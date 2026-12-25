"""Runs must stop when told to, keep what they have, and count what they sent."""

import json
import threading

import httpx
import pytest

from gd2 import run as run_module
from gd2.client import Client
from gd2.quota import Quota
from gd2.schema import Item, read_results

BODY = {"answers": {"q": {"type": "noul", "noul": 0.9, "confidence": 0.9}}, "usage": {"total_input_tokens": 9}}


def items(n):
    q = {"q": {"type": "noul", "instructions": "Is it?"}}
    return [Item(f"i{k}", "noul_facts", f"text {k}", q, {"q": True}) for k in range(n)]


@pytest.fixture
def go(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(run_module, "RUNS_DIR", tmp_path / "runs")

    def go(handler, n=40, catch=()):
        slept = []
        quota = Quota(tmp_path / "q.sqlite", clock=lambda: 1.8e9 + sum(slept), sleep=slept.append)
        client = Client(quota, tmp_path / "cache", transport=httpx.MockTransport(handler))
        try:
            run_module.run(client, items(n))
        except catch:
            pass
        out = max((tmp_path / "runs").iterdir(), key=lambda p: p.stat().st_mtime_ns)
        return client, json.loads((out / "meta.json").read_text()), read_results(out / "results.jsonl")

    return go


def after(n, late):
    """Answer n requests, then call late() for every other one."""
    lock, count = threading.Lock(), [0]

    def handler(request):
        with lock:
            count[0] += 1
            k = count[0]
        return httpx.Response(200, json=BODY) if k <= n else late()

    return handler


def interrupt():
    raise KeyboardInterrupt


def crash():
    raise RuntimeError("bug")


@pytest.mark.parametrize("late, error", [(interrupt, KeyboardInterrupt), (crash, RuntimeError)])
def test_interrupt_or_crash_stops_sending_and_saves(go, late, error):
    client, meta, results = go(after(10, late), catch=error)
    assert client.sent < 25  # the four workers may have started a few more
    assert len(results) == 10
    assert error.__name__ in meta["stopped_early"]


def test_persistent_429_ends_the_run(go):
    client, meta, results = go(lambda r: httpx.Response(429, json={"error": {"message": "slow down"}}))
    # 5 attempts per item; each of 4 workers may start one more item before the stop reaches it.
    assert client.sent <= 4 * 2 * 5
    assert "QuotaExceeded" in meta["stopped_early"] and results == []


def test_retries_are_counted_and_items_keep_their_order(go):
    seen, lock = set(), threading.Lock()

    def flaky(request):
        with lock:
            first = request.content not in seen
            seen.add(request.content)
        return httpx.Response(503 if first else 200, json=BODY)

    _, meta, results = go(flaky, n=12)
    assert meta["requests_sent"] == 24
    assert [r.item_id for r in results] == [f"i{k}" for k in range(12)]


def test_stopped_run_resumes_without_resending(go):
    _, meta, first = go(after(10, lambda: httpx.Response(401, json={"error": {"message": "no"}})))
    assert "AuthError" in meta["stopped_early"] and len(first) == 10
    client, meta, second = go(lambda r: httpx.Response(200, json=BODY))
    assert client.sent == 30 and meta["answers_from_cache"] == 10 and len(second) == 40


def test_undecodable_body_and_safety_block_are_item_errors(go):
    def handler(request):
        if b"text 1\"" in request.content:
            return httpx.Response(200, content=b"junk", headers={"content-encoding": "gzip"})
        if b"text 2\"" in request.content:
            return httpx.Response(400, json={"error": {"code": "safety", "status": "INVALID_ARGUMENT", "message": "blocked"}})
        return httpx.Response(200, json=BODY)

    _, meta, results = go(handler, n=4)
    errors = {r.item_id: r.error for r in results if r.error}
    assert set(errors) == {"i1", "i2"} and "safety" in errors["i2"]
    assert meta["stopped_early"] is None


def test_report_command_keeps_shop_reports_separate(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from gd2 import cli, report
    from gd2.shop import score

    used = []
    monkeypatch.setattr(report, "write_report", lambda d: used.append("suite"))
    monkeypatch.setattr(score, "write_shop_report", lambda d: used.append("shop"))
    for name in ("live-shop-1", "live-1"):
        cli.cmd_report(SimpleNamespace(run_dir=tmp_path / name))
    assert used == ["shop", "suite"]
