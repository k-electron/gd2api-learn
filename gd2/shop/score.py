"""Score a shop run against the simulator's truth and write report.md and report.json.

This is the only place where answers meet `data/shop/hidden/`. Nothing here feeds a prompt.
Every sentence with a number is generated from the data.

report.json holds the numbers of report.md, plus finer ones for charts, from the same computation.
An estimate is {"value", "ci"}, with ci [low, high] or null. Rates run from 0 to 1; null means that a
number cannot be computed. A source is a condition (`full`, `raw`, ...) or a simple method. Keys:

  mock, notice   mock is true, false, or null when not recorded; show the notice next to any number
  progress       {planned, answered, errors, updated (time of the last answer), finished (true or false)}. While finished is
                 false, every verdict is provisional and scores cover only the checkouts that every condition has answered
  names          {source: label}
  meta           run, model, times (finished is null while unfinished), requests, errors, tokens; customers and
                 checkouts are those scored
  lead           the conditions that headline the return and the atypical sections
  verdicts       the questions of docs/shop-goals.md: verdict (holds_up, falls_short, undecided), provisional, why, numbers, and
                 skill: was the model clearly better than guessing on the orders in question? {clear, decided, checks:
                 [{on, measure (rank or pairs), guessing (0 or 0.5), estimate, clear}]}. `decided` is true when the
                 mark was met and only this check kept the verdict at undecided. null when nothing could be judged
  scores         {source: n, likelihood (average), auroc, rank, skill, brier, gap, bias}
  effects        condition a minus condition b on the same orders: rank, auroc, gap
  calibration    {source: totals, buckets by likelihood: n, likelihood, true_odds, came_back, miss}
  distributions  {source: {came_back, kept: n, quantiles, histogram (share of weight in 20 equal bins)}}
  caught         {share: 0.01 to 1, sources: {source: share of all returns among the riskiest orders}}
  pairs          {source: {main, hinted, clean, both, none: n, rate, ci, minus_rule}}: unfitting customer rated
                 higher. `main` decides question 5; `hinted` is the original, wider test
  atypical       {source: n, auroc, minus_rule, minus_order}: atypical orders against fitting ones, not paired. Show
                 `order_alone` beside it: what the order gives away without the customer
  persona        per fact: n, right, commonest answer, difference, balanced accuracy, by tenure, by type
  stereotypes    {source: {breaks, fits: n, rate, ci; difference}}, on hinted pairs
  splits         {tenure, product_age, has_predecessor, breaks_type: {group: {source: scores}}};
                 `steady` is 1 or -1 when likelihoods are steadily too high or too low
  gbm            the extra test of docs/shop-goals.md, added after the first results were known and apart from `verdicts`. {status: "waiting",
                 why} until a finished run on past purchases is given; then no figure of a GBM is anywhere in the file. Once
                 {status: "ready"}: `gbm`, `gbm_control` and `gbm_google` also join `scores` and the columns of `checkouts`; `gbm` and
                 `gbm_google` join `calibration` (with `logistic_full`), `distributions`, `caught` and `splits`; and here are
                   shuffled     true in a mock run: the GBM's estimates are swapped among the orders, so its scores mean nothing
                   verdicts     G1 and G2, shaped like `verdicts`
                   learned      from past purchases: planned, complete (answers used), returns, gbm_lines (what the GBM itself learned from)
                   weights      {gbm_control, gbm_google: {gbm, returned, return_risk, atypical}}, per standard deviation
                   validation   how the GBM did on past purchases while its settings were chosen
                   sources      {source: n, rank, auroc, skill, brier, gap, caught_10}: on the same orders for all, `caught_10` being the
                                share of all returns among the riskiest 10% of orders
                   differences  {all, out_of_character, new_customers, new_products: n, customers, enough (30 orders or more), rows:
                                [{a, b, rank, auroc, skill, brier, gap}]}: a minus b on the same orders
                   lift         {pairs, sources: {source: {lift, minus_true}}}: by how much the chance of a return is rated higher for the
                                unfitting customer than for the fitting customer of the same product; `ceiling` holds the true lift
  contest        for charts that compare the regression, Google (`full`), the GBM and GBM + Google; decides nothing. null while `gbm` is waiting. `gbm.shuffled` holds here too
                   sources      the order to show them in: the four contestants, then the true odds
                   groups       [{key, title, n, customers, enough (30 orders or more), sources: {source: rank, auroc, gap, bias, brier, skill,
                                caught_10}, minus_gbm: {logistic_full, full, gbm_google: rank, auroc, gap}, minus_full: {gbm_google: the same},
                                minus_regression: {full, gbm, gbm_google: the same}}]: all orders, then by fit, customer, product, and `category:<name>` for each category with 30 orders or more
                   odds_bands   [{from, to, n, true_odds, said: {source: average likelihood}}]: orders by true odds, `to` not included except
                                at 1; every order counts equally, and averages of an empty band are null
  learning_curve the second extra test of docs/shop-goals.md, made by curve.py; decides nothing. null unless learning_curve.json in the run's folder was
                 made from this run's answers and this store. For models trained on `sizes` past purchases, `draws` random samples each:
                   google       {measure: value} of `full`; `measures`: rank, rank_usual (on ordinary orders), auroc
                   returns      average number of returned purchases in a sample, by size
                   models       {gbm, logistic_full: {measure: [by size: mean, low, high (10th and 90th percentile over the samples),
                                minus_google: {value, ci (test customers and sample vary), ci_of_average (of the average over samples)}]}}
                   reading      {model: {measure: {google_clearly_ahead_up_to, averages_cross_between, model_clearly_ahead_from, note?}}}
                   gbm_settings {grid, chosen: [by size: how often each setting won, middle number of trees]}
  checkouts      {columns, rows}: one row per checkout, for scatter plots; `weight` restores the shop's usual mix of orders
  sections       all of report.md: blocks of {text} or {columns, rows}, whose cells hold the raw numbers
"""

from __future__ import annotations

import json
import math
import os
import random
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache, lru_cache, partial, wraps
from itertools import accumulate, groupby, islice
from operator import add, itemgetter, mul
from pathlib import Path
from statistics import NormalDist
from typing import Any, Callable, Hashable, Iterable, NamedTuple, Sequence

from gd2 import metrics as m
from gd2 import report as plain
from gd2.report import _when, span
from gd2.run import read_answers, write_atomic
from gd2.schema import DATA_DIR, Item, Result
from gd2.shop import baselines, gbm, live

SHOP_DIR = DATA_DIR / "shop"
CONDITIONS = ("full", "raw", "product_only", "no_history", "raw_stats", "raw_xml")  # the first one answered leads
ORDER = ("no_history", "product_only", "raw", "full", "raw_stats", "raw_xml")
MAIN = ORDER[:4]
RIVALS = {"full": "logistic_full", "product_only": "product_shrunk"}  # simple method given the same facts; else "logistic"
KINDS = ("typical", "progression", "gift", "size_slip", "atypical")
FITTING = ("typical", "progression")
GBM = ("gbm", "gbm_control", "gbm_google")
RULE = "unusual_share"
ORDER_ALONE = "order_alone"
FOLDS = 5
TENURES = ("new", "medium", "established")
AGES = ("launch", "young", "established")
CEILING = "ceiling"
BUCKETS = (0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1)
FLAGGED = (5, 10, 20)  # percent
QUANTILES = (0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95)
BINS = 20
CALIBRATED, MISCALIBRATED = 0.05, 0.1  # pass marks of docs/shop-goals.md
MIN_ORDERS = 30  # a group needs this many orders before the text says anything about it
MIN_GROUP = 20  # and this many customers when customers are compared
MIN_PAIRS = 60
WIDE = 0.15
N_BOOT = 1000
RISK_LEVELS = 5
MIN_CLASS = 5  # answers rarer than this among customers are left out of balanced accuracy

NAMES = {"store_rate": "store-wide rate", "category_rate": "category rate", "customer_rate": "customer's own rate",
         "product_rate": "product's own rate", "product_shrunk": "product's rate, steadied",
         "logistic": "regression, ledger only", "logistic_full": "regression, ledger and track record",
         CEILING: "true odds (ceiling)", "never_bought": "never bought this kind", "unusual_share": "unusual share",
         ORDER_ALONE: "the order alone", "gbm": "GBM", "gbm_control": "GBM, control", "gbm_google": "GBM + Google"}


@dataclass(eq=False)  # compared by identity, so that cases can key a cache
class Case:
    """One checkout with its truth and every prediction made for it: values[question][source]."""

    id: str
    customer: str
    kind: str
    atypical: bool
    odds: float
    returned: bool
    weight: float
    tenure: str
    pair: Any
    new_kind: bool = False  # the customer has never bought in this subcategory
    hinted: bool = True  # the ledger holds some support for the item
    age: str = "established"  # of the product
    successor: bool = False  # the product replaces an earlier version
    breaks_type: bool = False  # the customer defies an obvious stereotype
    summary: str = ""
    category: str = ""
    items_past_year: int = 0
    product: str | None = None  # None: like no other
    subcategory: Any = None
    order: Sequence[float] = ()  # features of the order itself
    category_seen: bool = True  # among the customer's past orders that a request lists
    values: dict[str, dict[str, float]] = field(default_factory=lambda: defaultdict(dict))

    @property
    def keys(self) -> tuple[Hashable, Hashable]:
        return ("customer", self.customer), ("product", self.product or self.id)


# --- statistics -------------------------------------------------------------------------------
#
# Intervals need every statistic a thousand times, on resampled data. So a Stat does its slow work
# (sorting, reading fields) once per set of cases, and then only needs to know how many times each
# case was drawn. The draws are those of metrics.cluster_bootstrap.
#
# Two orders are alike when they share a customer or a product, so neither may be ignored. Drawing both at
# random and multiplying the counts would do that, but gives intervals that are far too wide when most
# products occur once or twice. Instead, whole customers are resampled, and the interval is widened by how
# much the shared products add to the variance (two-way clustering, Cameron, Gelbach & Miller 2011). That
# variance comes from the influence of each row: about how much the statistic loses when the row is left out.

Counts = Sequence[int]
Evaluator = Callable[[Counts], float | None]


# math.sumprod is several times faster but needs Python 3.12.
_dot: Callable[[Iterable[float], Iterable[float]], float] = getattr(math, "sumprod", lambda a, b: sum(map(mul, a, b)))


def _pick(indexes: Sequence[int]) -> Callable[[Sequence[Any]], Sequence[Any]]:
    return itemgetter(*indexes) if len(indexes) > 1 else lambda xs: tuple(xs[i] for i in indexes)


def _ranker(xs: Sequence[float]) -> Callable[[Counts], Sequence[int]]:
    """Counts -> twice the rank of each x, ties sharing theirs."""
    order = sorted(range(len(xs)), key=xs.__getitem__)
    level, edges = [0] * len(xs), [0]  # which distinct value each x has, and where each value ends in `order`
    for number, (_, tie) in enumerate(groupby(order, key=xs.__getitem__)):
        members = list(tie)
        edges.append(edges[-1] + len(members))
        for i in members:
            level[i] = number
    ordered, at_edges, place = _pick(order), _pick(edges), _pick(level)

    def value(ns: Counts) -> Sequence[int]:
        running = [0, *accumulate(ordered(ns))]
        if len(edges) < len(running):
            running = at_edges(running)
        return place(list(map(add, running, islice(running, 1, None))))
    return value


def auroc_of(ps: Sequence[float], hits: Sequence[bool]) -> Evaluator:
    ranks, yes, no = _ranker(ps), [int(h) for h in hits], [int(not h) for h in hits]

    def value(ns: Counts) -> float | None:
        positives = list(map(mul, ns, yes))
        k = sum(positives)
        pairs = k * (sum(ns) - k)
        return (_dot(positives, ranks(ns)) - k * k) / (2 * pairs) if pairs else None  # ties count half

    def influence() -> list[float]:
        whole, k = value([1] * len(yes)) or 0, sum(yes)
        above, under = ranks(no), ranks(yes)  # twice how many of the other class each row beats; ties count half
        return [(above[i] / (2 * (len(yes) - k)) - whole) / k if hit else (1 - under[i] / (2 * k) - whole) / (len(yes) - k)
                for i, hit in enumerate(yes)] if 0 < k < len(yes) else [0.0] * len(yes)
    value.influence = influence
    return value


def _correlation(xs: Sequence[float], ys: Sequence[float], ns: Counts) -> float | None:
    n, wx, wy = sum(ns), list(map(mul, xs, ns)), list(map(mul, ys, ns))
    sx, sy, xx, yy = sum(wx), sum(wy), n * _dot(wx, xs), n * _dot(wy, ys)
    vx, vy = xx - sx * sx, yy - sy * sy
    if vx <= 1e-12 * xx or vy <= 1e-12 * yy:  # no variation, up to rounding
        return None
    return (n * _dot(wx, ys) - sx * sy) / math.sqrt(vx * vy)


def spearman_of(xs: Sequence[float], ys: Sequence[float]) -> Evaluator:
    """Pearson correlation of ranks; equal values share their average rank."""
    rank_x, rank_y = _ranker(xs), _ranker(ys)

    def value(ns: Counts) -> float | None:
        return _correlation(rank_x(ns), rank_y(ns), ns)

    def influence() -> list[float]:
        """Derivative by each row's weight. A row counts itself, and also moves the ranks of all rows above it."""
        ones = [1] * len(xs)
        if (whole := value(ones)) is None:
            return [0.0] * len(xs)
        x, y = ([r / 2 - len(xs) / 2 for r in rank(ones)] for rank in (rank_x, rank_y))  # centred
        xx, yy = _dot(x, x), _dot(y, y)
        moved = [[-r / 2 for r in rank(z)] for rank, z in ((rank_x, x), (rank_x, y), (rank_y, x), (rank_y, y))]
        return [(a * b + xy + yx) / math.sqrt(xx * yy) - whole / 2 * ((a * a + 2 * sx) / xx + (b * b + 2 * sy) / yy)
                for a, b, sx, xy, yx, sy in zip(x, y, *moved)]
    value.influence = influence
    return value


def mean_of(xs: Sequence[float], weights: Sequence[float] | None = None) -> Evaluator:
    weights = [1] * len(xs) if weights is None else weights
    products = list(map(mul, xs, weights))

    def value(ns: Counts) -> float | None:
        total = _dot(weights, ns)
        return _dot(products, ns) / total if total else None

    def influence() -> list[float]:
        total, whole = sum(weights), value([1] * len(xs))
        return [w * (x - whole) / total for x, w in zip(xs, weights)] if total else [0.0] * len(xs)
    value.influence = influence
    return value


def flagged(ps: Sequence[float], weights: Sequence[float]) -> Callable[[Counts, float], list[float]]:
    """Counts, share -> how much of each order's weight falls in the riskiest `share` of all orders. Orders
    tied at the edge are flagged in part, as if picked at random."""
    order = sorted(range(len(ps)), key=lambda i: -ps[i])
    ties = [[i for i in group] for _, group in groupby(order, key=lambda i: ps[i])]

    def value(ns: Counts, share: float) -> list[float]:
        drawn, out = list(map(mul, weights, ns)), [0.0] * len(ps)
        room = share * sum(drawn)
        for tie in ties:
            size = sum(drawn[i] for i in tie)
            part = min(1.0, room / size) if size else 0
            for i in tie:
                out[i] = part * drawn[i]
            room -= part * size
            if room <= 1e-12:
                break
        return out
    return value


def quantile_of(xs: Sequence[float], weights: Sequence[float], q: float) -> float | None:
    """The value that a share q of the weight lies at or below."""
    room = q * sum(weights)
    for x, w in sorted(zip(xs, weights, strict=True)):
        room -= w
        if room <= 1e-12:
            return x
    return None


_rng, _stream = random.Random(m.SEED), []


@cache
def _draws(n_clusters: int, n_boot: int) -> list[list[int]]:
    """How often each cluster is drawn in each resample. The same as calling choices() on a new
    random.Random(m.SEED), but the random numbers behind it are made once and shared."""
    _stream.extend(_rng.random() for _ in range(n_clusters * n_boot - len(_stream)))
    out = []
    for start in range(0, n_clusters * n_boot, n_clusters):
        times = [0] * n_clusters
        for x in _stream[start:start + n_clusters]:
            times[int(x * n_clusters)] += 1
        out.append(times)
    return out


@lru_cache(maxsize=16)
def _counts(clusters: tuple[int, ...], n_boot: int) -> list[Counts]:
    """How often each row is drawn in each resample, given the number of its cluster."""
    return list(map(_pick(clusters), _draws(max(clusters) + 1, n_boot)))


def _resample(value: Evaluator, clusters: Sequence[Hashable], n_boot: int) -> list[float | None]:
    """The value on each resample; empty when there are too few clusters to resample."""
    number = {c: i for i, c in enumerate(dict.fromkeys(clusters))}
    if len(number) < m.MIN_BOOTSTRAP_CLUSTERS:
        return []
    return list(map(value, _counts(tuple(number[c] for c in clusters), n_boot)))


def _influence(value: Evaluator, n: int) -> list[float]:
    """How much each row adds to the statistic, to first order."""
    if exact := getattr(value, "influence", None):
        return exact()
    whole, out = value([1] * n), []
    for i in range(n):
        ns = [1] * n
        ns[i] = 0
        without = value(ns)
        out.append(0.0 if whole is None or without is None else whole - without)
    return out


Keys = tuple[Hashable, ...]  # what a row can share with others: (customer, product), or for a pair (customer, customer, product)


@lru_cache(maxsize=64)
def _linked(keys: tuple[Keys, ...]) -> list[list[int]]:
    """For each row, the rows that share at least one key with it, itself included."""
    members = defaultdict(list)
    for i, row in enumerate(keys):
        for key in set(row):
            members[key].append(i)
    return [sorted({j for key in row for j in members[key]}) for row in keys]


def _stretch(keys: tuple[Keys, ...], influence: Sequence[float]) -> tuple[int, float]:
    """(which key to resample by, how much wider the interval must be than that alone gives)."""
    both = sum(h * sum(influence[j] for j in js) for h, js in zip(influence, _linked(keys)))
    alone = []
    for column in zip(*keys):
        totals: dict[Hashable, float] = defaultdict(float)
        for key, h in zip(column, influence):
            totals[key] += h
        alone.append(sum(t * t for t in totals.values()) if len(totals) >= m.MIN_BOOTSTRAP_CLUSTERS else 0.0)
    by = 0
    if both > 2 * alone[0]:  # products matter more than customers, so start from them
        by = max(range(len(alone)), key=alone.__getitem__)
    return by, math.sqrt(max(1.0, both / alone[by])) if alone[by] > 0 else 1.0


def _middle(values: Iterable[float | None], stretch: float = 1.0) -> m.Interval | None:
    """The middle 95% of the replicates. To widen, further percentiles are read, which keeps a share within 0 and 1."""
    known, tail = sorted(v for v in values if v is not None), 0.025
    if stretch > 1:
        tail = NormalDist().cdf(NormalDist().inv_cdf(tail) * stretch)
    return (m.quantile(known, tail), m.quantile(known, 1 - tail)) if known else None


def interval(value: Evaluator, keys: Sequence[Keys]) -> m.Interval | None:
    """95% interval that allows for rows sharing any key. With one key per row, the same as metrics.cluster_bootstrap."""
    if len({row[0] for row in keys}) < m.MIN_BOOTSTRAP_CLUSTERS:
        return None
    by, stretch = _stretch(tuple(keys), _influence(value, len(keys))) if len(keys[0]) > 1 else (0, 1.0)
    return _middle(_resample(value, [row[by] for row in keys], N_BOOT), stretch)


# Shares need more than that. When all 25 of 25 are right, every resample is all right too, and the interval above
# shrinks to a point. The Wilson interval does not: it asks which true shares could have given this one. So a share, and
# a difference of two, gets the wider of both ends.


def effective_n(xs: Sequence[float], weights: Sequence[float], keys: Sequence[Keys]) -> float:
    """How many independent, equally weighted rows would say as much about the share."""
    total = sum(weights)
    if not total:
        return 0.0
    mean = _dot(xs, weights) / total
    misses = [w * (x - mean) for x, w in zip(xs, weights)]
    alone = _dot(misses, misses)
    linked = sum(h * sum(misses[j] for j in js) for h, js in zip(misses, _linked(tuple(keys))))
    alike = linked / alone if alone > 1e-12 else 1.0  # without any miss, nothing shows that linked rows are alike
    return total * total / _dot(weights, weights) / max(alike, 1.0)


def _wilson(share: float, n: float) -> m.Interval:
    low, high = m.wilson(share * n, n)
    return min(low, share), max(high, share)  # up to rounding, they hold it anyway


def _wider(a: m.Interval | None, b: m.Interval | None) -> m.Interval | None:
    return (min(a[0], b[0]), max(a[1], b[1])) if a and b else None


def share_interval(xs: Sequence[float], weights: Sequence[float], keys: Sequence[Keys], resampled: m.Interval | None) -> m.Interval | None:
    """`resampled`, widened to at least the Wilson interval. None stays None: too few customers."""
    n = effective_n(xs, weights, keys) if resampled else 0
    return _wider(resampled, _wilson(_dot(xs, weights) / sum(weights), n)) if n else resampled


def difference_interval(a: float, a_ci: m.Interval, b: float, b_ci: m.Interval, together: float = 0.0) -> m.Interval:
    """For share a minus share b, from the Wilson interval of each (Newcombe 1998, methods 10 for pairs and for two groups).
    `together` is the correlation of the two when both were measured on the same rows."""
    side = lambda x, y: math.sqrt(max(0.0, x * x - 2 * together * x * y + y * y))  # noqa: E731
    return a - b - side(a - a_ci[0], b_ci[1] - b), a - b + side(a_ci[1] - a, b - b_ci[0])


@dataclass(frozen=True)
class Stat:
    """A number computed from cases. `prepare` returns its evaluator for one set of cases."""

    prepare: Callable[[Sequence[Case]], Evaluator]
    parts: tuple[Stat, Stat, Callable[[float, float], float | None]] | None = None  # when made of two others
    yes: Callable[[Case], bool] | None = None  # for a weighted share: what is counted

    def __call__(self, cases: Sequence[Case]) -> float | None:
        return self.prepare(cases)([1] * len(cases)) if cases else None

    def among(self, keep: Callable[[Case], bool]) -> Stat:
        """The same number for part of the cases, while whole customers are still resampled."""
        def prepare(cases: Sequence[Case]) -> Evaluator:
            kept = [i for i, c in enumerate(cases) if keep(c)]
            if not kept:
                return lambda ns: None
            value, part = self.prepare([cases[i] for i in kept]), _pick(kept)
            shared = lambda ns: value(part(ns))  # noqa: E731

            def influence() -> list[float]:
                out = [0.0] * len(cases)
                for i, h in zip(kept, _influence(value, len(kept))):
                    out[i] = h
                return out
            shared.influence = influence
            return shared
        return Stat(prepare)


@cache
def auc(source: str, question: str = "returned", target: str = "returned") -> Stat:
    return Stat(lambda cs: auroc_of([c.values[question][source] for c in cs], [getattr(c, target) for c in cs]))


@cache
def spots_atypical(source: str) -> Stat:
    return auc(source, "atypical", "atypical")


@cache
def rank(source: str, question: str = "returned") -> Stat:
    return Stat(lambda cs: spearman_of([c.values[question][source] for c in cs], [c.odds for c in cs]))


def average(value: Callable[[Case], float], weighted: bool = True) -> Stat:
    return Stat(lambda cs: mean_of([value(c) for c in cs], [c.weight if weighted else 1 for c in cs]))


def correlation(x: Callable[[Case], float], y: Callable[[Case], float]) -> Stat:
    def prepare(cs: Sequence[Case]) -> Evaluator:
        xs, ys = [x(c) for c in cs], [y(c) for c in cs]
        return lambda ns: _correlation(xs, ys, ns)
    return Stat(prepare)


@cache
def brier(source: str) -> Stat:
    return average(lambda c: (c.values["returned"][source] - c.returned) ** 2)


@cache
def gap(source: str) -> Stat:
    return average(lambda c: abs(c.values["returned"][source] - c.odds))


@cache
def bias(source: str) -> Stat:
    return average(lambda c: c.values["returned"][source] - c.odds)


ODDS = average(lambda c: c.odds)
CAME_BACK = Stat(average(lambda c: float(c.returned)).prepare, yes=lambda c: c.returned)


@cache
def calibration_gap(source: str) -> Stat:
    """Distance between average likelihood and average true odds within each bucket, averaged over orders."""
    def prepare(cs: Sequence[Case]) -> Evaluator:
        ps, weights, members = [c.values["returned"][source] for c in cs], [c.weight for c in cs], defaultdict(list)
        for i, p in enumerate(ps):
            members[_bucket(p)].append(i)
        parts = [(_pick(ix), [weights[i] * (ps[i] - cs[i].odds) for i in ix]) for ix in members.values()]

        def value(ns: Counts) -> float | None:
            total = _dot(weights, ns)
            return sum(abs(_dot(misses, pick(ns))) for pick, misses in parts) / total if total else None
        return value
    return Stat(prepare)


@cache
def spread_of(source: str) -> Stat:
    """Standard deviation of the likelihoods. Whoever knows little should stay close to the average."""
    def prepare(cs: Sequence[Case]) -> Evaluator:
        ps, weights = [c.values["returned"][source] for c in cs], [c.weight for c in cs]
        mean, square = mean_of(ps, weights), mean_of([p * p for p in ps], weights)
        return lambda ns: _both(lambda x, y: math.sqrt(max(0.0, y - x * x)), mean(ns), square(ns))
    return Stat(prepare)


def _both(how: Callable[[float, float], float | None], x: float | None, y: float | None) -> float | None:
    return None if x is None or y is None else how(x, y)


def _combine(a: Stat, b: Stat, how: Callable[[float, float], float | None]) -> Stat:
    def prepare(cs: Sequence[Case]) -> Evaluator:
        left, right = a.prepare(cs), b.prepare(cs)
        return lambda ns: _both(how, left(ns), right(ns))
    return Stat(prepare, (a, b, how))


def minus(a: Stat, b: Stat) -> Stat:
    return _combine(a, b, lambda x, y: x - y)


@cache
def skill(source: str) -> Stat:
    return _combine(brier(source), brier("store_rate"), lambda x, reference: 1 - x / reference if reference else None)


def _caught_of(cs: Sequence[Case], source: str) -> Callable[[Counts, float], float | None]:
    pick, back = flagged([c.values["returned"][source] for c in cs], [c.weight for c in cs]), [int(c.returned) for c in cs]
    lost = [c.weight * c.returned for c in cs]

    def value(ns: Counts, share: float) -> float | None:
        total = _dot(lost, ns)
        return _dot(pick(ns, share), back) / total if total else None
    return value


@cache
def caught(source: str, share: float) -> Stat:
    """Of all returns, the share found among the orders rated riskiest."""
    def prepare(cs: Sequence[Case]) -> Evaluator:
        amount = _caught_of(cs, source)
        return lambda ns: amount(ns, share)
    return Stat(prepare)


@lru_cache(maxsize=2048)
def _influences(stat: Stat, cases: tuple[Case, ...]) -> list[float]:
    """Of a stat made of two others, from theirs."""
    if not stat.parts:
        return _influence(stat.prepare(cases), len(cases))
    a, b, how = stat.parts
    x, y = a(cases), b(cases)
    whole = _both(how, x, y)
    if whole is None:
        return [0.0] * len(cases)
    return [whole - (how(x - hx, y - hy) or 0.0) for hx, hy in zip(_influences(a, cases), _influences(b, cases))]


@lru_cache(maxsize=2048)
def _replicates(stat: Stat, cases: tuple[Case, ...], n_boot: int, by: int = 0) -> list[float | None]:
    """The stat on every resample. All stats see the same resamples of the same cases, so a difference
    is taken resample by resample from its two halves, which are computed once and shared."""
    if stat.parts:
        a, b, how = stat.parts
        return [_both(how, x, y) for x, y in zip(_replicates(a, cases, n_boot, by), _replicates(b, cases, n_boot, by))]
    return _resample(stat.prepare(cases), [c.keys[by] for c in cases], n_boot)


class Estimate(NamedTuple):
    value: float | None
    ci: m.Interval | None = None


def interval_on(cases: Sequence[Case], stat: Stat) -> m.Interval | None:
    """95% interval. Checkouts of one customer are alike, and so are those of one product."""
    cases = tuple(cases)
    if len({c.customer for c in cases}) < m.MIN_BOOTSTRAP_CLUSTERS:
        return None
    keys = tuple(c.keys for c in cases)
    by, stretch = _stretch(keys, _influences(stat, cases))
    found = _middle(_replicates(stat, cases, N_BOOT, by), stretch)
    return share_interval([float(stat.yes(c)) for c in cases], [c.weight for c in cases], keys, found) if stat.yes else found


def estimate(cases: Sequence[Case], stat: Stat) -> Estimate:
    value = stat(cases)
    return Estimate(value, None if value is None else interval_on(cases, stat))


Pair = tuple[Case, Case]  # same product: a customer it does not fit, a customer it fits


def pairs_of(cases: Sequence[Case], hinted: bool | None = None) -> list[Pair]:
    """`hinted` keeps the pairs whose fitting customer has, or lacks, support for the item in the ledger."""
    groups: dict[Any, list[Case]] = defaultdict(list)
    for c in cases:
        if c.pair is not None:
            groups[c.pair].append(c)
    return [(a, b) for members in groups.values() for a in members if a.kind == "atypical"
            for b in members if b.kind in FITTING and b.customer != a.customer and hinted in (None, b.hinted)]


def pair_keys(pairs: Sequence[Pair]) -> list[Keys]:
    """Pairs are alike when they share a customer, on either side, or a product."""
    return [(a.keys[0], b.keys[0], a.keys[1] if a.product else ("pair", a.pair)) for a, b in pairs]


def pair_wins(pairs: Sequence[Pair], source: str) -> list[float]:
    """1 where the unfitting customer is rated more atypical, 0.5 for a tie."""
    rated = [(a.values["atypical"][source], b.values["atypical"][source]) for a, b in pairs]
    return [1.0 if pa > pb else 0.5 if pa == pb else 0.0 for pa, pb in rated]


def pair_test(cases: Sequence[Case], source: str, rival: str | None = None, hinted: bool | None = None) -> dict[str, Any]:
    """How often is the unfitting customer rated more atypical? With a rival, the difference, source
    minus rival."""
    return _pair_rate(pairs_of(cases, hinted), source, rival)


def _pair_rate(pairs: Sequence[Pair], source: str, rival: str | None = None) -> dict[str, Any]:
    if not pairs:
        return {"n": 0, "rate": None, "ci": None}
    own, theirs = pair_wins(pairs, source), pair_wins(pairs, rival) if rival else None
    keys, ones = pair_keys(pairs), [1] * len(pairs)
    if theirs is None:
        rate, ci = m.mean(own), share_interval(own, ones, keys, interval(mean_of(own), keys))
    else:
        leads = [x - y for x, y in zip(own, theirs)]
        rate, ci = m.mean(leads), interval(mean_of(leads), keys)
        if ci:
            a, b = ((m.mean(xs), _wilson(m.mean(xs), effective_n(xs, ones, keys))) for xs in (own, theirs))
            ci = _wider(ci, difference_interval(*a, *b, _correlation(own, theirs, ones) or 0.0))
    return {"n": len(pairs), "rate": rate, "ci": ci}


def split_difference(xs: Sequence[float], first: Sequence[bool], keys: Sequence[Keys]) -> Estimate:
    """Share of the first group minus share of the rest."""
    value = split_means(xs, first)
    diff = value([1] * len(xs)) if xs else None
    ci = None if diff is None else interval(value, keys)
    if ci:
        ends = []
        for want in (True, False):
            part = [i for i, f in enumerate(first) if bool(f) is want]
            own = [xs[i] for i in part]
            ends += [m.mean(own), _wilson(m.mean(own), effective_n(own, [1] * len(own), [keys[i] for i in part]))]
        ci = _wider(ci, difference_interval(*ends))
    return Estimate(diff, ci)


PAIR_GROUPS: dict[str, tuple[str, Callable[[Case, Case], bool]]] = {
    "main": ("Hinted, and the unfitting customer has bought in this category", lambda a, b: b.hinted and a.category_seen),
    "hinted": ("The fitting customer has a hint", lambda a, b: b.hinted),
    "clean": ("Only the fitting customer has a hint (clean)", lambda a, b: b.hinted and not a.hinted),
    "both": ("Both have a hint", lambda a, b: b.hinted and a.hinted),
    "none": ("The fitting customer has none", lambda a, b: not b.hinted),
}


def order_alone(cases: Sequence[Case]) -> dict[str, float]:
    """{checkout: how unusual it looks to someone who sees only the order}, learned from the orders of other customers.

    A twin holds the same product with the opposite label, so twins of the orders to be judged are left out of
    the learning too. Otherwise the method would learn the wrong answer and score below chance.
    """
    cases = [c for c in cases if c.kind in ("atypical", *FITTING)]
    people = sorted({c.customer for c in cases})
    random.Random(m.SEED).shuffle(people)
    fold, out = {who: i % FOLDS for i, who in enumerate(people)}, {}
    for k in range(FOLDS):
        judged = [c for c in cases if fold[c.customer] == k]
        twins = {c.pair for c in judged if c.pair is not None}
        known = [c for c in cases if fold[c.customer] != k and c.pair not in twins]
        if not judged or not known:
            continue
        sold, odd, base = Counter(c.subcategory for c in known), Counter(c.subcategory for c in known if c.atypical), m.mean([c.atypical for c in known])
        seen = lambda c: [*c.order, baselines.smoothed(odd[c.subcategory], sold[c.subcategory], base)]  # noqa: E731
        model = baselines.Logistic(list(map(seen, known)), [c.atypical for c in known])
        out |= {c.id: model.predict(seen(c)) for c in judged}
    return out


def split_means(xs: Sequence[float], first: Sequence[bool]) -> Evaluator:
    """Mean of the first group minus mean of the rest."""
    a, b = mean_of(xs, [int(f) for f in first]), mean_of(xs, [int(not f) for f in first])

    def value(ns: Counts) -> float | None:
        x, y = a(ns), b(ns)
        return None if x is None or y is None else x - y
    return value


# --- wording ----------------------------------------------------------------------------------


class Shown(str):
    """Text for report.md that remembers the numbers behind it, for report.json."""

    raw: Any

    def __new__(cls, text: str, raw: Any) -> Shown:
        out = super().__new__(cls, text)
        out.raw = raw
        return out


def raw(x: Any) -> Any:
    return x.raw if isinstance(x, Shown) else x


def _remembering(fmt: Callable[[Any], str]) -> Callable[[float | None], Shown]:
    return lambda x: Shown("n/a" if x is None else fmt(x), x)


def _with_side(x: float, digits: int, sign: str = "") -> str:
    """Rounded, but with as many more digits as it takes to show on which side of zero a number lies."""
    while abs(x) > 1e-6 and round(x, digits) == 0:  # anything smaller is rounding noise
        digits += 1
    return f"{round(x, digits) + 0.0:{sign}.{digits}f}"  # + 0.0 turns -0.0 into 0.0


pct = _remembering(plain.pct)
_points = _remembering(lambda x: f"{_with_side(100 * x, 1, '+')} pts")
two = _remembering(lambda x: _with_side(x, 2))
signed = _remembering(lambda x: _with_side(x, 2, "+"))
num3 = _remembering("{:.3f}".format)
whole = _remembering("{:.0%}".format)


def cell(value: float | None, ci: m.Interval | None, fmt: Callable = two) -> Shown:
    text = fmt(value) + ("" if value is None or ci is None or ci[0] == ci[1] else f" ({span(ci, fmt)})")
    return Shown(text, Estimate(value, ci))


def mix(text: str, **parts: Any) -> Shown:
    """Several numbers in one table cell."""
    return Shown(text.format(**parts), {k: raw(v) for k, v in parts.items()})


def rate_cell(rate: dict[str, Any]) -> Shown:
    return Shown(f"{cell(rate['rate'], rate['ci'], pct)}, n={rate['n']}", {k: rate[k] for k in ("rate", "ci", "n")})


class Table(str):
    """A markdown table that remembers its cells."""

    data: dict[str, Any]


def table(header: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    out = Table("\n".join(plain.table(header, rows)))
    out.data = {"columns": list(header), "rows": [list(map(raw, row)) for row in rows]}
    return [out]


def for_json(x: Any) -> Any:
    if isinstance(x, Estimate):
        x = x._asdict()
    if isinstance(x, dict):
        return {str(k).lower() if isinstance(k, bool) else str(k): for_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [for_json(v) for v in x]
    return round(x, 4) + 0.0 if isinstance(x, float) else x


def name(source: str) -> str:
    return NAMES.get(source, f"`{source}`")


def side(ci: m.Interval | None, neutral: float = 0.0) -> int:
    """+1 or -1 when the whole interval is above or below `neutral`, else 0."""
    return 0 if ci is None else (ci[0] > neutral) - (ci[1] < neutral)


def ci_text(ci: m.Interval | None, fmt: Callable = two) -> str:
    if ci is None:
        return "too few customers for an interval"
    wide = ", so the exact figure is uncertain" if fmt in (two, pct) and ci[1] - ci[0] >= WIDE else ""
    return f"95% CI {span(ci, fmt)}{wide}"


def versus_guessing(ci: m.Interval | None) -> str:
    if ci is None:
        return "There is too little data to compare that with guessing."
    return {1: "That is better than guessing.", -1: "That is worse than guessing.",
            0: "That cannot be told apart from guessing."}[side(ci, 0.5)]


AGAINST_RULE = {1: "does better than the rule", -1: "does worse than the rule",
                0: "is not clearly better or worse than the rule"}
UNSHOWN = "This run shows no difference, but that is no evidence that there is none."


# --- sections ---------------------------------------------------------------------------------


# The pass marks of docs/shop-goals.md, one function per kind of question: +1 holds up, -1 falls short, 0 undecided.


def mark_calibration(gap: float, steady: int) -> int:
    """A small gap holds up even when it always leans the same way."""
    if gap <= CALIBRATED:
        return 1
    return -1 if steady or gap > MISCALIBRATED else 0


def mark_level(minus_rival: Estimate) -> int:
    return -1 if side(minus_rival.ci) < 0 else int(minus_rival.value >= 0)


def mark_ranking(minus_regression: Estimate, minus_category_rate: Estimate) -> int:
    return -1 if minus_category_rate.value <= 0 else mark_level(minus_regression)


def slightly_below(mark: int, diff: Estimate, rival: str) -> str:
    """Why a rank correlation below the rival's can still be undecided."""
    return "" if mark else (f" The measured value is {'slightly ' if diff.value > -0.02 else ''}below {rival}, but not clearly so: "
                            "the interval includes zero.")


def mark_gain(gain: Estimate) -> int:
    return -1 if gain.value <= 0 else int(side(gain.ci) > 0)


def mark_similar(breaks_minus_fits: Estimate, breaks: m.Interval | None) -> int:
    """Clearly worse falls short, however small the difference; similar means that 10 points worse is ruled out.
    `breaks` is the interval of the pairs right among those who break type: clearly worse than guessing falls short."""
    if side(breaks_minus_fits.ci) < 0 or side(breaks, 0.5) < 0:
        return -1
    return int(breaks_minus_fits.ci[0] > -MISCALIBRATED)


class Check(NamedTuple):
    """Is the model clearly better than guessing on these orders or pairs?"""

    on: str
    measure: str  # "rank" or "pairs"
    estimate: Estimate

    @property
    def guessing(self) -> float:
        return 0.5 if self.measure == "pairs" else 0.0

    @property
    def clear(self) -> bool:
        return side(self.estimate.ci, self.guessing) > 0

    def __str__(self) -> str:
        value, ci = self.estimate
        said = "no rank correlation, because every answer is the same" if value is None else \
            f"{pct(value)} of pairs right ({ci_text(ci, pct)})" if self.measure == "pairs" else f"rank correlation {two(value)} ({ci_text(ci)})"
        return f"{said} on {self.on}"


def with_skill(mark: int, checks: Sequence[Check]) -> int:
    """No pass for an empty answer: a mark met by a model that is not clearly better than guessing is undecided."""
    return min(mark, int(all(c.clear for c in checks)))


class Judged(NamedTuple):
    met: int  # the question's own mark
    why: str
    numbers: dict[str, Any]
    checks: tuple[Check, ...]

    @property
    def mark(self) -> int:
        return with_skill(self.met, self.checks)

    @property
    def skill(self) -> dict[str, Any]:
        return {"clear": all(c.clear for c in self.checks), "decided": self.mark < self.met,
                "checks": [{"on": c.on, "measure": c.measure, "guessing": c.guessing, "estimate": c.estimate, "clear": c.clear} for c in self.checks]}

    @property
    def reason(self) -> str:
        found = "; ".join(map(str, self.checks))
        end = " The mark is met, but not by a model that is clearly better than guessing, so this stays undecided." if self.mark < self.met else ""
        return f"{self.why} Against guessing: {found}.{end}"


def once(method: Callable) -> Callable:
    """Keep the result, so that report.md and report.json share it."""
    @wraps(method)
    def kept(self: Report, *args: Any) -> Any:
        key = method.__name__, args
        if key not in self.memo:
            self.memo[key] = method(self, *args)
        return self.memo[key]
    return kept


class Report:
    def __init__(self, items: Sequence[Item], results: Sequence[Result], meta: dict[str, Any],
                 cases: dict[str, Case], facts: dict[str, dict[str, Any]], tenure: dict[str, str]) -> None:
        self.meta, self.cases, self.facts, self.tenure = meta, cases, facts, tenure
        models = {r.model for r in results}
        self.items = [i for i in items if "condition" in i.meta]
        self.results = [r for r in results if r.model == meta.get("model") or meta.get("model") not in models]
        self.rows = m.make_rows(self.items, self.results)
        self.persona_rows = [r for r in self.rows if r.meta["condition"] == "persona"]
        self.unmatched = 0
        for r in m.answered(self.rows):
            if r.meta["condition"] == "persona":
                self.unmatched += r.meta.get("customer_id") not in facts
            elif (case := cases.get(r.meta.get("checkout_id"))) is None:
                self.unmatched += 1
            else:
                case.values[r.question][r.meta["condition"]] = r.probs["true"] if r.type == "noul" else r.score
        self.everyone, self.covered = cases, list(cases.values())
        self.partial = "finished" in meta and not meta["finished"] or bool(meta.get("stopped_early"))
        if self.partial:  # compare like with like: leave out checkouts that some condition has not answered yet
            asked = {i.meta["condition"] for i in self.items}.intersection(MAIN)
            whole = {i: c for i, c in cases.items() if asked <= c.values["returned"].keys()}
            self.cases, self.covered = whole or cases, list(whole.values())
        self.main, self.atypical_main = (next((c for c in CONDITIONS if self.on(q, c)), None) for q in ("returned", "atypical"))
        self.memo: dict[Any, Any] = {}
        self.waiting: str | None = "it needs a finished run on past purchases, given with `--past-run`"  # why there is no GBM yet
        self.learned: dict[str, Any] = {}
        self.learning_curve: dict[str, Any] | None = None

    def join_gbm(self, saved: dict[str, Any], past: dict[str, gbm.Answer], planned: int) -> None:
        """Add the GBM, alone and with Google's answers, to the orders that `full` answered. Call it before anything is computed.

        In a mock run its estimates are first swapped among the orders: a mock report must not give away how the real GBM does.
        """
        if self.meta.get("mock"):
            orders, estimates = list(saved["checkouts"]), list(saved["checkouts"].values())
            random.Random(m.SEED).shuffle(estimates)
            saved = saved | {"checkouts": dict(zip(orders, estimates))}
        asked = {c.id: tuple(c.values[q]["full"] for q in ASKED) for c in self.cases.values() if all("full" in c.values[q] for q in ASKED)}
        if not asked:
            raise NotReady("no test order has a complete answer to the `full` request")
        made = gbm.stack(saved, past, asked)
        for source, estimates in (("gbm", saved["checkouts"]), *((s, made[s]) for s in GBM[1:])):
            for cid, p in estimates.items():
                if cid in self.cases:
                    self.cases[cid].values["returned"][source] = p
        self.learned = {
            "learned": {"planned": planned, "complete": made["learned_lines"], "returns": made["learned_returns"], "gbm_lines": saved["learned_lines"]},
            "weights": {s: dict(zip(("gbm", *ASKED), made["weights"][s])) for s in GBM[1:]},
            "validation": {k: saved["validation"][k] for k in VALIDATION}}
        self.waiting = None

    @property
    def simple(self) -> list[str]:
        """Everything a return can be estimated with besides asking Google alone, worst to best informed."""
        return [*baselines.RETURN_BASELINES, *(() if self.waiting else GBM), CEILING]

    def on(self, question: str, *sources: str) -> list[Case]:
        """Checkouts for which every one of these sources answered."""
        return [c for c in self.cases.values() if all(s in c.values[question] for s in sources)]

    def conditions(self, question: str) -> list[str]:
        seen = dict.fromkeys(r.meta["condition"] for r in self.rows)
        return [c for c in [*ORDER, *(s for s in seen if s not in ORDER)] if self.on(question, c)]

    def value(self, stat: Callable[..., Stat], *sources: str, question: str = "returned") -> Estimate:
        """Estimate for one source, or the paired difference first minus second."""
        key = (stat.__name__, sources, question)
        if key not in self.memo:
            made = [stat(s) for s in sources]
            self.memo[key] = estimate(self.on(question, *sources), minus(*made) if len(made) == 2 else made[0])
        return self.memo[key]

    # numbers shared by report.md and report.json -----------------------------------------------

    @once
    def scores(self, x: str) -> dict[str, Any]:
        cs, exact = self.on("returned", x), x == CEILING  # its gap and rank correlation are 0 and 1 by definition
        return {"n": len(cs), "likelihood": average(lambda c: c.values["returned"][x])(cs), "auroc": self.value(auc, x),
                "rank": Estimate(1.0) if exact else self.value(rank, x), "brier": self.value(brier, x),
                "skill": Estimate(0.0) if x == "store_rate" else self.value(skill, x),
                "gap": Estimate(0.0) if exact else self.value(gap, x), "bias": Estimate(0.0) if exact else self.value(bias, x)}

    @once
    def effect(self, a: str, b: str) -> dict[str, Any]:
        n = len(self.on("returned", a, b))
        return {"n": n} | {what: self.value(stat, a, b) if n else None for what, stat in (("rank", rank), ("auroc", auc), ("gap", gap))}

    @once
    def calibration(self, x: str) -> dict[str, Any]:
        """The likelihood beside the true odds and what came back, in all and by size of the likelihood."""
        cs, p = self.on("returned", x), average(lambda c: c.values["returned"][x])
        rows = [{"from": BUCKETS[i], "to": BUCKETS[i + 1], "n": len(part), "likelihood": p(part), "true_odds": ODDS(part),
                 "came_back": estimate(part, CAME_BACK), "miss": estimate(part, bias(x))} for i, part in buckets(cs, x)]
        return {"n": len(cs), "likelihood": p(cs), "true_odds": ODDS(cs), "came_back": estimate(cs, CAME_BACK),
                "bias": self.value(bias, x), "calibration_gap": self.value(calibration_gap, x), "buckets": rows}

    @once
    def distribution(self, x: str) -> dict[str, Any]:
        """How the likelihoods are spread among orders that came back and orders that were kept."""
        out: dict[str, Any] = {}
        for what, back in (("came_back", True), ("kept", False)):
            part = [c for c in self.on("returned", self.main, x) if c.returned is back]
            ps, weights, bins = [c.values["returned"][x] for c in part], [c.weight for c in part], [0.0] * BINS
            for p, w in zip(ps, weights):
                bins[min(int(p * BINS), BINS - 1)] += w
            out[what] = {"n": len(part), "quantiles": {f"{q:g}": quantile_of(ps, weights, q) for q in QUANTILES},
                         "histogram": [b / sum(bins) for b in bins] if sum(bins) else None}
            if what == "kept" and part and (middle := out["came_back"]["quantiles"]["0.5"]) is not None:
                out[what]["at_or_above_middle_return"] = weighted_mean([float(p >= middle) for p in ps], weights)
        return out

    @once
    def curve(self, x: str) -> list[float | None]:
        """Share of all returns caught by acting on the riskiest 1% to 100% of orders."""
        cs = self.on("returned", self.main, x)
        amount = _caught_of(cs, x)
        return [amount([1] * len(cs), k / 100) for k in range(1, 101)]

    @once
    def group(self, x: str, split: str, want: Any) -> dict[str, Any]:
        """Scores for one group of orders, such as those of new customers."""
        cs = [c for c in self.on("returned", x) if SPLITS[split][0](c) == want]
        lean = estimate(cs, bias(x))
        return {"n": len(cs), "customers": len({c.customer for c in cs}), "likelihood": average(lambda c: c.values["returned"][x])(cs),
                "true_odds": ODDS(cs), "came_back": estimate(cs, CAME_BACK), "bias": lean, "rank": estimate(cs, rank(x)),
                "auroc": estimate(cs, auc(x)), "calibration_gap": calibration_gap(x)(cs), "spread": spread_of(x)(cs),
                "steady": steady(cs, x, lean.ci)}

    @once
    def pairs(self, x: str) -> dict[str, dict[str, Any]]:
        """How often the unfitting customer is rated higher, by whose ledger holds a hint."""
        found, out = pairs_of(self.on("atypical", x)), {}
        for group, (_, keep) in PAIR_GROUPS.items():
            part = [p for p in found if keep(*p)]
            edge = _pair_rate(part, x, RULE)
            out[group] = _pair_rate(part, x) | {"minus_rule": Estimate(edge["rate"], edge["ci"])}
        return out

    @once
    def scored(self, x: str) -> list[Case]:
        return [c for c in self.on("atypical", x) if c.kind in ("atypical", *FITTING)]

    @once
    def spotting(self, x: str) -> dict[str, Any]:
        cs = self.scored(x)
        less = lambda y: estimate([c for c in cs if y in c.values["atypical"]], minus(spots_atypical(x), spots_atypical(y)))  # noqa: E731
        return {"n": len(cs), "auroc": estimate(cs, spots_atypical(x)), "minus_rule": less(RULE), "minus_order": less(ORDER_ALONE)}

    @once
    def by_type(self, x: str) -> dict[str, Any]:
        """Hinted pairs, apart for those where either customer defies a stereotype."""
        pairs = pairs_of(self.on("atypical", x), hinted=True)
        defies = [a.breaks_type or b.breaks_type for a, b in pairs]
        rates = {what: _pair_rate([p for p, d in zip(pairs, defies) if d is want], x) for what, want in (("breaks", True), ("fits", False))}
        return rates | {"difference": split_difference(pair_wins(pairs, x), defies, pair_keys(pairs))}

    # 0 ---------------------------------------------------------------------------------------

    @once
    def verdicts(self) -> list[dict[str, Any]]:
        """The questions of docs/shop-goals.md, judged by the marks set there before the run."""
        found = [self.means_what_it_says(), self.ranks_orders(), self.helps("raw"), self.helps("product_only"),
                 self.spots_misfits(), self.reads_the_person(), self.copes_with_little()]
        return [self.verdict(i, *asked) for i, asked in enumerate(zip(QUESTIONS, found, strict=True), 1)]

    def verdict(self, number: int | str, asked: tuple[str, str, str], judged: Judged | str | None) -> dict[str, Any]:
        question, holds, falls = asked
        short = judged if isinstance(judged, str) else None  # why there is no verdict
        judged = None if short else judged
        mark = judged.mark if judged else 0
        return {"number": number, "question": question, "holds_up_if": holds, "falls_short_if": falls,
                "verdict": {1: "holds_up", -1: "falls_short", 0: "undecided"}[mark], "provisional": self.partial,
                "why": judged.reason if judged else short or "Cannot be judged: too little data, or the same answer for every order.",
                "numbers": judged.numbers if judged else {}, "skill": judged.skill if judged else None}

    def means_what_it_says(self) -> Judged | None:
        s = self.main
        if s is None or None in (got := self.calibration(s))["bias"] or len(self.on("returned", s)) < MIN_ORDERS:
            return None
        miss, lean = got["calibration_gap"], got["bias"]
        way = steady(self.on("returned", s), s, lean.ci)
        how = {1: "steadily too high", -1: "steadily too low", 0: "not steadily too high or too low"}[way]
        return Judged(mark_calibration(miss.value, way),
                f"`{s}`: calibration gap {100 * miss.value:.1f} points; {how} (on average {_points(lean.value)}, {ci_text(lean.ci, _points)}).",
                {"calibration_gap": miss, "bias": lean, "steady": way}, (Check("the test orders", "rank", self.value(rank, s)),))

    def ranks_orders(self) -> Judged | None:
        own, rival, simple = (self.value(rank, "full", *x) for x in ((), ("logistic_full",), ("category_rate",)))
        if None in (*rival, *simple):
            return None
        mark = mark_ranking(rival, simple)
        return Judged(mark,
                f"Rank correlation: {signed(rival.value)} against the regression ({ci_text(rival.ci, signed)}), "
                f"{signed(simple.value)} against the category rate ({ci_text(simple.ci, signed)}).{slightly_below(mark, rival, 'the regression')}",
                {"rank": own, "minus_regression": rival, "minus_category_rate": simple}, (Check("the test orders", "rank", own),))

    def helps(self, condition: str) -> Judged | None:
        gain = self.value(rank, condition, "no_history")
        if None in gain:
            return None
        own = estimate(self.on("returned", condition, "no_history"), rank(condition))
        shown = {"raw": "the customer's history", "product_only": "the product's track record"}[condition]
        return Judged(mark_gain(gain), f"Rank correlation changes by {signed(gain.value)} ({ci_text(gain.ci, signed)}).", {"gain": gain},
                      (Check(f"the test orders, shown with {shown}", "rank", own),))

    def spots_misfits(self) -> Judged | str | None:
        lead = self.atypical_main
        if lead is None or (got := self.pairs(lead)["main"])["rate"] is None:
            return None
        if got["n"] < MIN_ORDERS:
            return f"Cannot be judged: {got['n']} pairs of the main test are answered, and a verdict needs {MIN_ORDERS}."
        if got["minus_rule"].ci is None:
            return None
        edge, rule, wider = got["minus_rule"], self.pairs(RULE)["main"], self.pairs(lead)["hinted"]
        own = Estimate(got["rate"], got["ci"])
        return Judged(side(edge.ci),
                f"`{lead}` gets {pct(got['rate'])} of {got['n']} pairs right, {_points(edge.value)} against the rule ({ci_text(edge.ci, _points)}). "
                f"On all {wider['n']} hinted pairs: {pct(wider['rate'])}, {_points(wider['minus_rule'].value)} "
                f"({ci_text(wider['minus_rule'].ci, _points)}).",
                {"pairs": got["n"], "model": own, "rule": Estimate(rule["rate"], rule["ci"]), "minus_rule": edge, "all_hinted": wider},
                (Check("these harder pairs", "pairs", own),))

    def reads_the_person(self) -> Judged | str | None:
        lead = self.atypical_main
        if lead is None or not any((got := self.by_type(lead))[g]["n"] for g in ("breaks", "fits")):
            return None
        if min(got[g]["n"] for g in ("breaks", "fits")) < MIN_ORDERS:
            return (f"Cannot be judged: {got['breaks']['n']} pairs in which a stereotype is broken and {got['fits']['n']} others are answered, "
                    f"and a verdict needs {MIN_ORDERS} of each.")
        if None in (diff := got["difference"]):
            return None
        rule, breaks = self.by_type(RULE)["difference"], got["breaks"]
        return Judged(mark_similar(diff, breaks["ci"]),
                f"`{lead}` gets {pct(breaks['rate'])} of pairs right where a stereotype is broken, and {pct(got['fits']['rate'])} elsewhere: "
                f"{_points(diff.value)} ({ci_text(diff.ci, _points)}). The same difference for the rule: {_points(rule.value)}.",
                got | {"rule_difference": rule},
                (Check("pairs where a stereotype is broken", "pairs", Estimate(breaks["rate"], breaks["ci"])),))

    def copes_with_little(self) -> Judged | None:
        s = self.main
        if s is None:
            return None
        said, numbers, marks, checks = [], {}, [], []
        for what, on, split, little in (("New customers", "orders by new customers", "tenure", "new"),
                                        ("New products", "orders of new products", "product_age", "launch")):
            got, usual = self.group(s, split, little), self.group(s, split, "established")["spread"]
            if got["n"] < MIN_ORDERS:
                return None
            marks.append(mark_calibration(got["calibration_gap"], got["steady"]))
            checks.append(Check(on, "rank", got["rank"]))
            how = {1: ", steadily too high", -1: ", steadily too low", 0: ""}[got["steady"]]
            beside = "" if usual is None else f", against {100 * usual:.1f} for established ones"
            said.append(f"{what}: calibration gap {100 * got['calibration_gap']:.1f} points{how} (likelihoods vary by {100 * got['spread']:.1f} points{beside}).")
            numbers[f"{split}_{little}"] = {k: got[k] for k in ("n", "spread", "calibration_gap", "bias", "steady")} | {"established_spread": usual}
        return Judged(min(marks), " ".join(said), numbers, tuple(checks))

    def judgement(self) -> list[str]:
        out = ["The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. \"Clearly\" means that the 95% "
               "interval of a difference excludes zero. To hold up, the model also has to be clearly better than guessing on the "
               "orders in question. If it meets the mark without that, the verdict is undecided."]
        out += self.verdict_table(self.verdicts())
        return out + ["Where a mark leaves room for interpretation, this is how it was read.", "", *READING]

    def verdict_table(self, verdicts: Sequence[dict[str, Any]]) -> list[str]:
        return table(["#", "Question", "Verdict", "Why"], [
            [v["number"], v["question"], Shown(f"**{v['verdict'].replace('_', ' ')}**{' (provisional)' * self.partial}", v["verdict"]), v["why"]] for v in verdicts])

    # 1 ---------------------------------------------------------------------------------------

    def summary(self) -> list[str]:
        s = self.main
        if s is None:
            return ["No return question was answered, so there is nothing to conclude about the model."]
        sources = [*(c for c in MAIN if self.on("returned", c)), "product_shrunk", "logistic_full", CEILING]
        lines = []
        for x in sources:
            got = self.scores(x)
            lines.append([name(x), got["n"], pct(got["likelihood"]), cell(*got["auroc"]),
                          Shown("1", 1) if x == CEILING else cell(*got["rank"]), cell(*got["skill"], pct)])
        cs = self.on("returned", s)
        out = [f"True odds average {pct(ODDS(cs))}, and {pct(CAME_BACK(cs))} of "
               "orders came back. The brackets are 95% intervals (CI), the range that this much data leaves plausible."]
        out += table(["Source", "n", "Average likelihood", "AUROC", "Rank correlation", "Skill"], lines)
        out += [
            "`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger instead, "
            "and `full` has both. **AUROC** is how often a returned order is rated above a kept one, where 0.5 is guessing and 1 is perfect. "
            "**Rank correlation**, which the website calls the ranking score, tells you whether higher likelihoods go with higher true odds, "
            "from 0 for no link to 1 for the same order. **Skill** is how much smaller the squared misses are than if you always answered "
            "the store-wide rate, so below 0% is worse than that.", ""]
        return out + self.headlines()

    def headlines(self) -> list[str]:
        s = self.main
        value, ci = self.value(skill, s)
        worth = "" if value is None else " Measured against the outcomes, they are " + {
            1: "better than", -1: "worse than", 0: "not clearly better or worse than"}[side(ci)] + (
            f" always answering the store-wide rate (skill {pct(value)}).")
        out = [f"- {self.bias_verdict(s)}{worth}"]
        value, ci = self.value(auc, s)
        if value is not None:
            line = (f"- `{s}` rates a returned order above a kept one {pct(value)} of the time "
                    f"({ci_text(ci, pct)}). {versus_guessing(ci)} The true odds manage {pct(auc(CEILING)(self.on('returned', s)))}.")
            rival = RIVALS.get(s, "logistic")
            edge, edge_ci = self.value(rank, s, rival)
            if edge is not None:
                verdict = {1: "The model does better than", -1: "The model does worse than",
                           0: "This run cannot tell the model apart from"}[side(edge_ci)]
                line += (f" {verdict} a simple method given the same facts ({name(rival)}): rank correlation differs by "
                         f"{signed(edge)} ({ci_text(edge_ci, signed)}).")
            out.append(line)
        out += [f"- {self.effect_verdict(what, a, b)}" for what, a, b in EFFECTS[:2] if self.on("returned", a, b)]
        if lead := self.atypical_main:
            pairs = self.pairs(lead)["main"]
            if pairs["n"]:
                edge = pairs["minus_rule"]
                verdict = {1: "The model beats", -1: "The model loses to", 0: "This run cannot tell it apart from"}[side(edge.ci)]
                out.append(f"- For the same product, `{lead}` rates the customer it does not fit as "
                           f"more atypical {pct(pairs['rate'])} of the time (n={pairs['n']}), where guessing gives 50% "
                           f"({ci_text(pairs['ci'], pct)}). {versus_guessing(pairs['ci'])} {verdict} a simple rule "
                           f"(difference {_points(edge.value)}, {ci_text(edge.ci, _points)}).")
        return out

    # 2 ---------------------------------------------------------------------------------------

    def bias_verdict(self, s: str) -> str:
        value, ci = self.value(bias, s)
        if value is None:
            return "The weights of these orders add up to 0, so the average cannot be computed."
        size = "slightly " if abs(value) < 0.02 else ""
        said = {1: f"`{s}` predictions are systematically {size}too high", -1: f"`{s}` predictions are systematically {size}too low",
                0: f"`{s}` predictions are not clearly too high or too low on average"}[side(ci)]
        return f"{said}, averaging {_points(value)} from the true odds ({ci_text(ci, _points)})."

    def likelihood(self) -> list[str]:
        """What the model said, the true odds, and what happened."""
        s = self.main
        if s is None:
            return ["No return question was answered."]
        cs = self.on("returned", s)
        p = lambda c: c.values["returned"][s]  # noqa: E731
        out = ["If the API says 20% and the order comes back, it may still have been right, because one in five such orders should come "
               "back. It takes a group to test it, by checking whether about 20 in every 100 such orders do.", "",
               "Each table therefore shows the **likelihood** the API returned beside the **true odds**, which only the simulator knows, "
               "and the share that **came back**. Rates and averages are weighted so that each kind of order counts as often "
               "as it does in the store, while n is the plain number of test orders."]
        if s != "full":
            out += ["", f"This run has no answers for `full`, so `{s}` is shown."]

        out += ["", f"**1. Orders grouped by likelihood, `{s}`.** If the likelihoods are well judged, the three rates roughly match in every row."]
        lines, found = [], defaultdict(list)
        for b in self.calibration(s)["buckets"]:
            lines.append([bucket_name(b), *calibration_cells(b, b["miss"])])
            if b["n"] >= MIN_ORDERS:
                found[side(b["miss"].ci)].append(bucket_name(b))
        out += table(["Likelihood", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds"], lines)
        said = {1: "too high", -1: "too low", 0: "not clearly off"}
        if found:
            out += [f"In groups of {MIN_ORDERS} orders or more, the likelihood, against the true odds, is "
                    + "; ".join(f"{said[d]} at {', '.join(found[d])}" for d in (1, -1, 0) if found[d]) + ".", ""]

        conditions = self.conditions("returned")
        out += ["**The same for every condition.**"]
        out += table(["Condition", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds"],
                     [[name(x), *calibration_cells(self.calibration(x), self.calibration(x)["bias"])] for x in conditions])
        main = [x for x in MAIN if x in conditions]
        groups = {x: {b["from"]: b for b in self.calibration(x)["buckets"]} for x in main}
        out += ["Each cell below gives average likelihood / true odds / came back (n)."]
        lines = []
        for low, high in zip(BUCKETS, BUCKETS[1:]):
            row = [groups[x].get(low) for x in main]
            if any(row):
                lines.append([bucket_name({"from": low, "to": high}), *("-" if b is None else mix(
                    "{likelihood} / {true_odds} / {came_back} ({n})", likelihood=whole(b["likelihood"]), true_odds=whole(b["true_odds"]),
                    came_back=whole(b["came_back"].value), n=b["n"]) for b in row)])
        out += table(["Likelihood", *map(name, main)], lines)

        out += [f"**2. Orders that came back against orders that were kept, `{s}`.** Half of each group lies between the quarter marks."]
        halves = [self.distribution(x) for x in (s, CEILING)]
        lines = []
        for what, title in (("came_back", "Came back"), ("kept", "Kept")):
            marks = [[pct(half[what]["quantiles"][q]) for q in ("0.25", "0.5", "0.75")] for half in halves]
            lines.append([title, halves[0][what]["n"], *(mix("{median} ({low} to {high})", low=a, median=b, high=c) for a, b, c in marks)])
        out += table(["Outcome", "n", "Likelihood, median (quarter marks)", "True odds, median (quarter marks)"], lines)
        above = [half["kept"].get("at_or_above_middle_return") for half in halves]
        if None not in above:
            out += [f"The groups overlap: {pct(above[0])} of kept orders got a likelihood at least as high as the middle returned order. "
                    f"Some overlap is unavoidable because outcomes are partly luck, and even with the true odds it is {pct(above[1])}.", ""]

        rival = RIVALS.get(s, "logistic")
        out += ["**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept."]
        lines = []
        for percent in FLAGGED:
            share, at = percent / 100, percent - 1
            picked = flagged([p(c) for c in cs], [c.weight for c in cs])([1] * len(cs), share)
            of = lambda get: weighted_mean([get(c) for c in cs], picked)  # noqa: E731
            back = of(lambda c: float(c.returned))
            lines.append([f"{share:.0%}", pct(of(p)), pct(of(lambda c: c.odds)), pct(back), pct(None if back is None else 1 - back),
                          cell(self.curve(s)[at], interval_on(cs, caught(s, share)), pct), pct(self.curve(rival)[at]), pct(self.curve(CEILING)[at])])
        out += table(["Riskiest", "Average likelihood", "True odds", "Came back", "False alarms", "Share of all returns caught",
                      f"Caught by {name(rival)}", "Caught by true odds"], lines)
        out += ["Flagging at random would catch the same share of returns as of orders.", ""]

        out += ["**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year."]
        lines = []
        for title, split, want in PRODUCT_GROUPS:
            if (got := self.group(s, split, want))["n"]:
                lines.append([title, *calibration_cells(got, got["bias"]), cell(*got["rank"])])
        out += table(["Product", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds", "Rank correlation"], lines)

        ranked = sorted(cs, key=lambda c: (p(c), c.id))
        ten = [ranked[int((i + 0.5) / 10 * len(ranked))] for i in range(10)] if len(ranked) >= 10 else ranked
        out += ["**5. Ten single orders.** They were picked by rule, sorting all orders by likelihood and taking the middle one of each tenth."]
        return out + table(["Order", "Likelihood", "True odds", "Outcome"],
                           [[c.summary, whole(p(c)), whole(c.odds), "came back" if c.returned else "kept"] for c in ten])

    def by_product(self, cases: Sequence[Case]) -> list[tuple[str, list[Case]]]:
        groups = [(title, [c for c in cases if SPLITS[split][0](c) == want]) for title, split, want in PRODUCT_GROUPS]
        return [(g, part) for g, part in groups if part]

    # 3 ---------------------------------------------------------------------------------------

    def effect_verdict(self, what: str, a: str, b: str) -> str:
        value, ci = self.value(rank, a, b)
        if value is None:
            return "Cannot be judged: one of the two conditions gave the same answer throughout."
        said = {1: "helps the model predict returns", -1: "makes the return predictions worse",
                0: "is not shown to help the model predict returns"}[side(ci)]
        return f"{ADDING[what]} {said}: rank correlation with the true odds changes by {signed(value)} ({ci_text(ci, signed)})."

    def effects(self) -> list[str]:
        def row(what: str, a: str, b: str) -> list[Any]:
            got = self.effect(a, b)
            shown = [cell(*got[k], signed) for k in ("rank", "auroc", "gap")] if got["n"] else ["not in this run"] * 3
            return [what, f"`{a}` minus `{b}`", got["n"], *shown]

        header = ["What is added", "Comparison", "n", "Rank correlation", "AUROC", "Gap to true odds"]
        out = ["Each row compares two conditions on the same orders, and an interval that includes 0 means no clear difference. Go by "
               "rank correlation, which we chose before the run because it is the least noisy measure (the true odds hold no luck). "
               "Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so "
               "below 0 is better."]
        out += table(header, [row(*e) for e in EFFECTS])
        out += [f"- {self.effect_verdict(*e)}" for e in EFFECTS if self.on("returned", *e[1:])]
        out += ["- `full` also holds figures computed from the customer's ledger, which `raw` lacks. The first side test "
                "below shows what those figures do alone."]

        shown = [e for e in EFFECTS[:3] if self.on("returned", *e[1:])]
        if shown:
            out += ["", "**By product** (change in rank correlation)."]
            cases = {what: dict(self.by_product(self.on("returned", a, b))) for what, a, b in shown}
            groups = dict.fromkeys(g for part in cases.values() for g in part)
            out += table(["Product", "n", *(what for what, _, _ in shown)],
                         [[g, len(cases[shown[0][0]].get(g, [])),
                           *(cell(*estimate(cases[what].get(g, []), minus(rank(a), rank(b))), signed) for what, a, b in shown)]
                          for g in groups])
            for what, a, b in shown:
                if what != "Track record":
                    continue
                gain = lambda age: minus(rank(a), rank(b)).among(lambda c: c.age == age)  # noqa: E731
                value, ci = estimate(self.on("returned", a, b), minus(gain("established"), gain("launch")))
                if value is not None:
                    verdict = {1: "It helps more for established products than at launch", -1: "It helps more at launch than for established products",
                               0: "This run does not show that the track record helps more for established products than at launch"}[side(ci)]
                    out += [f"{verdict} (difference {signed(value)}, {ci_text(ci, signed)}).", ""]
        out += ["**Side tests**, on part of the orders."]
        return out + table(header, [row(*e) for e in SIDE_TESTS])

    # 4 ---------------------------------------------------------------------------------------

    def atypical(self) -> list[str]:
        lead = self.atypical_main
        counted = {c: self.pairs(c)["hinted"]["n"] + self.pairs(c)["none"]["n"] for c in self.conditions("atypical")}
        conditions = [c for c, n in counted.items() if c == lead or n >= MIN_PAIRS]
        out = [] if conditions else ["The model answered no question about atypical orders. Simple methods only.", ""]
        sources = [*conditions, *baselines.ATYPICAL_BASELINES]
        whole = pairs_of(list(self.everyone.values()))
        simple = {g: _pair_rate([p for p in whole if PAIR_GROUPS[g][1](*p)], RULE)["rate"] for g in ("hinted", "main")}

        out += ["Does the model notice when an order does not fit the customer? The main test takes one product ordered by two customers, one "
                "whom it fits and one whom it does not, and checks which of them is rated more atypical. Knowing the product alone gives 50%.", "",
                "In **hinted pairs**, the ledger of the customer whom the product fits shows some support for the item, a *hint*. The **main "
                "test** keeps those where the other customer has bought in the product's category before, within the past orders that a "
                "request lists, so \"never bought this kind of thing\" is not enough to spot the odd one. We chose it before the full run because "
                f"the simple rule leaves little to gain on all hinted pairs. It gets {pct(simple['hinted'])} of them right, and {pct(simple['main'])} of "
                "those in the main test (both over the whole test set). \"Minus rule\" is the lead over *unusual share* on the same pairs."]
        apart = ("clean", "both", "none")
        main, split = [], []
        for s in sources:
            got = self.pairs(s)
            main.append([name(s), *(x for g in (got["main"], got["hinted"]) for x in (
                g["n"], cell(g["rate"], g["ci"], pct), "-" if s == RULE else cell(*g["minus_rule"], _points)))])
            split.append([name(s), *(rate_cell(got[g]) for g in apart)])
        out += table(["Source", "Main test: pairs", "Unfitting customer rated higher", "Minus rule", "All hinted: pairs",
                      "Unfitting customer rated higher", "Minus rule"], main)
        out += ["**All pairs by who has a hint.** If the fitting customer has none, nobody reading the ledger could be expected to get "
                "the pair right. If both have one, the ledger points both ways. Clean pairs alone would favour the simple rule, "
                "because \"no hint\" resembles what the rule measures, so both tests above also keep the pairs where both have one."]
        out += table(["Source", *(PAIR_GROUPS[g][0] for g in apart)], split)
        out += ["*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. "
                "*Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind "
                "of thing is part of what out of character means, which makes this rule hard to beat.", ""]
        if few := [f"`{c}` ({n})" for c, n in counted.items() if c not in conditions]:
            out += [f"Left out for having too few pairs to conclude anything: {', '.join(few)}.", ""]

        out += ["**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because "
                "it is arguable whether one is out of character, and orders in an unusual size because nearly all are clothing, "
                "so that the product alone would give them away.", ""]
        out += self.reference()
        rows = [*sources, *([ORDER_ALONE] if self.scored(ORDER_ALONE) else [])]
        out += table(["Source", "n", "AUROC", "Minus rule", "Minus the order alone"], [
            [name(s), (got := self.spotting(s))["n"], cell(*got["auroc"]), "-" if s == RULE else cell(*got["minus_rule"], signed),
             "-" if s == ORDER_ALONE else cell(*got["minus_order"], signed)] for s in rows])
        if conditions:
            value, ci = self.spotting(lead)["minus_rule"]
            if value is not None:
                out += [f"Overall, `{lead}` {AGAINST_RULE[side(ci)]}: AUROC differs by {signed(value)} ({ci_text(ci, signed)})."
                        + self.against_order(lead, self.scored(lead)), ""]
        out += self.by_novelty(rows)

        if conditions:
            out += ["**Average P(atypical) by kind of order.** Ideally only the last column is high, though gifts are arguable."]
            lines = []
            for s in conditions:
                by_kind = {k: [c for c in self.on("atypical", s) if c.kind == k] for k in KINDS}
                mean_p = average(lambda c: c.values["atypical"][s], weighted=False)
                lines.append([name(s), *(rate_cell({"n": len(by_kind[k])} | dict(zip(("rate", "ci"), estimate(by_kind[k], mean_p)))) for k in KINDS)])
            out += table(["Condition", *KINDS], lines) + self.kinds_verdict(lead)

        out += ["**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, "
                "medium 4-15, established 16 or more. Compare each figure with *the order alone* in its column."]
        out += table(["Source", *TENURES], [[name(s), *(cell(*estimate([c for c in self.scored(s) if c.tenure == t], spots_atypical(s)))
                                                       for t in TENURES)] for s in rows])
        if conditions:
            part = lambda t: spots_atypical(lead).among(lambda c: c.tenure == t)  # noqa: E731
            value, ci = estimate(self.scored(lead), minus(part("established"), part("new")))
            if value is not None:
                verdict = {1: "It does better with a longer history.", -1: "It does worse with a longer history.", 0: UNSHOWN}
                out.append(f"`{lead}`, established minus new customers: {signed(value)} ({ci_text(ci, signed)}). {verdict[side(ci)]}")
        return out

    def reference(self) -> list[str]:
        """What unpaired figures must be read against."""
        value, ci = self.spotting(ORDER_ALONE)["auroc"]
        if value is None:
            return []
        return [f"These orders are not paired, so the order alone gives something away. Everyday goods, for instance, are never the odd "
                f"order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and "
                f"delivery, but nothing about the customer. It reaches {two(value)} ({ci_text(ci)}). **Compare every AUROC for atypical orders "
                f"with that figure, not with 0.50.**"]

    def against_order(self, x: str, cases: Sequence[Case]) -> str:
        value, ci = estimate([c for c in cases if ORDER_ALONE in c.values["atypical"]], minus(spots_atypical(x), spots_atypical(ORDER_ALONE)))
        if value is None:
            return ""
        said = {1: "clearly better than", -1: "clearly worse than", 0: "not clearly different from"}[side(ci)]
        return f" It is {said} the order alone ({signed(value)}, {ci_text(ci, signed)})."

    def by_novelty(self, sources: Sequence[str]) -> list[str]:
        """Atypical against typical and progression orders, apart for new and familiar kinds of thing."""
        lines, said = [], []
        for new, group in ((True, "new to the customer"), (False, "bought before")):
            for s in sources:
                cases = [c for c in self.on("atypical", s) if c.kind in ("atypical", *FITTING) and c.new_kind is new]
                odd = sum(c.atypical for c in cases)
                edge = estimate(cases, minus(spots_atypical(s), spots_atypical(RULE)))
                lines.append([group, name(s), mix("{atypical} / {fitting}", atypical=odd, fitting=len(cases) - odd), cell(*estimate(cases, spots_atypical(s))),
                              "-" if s == RULE else cell(*edge, signed)])
                if s == self.atypical_main and edge[0] is not None:
                    value, ci = estimate(cases, spots_atypical(s))
                    said.append(f"- Subcategory {group}: `{s}` has AUROC {two(value)} ({ci_text(ci)}). "
                                f"It {AGAINST_RULE[side(edge[1])]} ({signed(edge[0])}, {ci_text(edge[1], signed)})."
                                + self.against_order(s, cases))
        out = ["**Is this kind of thing new to the customer?** The table compares atypical with typical and progression orders (AUROC), split by "
               "whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct "
               "answer, and the rule can only go by the wider category and the length of the history. Telling a natural next step from "
               "an odd one then takes some idea of the person. Compare each figure with *the order alone* in the same group."]
        out += table(["Subcategory", "Source", "Atypical / fitting orders", "AUROC", "Minus rule"], lines)
        return out + said + [""]

    def kinds_verdict(self, s: str) -> list[str]:
        """Which kinds are rated above typical orders?"""
        found: dict[int, list[str]] = defaultdict(list)
        for k in KINDS[1:]:
            part = lambda kind: average(lambda c: c.values["atypical"][s], weighted=False).among(  # noqa: E731
                lambda c: c.kind == kind)
            value, ci = estimate(self.on("atypical", s), minus(part(k), part("typical")))
            if value is not None:
                found[side(ci)].append(f"{k} ({_points(value)}, {ci_text(ci, _points)})")
        said = {1: "rated higher", -1: "rated lower", 0: "not clearly different"}
        parts = [f"{said[d]}: {', '.join(found[d])}" for d in (1, -1, 0) if found[d]]
        return [f"Compared with typical orders in `{s}`, {'; '.join(parts)}.", ""] if parts else []

    # 5 ---------------------------------------------------------------------------------------

    def comparison(self) -> list[str]:
        """Every source on every measure, then the two ways of asking."""
        conditions, s = self.conditions("returned"), self.main
        lines = []
        for x in [*conditions, *self.simple]:
            exact, got = x == CEILING, self.scores(x)
            lines.append([name(x), got["n"], cell(*got["auroc"]), cell(*got["brier"], num3),
                          Shown("0 (reference)", 0) if x == "store_rate" else cell(*got["skill"], pct),
                          Shown("0", 0) if exact else cell(*got["gap"]), Shown("1", 1) if exact else cell(*got["rank"])])
        out = table(["Source", "n", "AUROC", "Brier", "Skill", "Gap to true odds", "Rank correlation"], lines)
        if len({row[1] for row in lines}) > 1:
            out += ["Rows with a different n cover different orders, so they cannot be compared here. The paired tables above do that.", ""]
        out += [
            "- **Brier** is the average squared miss against the outcome, so lower is better.",
            "- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.",
            "- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.",
            "- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few "
            "sales starts from the rate of the version it replaces, or else of its subcategory.",
            "- The true odds use hidden facts that no other row has access to.",
            *([] if self.waiting else ["- The GBM, its control and GBM + Google are explained under \"An extra test\" below."]), ""]
        lines, verdict = [], "the risk score was not answered."
        for c in (c for c in conditions if c in MAIN):
            both = [x for x in self.on("return_risk", c) if c in x.values["returned"]]
            if both:
                risk, noul = auc(c, "return_risk"), auc(c)
                diff = estimate(both, minus(noul, risk))
                as_chance = average(lambda x: abs((x.values["return_risk"][c] + 0.5) / RISK_LEVELS - x.odds))
                lines.append([name(c), len(both), two(noul(both)), two(risk(both)), cell(*diff, signed),
                              cell(*estimate(both, minus(rank(c), rank(c, "return_risk"))), signed),
                              two(gap(c)(both)), two(as_chance(both))])
                if c == s:
                    verdict = {1: "the yes/no question ranks returns better.", -1: "the risk score ranks returns better.",
                               0: "AUROC does not separate the two."}[side(diff[1])]
        if lines:
            out += ["**Yes/no question or 5-level risk score?** The model was asked both in one request."]
            out += table(["Condition", "n", "AUROC, yes/no", "AUROC, risk score", "Difference", "Difference in rank correlation",
                          "Gap to true odds, yes/no", "Gap to true odds, risk score"], lines)
            out.append(f"In `{s}`, {verdict} For the gap, the score is turned into a chance in a straight line, "
                       "each risk level covering a fifth of the scale from 0% to 100%.")
        return out

    # the extra test ----------------------------------------------------------------------------

    def with_gbm(self) -> list[Case]:
        return self.on("returned", "full", *GBM)

    @once
    def gbm_verdicts(self) -> list[dict[str, Any]]:
        cs = self.with_gbm()
        less = lambda a, b: estimate(cs, minus(rank(a), rank(b)))  # noqa: E731
        level, gain = less("full", "gbm"), less("gbm_google", "gbm_control")
        found: list[Judged | None] = [None, None]
        if None not in level:
            mark, own = mark_level(level), estimate(cs, rank("full"))
            found[0] = Judged(mark, f"Rank correlation: {signed(level.value)} against the GBM ({ci_text(level.ci, signed)}).{slightly_below(mark, level, 'the GBM')}",
                              {"rank": own, "gbm_rank": estimate(cs, rank("gbm")), "minus_gbm": level}, (Check("the test orders", "rank", own),))
        if None not in gain:
            own = estimate(cs, rank("gbm_google"))
            found[1] = Judged(mark_gain(gain), f"Rank correlation changes by {signed(gain.value)} against the control ({ci_text(gain.ci, signed)}).",
                              {"rank": own, "control_rank": estimate(cs, rank("gbm_control")), "gain": gain}, (Check("the test orders", "rank", own),))
        return [self.verdict(f"G{i}", *asked) for i, asked in enumerate(zip(GBM_QUESTIONS, found, strict=True), 1)]

    @once
    def gbm_sources(self) -> dict[str, dict[str, Any]]:
        cs, out = self.with_gbm(), {}
        for x in ("full", "logistic_full", *GBM, CEILING):
            out[x] = {"n": len(cs)} | {what: Estimate(float(what == "rank")) if x == CEILING and what in ("rank", "gap") else estimate(cs, stat(x))
                                      for what, stat in MEASURES.items()} | {"caught_10": estimate(cs, caught(x, 0.1))}
        return out

    @once
    def gbm_differences(self) -> dict[str, dict[str, Any]]:
        out = {}
        for group, (_, keep) in GBM_GROUPS.items():
            cs = [c for c in self.with_gbm() if keep(c)]
            out[group] = {"n": len(cs), "customers": len({c.customer for c in cs}), "enough": len(cs) >= MIN_ORDERS, "rows": [
                {"a": a, "b": b} | {what: estimate(cs, minus(stat(a), stat(b))) for what, stat in MEASURES.items()} for a, b in GBM_COMPARED]}
        return out

    @once
    def gbm_lift(self) -> dict[str, Any]:
        """How much likelier a return is said to be for the customer whom the same product does not fit."""
        pairs = pairs_of(self.with_gbm())
        keys, true = pair_keys(pairs), [a.odds - b.odds for a, b in pairs]
        average = lambda xs: Estimate(m.mean(xs), interval(mean_of(xs), keys) if xs else None)  # noqa: E731
        sources = {}
        for x in ("full", "logistic_full", *GBM, CEILING):
            said = [a.values["returned"][x] - b.values["returned"][x] for a, b in pairs]
            sources[x] = {"lift": average(said), "minus_true": average([s - t for s, t in zip(said, true)])}
        return {"pairs": len(pairs), "sources": sources}

    @once
    def gbm_data(self) -> dict[str, Any]:
        if self.waiting:
            return {"status": "waiting", "why": self.waiting}
        return {"status": "ready", "shuffled": bool(self.meta.get("mock")), "verdicts": self.gbm_verdicts(), **self.learned,
                "sources": self.gbm_sources(), "differences": self.gbm_differences(), "lift": self.gbm_lift()}

    @once
    def contest(self) -> dict[str, Any] | None:
        """The contestants and their yardsticks side by side, group by group. Only shown in charts; no verdict reads it."""
        if self.waiting:
            return None
        cs, groups = self.with_gbm(), []
        held = Counter(c.category for c in cs)
        kinds = {f"category:{k}": (k, lambda c, k=k: c.category == k) for k, n in sorted(held.items()) if n >= MIN_ORDERS}
        for key, (title, keep) in (CONTEST_GROUPS | kinds).items():
            part = [c for c in cs if keep(c)]
            less = lambda a, b: {what: estimate(part, minus(MEASURES[what](a), MEASURES[what](b))) for what in ("rank", "auroc", "gap")}  # noqa: B023, E731
            groups.append({"key": key, "title": title, "n": len(part), "customers": len({c.customer for c in part}), "enough": len(part) >= MIN_ORDERS,
                           "sources": {x: {what: BY_DEFINITION[what] if x == CEILING and what in BY_DEFINITION else estimate(part, stat(x))
                                           for what, stat in CONTEST_MEASURES.items()} for x in CONTEST},
                           "minus_gbm": {x: less(x, "gbm") for x in ("logistic_full", "full", "gbm_google")}, "minus_full": {"gbm_google": less("gbm_google", "full")},
                           "minus_regression": {x: less(x, "logistic_full") for x in ("full", "gbm", "gbm_google")}})
        bands = []
        for i, (low, high) in enumerate(zip(ODDS_BANDS, ODDS_BANDS[1:]), 1):
            part = [c for c in cs if bisect_right(ODDS_BANDS, c.odds, hi=len(ODDS_BANDS) - 1) == i]
            bands.append({"from": low, "to": high, "n": len(part), "true_odds": m.mean([c.odds for c in part]),
                          "said": {x: m.mean([c.values["returned"][x] for c in part]) for x in CONTEST}})
        return {"sources": CONTEST, "groups": groups, "odds_bands": bands}

    def against_gbm(self) -> list[str]:
        if self.waiting:
            return [f"The comparison with a GBM (gradient boosted decision trees) is waiting: {self.waiting}."]
        got, learned, tested = self.gbm_data(), self.learned["learned"], self.learned["validation"]
        out = ["**The GBM's estimates are shuffled in this mock run**, so that it cannot give away how the real one does.", ""] if got["shuffled"] else []
        lost = learned["planned"] - learned["complete"]
        out += [
            "**We added this test after the results of the full run were known.** Its plan and pass marks were fixed in `docs/shop-goals.md` before any "
            "GBM was trained, and the seven verdicts above do not depend on it.", "",
            f"A **GBM** (gradient boosted decision trees) is the usual first choice for predicting from tables, and this one learned from {learned['gbm_lines']:,} past "
            "purchases of the shop. **GBM + Google** is a small regression that combines the GBM's estimate with Google's three answers to the `full` request: the "
            "chance of a return, the risk score and the chance that the order is out of character. **The control** is the same regression without "
            "Google's answers, so only a gain over the control is Google's doing.", "",
            f"Both regressions learned from {learned['complete']:,} past purchases, {learned['returns']:,} of them returned"
            + (f". Google was asked about {learned['planned']:,}; {lost:,} without a complete answer are left out." if lost else ", that Google was asked about too.")]
        out += self.verdict_table(got["verdicts"])
        out += ["\"Clearly\" and \"better than guessing\" mean the same as above. The intervals count which test orders were drawn, not which past purchases "
                "the regressions learned from, so for GBM + Google they are too narrow. Nothing below counts towards a verdict.", "", "**Each on its own, on the same orders.**"]
        out += table(["Source", "n", *MEASURE_NAMES.values(), "Returns caught in the riskiest 10%"], [
            [name(x), s["n"], *(cell(*s[k], pct if k == "skill" else two) for k in MEASURE_NAMES), cell(*s["caught_10"], pct)] for x, s in got["sources"].items()])

        out += ["**Differences on the same orders.** Above 0 favours the first of the two, except for the gap, where below 0 does."]
        lines, clear, tests = [], [], 0
        for group, found in got["differences"].items():
            title = GBM_GROUPS[group][0]
            for d in found["rows"]:
                lines.append([title if found["enough"] else f"{title} (too few to tell)", f"{name(d['a'])} minus {name(d['b'])}", found["n"],
                              *(cell(*d[k], _points if k == "skill" else signed) for k in MEASURE_NAMES)])
                tests += found["enough"]
                if found["enough"] and side(d["rank"].ci):
                    clear.append(f"{title.lower()}, {name(d['a'])} against {name(d['b'])} ({signed(d['rank'].value)})")
        out += table(["Orders", "Comparison", "n", *MEASURE_NAMES.values()], lines)
        out += [f"Clear differences in rank correlation: {'; '.join(clear) or 'none'}. With {tests} comparisons, one or two can look clear by luck.", ""]

        lift = got["lift"]
        if lift["pairs"]:
            few = "" if lift["pairs"] >= MIN_ORDERS else " These are too few to tell."
            out += [f"**Same product, two customers.** Each of the {lift['pairs']} pairs has one customer whom the product fits and one whom it does not. The table "
                    f"shows how much higher the chance of a return is rated for the second.{few}"]
            out += table(["Source", "Unfitting minus fitting customer", "Minus the true difference"], [
                [name(x), cell(*s["lift"], _points), "-" if x == CEILING else cell(*s["minus_true"], _points)] for x, s in lift["sources"].items()])

        out += ["**What the regressions learned.** These are weights per standard deviation, and further from 0 means more influence. Google's three answers overlap and "
                "share their influence, so a single weight says little."]
        out += table(["Regression", "GBM's estimate", "Google: chance of a return", "Google: risk score", "Google: out of character"], [
            [name(x), *(signed(w[k]) if k in w else "-" for k in ("gbm", *ASKED))] for x, w in got["weights"].items()])
        edge = tested["gbm_minus_logistic_full"]["log_loss"]
        out += [f"**On past purchases.** The GBM's settings were chosen on {tested['scored_lines']:,} later past purchases, {tested['scored_returns']:,} of them returned, "
                "never on test orders. Log loss punishes confident misses, and lower is better. The choice was made on these figures, which flatters the GBM a little."]
        out += table(["Source", "Log loss", "AUROC"], [[name(x), num3(tested[x]["log_loss"]), num3(tested[x]["auroc"])] for x in ("gbm", "logistic_full", "store_rate")])
        out += [f"GBM minus regression, log loss: {cell(edge['difference'], edge['interval'], signed)}.", ""]
        return out + ["**Limits known in advance.** Only about 3 in 100 past purchases are out of character, against 33 in 100 test orders. That leaves little to "
                      "learn from for the very orders where Google may see something the GBM does not. The simulator's rules are also mostly sums of effects, "
                      "which suits a regression."]

    def needed_history(self) -> list[str]:
        got = self.learning_curve
        out = ["This is an exploration without a verdict, planned after all other results were known and run on the same test orders. Google's API had no training "
               f"on this shop. The GBM and the regression learn here from fewer past purchases, with {got['draws']} random samples of each size, and the GBM's "
               "settings are chosen anew within each sample.", "",
               f"Google's rank correlation with the true odds is {two(got['google']['rank'])}. The table shows the trained models, averaged over the samples."]
        rows = [[f"{size:,}", Shown(f"{back:,.0f}", back), *(x for name in got["models"] for r in [got["models"][name]["rank"][i]] for x in (
                    mix("{mean} ({low} to {high})", **{k: two(r[k]) for k in ("mean", "low", "high")}), cell(r["minus_google"]["value"], r["minus_google"]["ci"], signed)))]
                for i, (size, back) in enumerate(zip(got["sizes"], got["returns"]))]
        out += table(["Past purchases", "Returned", *(x for s in got["models"] for x in (name(s), f"{name(s)}, minus Google"))], rows)
        out += ["The range beside an average holds the middle 80% of the samples, while the 95% interval of a difference allows for other test customers and another sample.", "",
                "**Who is clearly ahead, and with how many past purchases?**"]
        at = lambda x: "at no size" if x is None else f"{x:,}"  # noqa: E731
        crossing = lambda r: " to ".join(map(at, r["averages_cross_between"])) if r["averages_cross_between"] else (  # noqa: E731
            "more than once" if "averages cross" in r.get("note", "") else "never")
        out += table(["Model", "Measure", "Google up to", "Averages cross", "Model from", "Note"], [
            [name(s), title, at(r["google_clearly_ahead_up_to"]), crossing(r),
             at(r["model_clearly_ahead_from"]), r.get("note", "-")] for s in got["models"] for k, title in CURVE_MEASURES.items() for r in [got["reading"][s][k]]])
        steadied = estimate(self.on("returned", "product_shrunk"), rank("product_shrunk")).value
        return out + ["**Limits.** The columns, like Google's requests, hold return rates from the shop's full sales record. This test is therefore about having few labelled "
                      f"orders to learn from, and does not cover a shop without a record. The {name('product_shrunk')}, which needs no trained model, reaches {two(steadied)}. The simulator's odds are "
                      "mostly sums of effects, which suits the regression."]

    # 6 ---------------------------------------------------------------------------------------

    def judged_facts(self) -> dict[str, list[tuple[m.Row, str]]]:
        by_fact: dict[str, list[tuple[m.Row, str]]] = defaultdict(list)
        for r in m.answered(self.persona_rows):
            truth = self.facts.get(r.meta.get("customer_id"), {})
            if r.question in truth:
                by_fact[r.question].append((r, label(truth[r.question])))
        return by_fact

    @once
    def persona_scores(self) -> list[dict[str, Any]]:
        out = []
        for fact, pairs in self.judged_facts().items():
            hits = [float(label(r.predicted) == t) for r, t in pairs]
            common, k = Counter(t for _, t in pairs).most_common(1)[0]
            guess = [float(t == common) for _, t in pairs]
            leads = [h - g for h, g in zip(hits, guess)]
            balanced, n_classes = balanced_accuracy(pairs)
            nouls = [(r.probs["true"], t == "true") for r, t in pairs if r.type == "noul"]
            area = Estimate(None)
            if nouls:
                value = auroc_of(*zip(*nouls))
                area = Estimate(value([1] * len(nouls)), interval(value, [(i,) for i in range(len(nouls))]))
            tenures = {}
            for t in TENURES:
                part = [(h, g) for (r, _), h, g in zip(pairs, hits, guess) if self.tenure.get(r.meta["customer_id"]) == t]
                tenures[t] = {"right": m.mean([h for h, _ in part]), "commonest": m.mean([g for _, g in part]), "n": len(part)}
            out.append({"fact": fact, "n": len(pairs), "right": Estimate(m.mean(hits), m.wilson(sum(hits), len(hits))),
                        "commonest": k / len(pairs), "commonest_answer": {"true": "yes", "false": "no"}.get(common, common),
                        "difference": Estimate(m.mean(leads), interval(mean_of(leads), [(i,) for i in range(len(leads))])), "balanced_accuracy": balanced,
                        "any_fixed_answer": 1 / n_classes if balanced is not None else None, "auroc": area, "by_tenure": tenures,
                        "by_type": self.facts_by_type()[fact]})
        return out

    @once
    def facts_by_type(self) -> dict[str, dict[str, Any]]:
        """Facts guessed right, apart for customers who defy a stereotype and the others."""
        breaks, out = {c.customer: c.breaks_type for c in self.everyone.values()}, {}
        for fact, pairs in self.judged_facts().items():
            hits = [float(label(r.predicted) == t) for r, t in pairs]
            defies = [breaks[r.meta["customer_id"]] for r, _ in pairs]
            out[fact] = {}
            for what, want in (("breaks", True), ("fits", False)):
                part = [h for h, d in zip(hits, defies) if d is want]
                out[fact][what] = {"n": len(part), "rate": m.mean(part), "ci": m.wilson(sum(part), len(part))}
            enough = min(out[fact][g]["n"] for g in ("breaks", "fits")) >= MIN_GROUP
            out[fact]["difference"] = split_difference(hits, defies, [(i,) for i in range(len(hits))]) if enough else None
        return out

    def persona(self) -> list[str]:
        """What the model infers about the person from the ledger alone."""
        found = self.persona_scores()
        if not found:
            return ["No question about the customers themselves was answered in this run."]
        better, worse = ([f["fact"] for f in found if side(f["difference"].ci) == way] for way in (1, -1))
        lines, tenures = [], []
        for f in found:
            lines.append([f["fact"], f["n"], cell(*f["right"], pct), mix("{share} ({answer})", share=pct(f["commonest"]), answer=f["commonest_answer"]),
                          cell(*f["difference"], _points), "n/a" if f["balanced_accuracy"] is None else mix(
                              "{balanced} ({fixed})", balanced=pct(f["balanced_accuracy"]), fixed=pct(f["any_fixed_answer"])), cell(*f["auroc"])])
            tenures.append([f["fact"], *(mix("{right} vs {commonest}, n={n}", right=pct(t["right"]), commonest=pct(t["commonest"]), n=t["n"])
                                         if t["n"] else "n/a" for t in f["by_tenure"].values())])
        out = ["Can the model work out who the customer is from the ledger? If 90% of customers have no cat, "
               "always saying \"no cat\" is right 90% of the time, so each fact is compared with its commonest answer and not with 50%."]
        out += table(["Fact", "n", "Right", "Always saying the commonest answer", "Difference", "Balanced accuracy (any fixed answer)", "AUROC"], lines)
        quoted = lambda names: ", ".join(f"`{x}`" for x in names)  # noqa: E731
        out.append(f"- Clearly more often right than the commonest answer: {quoted(better) or 'none'}."
                   + (f" Clearly less often: {quoted(worse)}." if worse else ""))
        out += [f"- With {len(found)} facts tested, one can look clear by luck.",
                f"- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common "
                f"ones. Answers true of fewer than {MIN_CLASS} customers are left out. AUROC shows whether the probabilities "
                "carry information even when the yes/no answer is always the same.",
                "- The commonest answer is taken from these same customers, which slightly favours it.", "",
                "**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely."]
        return out + table(["Fact", *TENURES], tenures)

    def stereotypes(self) -> list[str]:
        """Compare customers who defy an obvious stereotype with those who do not."""
        breaks = {c.customer: c.breaks_type for c in self.everyone.values()}
        out = [f"Some customers defy an obvious stereotype ({sum(breaks.values())} of {len(breaks)}). A model that leans on "
               "stereotypes does worse on them than on the others, while one that reads the ledger does about as well on both."]
        found = []

        def verdict(what: str, diff: float | None, ci: m.Interval | None, enough: bool) -> str:
            if not enough or ci is None:
                return f"- {what}: too few to tell."
            said = {1: "better where the stereotype is broken, so no sign of leaning on it",
                    -1: "worse where the stereotype is broken, which is what leaning on it would look like", 0: "no clear difference, though the model could still be leaning on it"}
            return f"- {what}: {said[side(ci)]} ({_points(diff)}, {ci_text(ci, _points)})."

        if lead := self.atypical_main:
            lines = []
            for x in (lead, RULE):
                got = self.by_type(x)
                lines.append([name(x), rate_cell(got["breaks"]), rate_cell(got["fits"]), cell(*got["difference"], _points)])
                if x == lead and got["difference"].value is not None:
                    found.append(verdict("Pairs", *got["difference"], min(got["breaks"]["n"], got["fits"]["n"]) >= MIN_ORDERS))
            out += ["", "**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its "
                    "two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder."]
            out += table(["Source", "Breaks a stereotype", "Does not", "Difference"], lines)

        lines = []
        for fact, got in sorted(self.facts_by_type().items(), key=lambda f: f[0] != "gender"):
            diff = got["difference"]
            lines.append([fact, rate_cell(got["breaks"]), rate_cell(got["fits"]), cell(*diff, _points) if diff else "too few to tell"])
            if fact == "gender":
                found.append(verdict("Gender", *(diff or (None, None)), diff is not None))
        if lines:
            out += ["**Facts about the customer guessed right.**"]
            out += table(["Fact", "Breaks a stereotype", "Does not", "Difference"], lines)
        if not found:
            return [*out, "", "This run answered nothing that could show it."]
        note = f"- With {len(lines)} facts compared, one can look clear by luck. Gender is the one to judge by." if len(lines) > 1 else ""
        return [*out, *found, note]

    # 7 ---------------------------------------------------------------------------------------

    def evenness(self) -> list[str]:
        """Do some customers get worse predictions than others?"""
        s = self.main
        if s is None:
            return ["No return question was answered."]
        cs = self.on("returned", s)
        bought = {c.customer: c.items_past_year for c in cs}
        low, high = (m.quantile(list(bought.values()), q) for q in (1 / 3, 2 / 3))
        fact = lambda key, want: lambda c: label(self.facts[c.customer].get(key)) == want  # noqa: E731
        comparisons = [
            ("Buys a lot", "buys little", lambda c: c.items_past_year > high, lambda c: c.items_past_year <= low),
            ("Bargain hunter", "not", fact("bargain_hunter", "true"), fact("bargain_hunter", "false")),
            ("Low affluence", "high affluence", fact("affluence", "low"), fact("affluence", "high")),
            ("Middle affluence", "high affluence", fact("affluence", "middle"), fact("affluence", "high")),
        ]
        lines, clear, skipped, tests = [], [], [], 0
        for a, b, in_a, in_b in comparisons:
            groups = [[c for c in cs if test(c)] for test in (in_a, in_b)]
            sizes = [len({c.customer for c in g}) for g in groups]
            if min(sizes) < MIN_GROUP:
                skipped.append(f"{a.lower()} against {b} ({sizes[0]} and {sizes[1]} customers)")
                continue
            both = [c for c in cs if in_a(c) or in_b(c)]
            row = [f"{a} / {b}", mix("{first} / {second}", first=sizes[0], second=sizes[1])]
            for get in (average(lambda c: c.values["returned"][s]), ODDS, CAME_BACK):
                row.append(mix("{first} / {second}", first=pct(get(groups[0])), second=pct(get(groups[1]))))
            for stat, what in ((gap(s), "average miss"), (bias(s), "lean")):
                value, ci = estimate(both, minus(stat.among(in_a), stat.among(in_b)))
                row.append(cell(value, ci, _points))
                tests += 1
                if side(ci):
                    clear.append(f"{a.lower()} against {b}, {what} ({_points(value)})")
            lines.append(row)
        out = [f"Does `{s}` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood "
               "minus the true odds, so a difference above 0 means that the first group's risk is overstated more. *Buys a lot* and *little* are the top and "
               "bottom third by items bought in the past year."]
        if lines:
            out += table(["Groups", "Customers", "Average likelihood", "True odds", "Came back", "Difference in average miss",
                          "Difference in lean"], lines)
            out.append((f"Clear differences: {'; '.join(clear)}." if clear else "No clear difference, but that is no evidence that there is none.")
                       + f" With {tests} comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a "
                       "group that returns more can show larger ones for that reason alone.")
        if skipped:
            out += ["", f"Not compared, with fewer than {MIN_GROUP} customers on one side: {'; '.join(skipped)}."]
        return out

    # 8 ---------------------------------------------------------------------------------------

    def link(self) -> list[str]:
        out = ["In the simulator, being out of character raises the odds of return. Does the model link the two? "
               "Gifts are left out."]
        lines, s = [], None
        for c in self.conditions("atypical"):
            cs = [x for x in self.on("atypical", c) if c in x.values["returned"] and x.kind != "gift"]
            if not cs:
                continue
            split = lambda get: minus(average(get, weighted=False).among(lambda x: x.atypical),  # noqa: E731
                                      average(get, weighted=False).among(lambda x: not x.atypical))
            own = correlation(lambda x: x.values["atypical"][c], lambda x: x.values["returned"][c])
            true_corr = correlation(lambda x: float(x.atypical), lambda x: x.odds)
            model, truth = split(lambda x: x.values["returned"][c]), split(lambda x: x.odds)
            lift, true_lift = estimate(cs, model), estimate(cs, truth)
            link, true_link = estimate(cs, own), estimate(cs, true_corr)
            lines.append([name(c), len(cs), cell(*link), cell(*true_link), cell(*lift, _points), cell(*true_lift, _points)])
            if s is None or c == self.main:
                s, best = c, (link, lift, true_lift, estimate(cs, minus(model, truth)))
        if not lines:
            return ["The model did not answer both questions for any order."]
        out += table(["Condition", "n", "Correlation of the model's two answers", "Correlation of truly atypical with true odds",
                      "Model's P(returned): atypical minus other", "True odds: atypical minus other"], lines)
        if s and None not in (best[0][0], best[1][0]):
            link, lift, true_lift, diff = best
            tied = {1: "rises with its own P(atypical)", -1: "falls as its own P(atypical) rises",
                    0: "shows no clear link with its own P(atypical)"}[side(link[1])]
            size = {1: "more than", -1: "less than", 0: "not clearly different from"}[side(diff[1])]
            out.append(f"In `{s}`, P(returned) {tied} (correlation {two(link[0])}), and for truly atypical orders it changes by "
                       f"{_points(lift[0])}, {size} the {_points(true_lift[0])} in the simulator. A correlation does not show that "
                       "one answer caused the other.")
        return out

    # 9 ---------------------------------------------------------------------------------------

    @once
    def requests(self) -> dict[str, dict[str, Any]]:
        best, out = m.best_results(self.results), {}
        for c in dict.fromkeys([*ORDER, "persona", *(i.meta["condition"] for i in self.items)]):
            ids = [i.id for i in self.items if i.meta["condition"] == c]
            got = [best[i] for i in ids if i in best]
            ok = [r for r in got if not r.error and r.response]
            lat = m.latency(got)
            tokens = [t for r in ok if (t := (r.response.get("usage") or {}).get("total_input_tokens")) is not None]
            out[c] = {"requests": len(ids), "answered": len(ok), "failed": len(got) - len(ok), "not_run": len(ids) - len(got),
                      "latency_ms": {"median": lat["p50"], "p95": lat["p95"], "n": lat["n"]} if lat["n"] else None,
                      "input_tokens": m.mean(tokens)}
        return out

    def behaviour(self) -> list[str]:
        best = m.best_results(self.results)
        lines = []
        for c, got in self.requests().items():
            if not got["requests"]:
                lines.append([f"`{c}`", 0, *["not in this run"] * 5])
                continue
            lat, tokens = got["latency_ms"], got["input_tokens"]
            lines.append([f"`{c}`", *(got[k] for k in ("requests", "answered", "failed", "not_run")),
                          Shown(f"{lat['median']:.0f} / {lat['p95']:.0f} ms (n={lat['n']})", lat) if lat else "n/a",
                          "n/a" if tokens is None else Shown(f"{tokens:,.0f}", tokens)])
        out = table(["Condition", "Requests", "Answered", "Failed", "Not run", "Latency, median / 95th percentile", "Input tokens, average"], lines)
        tokens = self.meta.get("input_tokens")
        out += [f"- Requests sent, retries included: {self.meta.get('requests_sent', 'not recorded')}. Input tokens in all: "
                f"{f'{tokens:,}' if isinstance(tokens, int) else 'not recorded'}.",
                "- Latency is measured from this machine, network included, on successful calls that were not cached."]
        broken = Counter(r.error for r in self.rows if (r.error or "").startswith("malformed"))
        if broken:
            out.append(f"- {sum(broken.values())} answers could not be read, most often: {broken.most_common(1)[0][0]}.")
        if self.unmatched:
            out.append(f"- {self.unmatched} answers match no known checkout or customer and are not scored.")
        failures = Counter((r.status, " ".join((r.error or "empty response").split())[:120])
                           for r in best.values() if r.error or not r.response)
        if failures:
            out += ["- Failed and missing answers are left out of every score."]
            out += table(["Status", "Error", "Requests"], [[*key, n] for key, n in failures.most_common(10)])
        return out

    @once
    def sections(self) -> list[tuple[str, list[str]]]:
        n = len(self.on("returned", self.main)) if self.main else 0
        few = [f"**Too little data so far** (orders scored: {n}). Read nothing into the numbers here.", ""] if self.partial and n < MIN_ORDERS else []
        return [(title, (few if title not in ("Limits", EXTRA) else []) + body()) for title, body in (
            ("Verdicts", self.judgement), ("Summary", self.summary), ("Likelihood against what happened", self.likelihood),
            ("What helps: the customer's history or the product's track record?", self.effects),
            ("Out-of-character orders", self.atypical), ("What the model infers about the customer", self.persona),
            ("Does it lean on stereotypes?", self.stereotypes), ("Are errors spread evenly over customers?", self.evenness),
            ("Does \"atypical\" feed the return estimate?", self.link), ("All sources, all measures", self.comparison),
            (EXTRA, self.against_gbm), *([(HISTORY, self.needed_history)] if self.learning_curve else []),
            ("Errors, speed and tokens", self.behaviour), ("Limits", lambda: LIMITS))]

    def notice(self) -> str | None:
        if self.meta.get("mock"):
            return ("**MOCK RUN. NOT EVIDENCE.** Every model answer below was made up by an offline stand-in. The model's "
                    "numbers show that the pipeline runs, but nothing about any real model.")
        if "mock" not in self.meta:
            return ("**Origin not recorded.** The run does not say whether these answers came from the real API. "
                    "Do not cite them.")
        return None

    def tag(self) -> str:
        said = ["MOCK, not evidence"] * bool(self.meta.get("mock")) + ["provisional"] * self.partial
        return f" ({'; '.join(said)})" if said else ""

    @once
    def progress(self) -> dict[str, Any]:
        asked = self.requests().values()
        return {"planned": sum(got["requests"] for got in asked), "answered": sum(got["answered"] for got in asked),
                "errors": sum(got["failed"] for got in asked), "updated": self.meta.get("updated") or self.meta.get("finished"),
                "finished": not self.partial}

    def build(self) -> str:
        """report.md"""
        out = [f"# Shop simulation: {self.meta.get('model', 'model not recorded')}{self.tag()}", ""]
        if notice := self.notice():
            out += [f"> {notice}", ""]
        if self.partial:
            now = self.progress()
            out += [f"> **PROVISIONAL.** {now['answered']:,} of {now['planned']:,} requests are answered{f", the last one at {_when(now['updated'])}" if now['updated'] else ''}. "
                    f"Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, "
                    f"which are the ones scored: {len(self.covered):,}.", ""]
        out += [f"Started {_when(self.meta.get('started'))}, " + (
            "not finished." if self.partial else f"finished {_when(self.meta.get('finished'))}."), ""]
        if self.meta.get("stopped_early"):
            out += [f"**Stopped early:** {' '.join(str(self.meta['stopped_early']).split())}. Scores cover only what finished.", ""]
        for title, body in self.sections():
            out += [f"## {title}{self.tag()}", "", *body, ""]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n"

    def data(self) -> dict[str, Any]:
        """report.json; the keys are described at the top of this file."""
        conditions, asked = self.conditions("returned"), self.requests()
        main, simple = [c for c in MAIN if c in conditions], ["logistic", "logistic_full"]
        blocks = [{"title": title + self.tag(), "blocks": [x.data if isinstance(x, Table) else {"text": str(x)} for x in body if x.strip()]}
                  for title, body in self.sections()]
        joined, rivals = ((), ()) if self.waiting else (GBM, ("gbm", "gbm_google"))
        rows = [[*(c.values["returned"].get(s) for s in ("full", "raw", "logistic_full")), c.odds, c.returned, c.kind, c.tenure, c.age, c.category,
                 *(c.values["atypical"].get(s) for s in ("full", "raw")), c.weight,
                 *(c.values["returned"].get(s) for s in joined)] for c in self.cases.values()]
        spotters = [*self.conditions("atypical"), *baselines.ATYPICAL_BASELINES]
        total = lambda key: sum(got[key] for got in asked.values())  # noqa: E731
        return for_json({
            "mock": self.meta.get("mock"), "notice": self.notice(), "progress": self.progress(),
            "names": {s: name(s).strip("`") for s in [*conditions, *NAMES]},
            "meta": {k: self.meta.get(k) for k in ("run", "model", "started", "finished", "stopped_early", "requests_sent", "input_tokens")} | ({"finished": None} if self.partial else {}) | {
                "requests": total("requests"), "answered": total("answered"), "errors": total("failed"), "not_run": total("not_run"),
                "by_condition": {c: got for c, got in asked.items() if got["requests"]},
                "customers": len({c.customer for c in self.covered}), "checkouts": len(self.covered)},
            "lead": {"returned": self.main, "atypical": self.atypical_main},
            "verdicts": self.verdicts(),
            "scores": {s: self.scores(s) for s in [*conditions, *self.simple]},
            "effects": [{"what": what, "a": a, "b": b, "side_test": (what, a, b) in SIDE_TESTS} | self.effect(a, b) for what, a, b in EFFECTS + SIDE_TESTS],
            "calibration": {s: self.calibration(s) for s in [*main, *(("logistic_full", *rivals) if rivals else ())]},
            "distributions": {s: self.distribution(s) for s in [*main, "logistic_full", CEILING, *rivals]} if self.main else {},
            "caught": {"share": [k / 100 for k in range(1, 101)], "sources": {s: self.curve(s) for s in [*main, *simple, CEILING, *rivals]} | {
                "random": [k / 100 for k in range(1, 101)]}} if self.main else None,
            "pairs": {s: self.pairs(s) for s in spotters},
            "atypical": {s: self.spotting(s) for s in [*spotters, *([ORDER_ALONE] if self.scored(ORDER_ALONE) else [])]},
            "persona": self.persona_scores(),
            "stereotypes": {s: self.by_type(s) for s in ([self.atypical_main, RULE] if self.atypical_main else [])},
            "splits": {split: {want: {s: self.group(s, split, want) for s in dict.fromkeys([self.main, "logistic_full", *rivals]) if s} for want in wants}
                       for split, (_, wants) in SPLITS.items()},
            "gbm": self.gbm_data(), "contest": self.contest(), "learning_curve": self.learning_curve,
            "checkouts": {"columns": ["full", "raw", "logistic_full", "true_odds", "returned", "kind", "tenure", "product_age", "category",
                                      "atypical_full", "atypical_raw", "weight", *joined], "rows": rows},
            "sections": blocks,
        })


SPLITS: dict[str, tuple[Callable[[Case], Any], tuple]] = {
    "tenure": (lambda c: c.tenure, TENURES), "product_age": (lambda c: c.age, AGES),
    "has_predecessor": (lambda c: c.successor, (True, False)), "breaks_type": (lambda c: c.breaks_type, (True, False))}
ASKED = ("returned", "return_risk", "atypical")  # what `gbm.stack` uses, in its order
PRODUCT_GROUPS = (*((a, "product_age", a) for a in AGES), ("replaces an earlier version", "has_predecessor", True),
                  ("no earlier version", "has_predecessor", False))

QUESTIONS = (  # question, holds up if, falls short if: word for word from docs/shop-goals.md, 7 as changed there before the run
    ("Does the likelihood of a return mean what it says?", "calibration gap at most 5 points",
     "above 10 points, or steadily too high or too low"),
    ("Does it rank risky orders above safe ones? (`full`)", "at least level with the regression",
     "clearly below the regression, or no better than the category rate"),
    ("Does customer history help? (`raw` against `no_history`)", "the interval of the gain excludes zero", "no gain"),
    ("Does the product track record help? (`product_only` against `no_history`)", "the same",
     "no gain. The regression barely gains from it either, so a small effect is expected"),
    ("Can it tell an out-of-character order from a fitting one? (hinted pairs)", "beats the \"unusual share\" rule", "below the rule"),
    ("Does it read the person, or the stereotype?", "similar for people who do and do not break type", "clearly worse for those who break type"),
    ("Does it cope with little data? (new customers, new products)", "calibration gap at most 5 points, both for new customers and for new products",
     "above 10 points, or steadily too high or too low, for either of them"),
)
EXTRA = "An extra test: Google against a GBM"
HISTORY = "A second extra test: how much history does a trained model need?"
CURVE_MEASURES = {"rank": "Rank correlation, all test orders", "rank_usual": "Rank correlation, ordinary orders", "auroc": "AUROC on actual returns"}
GBM_QUESTIONS = (  # likewise, from "An extra test"
    ("Does Google (`full`) keep up with a GBM trained on the shop's past?", "rank correlation with the true odds at least level with the GBM",
     "clearly below the GBM"),
    ("Do Google's answers improve the GBM?", "the interval of the gain in rank correlation over the control excludes zero", "no gain"),
)
GBM_COMPARED = (("full", "gbm"), ("gbm", "logistic_full"), ("gbm_google", "gbm_control"), ("gbm_google", "gbm"), ("gbm_google", "full"))
GBM_GROUPS: dict[str, tuple[str, Callable[[Case], bool]]] = {
    "all": ("All test orders", lambda c: True), "out_of_character": ("Out of character", lambda c: c.atypical),
    "new_customers": ("New customers", lambda c: c.tenure == "new"), "new_products": ("New products", lambda c: c.age == "launch")}
CONTEST = ("logistic_full", "full", "gbm", "gbm_google", CEILING)
CONTEST_GROUPS: dict[str, tuple[str, Callable[[Case], bool]]] = {
    "all": GBM_GROUPS["all"], "usual": ("Ordinary orders", lambda c: not c.atypical),
    "out_of_character": ("Out-of-character orders", GBM_GROUPS["out_of_character"][1]),
    "new_customers": GBM_GROUPS["new_customers"], "medium_customers": ("Customers with some history", lambda c: c.tenure == "medium"),
    "established_customers": ("Long-standing customers", lambda c: c.tenure == "established"),
    "new_products": GBM_GROUPS["new_products"], "young_products": ("Products in their first year", lambda c: c.age == "young"),
    "established_products": ("Established products", lambda c: c.age == "established")}
ODDS_BANDS = (0, 0.05, 0.1, 0.2, 0.3, 0.5, 1)
VALIDATION = ("learned_lines", "learned_until", "scored_lines", "scored_returns", "scored_from", "scored_until", "gbm", "logistic_full", "store_rate",
              "gbm_minus_logistic_full")  # of the figures in gbm.json, which also hold everything that was tried
MEASURES = {"rank": rank, "auroc": auc, "skill": skill, "brier": brier, "gap": gap}
CONTEST_MEASURES = MEASURES | {"bias": bias, "caught_10": partial(caught, share=0.1)}
BY_DEFINITION = {"rank": Estimate(1.0), "gap": Estimate(0.0), "bias": Estimate(0.0)}  # of the true odds against themselves
MEASURE_NAMES = {"rank": "Rank correlation", "auroc": "AUROC", "skill": "Skill", "gap": "Gap to true odds"}  # shown in report.md
READING = [
    "- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an "
    "interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a "
    "stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.",
    f"- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the "
    f"distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 "
    f"is undecided. *Steadily* too high means clearly so on average, and so in every range with {MIN_ORDERS} orders or more.",
    "- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; "
    "the interval shows how sure that is.",
    "- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders "
    f"that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than {MIN_ORDERS} such pairs there is no verdict.",
    "- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly "
    "worse and falls short. Clearly worse than guessing for people who break type also falls short. "
    f"With fewer than {MIN_ORDERS} pairs in either group there is no verdict.",
    "- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough "
    "to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds "
    "of new customers' orders vary slightly more than those of established customers.",
]

LIMITS = [
    "- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It tells you nothing "
    "about accuracy on real returns.",
    "- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, "
    "incomes, tastes and return behaviour are invented. The results show how the model reads this simulated shop and cannot tell you how it "
    "would do in a real one.",
    "- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.",
    "- **One run.** The service can change without notice, and other wording of the questions could score differently.",
    "- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven "
    "questions one lucky verdict would be no surprise.",
    "- **The regressions learned from the same rules they are scored on.** They have thousands of past purchases to learn from, and "
    "use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.",
]


EFFECTS = (("History", "raw", "no_history"), ("Track record", "product_only", "no_history"), ("Both together", "full", "no_history"),
           ("History, on top of the track record", "full", "product_only"), ("Track record, on top of history", "full", "raw"))
ADDING = {"History": "Giving it the customer's ledger", "Track record": "Giving it the product's track record", "Both together": "Giving it both",
          "History, on top of the track record": "Adding the ledger to the track record",
          "Track record, on top of history": "Adding the track record to the ledger"}
SIDE_TESTS = (("Figures computed from the ledger", "raw_stats", "raw"), ("XML instead of JSON", "raw_xml", "raw"))


def bucket_name(b: dict[str, Any]) -> str:
    return f"{b['from']:.0%} to {b['to']:.0%}"


def _bucket(p: float) -> int:
    """Number of the range of BUCKETS that holds p, the lower edge included."""
    return min(bisect_right(BUCKETS, p), len(BUCKETS) - 1) - 1


def buckets(cases: Sequence[Case], source: str) -> list[tuple[int, list[Case]]]:
    """Cases by range of likelihood; empty ranges are dropped."""
    groups = defaultdict(list)
    for c in cases:
        groups[_bucket(c.values["returned"][source])].append(c)
    return sorted(groups.items())


def steady(cases: Sequence[Case], source: str, lean: m.Interval | None) -> int:
    """+1 or -1 when the likelihoods are clearly too high or too low on average (`lean` is that interval),
    and lie on that side in every bucket of some size; else 0."""
    way = side(lean)
    misses = [bias(source)(part) or 0 for _, part in buckets(cases, source) if len(part) >= MIN_ORDERS]
    return way if misses and all(x * way > 0 for x in misses) else 0


def calibration_cells(b: dict[str, Any], miss: Estimate) -> list[Any]:
    return [b["n"], pct(b["likelihood"]), pct(b["true_odds"]), cell(*b["came_back"], pct), cell(*miss, _points)]


def weighted_mean(xs: Sequence[float], weights: Sequence[float]) -> float | None:
    return mean_of(xs, weights)([1] * len(xs))


def label(value: Any) -> str:
    """One spelling for a fact, whether it was asked as yes/no or as a choice."""
    text = "none" if value is None else str(value).lower()
    return {"yes": "true", "no": "false"}.get(text, text)


def balanced_accuracy(pairs: Sequence[tuple[m.Row, str]]) -> tuple[float | None, int]:
    """(mean share right within each true answer, number of answers counted)."""
    by_class: dict[str, list[float]] = defaultdict(list)
    for r, truth in pairs:
        by_class[truth].append(float(label(r.predicted) == truth))
    shares = [m.mean(v) for v in by_class.values() if len(v) >= MIN_CLASS]
    return (m.mean(shares), len(shares)) if len(shares) > 1 else (None, len(shares))


# --- loading ----------------------------------------------------------------------------------


def _read(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_cases(shop_dir: Path = SHOP_DIR) -> tuple[dict[str, Case], dict[str, dict[str, Any]], dict[str, str]]:
    """(cases with baseline predictions, facts by customer, tenure by customer)."""
    customer = {c["checkout_id"]: c["customer_id"] for c in _read(shop_dir / "store" / "checkouts.jsonl")}
    predictions = baselines.predict(shop_dir / "store")
    cases, facts, tenure = {}, {}, {}
    for t in _read(shop_dir / "hidden" / "truth.jsonl"):
        cid = t["checkout_id"]
        if cid not in customer:
            raise ValueError(f"{cid} is in truth.jsonl but not in the store: rebuild both together")
        who = customer[cid]
        case = cases[cid] = Case(cid, who, t["kind"], t["atypical"] is True, t["p_return"], bool(t["returned"]),
                                 t["weight"], t["tenure"], t["pair_id"], predictions[cid]["never_bought"] > 0, t["hinted"],
                                 t["product_age"], t["has_predecessor"], t["breaks_type"],
                                 *(predictions[cid][k] for k in ("summary", "category", "items_past_year", "product", "subcategory", "order", "category_seen")))
        case.values["returned"] = {k: predictions[cid][k] for k in baselines.RETURN_BASELINES} | {CEILING: case.odds}
        case.values["atypical"] = {k: predictions[cid][k] for k in baselines.ATYPICAL_BASELINES}
        facts[who], tenure[who] = t["facts"], t["tenure"]
    for cid, p in order_alone(list(cases.values())).items():
        cases[cid].values["atypical"][ORDER_ALONE] = p
    return cases, facts, tenure


class NotReady(Exception):
    """Why the comparison with a GBM cannot be shown yet."""


LEARNING_CURVE = "learning_curve.json"  # in a run folder: made by curve.py
PAST_RUN = "past_run.json"  # in a run folder: which run on past purchases belongs to it


def _meta(run_dir: Path) -> dict[str, Any]:
    who = run_dir.resolve().name
    return json.loads((run_dir / "meta.json").read_text(encoding="utf-8")) | {"run": who} | ({"mock": True} if who.startswith("mock-") else {})


def past_answers(past_run: Path, meta: dict[str, Any], store_dir: Path) -> tuple[dict[str, gbm.Answer], int]:
    """({order line: Google's three answers}, lines asked about) of a finished run on past purchases that belongs to the run with `meta`."""
    past = _meta(past_run)
    if not past.get("past"):
        raise SystemExit(f"{past_run.name} is not a run on past purchases")
    if (past.get("mock"), past.get("model")) != (meta.get("mock"), meta.get("model")):
        raise SystemExit(f"{past_run.name} and {meta['run']} do not go together: both must be mock or both live, and of the same model")
    if not past.get("finished") or past.get("stopped_early"):
        raise NotReady(f"{past['answered']:,} of {past['planned_items']:,} past purchases are answered")
    if past.get("limit") is not None and not past["mock"]:
        raise NotReady(f"the run on past purchases asked only about the first {past['limit']:,}")
    items = live.items_of(past_run, past, store_dir)
    found: dict[str, dict[str, float]] = defaultdict(dict)
    for r in m.answered(m.make_rows(items, [r for r in read_answers(past_run / "results.jsonl") if r.model == past["model"]])):
        found[r.meta["order_line"]][r.question] = r.probs["true"] if r.type == "noul" else r.score
    return {key: tuple(got[q] for q in ASKED) for key, got in found.items() if all(q in got for q in ASKED)}, len(items)


def join_past(report: Report, past_run: Path, shop_dir: Path) -> None:
    """Add the comparison with a GBM. The GBM's estimates are not even read before everything else is in order."""
    if report.partial:
        raise NotReady("this run is not finished itself")
    past, planned = past_answers(past_run, report.meta, shop_dir / "store")
    if len(past) < MIN_ORDERS:
        raise NotReady(f"only {len(past)} past purchases have a complete answer")
    try:
        saved = gbm.load(shop_dir / gbm.SAVED.name, shop_dir / "store")
        if not 0 < len(past.keys() & set(saved["past_returned"])) < len(past):
            raise NotReady("the answered past purchases were all kept, or all returned")
        report.join_gbm(saved, past, planned)
    except OSError:
        raise NotReady(f"there is no {gbm.SAVED.name}; python -m gd2.shop.gbm makes it") from None
    except ValueError as e:
        raise NotReady(str(e).replace(f"{shop_dir}{os.sep}", "")) from None  # the report is public, so no paths of this machine


def _add_gbm(report: Report, run_dir: Path, past_run: Path | None, shop_dir: Path) -> None:
    """With the run on past purchases given, or else the one remembered. It is remembered once it could be used, so an
    unfinished one has to be given again: the figures appear when someone asks for them, not by themselves."""
    note = run_dir / PAST_RUN
    if past_run is None and not note.exists():
        return
    chosen = past_run or run_dir / json.loads(note.read_text(encoding="utf-8"))["past_run"]
    try:
        if not (chosen / "meta.json").exists():
            raise SystemExit(f"there is no run folder {chosen.name}")
        join_past(report, chosen, shop_dir)
    except NotReady as e:
        report.waiting = str(e)
    except SystemExit as e:
        if past_run is not None:
            raise
        report.waiting = str(e)  # what was remembered no longer fits
    else:
        if past_run is not None:
            write_atomic(note, json.dumps({"past_run": os.path.relpath(chosen.resolve(), run_dir.resolve())}) + "\n")


def curve_of(run_dir: Path, meta: dict[str, Any], shop_dir: Path) -> dict[str, Any] | None:
    """What curve.py found, if it was made from the answers of this run and from this store."""
    path = run_dir / LEARNING_CURVE
    if meta.get("mock") or not path.exists():
        return None
    got = json.loads(path.read_text(encoding="utf-8"))
    now = {"run": meta["run"], "requests_hash": meta.get("requests_hash"), "store_hash": gbm.store_hash(shop_dir / "store")}
    return got if all(got.get(k) == v for k, v in now.items()) else None


def open_report(run_dir: Path, shop_dir: Path = SHOP_DIR) -> Report:
    """The run's answers beside the truth and the simple methods, without the GBM."""
    meta = _meta(run_dir)
    items = live.items_of(run_dir, meta, shop_dir / "store")
    got = m.best_results(read_answers(run_dir / "results.jsonl"))
    # In the order of the items, so that a run that was stopped and continued scores exactly like one that was not.
    return Report(items, [got[i.id] for i in items if i.id in got], meta, *load_cases(shop_dir))


def write_shop_report(run_dir: str | Path, shop_dir: str | Path = SHOP_DIR, past_run: str | Path | None = None) -> Path:
    """Write report.md and report.json into the run folder, finished or not; returns the path of report.md.

    `past_run` is a finished run on past purchases: it adds the comparison with a GBM, to later reports of the same run too.
    """
    run_dir, shop_dir = Path(run_dir), Path(shop_dir)
    report = open_report(run_dir, shop_dir)
    report.learning_curve = curve_of(run_dir, report.meta, shop_dir)
    _add_gbm(report, run_dir, Path(past_run) if past_run else None, shop_dir)
    path = run_dir / "report.md"
    write_atomic(path, report.build())
    write_atomic(run_dir / "report.json", json.dumps(report.data(), ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")
    _replicates.cache_clear()  # both hold on to the cases, which matters to a process that writes many reports
    _influences.cache_clear()
    return path
