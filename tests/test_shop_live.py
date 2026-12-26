"""The full run takes hours: it must survive any stop, and any part of it must be a fair sample. Nothing here is sent."""

import json
import os
import random
import signal
import subprocess
import sys
import time
from collections import Counter

import httpx
import pytest

from gd2 import cli
from gd2 import run as run_module
from gd2.client import Client
from gd2.quota import Quota, QuotaExceeded
from gd2.schema import ROOT, Item, Result
from gd2.shop import live, score, view

NOUL = {"q": {"type": "noul", "instructions": "Is it?"}}
BODY = {"answers": {"q": {"type": "noul", "noul": 0.9, "confidence": 0.9}}, "usage": {"total_input_tokens": 9}}
ITEMS = [Item(f"i{k}", "shop_full", f"text {k}", NOUL) for k in range(40)]


@pytest.fixture
def make(tmp_path, monkeypatch):
    """A new client without any cache, as in a new container. `answer(n, text)` gives the reply to the nth request."""
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    count = Counter()

    def make(answer=lambda n, text: httpx.Response(200, json=BODY)):
        count["clients"] += 1
        slept, n = [], Counter()

        def handler(request):
            n["sent"] += 1
            return answer(n["sent"], json.loads(request.content)["input"])

        quota = Quota(tmp_path / f"q{count['clients']}.sqlite", clock=lambda: 1.8e9 + sum(slept), sleep=slept.append)
        return Client(quota, tmp_path / f"cache{count['clients']}", transport=httpx.MockTransport(handler))

    return make


def folder(out):
    return json.loads((out / "meta.json").read_text()), run_module.read_answers(out / "results.jsonl")


def stopping_after(n, stop):
    def answer(k, text):
        return httpx.Response(200, json=BODY) if k <= n else stop()
    return answer


def test_continues_in_the_same_folder_and_adds_up(make, tmp_path):
    out = tmp_path / "run"
    first = make(stopping_after(10, lambda: httpx.Response(401, json={"error": {"message": "no"}})))
    run_module.stream(first, ITEMS, out, {})
    meta, results = folder(out)
    assert meta["finished"] is None and "AuthError" in meta["stopped_early"]
    assert (meta["planned_items"], meta["answered"], len(results)) == (40, 10, 10)
    second = make()
    run_module.stream(second, ITEMS, out, {})
    again, results = folder(out)
    assert second.sent == 30 and sorted(r.item_id for r in results) == sorted(i.id for i in ITEMS)
    assert again["finished"] and again["stopped_early"] is None and again["started"] == meta["started"]
    assert again["answered"] == 40 and again["input_tokens"] == 360
    assert again["requests_sent"] == first.sent + 30 == meta["requests_sent"] + 30
    third = make()
    run_module.stream(third, ITEMS, out, {})
    assert third.sent == 0 and folder(out)[0] == again  # complete: nothing changes


def test_failed_requests_are_asked_again(make, tmp_path):
    def flaky(n, text):
        return httpx.Response(400, json={"error": {"message": "blocked"}}) if text == "text 3" else httpx.Response(200, json=BODY)

    out = tmp_path / "run"
    run_module.stream(make(flaky), ITEMS, out, {})
    meta, _ = folder(out)
    assert (meta["answered"], meta["errors"]) == (39, 1) and meta["finished"]
    client = make()
    run_module.stream(client, ITEMS, out, {})
    meta, results = folder(out)
    assert client.sent == 1 and (meta["answered"], meta["errors"], len(results)) == (40, 0, 41)


def test_daily_cap_stops_cleanly(make, tmp_path):
    out, client = tmp_path / "run", make()
    reserve, left = client.quota.reserve, iter(range(15))

    def capped(tokens):
        if next(left, None) is None:
            raise QuotaExceeded("daily budget is used up")
        return reserve(tokens)

    client.quota.reserve = capped
    run_module.stream(client, ITEMS, out, {})
    meta, results = folder(out)
    assert client.sent == len(results) == meta["answered"] == 15
    assert "daily budget" in meta["stopped_early"] and meta["finished"] is None


def test_an_outage_stops_the_run_but_safety_blocks_do_not(make, tmp_path):
    down = make(lambda n, text: httpx.Response(503, json={"error": {"message": "down"}}))
    run_module.stream(down, ITEMS, tmp_path / "a", {})
    meta, _ = folder(tmp_path / "a")
    assert "Outage" in meta["stopped_early"] and meta["finished"] is None and meta["errors"] < 30
    blocked = make(lambda n, text: httpx.Response(400, json={"error": {"message": "blocked"}}))
    run_module.stream(blocked, ITEMS, tmp_path / "b", {})
    assert folder(tmp_path / "b")[0]["errors"] == 40 and folder(tmp_path / "b")[0]["finished"]


def test_refuses_to_mix(make, tmp_path):
    out = tmp_path / "run"
    run_module.stream(make(), ITEMS[:5], out, {})
    changed = [*ITEMS[:4], Item("i4", "shop_full", "another text", NOUL)]
    before = (out / "results.jsonl").read_bytes()
    for items, mock in ((changed, False), (ITEMS[:6], False), (ITEMS[:5], True)):
        client = make()
        client.mock = mock
        with pytest.raises(SystemExit, match="other requests"):
            run_module.stream(client, items, out, {})
        assert client.sent == 0
    assert (out / "results.jsonl").read_bytes() == before
    run_module.stream(make(), ITEMS[:5][::-1], out, {})  # the order does not matter


def test_one_writer_at_a_time(make, tmp_path):
    journal = run_module.Journal(tmp_path / "run", make(), ITEMS, {})
    with pytest.raises(SystemExit, match="another process"):
        run_module.Journal(tmp_path / "run", make(), ITEMS, {})
    journal.file.close()
    run_module.Journal(tmp_path / "run", make(), ITEMS, {}).file.close()


@pytest.mark.parametrize("tail, kept", [(b'{"item_id": "i7", "sui', 3), ("n\u00e4".encode()[:2], 3), (None, 4)])
def test_a_cut_off_last_line(make, tmp_path, tail, kept):
    out = tmp_path / "run"
    out.mkdir()
    lines = [json.dumps(Result(f"i{k}", "shop_full", "m", BODY).__dict__).encode() for k in range(4)]
    path = out / "results.jsonl"
    path.write_bytes(b"\n".join(lines[:3]) + b"\n" + (tail or lines[3]))  # None: whole, but for its line end
    assert len(run_module.read_answers(path)) == kept
    client = make()
    run_module.stream(client, ITEMS, out, {})
    assert client.sent == 40 - kept and len(path.read_bytes().splitlines()) == 40 == len(folder(out)[1])


def test_damage_in_the_middle_is_not_hidden(tmp_path):
    path = tmp_path / "results.jsonl"
    path.write_text('{"half\n' + json.dumps(Result("a", "s", "m", BODY).__dict__) + "\n")
    with pytest.raises(ValueError, match="line 1 is damaged"):
        run_module.read_answers(path)


# --- the order of asking ----------------------------------------------------------------------


@pytest.fixture(scope="module")
def planned():
    return live.requests()


def test_any_first_part_is_a_fair_sample(planned):
    built = {i.id for c in view.CONDITIONS for i in view.build(view.load_store(), c)}
    assert len(planned) == len(built) and {i.id for i in planned} == built
    where = {}
    for n, i in enumerate(planned):
        if "checkout_id" in i.meta:
            where.setdefault(i.meta["checkout_id"], []).append(n)
    assert max(max(ns) - min(ns) for ns in where.values()) <= 6  # one checkout, asked in one go
    counts = Counter(i.meta["condition"] for i in planned)
    for part in (0.2, 0.4, 0.6, 0.8):
        so_far = Counter(i.meta["condition"] for i in planned[: int(part * len(planned))])
        for condition, n in counts.items():
            assert so_far[condition] / n == pytest.approx(part, abs=0.08), condition


def test_the_same_product_is_asked_together(planned):
    store = {c["checkout_id"]: view.base_sku(c["line"]["sku"]) for c in view.load_store().checkouts}
    run = [store[i.meta["checkout_id"]] for i in planned if "checkout_id" in i.meta]
    assert sum(a != b for a, b in zip(run, run[1:])) + 1 == len(set(run))


def test_limit_and_conditions():
    items = live.requests(["full", "raw"], 5)
    assert Counter(i.meta["condition"] for i in items) == {"raw": 5, "full": 5}
    assert len({i.meta["checkout_id"] for i in items}) == 5
    assert Counter(i.meta["condition"] for i in live.requests(["persona"], 4)) == {"persona": 4}
    with pytest.raises(SystemExit, match="unknown condition"):
        live.requests(["fulll"])


def test_durations():
    assert [live.seconds(x) for x in ("90s", "15m", "1h")] == [90, 900, 3600]
    for bad in ("15", "0m", "m", "1.5h"):
        with pytest.raises(ValueError):
            live.seconds(bad)


# --- from start to report, with made-up answers -------------------------------------------------


def shop(*args, **more):
    return subprocess.Popen([sys.executable, "-c", f"import sys; from gd2 import run, cli; from gd2.shop import score; score.N_BOOT = 40; run.RUNS_DIR = __import__('pathlib').Path({str(more['runs'])!r}); "
                             f"cli.main({['shop', *map(str, args)]!r})"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


@pytest.mark.parametrize("sign", [signal.SIGTERM, signal.SIGKILL])
def test_killed_run_ends_like_one_that_was_not(tmp_path, sign):
    whole = shop("eval", "--mock", "--limit", 120, runs=tmp_path / "a")
    broken = shop("eval", "--mock", "--limit", 120, runs=tmp_path / "b")
    while not (out := next((tmp_path / "b").glob("*/results.jsonl"), None)) or out.read_bytes().count(b"\n") < 60:
        assert broken.poll() is None
        time.sleep(0.01)
    broken.send_signal(sign)
    broken.wait()
    out = out.parent
    meta, results = folder(out)
    assert 60 <= len(results) < 840 and meta["finished"] is None
    assert (meta["stopped_early"] is None) == (sign == signal.SIGKILL)
    assert not (out / "items.jsonl").exists()
    log = shop("eval", "--mock", "--run-dir", out, runs=tmp_path).communicate()[0]
    assert whole.wait() == 0
    meta, results = folder(out)
    assert meta["finished"] and len(results) == len({r.item_id for r in results}) == meta["answered"] == meta["planned_items"] == 840, log
    texts = []
    for run in (out, next((tmp_path / "a").iterdir())):
        data = json.loads((run / "report.json").read_text())
        assert data["progress"]["finished"] is True
        data["meta"] = data["progress"] = None
        data["sections"] = [s for s in data["sections"] if not s["title"].startswith("Errors, speed")]
        texts.append(json.dumps(data))
    assert texts[0] == texts[1]


@pytest.fixture(scope="module")
def answers():
    """A made-up answer to every request of the full run."""
    rng, out = random.Random(1), []
    noul = lambda: {"type": "noul", "noul": rng.random(), "confidence": 0.5}  # noqa: E731
    for item in live.requests():
        got = {}
        for key, q in item.questions.items():
            if q["type"] == "noul":
                got[key] = noul()
            else:
                options = list(q["criteria"]) if q["type"] == "choice" else [str(n) for n in range(len(q["criteria"]))]
                pick = rng.randrange(len(options))
                got[key] = {"type": q["type"], "confidence": 1, "probabilities": {o: float(n == pick) for n, o in enumerate(options)}} | (
                    {"choice": options[pick]} if q["type"] == "choice" else {"score": float(pick)})
        out.append(Result(item.id, item.suite, "gemini-decision-2", {"answers": got, "usage": {"total_input_tokens": 9}}, ts=1.0))
    return out


def unfinished(answers, n, tmp_path):
    out = tmp_path / f"live-shop-{n}"
    items = live.requests()
    out.mkdir()
    (out / "results.jsonl").write_text("".join(json.dumps(r.__dict__) + "\n" for r in answers[:n]) + '{"cut off')
    meta = {"model": "gemini-decision-2", "mock": False, "started": 1.0, "updated": 2.0 if n else None, "stopped_early": None,
            "finished": 3.0 if n == len(items) else None, "requests_hash": run_module.requests_hash(items, "gemini-decision-2"),
            "conditions": None, "limit": None}
    (out / "meta.json").write_text(json.dumps(meta))
    return out


@pytest.mark.parametrize("n", [0, 1, 20, 300, 4500])
def test_report_at_any_moment(answers, tmp_path, monkeypatch, n):
    monkeypatch.setattr(score, "N_BOOT", 40)
    out = unfinished(answers, n, tmp_path)
    text = score.write_shop_report(out).read_text()
    data = json.loads((out / "report.json").read_text())
    done = n == 4500
    assert data["progress"] == {"planned": 4500, "answered": n, "errors": 0, "updated": 2.0 if n else None, "finished": done}
    assert all(v["provisional"] is not done for v in data["verdicts"])
    assert ("PROVISIONAL" in text) is not done and text.count("(provisional)") == (0 if done else 7 + 13 + 1)
    assert text.count("Too little data so far") == (11 if n < 100 else 0)
    if n >= 20:  # every row of the summary covers the same orders
        assert {data["scores"][s]["n"] for s in (*score.MAIN, "logistic_full", "ceiling")} == {data["meta"]["checkouts"]}
        assert data["meta"]["checkouts"] == len(data["checkouts"]["rows"])
    if n < 100:
        assert {v["verdict"] for v in data["verdicts"]} == {"undecided"}


def test_report_refuses_requests_it_cannot_rebuild(answers, tmp_path):
    out = unfinished(answers, 5, tmp_path)
    meta = json.loads((out / "meta.json").read_text())
    (out / "meta.json").write_text(json.dumps(meta | {"requests_hash": "0"}))
    with pytest.raises(SystemExit, match="Check out the commit"):
        score.write_shop_report(out)


def test_watch_follows_a_run_to_its_end(tmp_path, monkeypatch):
    out, to, naps, reports = tmp_path / "run", tmp_path / "site", [], []
    out.mkdir()

    def state(**meta):
        (out / "meta.json").write_text(json.dumps({"updated": 1, "finished": None, "stopped_early": None} | meta))

    def report(run_dir):
        reports.append(len(reports))
        if len(reports) == 2:
            raise ValueError("half a file")
        (run_dir / "report.json").write_text(f'{{"n": {len(reports)}}}')

    def nap(_):
        naps.append((to / "results.json").read_text())
        state(**({}, {"updated": 2}, {"updated": 2}, {"updated": 2, "finished": 3})[len(naps) - 1])

    monkeypatch.setattr(score, "write_shop_report", report)
    monkeypatch.setattr(live.time, "sleep", nap)
    monkeypatch.setattr(os, "nice", lambda _: 0)
    state()
    live.watch(out, 900, to)
    # Unchanged: no new report. A failed one: the old copy stays, and the next round tries again.
    assert naps == ['{"n": 1}', '{"n": 1}', '{"n": 1}', '{"n": 3}'] and (to / "results.json").read_text() == '{"n": 4}'
    assert sorted(p.name for p in to.iterdir()) == ["results.json"]


def test_command_line_refuses_unclear_requests(tmp_path):
    for args, why in ((["watch"], "needs --run-dir"), (["report"], "needs --run-dir"), (["watch", "--run-dir", tmp_path], "needs --to"),
                      (["eval", "--mock", "--run-dir", tmp_path, "--limit", 3], "leave them out"),
                      (["eval", "--mock", "--run-dir", tmp_path], "not a run that can be continued")):
        with pytest.raises(SystemExit, match=why):
            cli.main(["shop", *map(str, args)])
