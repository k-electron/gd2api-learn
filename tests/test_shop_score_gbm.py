"""The comparison with a GBM: its two verdicts, and that no GBM figure shows before the run on past purchases is finished.
Every GBM estimate here is planted; the real ones are not read."""

import json
import random

import pytest

from gd2 import cli
from gd2.schema import Item, Result, write_jsonl
from gd2.shop import gbm, score
from gd2.shop.score import CEILING, GBM, Report, write_shop_report
from test_shop_score import META, NOUL, RISK, case, fast, section, shop_run, world  # noqa: F401

QUESTIONS = {"returned": NOUL, "return_risk": RISK, "atypical": NOUL}
TESTED = {"log_loss": 0.4, "auroc": 0.7}
VALIDATION = {"learned_lines": 500, "learned_until": "2025", "scored_lines": 300, "scored_returns": 40, "scored_from": "2025", "scored_until": "2026",
              "gbm": TESTED, "logistic_full": TESTED, "store_rate": TESTED, "grid": ["everything tried"],
              "gbm_minus_logistic_full": {k: {"difference": 0.0, "interval": [-0.1, 0.1]} for k in TESTED}}


def saved_with(checkouts, past, returned, **more):
    return {"learned_lines": 1234, "validation": VALIDATION, "checkouts": checkouts, "past": past, "past_returned": returned} | more


# --- the two verdicts, on planted cases -------------------------------------------------------


def planted(google, rival, mock=False, n=800, seed=1):
    """A report on n orders and 1,500 past purchases. `google(odds, rng)` and `rival(odds, rng)` give the chance each states."""
    rng, cases = random.Random(seed), {}
    clip = lambda p: min(0.99, max(0.01, p))  # noqa: E731
    answer = lambda odds: (p := clip(google(odds, rng)), 4 * p, 0.3)  # noqa: E731
    for i in range(n):
        c = case(f"c{i}", "atypical" if i % 2 else "typical", odds=rng.uniform(0.02, 0.6), customer=f"u{(i * 7 + i % 2 * 3) % 200}", pair=i // 2)
        c.returned, c.age, c.tenure = rng.random() < c.odds, "launch" if i < 20 else "established", ("new", "established")[i % 4 > 1]
        c.values["returned"] = {"store_rate": 0.31, "logistic_full": clip(c.odds + rng.gauss(0, 0.1)), CEILING: c.odds}
        for question, value in zip(score.ASKED, answer(c.odds)):
            c.values[question]["full"] = value
        cases[c.id] = c
    odds = {f"o{i}/L1": rng.uniform(0.02, 0.6) for i in range(1500)}
    saved = saved_with({c.id: clip(rival(c.odds, rng)) for c in cases.values()}, {k: clip(rival(p, rng)) for k, p in odds.items()},
                       [k for k, p in odds.items() if rng.random() < p])
    report = Report([], [], {"mock": mock}, cases, {}, {})
    report.join_gbm(saved, {k: answer(p) for k, p in odds.items()}, 1600)
    return report


def noisy(size):
    return lambda odds, rng: odds + rng.gauss(0, size)


CASES = {  # Google, the GBM, G1, G2
    "better": (noisy(0.05), noisy(0.2), "holds_up", "holds_up"),
    "worse": (noisy(0.3), noisy(0.05), "falls_short", None),
    "worse, but it adds something": (noisy(0.2), noisy(0.12), "falls_short", "holds_up"),
    "the same estimates": (lambda odds, rng: 0.05 + 0.9 * odds, lambda odds, rng: odds, "holds_up", "falls_short"),
    "useless": (lambda odds, rng: rng.random(), noisy(0.1), "falls_short", None),
    "always the same": (lambda odds, rng: 0.2, noisy(0.1), "undecided", "falls_short"),
    "neither knows anything": (lambda odds, rng: rng.random(), lambda odds, rng: rng.random(), None, None),
}


@pytest.mark.parametrize("what", CASES)
def test_verdicts(what):
    google, rival, *wanted = CASES[what]
    got = planted(google, rival).gbm_verdicts()
    assert [v["number"] for v in got] == ["G1", "G2"]
    for v, want in zip(got, wanted):
        assert v["verdict"] == want if want else v["verdict"] != "holds_up", v["why"]
    if what == "always the same":
        assert got[0]["why"].startswith("Cannot be judged") and got[0]["skill"] is None


def test_marks():
    e = score.Estimate
    assert [score.mark_level(x) for x in (e(0.0, (-0.1, 0.1)), e(-0.01, (-0.1, 0.0)), e(-0.05, (-0.1, -0.001)), e(0.1, (0.01, 0.2)))] == [1, 0, -1, 1]


def test_the_section_and_its_data():
    report = planted(noisy(0.05), noisy(0.2))
    got = report.gbm_data()
    assert got["status"] == "ready" and not got["shuffled"]
    assert got["learned"]["planned"] == 1600 and got["learned"]["complete"] == 1500 and got["learned"]["gbm_lines"] == 1234
    assert list(got["weights"]["gbm_google"]) == ["gbm", "returned", "return_risk", "atypical"] and list(got["weights"]["gbm_control"]) == ["gbm"]
    assert got["weights"]["gbm_control"]["gbm"] > 0 and "grid" not in got["validation"]
    assert list(got["sources"]) == ["full", "logistic_full", *GBM, CEILING]
    assert got["sources"]["gbm"]["rank"].value < got["sources"]["gbm_google"]["rank"].value
    assert 0.1 < got["sources"]["full"]["caught_10"].value < got["sources"][CEILING]["caught_10"].value + 0.1

    groups = got["differences"]
    assert {k: (g["n"], g["enough"]) for k, g in groups.items()} == {"all": (800, True), "out_of_character": (400, True), "new_customers": (400, True), "new_products": (20, False)}
    for g in groups.values():
        assert [(d["a"], d["b"]) for d in g["rows"]] == [("full", "gbm"), ("gbm", "logistic_full"), ("gbm_google", "gbm_control"), ("gbm_google", "gbm"), ("gbm_google", "full")]
    first, own = groups["all"]["rows"][0], got["sources"]
    for what in ("rank", "auroc", "skill", "brier", "gap"):
        assert first[what].value == pytest.approx(own["full"][what].value - own["gbm"][what].value) and first[what].ci
    assert got["verdicts"][0]["numbers"]["minus_gbm"] == first["rank"] and got["verdicts"][1]["numbers"]["gain"] == groups["all"]["rows"][2]["rank"]

    text = "\n".join(report.against_gbm())
    assert "We added this test after the results of the full run were known" in text and "100 without a complete answer are left out" in text
    assert "New products (too few to tell)" in text and "new products, " not in text  # no word on whether that is clear


def test_contest():
    report = planted(noisy(0.05), noisy(0.2))
    for i, c in enumerate(report.cases.values()):
        c.tenure, c.age = ("new", "medium", "established")[i % 3], ("launch", "young", "established")[i % 5 % 3]
        c.category = "Rare" if i < 29 else "Books" if i < 59 else "Pets"
    got = report.contest()
    assert got["sources"] == ("logistic_full", "full", "gbm", "gbm_google", CEILING)
    assert [g["key"] for g in got["groups"]] == ["all", "usual", "out_of_character", "new_customers", "medium_customers", "established_customers",
                                                  "new_products", "young_products", "established_products", "category:Books", "category:Pets"]
    groups = {g["key"]: g for g in got["groups"]}
    assert groups["usual"]["n"] == groups["out_of_character"]["n"] == 400 and groups["category:Books"]["n"] == 30 and groups["category:Books"]["title"] == "Books"
    for g in got["groups"]:
        assert list(g) == ["key", "title", "n", "customers", "enough", "sources", "minus_gbm", "minus_full", "minus_regression"] and g["title"] and g["enough"]
        assert tuple(g["sources"]) == got["sources"] and list(g["minus_gbm"]) == ["logistic_full", "full", "gbm_google"]
        assert list(g["minus_full"]) == ["gbm_google"] and list(g["minus_regression"]) == ["full", "gbm", "gbm_google"]
        for x in g["sources"].values():
            assert x.keys() == {"rank", "auroc", "gap", "bias", "brier", "skill", "caught_10"} and all(isinstance(e, score.Estimate) for e in x.values())
        for diff in (*g["minus_gbm"].values(), *g["minus_full"].values(), *g["minus_regression"].values()):
            assert list(diff) == ["rank", "auroc", "gap"]
        there, back = g["minus_gbm"]["logistic_full"], g["minus_regression"]["gbm"]
        for k in there:
            assert (-there[k].value, -there[k].ci[1], -there[k].ci[0]) == pytest.approx((back[k].value, *back[k].ci))
        assert [g["sources"][CEILING][k].value for k in ("rank", "gap", "bias")] == [1, 0, 0]

    # the same figures as elsewhere in the report
    for x, own in groups["all"]["sources"].items():
        assert {k: own[k] for k in (*score.MEASURES, "caught_10")} == {k: v for k, v in report.gbm_sources()[x].items() if k != "n"}
        assert own["bias"] == report.scores(x)["bias"]
    for key, found in report.gbm_differences().items():
        rows = {(d["a"], d["b"]): {k: d[k] for k in ("rank", "auroc", "gap")} for d in found["rows"]}
        got = groups[key]
        assert {x: got["minus_gbm"][x] for x in ("full", "gbm_google")} == {x: rows[x, "gbm"] for x in ("full", "gbm_google")}
        assert got["minus_full"] == {"gbm_google": rows["gbm_google", "full"]} and got["minus_regression"]["gbm"] == rows["gbm", "logistic_full"]
    for key, split, want in (("medium_customers", "tenure", "medium"), ("young_products", "product_age", "young")):
        assert all(groups[key]["sources"][x][k] == report.group(x, split, want)[k] for x in ("full", "gbm") for k in ("rank", "auroc", "bias"))


def test_odds_bands_by_hand():
    report = planted(noisy(0.05), noisy(0.2), n=8)
    for c, odds in zip(report.cases.values(), (0, 0.05, 0.07, 0.2, 0.3, 0.49, 0.5, 1)):
        c.odds, c.weight = odds, 1 + odds
        c.values["returned"] |= {"full": odds / 2, CEILING: odds}
    bands = report.contest()["odds_bands"]
    assert [(b["from"], b["to"], b["n"]) for b in bands] == [(0, 0.05, 1), (0.05, 0.1, 2), (0.1, 0.2, 0), (0.2, 0.3, 1), (0.3, 0.5, 2), (0.5, 1, 2)]
    assert bands[1]["true_odds"] == pytest.approx(0.06) and bands[1]["said"]["full"] == pytest.approx(0.03) and bands[5]["said"]["full"] == 0.375
    assert bands[2]["true_odds"] is None and set(bands[2]["said"].values()) == {None}
    assert all(b["said"][CEILING] == b["true_odds"] for b in bands)


def test_lift_by_hand():
    report = planted(noisy(0.05), noisy(0.2), n=40)
    for c in report.cases.values():
        c.values["returned"]["full"], c.values["returned"]["gbm"], c.odds = (0.3, 0.2, 0.7) if c.atypical else (0.2, 0.2, 0.4)
        c.values["returned"][CEILING] = c.odds
    got = report.gbm_lift()
    assert got["pairs"] == 20 and got["sources"]["full"]["lift"].value == pytest.approx(0.1)
    assert got["sources"]["full"]["minus_true"].value == pytest.approx(-0.2)
    assert got["sources"]["gbm"]["lift"].value == 0 and got["sources"][CEILING]["lift"].value == pytest.approx(0.3)


def test_a_mock_report_hides_how_the_gbm_does():
    shown = {mock: planted(noisy(0.05), lambda odds, rng: odds, mock=mock).gbm_sources() for mock in (True, False)}
    assert shown[False]["gbm"]["rank"].value > 0.99
    assert abs(shown[True]["gbm"]["rank"].value) < 0.15 and abs(shown[True]["gbm_control"]["rank"].value) < 0.15


# --- when it may be shown ---------------------------------------------------------------------


@pytest.fixture
def shop(world, tmp_path):  # noqa: F811
    """The small world with a planted gbm.json, whose estimates are the true odds. Gives (shop folder, its keys of past purchases)."""
    root = tmp_path / "shop"
    root.mkdir()
    for part in ("store", "hidden"):
        (root / part).symlink_to(world / part)
    rng = random.Random(3)
    truth = [json.loads(x) for x in (world / "hidden" / "truth.jsonl").read_text().splitlines()]
    past = {f"o{i}/L1": rng.uniform(0.05, 0.6) for i in range(200)}
    saved = saved_with({t["checkout_id"]: t["p_return"] for t in truth}, past, [k for k, p in past.items() if rng.random() < p], store_hash=gbm.store_hash(root / "store"))
    (root / "gbm.json").write_text(json.dumps(saved))
    return root


def past_run(tmp_path, name="live-shop-past-1", n=200, fail=0, **meta):
    """A run on past purchases whose first `fail` answers are missing, and the next lacks one of the three."""
    rng, items, results = random.Random(4), [], []
    for i in range(n):
        items.append(Item(f"past-{i}", "shop_past", "x", QUESTIONS, meta={"order_line": f"o{i}/L1", "condition": "full"}))
        p = rng.uniform(0.05, 0.6)
        answers = {k: {"type": "noul", "noul": p, "confidence": 0.5} for k in ("returned", "atypical")}
        answers["return_risk"] = {"type": "score", "score": 4 * p, "confidence": 0.5, "probabilities": {"0": 1.0}}
        if fail and i == fail:
            del answers["atypical"]
        if i >= fail:
            results.append(Result(f"past-{i}", "shop_past", "test-model", {"answers": answers}, None, 200, 80.0))
    out = tmp_path / "runs" / name
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps({"model": "test-model", "mock": False, "past": True, "limit": None, "started": 1, "finished": 9.0, "stopped_early": None,
                                               "planned_items": n, "answered": len(results), "errors": fail} | meta))
    return out


def good(t, condition, rng):
    return min(0.99, max(0.01, t["p_return"] + rng.gauss(0, 0.1))), 0.9 if t["atypical"] else 0.1


@pytest.fixture
def main_run(shop, tmp_path):
    shop_run(shop, tmp_path / "runs", good, run="live-shop-1")
    return tmp_path / "runs" / "live-shop-1"


def read(run):
    return (run / "report.md").read_text(), json.loads((run / "report.json").read_text())


def is_waiting(run, because):
    text, data = read(run)
    body = section(text, "An extra test: Google against a GBM").splitlines()
    assert [x for x in body if x] == [f"The comparison with a GBM (gradient boosted decision trees) is waiting: {data['gbm']['why']}."]
    assert because in data["gbm"]["why"] and data["gbm"].keys() == {"status", "why"} and data["gbm"]["status"] == "waiting"
    assert not set(GBM) & {*data["scores"], *data["checkouts"]["columns"], *data["calibration"], *data["distributions"], *data["caught"]["sources"]}
    assert not any(set(GBM) & {*sources} for groups in data["splits"].values() for sources in groups.values()) and data["contest"] is None
    assert "| GBM" not in text
    return True


def test_nothing_shows_before_the_past_run_is_finished(shop, main_run, tmp_path, monkeypatch):
    before = read(main_run)
    assert is_waiting(main_run, "--past-run")
    monkeypatch.setattr(gbm, "load", lambda *_: pytest.fail("the GBM's estimates were read"))
    for n, (because, meta) in enumerate({"200 of 200 past": {"finished": None}, "150 of 200 past": {"stopped_early": "cap", "answered": 150},
                                         "only about the first 50": {"limit": 50}}.items()):
        write_shop_report(main_run, shop, past_run(tmp_path, f"live-shop-past-{n}", **meta))
        assert is_waiting(main_run, because) and not (main_run / score.PAST_RUN).exists()  # an unfinished run is not remembered
    write_shop_report(main_run, shop, past_run(tmp_path, "live-shop-past-few", n=20))
    assert is_waiting(main_run, "only 20 past purchases")
    write_shop_report(main_run, shop)
    assert read(main_run) == before


def test_wrong_folders_are_refused(shop, main_run, tmp_path):
    before = read(main_run)
    wrong = [past_run(tmp_path, "mock-shop-past-1"), past_run(tmp_path, "live-shop-past-2", mock=True), past_run(tmp_path, "live-shop-past-3", model="other"),
             past_run(tmp_path, "live-shop-past-4", past=False), main_run, tmp_path / "nothing"]
    for folder in wrong:
        with pytest.raises(SystemExit):
            write_shop_report(main_run, shop, folder)
    assert read(main_run) == before and not (main_run / score.PAST_RUN).exists()


def test_a_finished_past_run_is_used_and_remembered(shop, main_run, tmp_path):
    _, before = read(main_run)
    write_shop_report(main_run, shop, past_run(tmp_path, fail=7))
    text, data = read(main_run)
    assert json.dumps(data["verdicts"]) == json.dumps(before["verdicts"]) and len(data["verdicts"]) == 7
    changed = {k for k in data if data[k] != before[k]}
    assert changed == {"scores", "checkouts", "gbm", "sections", "calibration", "distributions", "caught", "splits", "contest"}
    joined = [(data["distributions"], before["distributions"], {"gbm", "gbm_google"}), (data["caught"]["sources"], before["caught"]["sources"], {"gbm", "gbm_google"})]
    joined += [(data["scores"], before["scores"], set(GBM)), (data["calibration"], before["calibration"], {"gbm", "gbm_google", "logistic_full"})]
    joined += [(sources, before["splits"][split][want], {"gbm", "gbm_google"}) for split, groups in data["splits"].items() for want, sources in groups.items()]
    assert all("logistic_full" in now for now, _, _ in joined)
    for now, then, new in joined:  # nothing that was there changed
        assert now.keys() - then.keys() == new and {k: v for k, v in now.items() if k in then} == then
        assert "full" not in now or all(now[x].keys() == now["full"].keys() for x in new if isinstance(now[x], dict))
    assert data["contest"]["groups"][0]["sources"]["gbm"]["rank"] == data["scores"]["gbm"]["rank"]
    width = len(before["checkouts"]["columns"])
    assert data["checkouts"]["columns"][width:] == list(GBM) and [r[:width] for r in data["checkouts"]["rows"]] == before["checkouts"]["rows"]
    for title, same in ((b["title"], a == b) for a, b in zip(data["sections"], before["sections"])):
        assert same or title in ("All sources, all measures", "An extra test: Google against a GBM"), title
    assert data["gbm"]["learned"]["planned"] == 200 and data["gbm"]["learned"]["complete"] == 192
    assert data["scores"]["gbm"]["rank"]["value"] == 1 and "8 without a complete answer are left out" in text
    assert "| GBM + Google |" in section(text, "All sources, all measures")

    write_shop_report(main_run, shop)  # remembered, wherever the runs are moved together
    assert read(main_run)[1] == data
    (tmp_path / "runs").rename(tmp_path / "moved")
    main_run = tmp_path / "moved" / "live-shop-1"
    write_shop_report(main_run, shop)
    assert read(main_run)[1] == data
    (tmp_path / "moved" / "live-shop-past-1").rename(tmp_path / "gone")
    write_shop_report(main_run, shop)
    assert is_waiting(main_run, "there is no run folder live-shop-past-1")


def test_waits_when_the_store_or_the_run_itself_does_not_fit(shop, main_run, tmp_path):
    past = past_run(tmp_path)
    saved = json.loads((shop / "gbm.json").read_text())
    (shop / "gbm.json").write_text(json.dumps(saved | {"store_hash": "other"}))
    write_shop_report(main_run, shop, past)
    assert is_waiting(main_run, "gbm.json was built from another version of the store") and str(tmp_path) not in read(main_run)[0]
    (shop / "gbm.json").unlink()
    write_shop_report(main_run, shop, past)
    assert is_waiting(main_run, "there is no gbm.json")
    (shop / "gbm.json").write_text(json.dumps(saved))
    (main_run / "meta.json").write_text(json.dumps(META | {"finished": None}))
    write_shop_report(main_run, shop, past)
    assert read(main_run)[1]["gbm"] == {"status": "waiting", "why": "this run is not finished itself"}


def test_mock_goes_with_mock(shop, tmp_path):
    shop_run(shop, tmp_path / "runs", good, run="mock-shop-1", meta=META | {"mock": True})
    run = tmp_path / "runs" / "mock-shop-1"
    with pytest.raises(SystemExit, match="mock"):
        write_shop_report(run, shop, past_run(tmp_path))
    write_shop_report(run, shop, past_run(tmp_path, "mock-shop-past-1", mock=True, limit=200))
    text, data = read(run)
    assert data["gbm"]["shuffled"] and "are shuffled in this mock run" in text
    assert abs(data["scores"]["gbm"]["rank"]["value"]) < 0.3  # planted as the true odds
    assert data["mock"] and data["contest"]["groups"][0]["sources"]["gbm"]["rank"] == data["scores"]["gbm"]["rank"]


def test_command_line(shop, main_run, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(score, "SHOP_DIR", shop)
    monkeypatch.setattr(write_shop_report, "__defaults__", (shop, None))
    past = past_run(tmp_path, finished=None)
    cli.main(["shop", "report", "--run-dir", str(main_run), "--past-run", str(past)])
    said = capsys.readouterr().out
    assert "No comparison with a GBM yet: 200 of 200 past purchases are answered. Give --past-run again" in said and "report.md" in said
    cli.main(["shop", "report", "--run-dir", str(main_run), "--past-run", str(past_run(tmp_path))])
    assert "No comparison" not in capsys.readouterr().out and read(main_run)[1]["gbm"]["status"] == "ready"
    for wrong in (["eval", "--mock"], ["watch", "--run-dir", str(main_run), "--to", str(tmp_path)], ["report", "--run-dir", str(past)]):
        with pytest.raises(SystemExit, match="past-run"):
            cli.main(["shop", *wrong, "--past-run", str(past)])


def test_questions_are_those_of_the_plan():
    from gd2.schema import ROOT

    plan = (ROOT / "docs" / "shop-goals.md").read_text()
    for n, row in enumerate(score.GBM_QUESTIONS, 1):
        assert f"| G{n} | {' | '.join(row)} |" in plan
