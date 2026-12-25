"""Run suites through the client and save everything needed to rebuild the report."""

from __future__ import annotations

import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .client import AuthError, estimate_tokens
from .quota import QuotaExceeded
from .report import write_report
from .schema import DATA_DIR, RUNS_DIR, Item, Result, read_items, write_jsonl


def load(suites: list[str] | None, limit: int | None = None) -> list[Item]:
    """Load suites from data/. `limit` keeps the first N items of each suite."""
    available = {p.stem: p for p in sorted(DATA_DIR.glob("*.jsonl"))}
    names = suites or list(available)
    if unknown := set(names) - set(available):
        raise SystemExit(f"unknown suite(s) {sorted(unknown)}; have {list(available)}")
    return [item for name in names for item in read_items(available[name])[:limit]]


def plan(items: list[Item], model: str) -> dict[str, int]:
    """Worst-case cost: assumes nothing is served from cache."""
    return {
        "requests": len(items),
        "est_tokens": sum(estimate_tokens(i.request(model)) for i in items),
    }


def run(client, items: list[Item], *, fresh: bool = False, repeat: int = 0, workers: int = 4) -> Path:
    mock = bool(getattr(client, "mock", False))
    started = time.time()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime(started))
    out = RUNS_DIR / f"{'mock' if mock else 'live'}-{stamp}"
    out.mkdir(parents=True, exist_ok=True)

    results: list[Result] = []
    stopped = None
    with ThreadPoolExecutor(workers) as pool:
        futures = [pool.submit(client.ask, i, fresh=fresh, repeat=repeat) for i in items]
        for n, future in enumerate(futures, 1):
            try:
                results.append(future.result())
            except (AuthError, QuotaExceeded) as e:
                # Fatal for the whole run. Finished answers are cached, so a rerun resumes.
                stopped = f"{type(e).__name__}: {e}"
                pool.shutdown(wait=True, cancel_futures=True)
                break
            if n % 50 == 0 or n == len(items):
                print(f"  {n}/{len(items)}", flush=True)

    live = [r for r in results if not r.cached]
    meta = {
        "model": client.model,
        "mock": mock,
        "started": started,
        "finished": time.time(),
        "suites": list(Counter(i.suite for i in items)),
        "planned_items": len(items),
        "stopped_early": stopped,
        "requests_sent": len(live),
        "input_tokens": sum(
            (r.response or {}).get("usage", {}).get("total_input_tokens", 0) for r in live
        ),
    }
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    write_report(out)
    if stopped:
        print(f"\nSTOPPED EARLY after {len(results)}/{len(items)} items. {stopped}")
    return out
