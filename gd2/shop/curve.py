"""How many past purchases does a trained model need to do better than Google, which was trained on none of them?

Follows the plan "A second extra test" in docs/shop-goals.md. The GBM and the regression of the shop learn from random
samples of 50 to 16,019 past purchases, 20 samples per size, and are compared with Google's answers to the `full`
request on the test orders. The truth is used for that comparison only: outcomes to learn from come from the store,
and the GBM's settings are chosen by cross-validation inside each sample.

`python -m gd2.shop.curve --run-dir runs/<run>` writes learning_curve.json into the folder of a finished run, and the
next `gd2 shop report` shows it. Needs LightGBM and numpy: pip install -e '.[ml]'.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from multiprocessing import get_context
from pathlib import Path
from statistics import fmean, median
from typing import Any, Sequence

import numpy as np

from gd2.run import write_atomic
from gd2.shop import gbm, score
from gd2.shop.baselines import RIDGE
from gd2.shop.view import load_store

SIZES = (50, 100, 200, 500, 1000, 2000, 4000, 8000, None)  # None: all of them
DRAWS = 20
LEAST = 2  # a sample needs this many returned and this many kept purchases
WORKERS = 3
CLOSE = 0.002  # an interval that ends this near zero could have fallen on either side with other random numbers
MODELS = ("gbm", "logistic_full")
GRID = tuple({"num_leaves": leaves, "min_data_in_leaf": rows} for leaves in (2, 4, 8) for rows in (5, 20, 60))
FIXED = {"learning_rate": 0.05, "lambda_l2": 10.0, "bagging_fraction": 0.7, "bagging_freq": 1, "feature_pre_filter": False,
         "objective": "binary", "metric": "binary_logloss", "seed": gbm.SEED, "deterministic": True, "force_row_wise": True,
         "num_threads": 1, "verbosity": -1}
MOST_TREES, PATIENCE = 1000, 50

Array = np.ndarray


# --- training -----------------------------------------------------------------------------------


def fit_regression(xs: Array, ys: Array) -> tuple[Array, Array, Array]:
    """The same as baselines.Logistic, faster: (averages, spreads, weights with the intercept first)."""
    mean, sd = xs.mean(axis=0), xs.std(axis=0)
    sd[sd == 0] = 1.0
    z = np.column_stack([np.ones(len(xs)), (xs - mean) / sd])
    penalty = np.full(z.shape[1], RIDGE)
    penalty[0] = 1e-6
    weights = np.zeros(z.shape[1])
    for _ in range(25):
        p = sigmoid(z @ weights)
        step = np.linalg.solve((z.T * (p * (1 - p))) @ z + np.diag(penalty), z.T @ (ys - p) - penalty * weights)
        weights += step
        if abs(step).max() < 1e-6:
            break
    return mean, sd, weights


def sigmoid(z: Array) -> Array:
    return 1 / (1 + np.exp(-np.clip(z, -35, 35)))


def regression(xs: Array, ys: Array, asked: Array) -> Array:
    mean, sd, weights = fit_regression(xs, ys)
    return sigmoid(weights[0] + (asked - mean) / sd @ weights[1:])


def choose(xs: Array, ys: Array, folds: Sequence[int]) -> tuple[dict[str, Any], int]:
    """The settings and number of trees with the lowest average log loss over the folds; the simplest one if several are level."""
    import lightgbm

    fold = np.array(folds)
    parts = [(np.flatnonzero(fold != k), np.flatnonzero(fold == k)) for k in sorted(set(folds))]
    best, found = math.inf, (GRID[0], 1)
    for settings in GRID:
        got = lightgbm.cv(FIXED | settings, lightgbm.Dataset(xs, ys, params=FIXED | settings), MOST_TREES, folds=parts,
                          callbacks=[lightgbm.early_stopping(PATIENCE, verbose=False)])["valid binary_logloss-mean"]
        if min(got) < best - 1e-12:
            best, found = min(got), (settings, 1 + int(np.argmin(got)))
    return found


def boosted(xs: Array, ys: Array, folds: Sequence[int], asked: Array) -> tuple[Array, dict[str, Any]]:
    import lightgbm

    settings, trees = choose(xs, ys, folds)
    model = lightgbm.train(FIXED | settings, lightgbm.Dataset(xs, ys, params=FIXED | settings), trees)
    return model.predict(asked, num_threads=1), settings | {"trees": trees}


def sample(outcomes: Sequence[bool], size: int, draw: int) -> list[int]:
    """Rows of one random sample. Drawn again while it holds too few returned or too few kept purchases."""
    rng = random.Random(f"{gbm.SEED} {size} {draw}")
    while True:
        rows = sorted(rng.sample(range(len(outcomes)), size))
        if LEAST <= sum(outcomes[i] for i in rows) <= size - LEAST:
            return rows


_shared: dict[str, Any] = {}  # the table, once per process


def _share(table: dict[str, Any]) -> None:
    _shared.update(table)


def learn(job: tuple[int, int]) -> dict[str, Any]:
    """Both models trained on one sample: their estimates for the test orders."""
    size, draw = job
    lines, xs, ys, asked, width = (_shared[k] for k in ("lines", "xs", "ys", "asked", "width"))
    rows = sample(ys, size, draw)
    known, outcomes = xs[rows], ys[rows].astype(float)
    trees, settings = boosted(known, outcomes, gbm.folds([lines[i] for i in rows]), asked)
    return {"gbm": trees, "logistic_full": regression(known[:, :width], outcomes, asked[:, :width]), "settings": settings,
            "returns": int(ys[rows].sum())}


def table_of(table: gbm.Table) -> dict[str, Any]:
    """The columns of the GBM; the first `width` are those of the regression."""
    return {"lines": table.settled, "xs": np.array(table.rows(table.settled, "present"), dtype=float), "ys": np.array(table.outcomes),
            "asked": np.array(table.rows(table.checkouts, "present"), dtype=float), "width": len(table.regression_row(table.settled[0]))}


def learn_all(shared: dict[str, Any], sizes: Sequence[int], draws: int = DRAWS, workers: int = WORKERS) -> dict[int, list[dict[str, Any]]]:
    """By size, what `learn` gives for each draw. All purchases can be drawn in one way only, so that is trained once."""
    whole = len(shared["ys"])
    jobs = [(size, draw) for size in sorted(sizes, reverse=True) for draw in range(1 if size == whole else draws)]
    with ProcessPoolExecutor(workers, get_context("spawn"), initializer=_share, initargs=(shared,)) as pool:
        done = dict(zip(jobs, pool.map(learn, jobs)))
    return {size: [done[size, 0 if size == whole else draw] for draw in range(draws)] for size in sizes}


# --- scoring ------------------------------------------------------------------------------------
#
# The measures are those of score.py, computed for all resamples at once. `counts` says how often each order (column)
# is in each resample (row).


def ranks(xs: Array, counts: Array) -> Array:
    """The rank of each order in each resample; ties share the middle rank."""
    order = np.argsort(xs, kind="stable")
    starts = np.flatnonzero(np.r_[True, np.diff(xs[order]) != 0])
    held = np.add.reduceat(counts[:, order], starts, axis=1)
    middle = np.cumsum(held, axis=1) - held + (held + 1) / 2
    out = np.empty(counts.shape)
    out[:, order] = np.repeat(middle, np.diff(np.r_[starts, len(xs)]), axis=1)
    return out


def rank_correlation(xs: Array, target: Array, counts: Array) -> Array:
    """With the true odds. 0 where one of the two is the same for every order: such an estimate ranks nothing."""
    n = counts.sum(axis=1, keepdims=True)
    a, b = (r - (counts * r).sum(axis=1, keepdims=True) / n for r in (ranks(xs, counts), ranks(target, counts)))
    spread = np.sqrt((counts * a * a).sum(axis=1) * (counts * b * b).sum(axis=1))
    return np.divide((counts * a * b).sum(axis=1), spread, out=np.zeros(len(counts)), where=spread > 1e-9)


def auroc(xs: Array, hits: Array, counts: Array) -> Array:
    pos = (counts * hits).sum(axis=1)
    neg = counts.sum(axis=1) - pos
    return ((counts * hits * ranks(xs, counts)).sum(axis=1) - pos * (pos + 1) / 2) / (pos * neg)


class Measure:
    """One measure on some of the test orders: the value first, then its value on every resample of the customers."""

    def __init__(self, cases: Sequence[score.Case], how: Any, target: str, keep: Any = lambda c: True) -> None:
        self.at = [i for i, c in enumerate(cases) if keep(c)]
        self.how, self.target = how, np.array([float(getattr(cases[i], target)) for i in self.at])
        numbers: dict[str, int] = {}
        clusters = tuple(numbers.setdefault(cases[i].customer, len(numbers)) for i in self.at)
        self.counts = np.array([[1] * len(self.at), *score._counts(clusters, score.N_BOOT)], dtype=float)

    def __call__(self, estimates: Array) -> Array:
        return self.how(np.asarray(estimates)[self.at], self.target, self.counts)


def measures_of(cases: Sequence[score.Case]) -> dict[str, Measure]:
    return {"rank": Measure(cases, rank_correlation, "odds"), "rank_usual": Measure(cases, rank_correlation, "odds", lambda c: not c.atypical),
            "auroc": Measure(cases, auroc, "returned")}


def against(got: Array, google: Array) -> dict[str, Any]:
    """One size: `got` holds a row for each draw, with the value first and then every resample of the test customers.

    The interval lets the test customers and the sample of past purchases vary together: every resample of the customers
    with the model trained on every single sample, since a shop has only one. `ci_of_average` is narrower. It asks how sure
    the average over samples is, and redraws all of them each time."""
    values, resampled = got[:, 0], got[:, 1:] - google[1:]
    rng = np.random.default_rng(gbm.SEED)
    times = rng.multinomial(len(got), [1 / len(got)] * len(got), size=resampled.shape[1]).T / len(got)
    middle = lambda xs: [float(v) for v in np.quantile(xs, (0.025, 0.975))]  # noqa: E731
    return {"mean": fmean(values), "low": float(np.quantile(values, 0.1)), "high": float(np.quantile(values, 0.9)),
            "minus_google": {"value": fmean(values) - float(google[0]), "ci": middle(resampled),
                             "ci_of_average": middle((resampled * times).sum(axis=0))}}


def read(sizes: Sequence[int], rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Up to where Google is clearly ahead, where the averages cross, and from where the model is clearly ahead.

    "Up to" holds at every smaller size too, and "from" at every larger one. What does not fit that pattern is in `note`."""
    found = [r["minus_google"] for r in rows]
    behind, ahead = [d["ci"][1] < 0 for d in found], [d["ci"][0] > 0 for d in found]
    first = next((i for i, b in enumerate(behind) if not b), len(sizes))  # Google is clearly ahead at all sizes before this one
    last = next((i for i in reversed(range(len(sizes))) if not ahead[i]), -1) + 1  # the model from this one on
    crossed = [i for i in range(1, len(sizes)) if (found[i - 1]["value"] < 0) != (found[i]["value"] < 0)]
    notes = [f"{who} is also clearly ahead at {', '.join(f'{s:,}' for s in stray)}, but not at all {side} sizes" for who, side, stray in (
        ("Google", "smaller", [s for i, s in enumerate(sizes) if behind[i] and i >= first]),
        ("the model", "larger", [s for i, s in enumerate(sizes) if ahead[i] and i < last])) if stray]
    if close := [s for s, d in zip(sizes, found) if min(map(abs, d["ci"])) < CLOSE]:
        notes.append(f"too close to call at {', '.join(f'{s:,}' for s in close)}: the interval ends within {CLOSE} of zero")
    if len(crossed) > 1:
        notes.append(f"the averages cross {len(crossed)} times")
    return {"google_clearly_ahead_up_to": sizes[first - 1] if first else None,
            "averages_cross_between": [sizes[crossed[0] - 1], sizes[crossed[0]]] if len(crossed) == 1 else None,
            "model_clearly_ahead_from": sizes[last] if last < len(sizes) else None} | ({"note": "; ".join(notes)} if notes else {})


def compare(cases: Sequence[score.Case], learned: dict[int, list[dict[str, Any]]]) -> dict[str, Any]:
    """The results file, without where it came from."""
    measures, sizes, draws = measures_of(cases), sorted(learned), len(next(iter(learned.values())))
    google = {k: measure([c.values["returned"]["full"] for c in cases]) for k, measure in measures.items()}
    models = {name: {k: [against(np.array([measure(d[name]) for d in learned[s]]), google[k]) for s in sizes]
                     for k, measure in measures.items()} for name in MODELS}
    return {
        "google": {k: float(v[0]) for k, v in google.items()}, "measures": list(measures), "sizes": sizes,
        "returns": [round(fmean(d["returns"] for d in learned[s]), 1) for s in sizes], "draws": draws, "models": models,
        "reading": {name: {k: read(sizes, rows) for k, rows in models[name].items()} for name in MODELS},
        "gbm_settings": {"grid": GRID, "chosen": [settings_chosen(learned[s]) for s in sizes]},
    }


def settings_chosen(draws: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """How often each number of leaves and least rows per leaf won, the middle number of trees, and how many models say the
    same for every order."""
    often = lambda key: {str(k): n for k, n in sorted(Counter(d["settings"][key] for d in draws).items())}  # noqa: E731
    return {"num_leaves": often("num_leaves"), "min_data_in_leaf": often("min_data_in_leaf"), "trees": median(d["settings"]["trees"] for d in draws),
            "same_for_all": sum(float(np.ptp(d["gbm"])) < 1e-12 for d in draws)}


def build(run_dir: Path, shop_dir: Path = score.SHOP_DIR, sizes: Sequence[int | None] = SIZES, draws: int = DRAWS) -> dict[str, Any]:
    report = score.open_report(run_dir, shop_dir)
    if report.partial or not report.meta.get("finished") or report.meta.get("mock") is not False:
        raise SystemExit(f"{run_dir.name} is not a finished live run")
    table = gbm.Table(load_store(shop_dir / "store"))
    cases = [report.cases[c.key] for c in table.checkouts]
    if missing := sum("full" not in c.values["returned"] for c in cases):
        raise SystemExit(f"{missing} test orders have no answer to the `full` request")
    learned = learn_all(table_of(table), [s or len(table.settled) for s in sizes], draws)
    return {"run": report.meta["run"], "requests_hash": report.meta["requests_hash"], "store_hash": gbm.store_hash(shop_dir / "store"),
            "made_with": {k: version(k) for k in ("lightgbm", "numpy")}} | score.for_json(compare(cases, learned))


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the shop's GBM and regression on samples of 50 to 16,019 past purchases, compare them with "
                                                 "Google's answers, and write learning_curve.json into the run folder. Needs LightGBM: pip install -e '.[ml]'")
    parser.add_argument("--run-dir", type=Path, required=True, help="a finished live run on the test orders")
    run_dir, began = parser.parse_args().run_dir, time.time()
    made = build(run_dir)
    path = run_dir / score.LEARNING_CURVE
    write_atomic(path, json.dumps(made, indent=1) + "\n")
    print(f"{path}, {time.time() - began:.0f} s. Google: {made['google']}")
    for name in MODELS:
        for measure in made["measures"]:
            print(f"\n{name}, {measure}: {made['reading'][name][measure]}")
            for size, r in zip(made["sizes"], made["models"][name][measure]):
                d = r["minus_google"]
                print(f"{size:>7,}  {r['mean']:.3f} ({r['low']:.3f}-{r['high']:.3f})  {d['value']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}]")
    print("\nGBM settings:", *made["gbm_settings"]["chosen"], sep="\n")


if __name__ == "__main__":
    main()
