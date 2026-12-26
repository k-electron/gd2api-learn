"""Running the shop's requests: which ones, in what order, into which folder, and a report that keeps up.

Requests are built from `data/shop/store/` alone, and so is their order.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from typing import Any, Sequence

from gd2.run import new_folder, requests_hash, stream, write_atomic
from gd2.schema import Item, read_items
from gd2.shop import baselines, view

SEED = "order-1"
PAST_SEED = "past-1"
PAST_LINES = 3000
PAST_PERIOD = timedelta(days=365)


def requests(conditions: Sequence[str] | None = None, limit: int | None = None, store_dir: Path = view.STORE_DIR) -> list[Item]:
    """The items of a run in the order they are asked. `limit` keeps the first N of each condition.

    Everything about one checkout comes together, and so do checkouts of the same product; the products are
    shuffled. Any first part of a run is then a fair sample on average, and every condition covers the same checkouts.
    """
    store = view.load_store(store_dir)
    wanted = [c for c in view.CONDITIONS if c in (conditions or view.CONDITIONS)]
    if unknown := set(conditions or ()) - set(wanted):
        raise SystemExit(f"unknown condition(s) {sorted(unknown)}; have {', '.join(view.CONDITIONS)}")
    built = {c: view.build(store, c)[:limit] for c in wanted}

    asked: dict[str, list[Item]] = defaultdict(list)
    first_of: dict[str, str] = {}  # customer: the checkout that brings the questions about the person along
    customer = {c["checkout_id"]: c["customer_id"] for c in store.checkouts}
    for condition, items in built.items():
        for item in items:
            if condition != "persona":
                asked[item.meta["checkout_id"]].append(item)
                first_of.setdefault(customer[item.meta["checkout_id"]], item.meta["checkout_id"])
    alone = []
    for item in built.get("persona", ()):
        checkout = first_of.get(item.meta["customer_id"])
        (alone if checkout is None else asked[checkout]).append(item)

    product = {c["checkout_id"]: view.base_sku(c["line"]["sku"]) for c in store.checkouts}
    return [i for c in sorted(asked, key=lambda c: (_shuffled(product[c]), _shuffled(c))) for i in asked[c]] + alone


def _shuffled(key: str, seed: str = SEED) -> str:
    return hashlib.sha256(f"{seed} {key}".encode()).hexdigest()


def past_lines(store: view.Store) -> list[tuple[view.Record, view.Record]]:
    """(order, line) for every line ordered in the year before the first checkout and settled by then, oldest first."""
    cutoff = min(view.when(c["as_of"]) for c in store.checkouts)
    return [(o, line) for o in store.orders
            if cutoff - PAST_PERIOD <= view.when(o["ordered_at"]) <= cutoff - baselines.SETTLED for line in o["lines"]]


def past_requests(limit: int | None = None, store_dir: Path = view.STORE_DIR) -> list[Item]:
    """The `full` request about 3,000 past order lines, in random order: any first part is a random sample too.

    `Item.meta["order_line"]` is the `key` that `baselines.lines_of` gives the line.
    """
    store = view.load_store(store_dir)
    drawn = sorted(past_lines(store), key=lambda pair: _shuffled(view.line_key(*pair), PAST_SEED))[:PAST_LINES]
    return [view.build_past(store, order, line) for order, line in drawn[:limit]]


def evaluate(client, *, run_dir: Path | None = None, conditions: Sequence[str] | None = None, limit: int | None = None,
             past: bool = False) -> Path:
    """Start a run, about past purchases if `past`, or continue the one in `run_dir`."""
    if run_dir is not None:
        recipe = _recipe(run_dir)
    elif past:
        recipe, run_dir = {"past": True, "limit": limit}, new_folder(client, "shop-past-")
    else:
        recipe = {"conditions": list(conditions) if conditions else None, "limit": limit}
        run_dir = new_folder(client, "shop-")
    stream(client, _requests_of(recipe), run_dir, recipe)
    return run_dir


def _recipe(run_dir: Path) -> dict[str, Any]:
    path = run_dir / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if "requests_hash" not in meta:
        raise SystemExit(f"{run_dir} is not a run that can be continued")
    return {k: meta[k] for k in (("past", "limit") if meta.get("past") else ("conditions", "limit"))}


def _requests_of(recipe: dict[str, Any], store_dir: Path = view.STORE_DIR) -> list[Item]:
    if recipe.get("past"):
        return past_requests(recipe["limit"], store_dir)
    return requests(**recipe, store_dir=store_dir)


def past_summary(run_dir: Path) -> str | None:
    """What to say in place of a report about a run on past purchases. None for any other run."""
    path = run_dir / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not meta.get("past"):
        return None
    mock = "MOCK, made-up answers. " if meta["mock"] else ""
    return (f"{mock}{run_dir} asks about past purchases: {meta['answered']} of {meta['planned_items']} answered, {meta['errors']} failed. "
            "Such a run has no report. Its answers are in results.jsonl.")


def items_of(run_dir: Path, meta: dict[str, Any], store_dir: Path = view.STORE_DIR) -> list[Item]:
    """What a run asked. Its folder does not hold the requests (35 MB for a full run), so they are built again."""
    if (saved := run_dir / "items.jsonl").exists():  # older runs
        return read_items(saved)
    items = _requests_of(_recipe(run_dir), store_dir)
    if requests_hash(items, meta["model"]) != meta["requests_hash"]:
        raise SystemExit(f"{run_dir} asked other requests than this shop and this code give. Check out the commit it came from.")
    return items


def seconds(text: str) -> float:
    """"90s", "15m" or "1h"."""
    if not (match := re.fullmatch(r"(\d+)([smh])", text)) or not int(match[1]):
        raise ValueError(f"not a duration: {text!r}; write 90s, 15m or 1h")
    return int(match[1]) * {"s": 1, "m": 60, "h": 3600}[match[2]]


def watch(run_dir: Path, every: float, to: Path) -> None:
    """Rewrite the report of a run and copy report.json to `to`/results.json, until the run is finished.

    Only reads what the run writes, sends nothing, and gives way to the run when the machine is busy.
    """
    from gd2.shop.score import write_shop_report

    os.nice(10)
    seen: Any = object()
    while True:
        start = time.monotonic()
        try:
            meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
            state = [meta.get(k) for k in ("updated", "finished", "stopped_early")]
            if state != seen:
                write_shop_report(run_dir)
                to.mkdir(parents=True, exist_ok=True)
                write_atomic(to / "results.json", (run_dir / "report.json").read_text(encoding="utf-8"))
                seen = state
                print(f"{time.strftime('%H:%M:%S')}  {meta.get('answered')} of {meta.get('planned_items')} answered", flush=True)
            if meta.get("finished"):
                return
        except Exception as e:  # keep watching: the next round starts afresh
            print(f"{time.strftime('%H:%M:%S')}  no report this time. {type(e).__name__}: {e}", flush=True)
        time.sleep(max(1.0, every - (time.monotonic() - start)))
