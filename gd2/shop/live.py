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
from pathlib import Path
from typing import Any, Sequence

from gd2.run import new_folder, requests_hash, stream, write_atomic
from gd2.schema import Item, read_items
from gd2.shop import view

SEED = "order-1"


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


def _shuffled(key: str) -> str:
    return hashlib.sha256(f"{SEED} {key}".encode()).hexdigest()


def evaluate(client, *, run_dir: Path | None = None, conditions: Sequence[str] | None = None, limit: int | None = None) -> Path:
    """Start a run, or continue the one in `run_dir`."""
    if run_dir is None:
        recipe = {"conditions": list(conditions) if conditions else None, "limit": limit}
        run_dir = new_folder(client, "shop-")
    else:
        recipe = _recipe(run_dir)
    stream(client, requests(**recipe), run_dir, recipe)
    return run_dir


def _recipe(run_dir: Path) -> dict[str, Any]:
    path = run_dir / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if "requests_hash" not in meta:
        raise SystemExit(f"{run_dir} is not a run that can be continued")
    return {k: meta[k] for k in ("conditions", "limit")}


def items_of(run_dir: Path, meta: dict[str, Any], store_dir: Path = view.STORE_DIR) -> list[Item]:
    """What a run asked. Its folder does not hold the requests (35 MB for a full run), so they are built again."""
    if (saved := run_dir / "items.jsonl").exists():  # older runs
        return read_items(saved)
    items = requests(**_recipe(run_dir), store_dir=store_dir)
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
