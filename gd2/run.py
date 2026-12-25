"""Run suites through the client and save everything needed to rebuild the report."""

from __future__ import annotations

import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .client import AuthError, estimate_tokens
from .quota import QuotaExceeded
from .report import write_report
from .schema import DATA_DIR, RUNS_DIR, Item, Result, read_items, write_jsonl


def load(suites: list[str] | None, limit: int | None = None) -> list[Item]:
    """Load suites from data/. `limit` keeps the first N items of each suite."""
    available = {p.stem: p for p in sorted(DATA_DIR.glob("*.jsonl"))}
    names = list(dict.fromkeys(suites or available))  # a suite named twice runs once
    if unknown := set(names) - set(available):
        raise SystemExit(f"unknown suite(s) {sorted(unknown)}; have {list(available)}")
    return [item for name in names for item in read_items(available[name])[:limit]]


def plan(items: list[Item], model: str) -> dict[str, int]:
    """Worst-case cost: assumes nothing is served from cache."""
    return {
        "requests": len(items),
        "est_tokens": sum(estimate_tokens(i.request(model)) for i in items),
    }


def run(
    client, items: list[Item], *, fresh: bool = False, repeat: int = 0, workers: int = 4,
    name: str = "", report=write_report,
) -> Path:
    mock = bool(getattr(client, "mock", False))
    started = time.time()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime(started))
    out = RUNS_DIR / f"{'mock' if mock else 'live'}-{name}{stamp}"
    out.mkdir(parents=True, exist_ok=True)

    sent_before = client.sent
    done: dict[int, Result] = {}
    failure: BaseException | None = None
    pool = ThreadPoolExecutor(workers)
    futures = {
        pool.submit(client.ask, i, fresh=fresh, repeat=repeat): n for n, i in enumerate(items)
    }
    try:
        for future in as_completed(futures):
            done[futures[future]] = future.result()
            if len(done) % 50 == 0 or len(done) == len(items):
                print(f"  {len(done)}/{len(items)}", flush=True)
    except BaseException as e:  # Ctrl-C too: never keep sending after a stop
        failure = e
    pool.shutdown(wait=True, cancel_futures=True)
    # Requests already in flight finished during the shutdown; keep their answers.
    for future, n in futures.items():
        if not future.cancelled() and future.exception() is None:
            done[n] = future.result()
    results = [done[n] for n in sorted(done)]
    stopped = f"{type(failure).__name__}: {failure}" if failure else None

    live = [r for r in results if not r.cached]
    meta = {
        "model": client.model,
        "mock": mock,
        "started": started,
        "finished": time.time(),
        "suites": list(Counter(i.suite for i in items)),
        "planned_items": len(items),
        "stopped_early": stopped,
        "requests_sent": client.sent - sent_before,
        "answers_from_cache": len(results) - len(live),
        "input_tokens": sum(
            (r.response or {}).get("usage", {}).get("total_input_tokens", 0) for r in live
        ),
    }
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    report(out)
    if stopped:
        print(f"\nSTOPPED EARLY after {len(results)}/{len(items)} items. {stopped}")
        print(f"Saved to {out}. Run the same command again to resume; answers so far are cached.")
    if failure and not isinstance(failure, (AuthError, QuotaExceeded)):
        raise failure
    return out
