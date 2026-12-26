"""A gradient boosted tree model (LightGBM): the usual first choice for tables, as the strongest rival to Google.

Learns from the same settled past purchases as the regressions in baselines.py, with the same columns plus
the two simple measures of how unusual an order is. Reads the store only. The plan it follows is "An extra
test" in docs/shop-goals.md: settings are chosen on past purchases, and nothing here scores a checkout.

`python -m gd2.shop.gbm` rebuilds data/shop/gbm.json, which holds every estimate. Only that needs LightGBM
(`pip install -e '.[ml]'`); `load` and `stack` do not. `load` refuses the file once the store has changed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import time
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
from importlib.metadata import version
from itertools import product
from operator import attrgetter
from pathlib import Path
from typing import Any, Mapping, Sequence

from gd2.metrics import auroc, cluster_bootstrap, paired_bootstrap
from gd2.run import write_atomic
from gd2.shop import baselines
from gd2.shop.baselines import SETTLED, Line, Logistic, TrackRecord
from gd2.shop.view import FIELDS, STORE_DIR, Store, load_store

SAVED = STORE_DIR.parent / "gbm.json"
SEED = 1
FOLDS = 5
VALIDATION = timedelta(days=365)  # settings are scored on this last stretch of settled purchases
KEPT = timedelta(days=395)  # out-of-fold estimates are saved for purchases this long before the first checkout
PATIENCE = 100  # stop adding trees after this many without a better validation score
CLIP = 0.001  # chances are moved this far from 0 and 1 before taking the logit

FEATURES = ("customer_rate", "product_rate", "log_past_items", "new_customer", "new_category", "new_subcategory",
            "owns_product", "log_price", "log_price_ratio", "has_size", "size_not_kept_before", "gift",
            "ships_elsewhere", "discount_pct", "several", "track_logit_rate", "track_log_units", "track_few_units",
            "has_predecessor", *baselines.ATYPICAL_BASELINES)

Rows = Sequence[Sequence[float]]
Answer = tuple[float, float, float]  # Google's chance of a return, risk score, chance of being out of character


# --- the table ----------------------------------------------------------------------------------


class Table:
    """The columns of any line as the store knew them when it was ordered.

    As for the regressions, only two things are fixed at `cutoff`: the store-wide return rate, which steadies
    small counts and is the same for every line, and the list of categories.
    """

    def __init__(self, store: Store, cutoff: datetime | None = None) -> None:
        self.orders, self.checkouts = baselines.lines_of(store)
        self.cutoff = cutoff or self.checkouts[0].at
        self.settled = [x for x in self.orders if x.at <= self.cutoff - SETTLED]
        self.outcomes = [x.returned_by(self.cutoff) for x in self.settled]
        self.base = sum(self.outcomes) / len(self.outcomes)
        self.categories = sorted({x.category for x in self.settled})
        self.names = [*(f"category: {c}" for c in self.categories[1:]), *FEATURES]
        self.track = TrackRecord(store.products, store.product_months, self.orders, self.base)
        self.by_customer = baselines._grouped(self.orders, attrgetter("customer"))
        self.by_product = baselines._grouped(self.orders, lambda x: x.product["sku"])
        self.times = sorted(x.at for x in self.orders)
        self.bought: dict[Any, list[datetime]] = defaultdict(list)  # category or subcategory -> when, oldest first
        for x in sorted(self.orders, key=attrgetter("at")):
            self.bought[x.category].append(x.at)
            self.bought[x.subcategory].append(x.at)

    def regression_row(self, x: Line) -> list[float]:
        """What `logistic_full` learns from."""
        mine = [y for y in self.by_customer[x.customer] if y.at < x.at]
        same = [y for y in self.by_product[x.product["sku"]] if y.at < x.at]
        return baselines.features(x, mine, same, self.base, self.categories) + self.track.features(x)

    def row(self, x: Line) -> list[float]:
        return self.regression_row(x) + self.unusual(x)

    def unusual(self, x: Line) -> list[float]:
        """`never_bought` and `unusual_share`, with the store-wide shares as of the line."""
        mine = [y for y in self.by_customer[x.customer] if y.at < x.at]
        sold, never, share = bisect_left(self.times, x.at), 0.0, 0.0
        for level in ("category", "subcategory"):
            kind = getattr(x, level)
            alike = bisect_left(self.bought[kind], x.at)
            never += all(getattr(y, level) != kind for y in mine)
            share += baselines._unusual_share(x, mine, Counter({kind: alike, None: sold - alike}), level)
        return [never / 2, share / 2]


def folds(lines: Sequence[Line], n: int = FOLDS) -> list[int]:
    """A fold for each line; all lines of a customer share one. Each customer, the biggest first, goes to the
    fold with the fewest lines so far."""
    size = Counter(x.customer for x in lines)
    held, fold = [0] * n, {}
    for customer in sorted(size, key=lambda c: (-size[c], c)):
        fold[customer] = held.index(min(held))
        held[fold[customer]] += size[customer]
    return [fold[x.customer] for x in lines]


# --- training -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Settings:
    """Named as in LightGBM."""

    num_leaves: int = 8
    min_data_in_leaf: int = 60
    feature_fraction: float = 0.5  # columns drawn for each tree
    lambda_l2: float = 10.0
    learning_rate: float = 0.03
    bagging_fraction: float = 0.7  # rows drawn for each tree
    trees: int = 1500  # at most, while choosing


GRID = tuple(Settings(leaves, rows, columns)
             for leaves, rows, columns in product((2, 3, 6, 12), (20, 60, 180), (0.25, 0.5, 1.0)))


def train(xs: Rows, ys: Sequence[bool], settings: Settings,
          watch: tuple[Rows, Sequence[bool]] | None = None) -> Any:
    """A LightGBM booster, the same for the same input. With `watch` (rows, outcomes) it stops at the lowest log
    loss on them, and `best_iteration` is the number of trees. One thread is enough for tables this small,
    and more gave the same result."""
    import lightgbm
    import numpy

    params = {k: v for k, v in asdict(settings).items() if k != "trees"}
    params |= {"objective": "binary", "metric": "binary_logloss", "bagging_freq": 1, "seed": SEED,
               "deterministic": True, "force_row_wise": True, "num_threads": 1, "verbosity": -1}
    table = lambda rows, outcomes, **more: lightgbm.Dataset(  # noqa: E731
        numpy.asarray(rows, dtype=float), numpy.asarray(outcomes, dtype=float), **more)
    data = table(xs, ys)
    if watch is None:
        return lightgbm.train(params, data, settings.trees)
    return lightgbm.train(params, data, settings.trees, valid_sets=[table(*watch, reference=data)],
                          callbacks=[lightgbm.early_stopping(PATIENCE, verbose=False)])


def estimate(model: Any, xs: Rows) -> list[float]:
    import numpy

    return model.predict(numpy.asarray(xs, dtype=float), num_threads=1).tolist()


def losses(ps: Sequence[float], ys: Sequence[bool]) -> list[float]:
    return [-math.log(p if y else 1 - p) for p, y in zip(ps, ys, strict=True)]


def scores(ps: Sequence[float], ys: Sequence[bool]) -> dict[str, float | None]:
    area = auroc(ps, ys)
    return {"log_loss": round(math.fsum(losses(ps, ys)) / len(ys), 5), "auroc": None if area is None else round(area, 5)}


def compare(a: Sequence[float], b: Sequence[float], ys: Sequence[bool], lines: Sequence[Line]) -> dict[str, Any]:
    """a minus b in log loss and AUROC, with 95% intervals that redraw whole customers."""
    customers = [x.customer for x in lines]
    loss = paired_bootstrap(losses(b, ys), losses(a, ys), customers, n_boot=1000)

    def lead(rows: Sequence[tuple[float, float, bool]]) -> float | None:
        p, q, y = zip(*rows)
        return auroc(p, y) - auroc(q, y) if any(y) and not all(y) else None

    cases = list(zip(a, b, ys))
    diffs = {"log_loss": (loss["diff"], loss["ci"]), "auroc": (lead(cases), cluster_bootstrap(cases, customers, lead))}
    return {k: {"difference": None if d is None else round(d, 5), "interval": ci and [round(v, 5) for v in ci]} for k, (d, ci) in diffs.items()}


def choose(store: Store, cutoff: datetime, grid: Sequence[Settings] = GRID) -> tuple[Settings, dict[str, Any]]:
    """The settings and number of trees with the lowest log loss on the last year of settled purchases.

    The learners see that year's outcomes only here. They learn from lines settled when the year began, so the
    30 days before it are in neither part. The GBM's score is a little flattered, as the choice was made on it.
    """
    table = Table(store, cutoff - SETTLED - VALIDATION)
    later = [x for x in table.orders if table.cutoff <= x.at <= cutoff - SETTLED]
    outcomes = [x.returned_by(cutoff) for x in later]
    known, asked = [table.row(x) for x in table.settled], [table.row(x) for x in later]
    tried = []
    for settings in grid:
        model = train(known, table.outcomes, settings, watch=(asked, outcomes))
        loss = float(model.best_score["valid_0"]["binary_logloss"])
        tried.append((loss, replace(settings, trees=model.best_iteration)))
    best = min(tried, key=lambda t: t[0])[1]
    width = len(table.regression_row(later[0]))
    regression = Logistic([r[:width] for r in known], table.outcomes)
    ours = estimate(train(known, table.outcomes, best), asked)
    theirs = [regression.predict(r[:width]) for r in asked]
    return best, {
        "learned_lines": len(known), "learned_until": (table.cutoff - SETTLED).isoformat(),
        "scored_lines": len(later), "scored_returns": sum(outcomes),
        "scored_from": table.cutoff.isoformat(), "scored_until": (cutoff - SETTLED).isoformat(),
        "gbm": scores(ours, outcomes),
        "logistic_full": scores(theirs, outcomes),
        "store_rate": scores([table.base] * len(later), outcomes),
        "gbm_minus_logistic_full": compare(ours, theirs, outcomes, later),
        "grid": [asdict(s) | {"log_loss": round(loss, 5)} for loss, s in tried],
    }


def out_of_fold(rows: Rows, outcomes: Sequence[bool], lines: Sequence[Line], settings: Settings) -> list[float]:
    """An estimate for each line from a copy that learned from other customers only."""
    fold, out = folds(lines), [0.0] * len(lines)
    for k in sorted(set(fold)):
        inside, asked = [i for i, f in enumerate(fold) if f != k], [i for i, f in enumerate(fold) if f == k]
        copy = train([rows[i] for i in inside], [outcomes[i] for i in inside], settings)
        for i, p in zip(asked, estimate(copy, [rows[i] for i in asked])):
            out[i] = p
    return out


# --- the saved file -----------------------------------------------------------------------------


def store_hash(store_dir: Path = STORE_DIR) -> str:
    digest = hashlib.sha256()
    for name in FIELDS:
        content = (Path(store_dir) / f"{name}.jsonl").read_bytes()
        digest.update(f"{name} {len(content)}\n".encode() + content)
    return digest.hexdigest()


def build(store_dir: Path = STORE_DIR, grid: Sequence[Settings] = GRID) -> dict[str, Any]:
    """Everything gbm.json holds: chosen settings, results on past purchases, and the estimates."""
    store = load_store(store_dir)
    table = Table(store)
    settings, validation = choose(store, table.cutoff, grid)
    rows = [table.row(x) for x in table.settled]
    model = train(rows, table.outcomes, settings)
    recent = [(x, p, y) for x, p, y in zip(table.settled, out_of_fold(rows, table.outcomes, table.settled, settings), table.outcomes)
              if x.at >= table.cutoff - KEPT]
    gain = model.feature_importance("gain").tolist()
    return {
        "made_with": {"lightgbm": version("lightgbm"), "numpy": version("numpy"),
                      "note": "A rebuild with these versions gives the same file; 1 and 3 threads were tried. Another LightGBM version may differ."},
        "store_hash": store_hash(store_dir),
        "cutoff": table.cutoff.isoformat(),
        "learned_lines": len(rows),
        "settings": asdict(settings),
        "validation": validation,
        "out_of_fold": {"lines": len(recent)} | scores([p for _, p, _ in recent], [y for *_, y in recent]),
        "importance": {n: round(g / (math.fsum(gain) or 1), 4) for g, n in sorted(zip(gain, table.names), key=lambda t: (-t[0], t[1]))},
        "checkouts": {c.key: round(p, 6) for c, p in zip(table.checkouts, estimate(model, [table.row(c) for c in table.checkouts]))},
        "past": {x.key: round(p, 6) for x, p, _ in recent},
        "past_returned": [x.key for x, _, y in recent if y],
    }


def load(path: Path = SAVED, store_dir: Path = STORE_DIR) -> dict[str, Any]:
    """gbm.json, if it was built from the store as it is now. `checkouts` maps checkout_id to the GBM's chance of
    a return; `past` maps "order_id/line_id" to the chance given by a copy that has not seen that customer."""
    saved = json.loads(Path(path).read_text(encoding="utf-8"))
    if saved["store_hash"] != store_hash(store_dir):
        raise ValueError(f"{path} was built from another version of the store; run python -m gd2.shop.gbm")
    return saved


# --- with Google's answers ----------------------------------------------------------------------


def logit(p: float) -> float:
    p = min(1 - CLIP, max(CLIP, p))
    return math.log(p / (1 - p))


def stack(saved: Mapping[str, Any], past: Mapping[str, Answer], checkouts: Mapping[str, Answer]) -> dict[str, Any]:
    """Two small regressions learned on the past purchases that Google answered, applied to the checkouts it
    answered: `gbm_google` sees the GBM's estimate and Google's answers, `gbm_control` only the GBM's estimate.

    An answer is (chance of a return, risk score, chance of being out of character). For the past, the GBM's
    estimate is out of fold. `weights` are per standard deviation, in the order gbm, returned, risk, atypical.
    """
    if unknown := [*(past.keys() - saved["past"].keys()), *(checkouts.keys() - saved["checkouts"].keys())]:
        raise ValueError(f"no GBM estimate for {len(unknown)} of the answered purchases, such as {min(unknown)}")
    known, returned = sorted(past), set(saved["past_returned"])
    outcomes = [k in returned for k in known]
    out: dict[str, Any] = {"learned_lines": len(known), "learned_returns": sum(outcomes), "weights": {}}

    def row(p: float, answer: Answer) -> list[float]:
        return [logit(p), logit(answer[0]), float(answer[1]), logit(answer[2])]

    for name, width in (("gbm_control", 1), ("gbm_google", 4)):
        model = Logistic([row(saved["past"][k], past[k])[:width] for k in known], outcomes)
        out[name] = {k: model.predict(row(saved["checkouts"][k], a)[:width]) for k, a in checkouts.items()}
        out["weights"][name] = model.weights[1:]
    return out


def main() -> None:
    argparse.ArgumentParser(description="Train the GBM on past purchases and save its estimates to data/shop/gbm.json. "
                                        "Needs LightGBM: pip install -e '.[ml]'").parse_args()
    began = time.time()
    saved = build()
    write_atomic(SAVED, json.dumps(saved, indent=1) + "\n")
    shown = {k: saved[k] for k in ("settings", "out_of_fold")} | {k: v for k, v in saved["validation"].items() if k != "grid"}
    print(f"{SAVED}, {time.time() - began:.0f} s\n{json.dumps(shown, indent=1)}")
    print("columns that matter most:", ", ".join(f"{k} {v:.0%}" for k, v in list(saved["importance"].items())[:8]))


if __name__ == "__main__":
    main()
