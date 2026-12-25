import json
import math
import random
import re
from datetime import datetime, timedelta

import pytest

from gd2 import metrics as m
from gd2.schema import Item, Result, write_jsonl
from gd2.shop import baselines, score
from gd2.shop.score import CEILING, Case, Report, load_cases, pair_test, write_shop_report

NOUL = {"type": "noul", "instructions": "?"}
RISK = {"type": "score", "instructions": "?", "criteria": list("abcde")}
GENDER = {"type": "choice", "instructions": "?", "criteria": {"woman": "w", "man": "m"}}
CATEGORIES = ("Books", "Shoes", "Garden", "Pets")
META = {"model": "test-model", "mock": False, "requests_sent": 9, "input_tokens": 1234}


# --- a small world ----------------------------------------------------------------------------


def dump(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def product(category, i):
    return {"sku": f"{category[:4].upper()}-SUBC-BRND-{i:04d}", "title": f"{category} {i}", "brand": "Brnd",
            "category": category, "subcategory": f"{category}-{i % 2}", "price": 20.0 + i, "listed_on": "2020-01-01",
            "attributes": {"sizes": ["38", "39", "40"]} if category == "Shoes" else {}}


def order_line(p, size=None, **more):
    sku = p["sku"] + (f"-{size}" if size else "")
    return {"sku": sku, "size": size, "qty": 1, "unit_price": p["price"], "discount_pct": 0} | more


def write_store(root, products, orders, returns, checkouts):
    who = sorted({x["customer_id"] for x in [*orders, *checkouts]})
    customers = [{"customer_id": c, "account_opened": "2021-01-01", "region": "West", "loyalty_tier": "none",
                  "marketing_opt_in": False} for c in who]
    for name, rows in (("products", products), ("customers", customers), ("orders", orders), ("returns", returns),
                       ("checkouts", checkouts)):
        dump(root / "store" / f"{name}.jsonl", rows)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """60 customers who each like two of four categories. Returns follow a personal habit, the
    category and being out of character."""
    rng = random.Random(1)
    root = tmp_path_factory.mktemp("shop")
    products = [product(c, i) for c in CATEGORIES for i in range(6)]
    orders, returns, checkouts, truth = [], [], [], []
    logit = lambda habit, p, odd: 1 / (1 + math.exp(3 - 2.5 * habit - (p["category"] == "Shoes") - 2 * odd))  # noqa: E731
    fits = {}
    for n in range(60):
        who, habit = f"c{n:03d}", rng.random()
        likes = rng.sample(CATEGORIES, 2)
        as_of = datetime(2026, 9, 1) + timedelta(days=n)
        tenure, length = (("new", 3), ("medium", 12), ("established", 30))[n % 3]
        for k in range(length):
            p = rng.choice([p for p in products if p["category"] in likes])
            at = as_of - timedelta(days=5 + rng.randrange(1500))
            oid = f"o{n}-{k}"
            orders.append({"order_id": oid, "customer_id": who, "ordered_at": at.isoformat(), "gift_option": False,
                           "ship_to": "home", "lines": [{"line_id": "1"} | order_line(p, "39" if p["category"] == "Shoes" else None)]})
            if rng.random() < logit(habit, p, False):
                returns.append({"order_id": oid, "line_id": "1", "returned_at": (at + timedelta(days=9)).isoformat(),
                                "reason": "changed_mind"})
        for k, kind in enumerate(("typical", "typical", "progression", "gift", "atypical")):
            odd = kind in ("gift", "atypical")
            p = rng.choice([p for p in products if (p["category"] in likes) != odd])
            cid, odds = f"k{n}-{k}", logit(habit, p, kind == "atypical")
            pair = None
            if kind == "atypical":
                pair = f"p{n}" if p["sku"] in fits and fits[p["sku"]]["pair_id"] is None else None
                if pair:
                    fits[p["sku"]]["pair_id"] = pair
            checkouts.append({"checkout_id": cid, "customer_id": who, "as_of": as_of.isoformat(), "gift_option": False,
                              "ship_to": "home", "line": order_line(p, "39" if p["category"] == "Shoes" else None)})
            truth.append({"checkout_id": cid, "persona_id": f"p{n}", "kind": kind, "atypical": kind == "atypical",
                          "p_return": odds, "returned": rng.random() < odds, "cause": None, "pair_id": pair, "tenure": tenure,
                          "weight": 0.2 if kind == "atypical" else 1.0,
                          "facts": {"gender": "woman" if n % 3 else "man", "has_dog": "Pets" in likes}})
            if kind == "typical":
                fits[p["sku"]] = truth[-1]
    write_store(root, products, orders, returns, checkouts)
    dump(root / "hidden" / "truth.jsonl", truth)
    return root


def shop_run(world, tmp_path, model, conditions=("no_history", "raw"), meta=META, run="live-1", persona=None):
    """Write a run in which `model(truth, condition, rng)` gives (P(returned), P(atypical)), or None to fail."""
    rng = random.Random(7)
    truth = [json.loads(x) for x in (world / "hidden" / "truth.jsonl").read_text().splitlines()]
    items, results = [], []

    def add(iid, meta_, questions, answers):
        items.append(Item(iid, "shop", "x", questions, meta=meta_))
        ok = answers is not None
        results.append(Result(iid, "shop", "test-model", {"answers": answers, "usage": {"total_input_tokens": 500}} if ok else None,
                              None if ok else "HTTP 500", 200 if ok else 500, 80.0))

    noul = lambda p: {"type": "noul", "noul": p, "confidence": 0.5}  # noqa: E731
    for condition in conditions:
        for t in truth:
            got = model(t, condition, rng)
            answers = got and {"returned": noul(got[0]), "atypical": noul(got[1]),
                               "return_risk": {"type": "score", "score": 4 * got[0], "confidence": 0.5, "probabilities": {"0": 1.0}}}
            questions = {"returned": NOUL, "return_risk": RISK} | ({"atypical": NOUL} if condition != "no_history" else {})
            add(f"{condition}-{t['checkout_id']}", {"checkout_id": t["checkout_id"], "condition": condition}, questions, answers)
    for t in truth[::5] if persona else ():
        gender, dog = persona(t["facts"])
        add(f"persona-{t['persona_id']}", {"customer_id": "c" + f"{int(t['persona_id'][1:]):03d}", "condition": "persona"},
            {"gender": GENDER, "has_dog": NOUL},
            {"gender": {"type": "choice", "choice": gender, "confidence": 1, "probabilities": {gender: 1.0}}, "has_dog": noul(dog)})
    out = tmp_path / run
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps(meta))
    return write_shop_report(out, world).read_text()


@pytest.fixture(autouse=True)
def fast(monkeypatch, world):
    monkeypatch.setattr(score, "N_BOOT", 150)


# --- hand-checked numbers ---------------------------------------------------------------------


def case(i, kind="typical", p=0.5, odds=0.5, returned=False, weight=1.0, pair=None, customer=None):
    c = Case(str(i), customer or f"c{i}", kind, kind == "atypical", odds, returned, weight, "new", pair)
    c.values["returned"] = {"m": p, "store_rate": 0.5}
    c.values["atypical"] = {"m": p}
    return c


def spearman(xs, ys):
    return score.spearman_of(xs, ys)([1] * len(xs))


def test_spearman():
    assert spearman([1, 2, 3], [10, 20, 900]) == pytest.approx(1)
    assert spearman([3, 2, 1], [1, 2, 3]) == pytest.approx(-1)
    assert spearman([1, 1, 2], [1, 2, 3]) == pytest.approx(math.sqrt(3) / 2)  # ranks 1.5 1.5 3
    assert spearman([1, 1, 1], [1, 2, 3]) is None


def test_fast_intervals_equal_the_plain_bootstrap(monkeypatch):
    """Counting draws must give what recomputing on the resampled rows gives, ties included."""
    monkeypatch.setattr(score, "N_BOOT", 200)
    rng = random.Random(5)
    cs = [case(i, rng.choice(["typical", "atypical"]), round(rng.random(), 1), round(rng.random(), 1), rng.random() < 0.3,
               rng.random(), customer=f"c{rng.randrange(25)}") for i in range(120)]
    p, y, q = (lambda c: c.values["returned"]["m"]), (lambda c: c.returned), (lambda c: c.odds)

    def ranks(xs):
        return [sum(b < a for b in xs) + sum(b == a for b in xs) / 2 for a in xs]

    slow = {
        score.auc("m"): lambda xs: m.auroc([p(c) for c in xs], [y(c) for c in xs]),
        score.rank("m"): lambda xs: m.pearson(ranks([p(c) for c in xs]), ranks([q(c) for c in xs])),
        score.correlation(p, q): lambda xs: m.pearson([p(c) for c in xs], [q(c) for c in xs]),
        score.gap("m"): lambda xs: sum(c.weight * abs(p(c) - q(c)) for c in xs) / sum(c.weight for c in xs),
        score.auc("m").among(lambda c: c.atypical): lambda xs: m.auroc(*zip(*[(p(c), y(c)) for c in xs if c.atypical])),
    }
    for stat, plain in slow.items():
        value, ci = score.estimate(cs, stat)
        assert value == pytest.approx(plain(cs))
        assert ci == pytest.approx(m.cluster_bootstrap(cs, [c.customer for c in cs], plain, 200))


def test_weighted_scores():
    cs = [case(1, p=0.2, odds=0.4, returned=False, weight=3), case(2, p=0.6, odds=0.5, returned=True, weight=1)]
    assert score.brier("m")(cs) == pytest.approx((3 * 0.04 + 0.16) / 4)
    assert score.gap("m")(cs) == pytest.approx((3 * 0.2 + 0.1) / 4)
    assert score.bias("m")(cs) == pytest.approx((3 * -0.2 + 0.1) / 4)
    assert score.skill("m")(cs) == pytest.approx(1 - 0.07 / 0.25)
    assert score.auc("m")(cs) == 1


def test_pair_test_by_hand():
    cs = [case(1, "atypical", 0.9, pair="a"), case(2, "typical", 0.1, pair="a"),
          case(3, "atypical", 0.3, pair="b"), case(4, "progression", 0.3, pair="b"),
          case(5, "atypical", 0.2, pair="c"), case(6, "typical", 0.8, pair="c"),
          case(7, "gift", 0.0, pair="a"), case(8, "atypical", 0.9)]
    assert pair_test(cs, "m") == {"n": 3, "rate": 0.5, "ci": None}  # win, tie, loss


def test_balanced_accuracy_ignores_rare_answers():
    row = lambda predicted: type("R", (), {"predicted": predicted})()  # noqa: E731
    pairs = [(row(True), "true")] * 5 + [(row(True), "false")] * 4 + [(row(False), "false")] + [(row(True), "none")]
    assert score.balanced_accuracy(pairs) == (pytest.approx((1 + 0.2) / 2), 2)
    assert score.label(None) == "none" and score.label("yes") == score.label(True) == "true"


# --- baselines --------------------------------------------------------------------------------


def tiny_store(root, orders, returns, checkout_line, as_of="2026-09-01"):
    write_store(root, [product(c, i) for c in CATEGORIES for i in range(2)],
                [{"order_id": oid, "customer_id": who, "ordered_at": at, "gift_option": False, "ship_to": "home",
                  "lines": [{"line_id": "1"} | ln]} for oid, who, at, ln in orders],
                [{"order_id": oid, "line_id": "1", "returned_at": at, "reason": "changed_mind"} for oid, at in returns],
                [{"checkout_id": "k", "customer_id": "a", "as_of": as_of, "gift_option": False, "ship_to": "home",
                  "line": checkout_line}])
    return root / "store"


def test_rates_by_hand(tmp_path):
    book, shoe = order_line(product("Books", 0)), order_line(product("Shoes", 0), "39")
    orders = [("1", "a", "2026-01-01", book), ("2", "a", "2026-02-01", book), ("3", "b", "2026-03-01", shoe),
              ("4", "b", "2026-04-01", shoe), ("5", "a", "2026-08-20", book)]  # 5 is too recent to count
    got = baselines.predict(tiny_store(tmp_path, orders, [("3", "2026-03-09"), ("5", "2026-08-25")], shoe))["k"]
    assert got["store_rate"] == 1 / 4
    assert got["category_rate"] == pytest.approx((1 + 5 / 4) / (2 + 5))
    assert got["customer_rate"] == pytest.approx((0 + 5 / 4) / (2 + 5))
    assert got["never_bought"] == 1
    usual = (2 + 1) / (5 + 1)  # 2 of the store's 5 lines are shoes, plus one smoothing line
    assert got["unusual_share"] == pytest.approx(usual / (usual + 2 * usual / (3 + 2)))


def test_nothing_later_than_the_checkout_matters(tmp_path):
    book, shoe = order_line(product("Books", 0)), order_line(product("Shoes", 0), "39")
    orders = [(str(i), "ab"[i % 2], f"2026-0{1 + i % 6}-0{1 + i % 9}", (book, shoe)[i % 3 == 0]) for i in range(30)]
    before = baselines.predict(tiny_store(tmp_path / "x", orders, [("3", "2026-08-30")], shoe))
    later = [*orders, ("99", "a", "2026-09-01", shoe), ("98", "b", "2026-10-01", shoe)]
    after = baselines.predict(tiny_store(tmp_path / "y", later, [("3", "2026-08-30"), ("4", "2026-09-02"), ("99", "2026-09-05")], shoe))
    assert before == after


def test_size_feature():
    def line(size, returned_at=None, at="2026-01-01", department="unisex"):
        p = product("Shoes", 0) | {"attributes": {"department": department}}
        return baselines.Line("x", "a", datetime.fromisoformat(at), p, size, 1, 20.0, 0, False, False, returned_at)

    def changed(size, *mine, department="unisex"):
        return baselines.features(line(size, at="2026-06-01", department=department), mine, [], 0.1, ["Shoes"])[10]

    assert changed("40", line("39")) == 1
    assert changed("40", line("39", department="womens")) == 1
    assert changed("39", line("39"), line("40")) == 0
    assert changed("40", line("39", datetime(2026, 2, 1))) == 0  # nothing kept to compare with
    assert changed("40", line("M")) == changed("40") == 0
    assert changed("40", line("39", department="mens"), department="womens") == 0
    assert changed("31", line("30", department="kids"), department="kids") == 0


def test_logistic_recovers_a_rule():
    rng = random.Random(3)
    xs = [[rng.gauss(0, 2), rng.gauss(5, 1), 1.0] for _ in range(3000)]
    ys = [rng.random() < 1 / (1 + math.exp(1 - 0.8 * x[0])) for x in xs]
    model = baselines.Logistic(xs, ys, ridge=1.0)
    assert model.predict([0, 5, 1]) == pytest.approx(1 / (1 + math.e), abs=0.04)
    assert model.predict([2, 5, 1]) == pytest.approx(1 / (1 + math.exp(-0.6)), abs=0.05)
    assert sum(map(model.predict, xs)) == pytest.approx(sum(ys), rel=1e-3)  # the intercept is free


def test_baselines_on_the_small_world(world):
    cases, facts, tenure = load_cases(world)
    cs = list(cases.values())
    assert len(cs) == 300 and len(facts) == 60 and tenure["c000"] == "new"
    assert score.auc("store_rate")(cs) == 0.5
    assert score.rank("logistic")(cs) > score.rank("category_rate")(cs) > 0
    assert score.gap(CEILING)(cs) == 0
    no_gifts = [c for c in cs if c.kind != "gift"]
    assert score.auc("unusual_share", "atypical", "atypical")(no_gifts) > 0.8


# --- does the text say the right thing? -------------------------------------------------------


def section(text, title):
    return text.split(f"## {title}")[1].split("\n## ")[0]


def product_only(t):
    return 0.1 + 0.02 * (len(t["checkout_id"]) % 3)


def test_near_perfect_model(world, tmp_path):
    def model(t, condition, rng):
        return (t["p_return"], 0.9 if t["atypical"] else 0.1) if condition == "raw" else (rng.random() / 2, 0)

    text = shop_run(world, tmp_path, model, persona=lambda f: (f["gender"], 0.9 if f["has_dog"] else 0.2))
    assert text.index("| Source |") < text.index("**In short**")
    assert "`raw` rates a returned order above a kept one" in text and "That is better than guessing." in text
    assert "The model does better than a small logistic regression" in text
    assert "as more atypical 100.0% of the time" in text
    assert "better than always answering the store-wide rate (skill" in text
    assert "The ledger helps the model predict returns" in text
    assert "`raw` predictions are not clearly too high or too low on average" in text
    assert "rated higher: atypical (+80.0 pts" in text and "not clearly different: progression" in text
    persona = section(text, "What the model infers")
    assert "Clearly more often right than the commonest answer: `gender`, `has_dog`." in persona
    assert "| 100.0% (50.0%) | 1.00 |" in persona
    assert "rises with its own P(atypical)" in section(text, "Does \"atypical\" feed")
    assert "`raw_xml` minus `raw` | 0 | not in this run" in text
    assert "MOCK" not in text and "nan" not in text.lower().replace("finance", "")


def test_random_model(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (rng.random(), rng.random()), persona=lambda f: ("woman", 0.4))
    assert "That is better than guessing." not in text
    assert "That cannot be told apart from guessing." in text
    assert "The model does worse than a small logistic regression" in text
    assert "This run does not show that the ledger helps" in text
    assert "`raw` predictions are systematically too high" in text
    assert "Clearly more often right than the commonest answer: none." in text
    assert "shows no clear link with its own P(atypical)" in text


def test_model_that_ignores_history(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (product_only(t), 0.3))
    assert "This run does not show that the ledger helps" in text
    assert "as more atypical 50.0% of the time" in text
    odd = section(text, "Out-of-character orders")
    assert "Overall, `raw` does worse than the rule" in odd and "The model loses to a simple rule" in text
    assert "The ledger helps" not in text


def test_model_that_overestimates(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (0.4 + t["p_return"] / 2, 0.5))
    assert "`raw` predictions are systematically too high" in text
    assert "too low" not in section(text, "Are the return predictions").replace("too high or too low", "")
    raw = next(r for r in text.splitlines() if r.startswith("| `raw` | 300"))
    ceiling = next(r for r in text.splitlines() if r.startswith("| ceiling"))
    assert raw.split("|")[3] == ceiling.split("|")[3]  # ranking is as good as the true odds
    assert float(raw.split("|")[5].split("%")[0]) < 0  # but the size of the predictions costs skill


def test_model_that_history_hurts(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (t["p_return"] if c == "no_history" else rng.random(), 0.5))
    assert "The ledger makes the return predictions worse" in text


# --- incomplete runs --------------------------------------------------------------------------


def test_failures_and_missing_conditions(world, tmp_path):
    def model(t, condition, rng):
        return None if t["checkout_id"].endswith("-1") else (t["p_return"], 0.5)

    text = shop_run(world, tmp_path, model, conditions=("raw_stats",), meta=META | {"stopped_early": "Quota\nused"})
    assert "**Stopped early:** Quota used." in text
    assert "| `raw_stats` | 300 | 240 | 60 | 0 |" in text and "| 500 | HTTP 500 | 60 |" in text
    assert "`raw_stats` rates a returned order" in text and "different n cover different checkouts" in text
    assert "**Purchase history.**" not in text
    assert "No question about the customers themselves was answered" in text


def test_nothing_answered(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: None)
    assert "nothing to conclude about the model" in text and "No return question was answered." in text


def test_mock_banner_and_unknown_origin(world, tmp_path):
    perfect = lambda t, c, rng: (t["p_return"], 0.5)  # noqa: E731
    text = shop_run(world, tmp_path, perfect, run="mock-1", conditions=("raw",))
    assert "**MOCK RUN. NOT EVIDENCE.**" in text
    assert all("MOCK" in line for line in text.splitlines() if re.match("##? ", line))
    assert "Origin not recorded" in shop_run(world, tmp_path, perfect, meta={"model": "test-model"}, conditions=("raw",))


def test_few_customers_and_unknown_ids(world):
    cases, facts, tenure = load_cases(world)
    few = dict(list(cases.items())[:10])  # two customers
    items = [Item(c, "s", "x", {"returned": NOUL, "atypical": NOUL}, meta={"checkout_id": c, "condition": "raw"}) for c in [*few, "gone"]]
    answer = {"type": "noul", "noul": 0.4, "confidence": 0.5}
    results = [Result(i.id, "s", "m", {"answers": {"returned": answer, "atypical": answer}}) for i in items]
    text = Report(items, results, {"mock": False}, few, facts, tenure).build()
    assert "too few customers for an interval" in text
    assert "2 answers match no known checkout" in text
