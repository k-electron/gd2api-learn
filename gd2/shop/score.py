"""Score a shop run against the simulator's truth and write report.md.

This is the only place where answers meet `data/shop/hidden/`. Nothing here feeds a prompt.
Every sentence with a number is generated from the data.
"""

from __future__ import annotations

import json
import math
import random
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache, lru_cache
from itertools import accumulate, groupby
from operator import add, itemgetter, mul
from pathlib import Path
from typing import Any, Callable, Hashable, Iterable, Sequence

from gd2 import metrics as m
from gd2.report import _points, _when, pct, span, table
from gd2.schema import DATA_DIR, Item, Result, read_items, read_results
from gd2.shop import baselines

SHOP_DIR = DATA_DIR / "shop"
CONDITIONS = ("full", "raw", "product_only", "no_history", "raw_stats", "raw_xml")  # the first one answered leads
ORDER = ("no_history", "product_only", "raw", "full", "raw_stats", "raw_xml")
MAIN = ORDER[:4]
RIVALS = {"full": "logistic_full", "product_only": "product_shrunk"}  # simple method given the same facts; else "logistic"
KINDS = ("typical", "progression", "gift", "size_slip", "atypical")
FITTING = ("typical", "progression")
RULE = "unusual_share"
TENURES = ("new", "medium", "established")
AGES = ("launch", "young", "established")
CEILING = "ceiling"
BUCKETS = (0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1)
FLAGGED = (0.05, 0.1, 0.2)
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
         CEILING: "true odds (ceiling)", "never_bought": "never bought this kind", "unusual_share": "unusual share"}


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
    items_past_year: int = 0
    values: dict[str, dict[str, float]] = field(default_factory=lambda: defaultdict(dict))


# --- statistics -------------------------------------------------------------------------------
#
# Intervals need every statistic a thousand times, on resampled customers. So a Stat does its slow work
# (sorting, reading fields) once per set of cases, and then only needs to know how many times each
# case was drawn. The draws are those of metrics.cluster_bootstrap, and so are the results.

Counts = Sequence[int]
Evaluator = Callable[[Counts], float | None]


# math.sumprod is several times faster but needs Python 3.12.
_dot: Callable[[Iterable[float], Iterable[float]], float] = getattr(math, "sumprod", lambda a, b: sum(map(mul, a, b)))


def _pick(indexes: Sequence[int]) -> Callable[[Sequence[Any]], Sequence[Any]]:
    return itemgetter(*indexes) if len(indexes) > 1 else lambda xs: [xs[i] for i in indexes]


def _below(xs: Sequence[float]) -> Callable[[Counts], tuple[Sequence[int], Sequence[int]]]:
    """Counts -> for each x, the number of draws strictly below it, and the number at or below it."""
    order = sorted(range(len(xs)), key=xs.__getitem__)
    first, last, i = [0] * len(xs), [0] * len(xs), 0
    while i < len(xs):
        j = i
        while j < len(xs) and xs[order[j]] == xs[order[i]]:
            j += 1
        for k in order[i:j]:
            first[k], last[k] = i, j
        i = j
    ordered, before, through = _pick(order), _pick(first), _pick(last)

    def value(ns: Counts) -> tuple[Sequence[int], Sequence[int]]:
        running = [0, *accumulate(ordered(ns))]
        return before(running), through(running)
    return value


def _ranker(xs: Sequence[float]) -> Callable[[Counts], list[int]]:
    """Counts -> twice the rank of each x, ties sharing theirs."""
    below = _below(xs)
    return lambda ns: list(map(add, *below(ns)))


def auroc_of(ps: Sequence[float], hits: Sequence[bool]) -> Evaluator:
    below, yes, no = _below(ps), [int(h) for h in hits], [int(not h) for h in hits]

    def value(ns: Counts) -> float | None:
        positives, negatives = list(map(mul, ns, yes)), list(map(mul, ns, no))
        pairs = sum(positives) * sum(negatives)
        if not pairs:
            return None
        lower, level = below(negatives)  # ties count half
        return (_dot(positives, lower) + _dot(positives, level)) / (2 * pairs)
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
    return lambda ns: _correlation(rank_x(ns), rank_y(ns), ns)


def mean_of(xs: Sequence[float], weights: Sequence[float] | None = None) -> Evaluator:
    weights = [1] * len(xs) if weights is None else weights
    products = list(map(mul, xs, weights))

    def value(ns: Counts) -> float | None:
        total = _dot(weights, ns)
        return _dot(products, ns) / total if total else None
    return value


def flagged(ps: Sequence[float], weights: Sequence[float], share: float) -> Callable[[Counts], list[float]]:
    """Counts -> how much of each order's weight falls in the riskiest `share` of all orders. Orders
    tied at the edge are flagged in part, as if picked at random."""
    order = sorted(range(len(ps)), key=lambda i: -ps[i])
    ties = [[i for i in group] for _, group in groupby(order, key=lambda i: ps[i])]

    def value(ns: Counts) -> list[float]:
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


@cache
def _draws(n_clusters: int, n_boot: int) -> list[list[int]]:
    """How often each cluster is drawn in each resample."""
    rng = random.Random(m.SEED)
    out = []
    for _ in range(n_boot):
        times = [0] * n_clusters
        for i in rng.choices(range(n_clusters), k=n_clusters):
            times[i] += 1
        out.append(times)
    return out


def _resample(value: Evaluator, clusters: Sequence[Hashable], n_boot: int) -> list[float | None]:
    """The value on each resample; empty when there are too few clusters to resample."""
    number = {c: i for i, c in enumerate(dict.fromkeys(clusters))}
    if len(number) < m.MIN_BOOTSTRAP_CLUSTERS:
        return []
    spread = _pick([number[c] for c in clusters])
    return [value(spread(drawn)) for drawn in _draws(len(number), n_boot)]


def _middle(values: Iterable[float | None]) -> m.Interval | None:
    known = sorted(v for v in values if v is not None)
    return (m.quantile(known, 0.025), m.quantile(known, 0.975)) if known else None


def interval(value: Evaluator, clusters: Sequence[Hashable]) -> m.Interval | None:
    """Same result as metrics.cluster_bootstrap, faster."""
    return _middle(_resample(value, clusters, N_BOOT))


@dataclass(frozen=True)
class Stat:
    """A number computed from cases. `prepare` returns its evaluator for one set of cases."""

    prepare: Callable[[Sequence[Case]], Evaluator]
    parts: tuple[Stat, Stat, Callable[[float, float], float | None]] | None = None  # when made of two others

    def __call__(self, cases: Sequence[Case]) -> float | None:
        return self.prepare(cases)([1] * len(cases)) if cases else None

    def among(self, keep: Callable[[Case], bool]) -> Stat:
        """The same number for part of the cases, while whole customers are still resampled."""
        def prepare(cases: Sequence[Case]) -> Evaluator:
            kept = [i for i, c in enumerate(cases) if keep(c)]
            if not kept:
                return lambda ns: None
            value, part = self.prepare([cases[i] for i in kept]), _pick(kept)
            return lambda ns: value(part(ns))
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


def _both(how: Callable[[float, float], float | None], x: float | None, y: float | None) -> float | None:
    return None if x is None or y is None else how(x, y)


def _combine(a: Stat, b: Stat, how: Callable[[float, float], float | None]) -> Stat:
    def prepare(cs: Sequence[Case]) -> Evaluator:
        left, right = a.prepare(cs), b.prepare(cs)
        return lambda ns: _both(how, left(ns), right(ns))
    return Stat(prepare, (a, b, how))


def minus(a: Stat, b: Stat) -> Stat:
    return _combine(a, b, lambda x, y: x - y)


def skill(source: str) -> Stat:
    return _combine(brier(source), brier("store_rate"), lambda x, reference: 1 - x / reference if reference else None)


def caught(source: str, share: float) -> Stat:
    """Of all returns, the share found among the orders rated riskiest."""
    def prepare(cs: Sequence[Case]) -> Evaluator:
        pick = flagged([c.values["returned"][source] for c in cs], [c.weight for c in cs], share)
        lost = [c.weight * c.returned for c in cs]
        came_back = [int(c.returned) for c in cs]

        def value(ns: Counts) -> float | None:
            total = _dot(lost, ns)
            return _dot(pick(ns), came_back) / total if total else None
        return value
    return Stat(prepare)


@lru_cache(maxsize=512)
def _replicates(stat: Stat, cases: tuple[Case, ...], n_boot: int) -> list[float | None]:
    """The stat on every resample. All stats see the same resamples of the same cases, so a difference
    is taken resample by resample from its two halves, which are computed once and shared."""
    if stat.parts:
        a, b, how = stat.parts
        return [_both(how, x, y) for x, y in zip(_replicates(a, cases, n_boot), _replicates(b, cases, n_boot))]
    return _resample(stat.prepare(cases), [c.customer for c in cases], n_boot)


def estimate(cases: Sequence[Case], stat: Stat) -> tuple[float | None, m.Interval | None]:
    """Value and 95% interval, resampling customers, because one customer's checkouts are alike."""
    value = stat(cases)
    return value, None if value is None else _middle(_replicates(stat, tuple(cases), N_BOOT))


Pair = tuple[Case, Case]  # same product: a customer it does not fit, a customer it fits


def pairs_of(cases: Sequence[Case], hinted: bool | None = None) -> list[Pair]:
    """`hinted` keeps the pairs whose fitting customer has, or lacks, support for the item in the ledger."""
    groups: dict[Any, list[Case]] = defaultdict(list)
    for c in cases:
        if c.pair is not None:
            groups[c.pair].append(c)
    return [(a, b) for members in groups.values() for a in members if a.kind == "atypical"
            for b in members if b.kind in FITTING and b.customer != a.customer and hinted in (None, b.hinted)]


def pair_interval(value: Evaluator, pairs: Sequence[Pair]) -> m.Interval | None:
    """A customer can be in several pairs on either side, so each side is resampled in turn and the
    wider interval is kept."""
    cis = [interval(value, [pair[side].customer for pair in pairs]) for side in (0, 1)]
    return None if None in cis else max(cis, key=lambda ci: ci[1] - ci[0])


def pair_wins(pairs: Sequence[Pair], source: str) -> list[float]:
    """1 where the unfitting customer is rated more atypical, 0.5 for a tie."""
    rated = [(a.values["atypical"][source], b.values["atypical"][source]) for a, b in pairs]
    return [1.0 if pa > pb else 0.5 if pa == pb else 0.0 for pa, pb in rated]


def pair_test(cases: Sequence[Case], source: str, rival: str | None = None, hinted: bool | None = None) -> dict[str, Any]:
    """How often is the unfitting customer rated more atypical? With a rival, the difference, source
    minus rival."""
    return _pair_rate(pairs_of(cases, hinted), source, rival)


def _pair_rate(pairs: Sequence[Pair], source: str, rival: str | None = None) -> dict[str, Any]:
    wins = pair_wins(pairs, source)
    if rival:
        wins = [x - y for x, y in zip(wins, pair_wins(pairs, rival))]
    return {"n": len(pairs), "rate": m.mean(wins), "ci": pair_interval(mean_of(wins), pairs) if pairs else None}


def split_means(xs: Sequence[float], first: Sequence[bool]) -> Evaluator:
    """Mean of the first group minus mean of the rest."""
    a, b = mean_of(xs, [int(f) for f in first]), mean_of(xs, [int(not f) for f in first])

    def value(ns: Counts) -> float | None:
        x, y = a(ns), b(ns)
        return None if x is None or y is None else x - y
    return value


# --- wording ----------------------------------------------------------------------------------


def two(x: float | None) -> str:
    return "n/a" if x is None else f"{round(x, 2) + 0.0:.2f}"  # + 0.0 turns -0.0 into 0.0


def signed(x: float) -> str:
    return f"{round(x, 2) + 0.0:+.2f}"


def cell(value: float | None, ci: m.Interval | None, fmt: Callable = two) -> str:
    if value is None:
        return "n/a"
    return fmt(value) + ("" if ci is None or ci[0] == ci[1] else f" ({span(ci, fmt)})")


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
UNSHOWN = "This run does not show a difference, which is not evidence that there is none."


# --- sections ---------------------------------------------------------------------------------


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
        self.main, self.atypical_main = (next((c for c in CONDITIONS if self.on(q, c)), None) for q in ("returned", "atypical"))
        self.memo: dict[Any, Any] = {}

    def on(self, question: str, *sources: str) -> list[Case]:
        """Checkouts for which every one of these sources answered."""
        return [c for c in self.cases.values() if all(s in c.values[question] for s in sources)]

    def conditions(self, question: str) -> list[str]:
        seen = dict.fromkeys(r.meta["condition"] for r in self.rows)
        return [c for c in [*ORDER, *(s for s in seen if s not in ORDER)] if self.on(question, c)]

    def value(self, stat: Callable[..., Stat], *sources: str, question: str = "returned") -> tuple:
        """Estimate for one source, or the paired difference first minus second."""
        key = (stat.__name__, sources, question)
        if key not in self.memo:
            made = [stat(s) for s in sources]
            self.memo[key] = estimate(self.on(question, *sources), minus(*made) if len(made) == 2 else made[0])
        return self.memo[key]

    # 1 ---------------------------------------------------------------------------------------

    def summary(self) -> list[str]:
        s = self.main
        if s is None:
            return ["No return question was answered, so there is nothing to conclude about the model."]
        sources = [*(c for c in MAIN if self.on("returned", c)), "product_shrunk", "logistic_full", CEILING]
        lines = []
        for x in sources:
            cs = self.on("returned", x)
            lines.append([name(x), len(cs), pct(average(lambda c: c.values["returned"][x])(cs)), cell(*self.value(auc, x)),
                          "1" if x == CEILING else cell(*self.value(rank, x)), cell(*self.value(skill, x), pct)])
        cs = self.on("returned", s)
        out = [f"True odds average {pct(average(lambda c: c.odds)(cs))}, and {pct(average(lambda c: float(c.returned))(cs))} of "
               "orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible."]
        out += table(["Source", "n", "Average likelihood", "AUROC", "Rank correlation", "Skill"], lines)
        out += [
            "`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, "
            "and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. "
            "**Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: "
            "how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.", ""]
        return out + self.headlines()

    def headlines(self) -> list[str]:
        s = self.main
        value, ci = self.value(skill, s)
        worth = "" if value is None else " Against the outcomes, they are " + {
            1: "better than", -1: "worse than", 0: "not clearly better or worse than"}[side(ci)] + (
            f" always answering the store-wide rate (skill {pct(value)}).")
        out = [f"- **Likelihood against outcome.** {self.bias_verdict(s)}{worth}"]
        value, ci = self.value(auc, s)
        if value is not None:
            line = (f"- **Telling returns apart.** `{s}` rates a returned order above a kept one {pct(value)} of the time "
                    f"({ci_text(ci, pct)}). {versus_guessing(ci)} The true odds manage {pct(auc(CEILING)(self.on('returned', s)))}.")
            rival = RIVALS.get(s, "logistic")
            edge, edge_ci = self.value(rank, s, rival)
            if edge is not None:
                verdict = {1: "The model does better than", -1: "The model does worse than",
                           0: "This run does not separate the model from"}[side(edge_ci)]
                line += (f" {verdict} a simple method given the same facts ({name(rival)}): rank correlation differs by "
                         f"{signed(edge)} ({ci_text(edge_ci, signed)}).")
            out.append(line)
        out += [f"- **{what}.** {self.effect_verdict(what, a, b)}" for what, a, b in EFFECTS[:2] if self.on("returned", a, b)]
        if lead := self.atypical_main:
            pairs = pair_test(self.on("atypical", lead), lead, hinted=True)
            if pairs["n"]:
                edge = pair_test(self.on("atypical", lead), lead, RULE, hinted=True)
                verdict = {1: "The model beats", -1: "The model loses to", 0: "This run does not separate it from"}[side(edge["ci"])]
                out.append(f"- **Out-of-character orders.** For the same product, `{lead}` rates the customer it does not fit as "
                           f"more atypical {pct(pairs['rate'])} of the time, where guessing gives 50% "
                           f"({ci_text(pairs['ci'], pct)}). {versus_guessing(pairs['ci'])} {verdict} a simple rule "
                           f"(difference {_points(edge['rate'])}, {ci_text(edge['ci'], _points)}).")
        return out

    # 2 ---------------------------------------------------------------------------------------

    def bias_verdict(self, s: str) -> str:
        value, ci = self.value(bias, s)
        if value is None:
            return "The weights of these orders add up to 0, so the average cannot be computed."
        size = "slightly " if abs(value) < 0.02 else ""
        said = {1: f"`{s}` predictions are systematically {size}too high", -1: f"`{s}` predictions are systematically {size}too low",
                0: f"`{s}` predictions are not clearly too high or too low on average"}[side(ci)]
        return f"{said}: they average {_points(value)} from the true odds ({ci_text(ci, _points)})."

    def likelihood(self) -> list[str]:
        """What the model said, the true odds, and what happened."""
        s = self.main
        if s is None:
            return ["No return question was answered."]
        cs = self.on("returned", s)
        p = lambda c: c.values["returned"][s]  # noqa: E731
        odds, came_back = average(lambda c: c.odds), average(lambda c: float(c.returned))
        out = ["If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come "
               "back. Only a group can test it, by checking whether about 20 in every 100 such orders do.", "",
               "So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the "
               "simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often "
               "as it does in the store; n is the plain number of test orders."]
        if s != "full":
            out += ["", f"This run has no answers for `full`, so `{s}` is shown."]

        out += ["", f"**1. Orders grouped by likelihood, `{s}`.** For a well-judged likelihood, all three rates match in every row."]
        lines, found = [], defaultdict(list)
        for group, part in buckets(cs, s):
            miss = estimate(part, average(lambda c: p(c) - c.odds))
            lines.append([group, len(part), pct(average(p)(part)), pct(odds(part)), cell(*estimate(part, came_back), pct),
                          cell(*miss, _points)])
            if len(part) >= MIN_ORDERS:
                found[side(miss[1])].append(group)
        out += table(["Likelihood", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds"], lines)
        said = {1: "too high", -1: "too low", 0: "not clearly off"}
        if found:
            out += [f"In groups of {MIN_ORDERS} orders or more, the likelihood, against the true odds, is "
                    + "; ".join(f"{said[d]} at {', '.join(found[d])}" for d in (1, -1, 0) if found[d]) + ".", ""]

        conditions = self.conditions("returned")
        out += ["**The same for every condition.**"]
        out += table(["Condition", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds"],
                     [[name(x), len(part := self.on("returned", x)), pct(average(lambda c: c.values["returned"][x])(part)),
                       pct(odds(part)), cell(*estimate(part, came_back), pct), cell(*self.value(bias, x), _points)] for x in conditions])
        main = [x for x in MAIN if x in conditions]
        groups = {x: dict(buckets(self.on("returned", x), x)) for x in main}
        out += ["Each cell below reads: average likelihood / true odds / came back (n)."]
        out += table(["Likelihood", *map(name, main)], [
            [g, *("-" if g not in groups[x] else
                  f"{whole(average(lambda c: c.values['returned'][x])(part := groups[x][g]))} / {whole(odds(part))} / "
                  f"{whole(came_back(part))} ({len(part)})" for x in main)]
            for g in map(bucket_name, zip(BUCKETS, BUCKETS[1:])) if any(g in groups[x] for x in main)])

        out += [f"**2. Orders that came back against orders that were kept, `{s}`.** Half of each group lies between the quarter marks."]
        halves = {what: [c for c in cs if c.returned is back] for what, back in (("Came back", True), ("Kept", False))}
        lines = []
        for what, part in halves.items():
            marks = [[pct(quantile_of([get(c) for c in part], [c.weight for c in part], q)) for q in (0.25, 0.5, 0.75)]
                     for get in (p, lambda c: c.odds)]
            lines.append([what, len(part), *(f"{mid} ({low} to {high})" for low, mid, high in marks)])
        out += table(["Outcome", "n", "Likelihood, median (quarter marks)", "True odds, median (quarter marks)"], lines)
        if all(halves.values()):
            above = []
            for get in (p, lambda c: c.odds):
                middle = quantile_of([get(c) for c in halves["Came back"]], [c.weight for c in halves["Came back"]], 0.5)
                above.append(pct(average(lambda c: float(get(c) >= middle))(halves["Kept"])))
            out += [f"The groups overlap: {above[0]} of kept orders got a likelihood at least as high as the middle returned order. "
                    f"Some overlap is unavoidable, because outcomes contain luck: with the true odds it is {above[1]}.", ""]

        rival = RIVALS.get(s, "logistic")
        out += ["**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept."]
        lines = []
        for share in FLAGGED:
            picked = flagged([p(c) for c in cs], [c.weight for c in cs], share)([1] * len(cs))
            of = lambda get: weighted_mean([get(c) for c in cs], picked)  # noqa: E731
            back = of(lambda c: float(c.returned))
            lines.append([f"{share:.0%}", pct(of(p)), pct(of(lambda c: c.odds)), pct(back), pct(None if back is None else 1 - back),
                          cell(*estimate(cs, caught(s, share)), pct), pct(caught(rival, share)(cs)), pct(caught(CEILING, share)(cs))])
        out += table(["Riskiest", "Average likelihood", "True odds", "Came back", "False alarms", "Share of all returns caught",
                      f"Caught by {name(rival)}", "Caught by true odds"], lines)
        out += ["Flagging at random would catch the same share of returns as of orders.", ""]

        out += ["**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year."]
        lines = []
        for group, part in self.by_product(cs):
            lines.append([group, len(part), pct(average(p)(part)), pct(odds(part)), cell(*estimate(part, came_back), pct),
                          cell(*estimate(part, bias(s)), _points), cell(*estimate(part, rank(s)))])
        out += table(["Product", "n", "Average likelihood", "True odds", "Came back", "Likelihood minus true odds", "Rank correlation"], lines)

        ranked = sorted(cs, key=lambda c: (p(c), c.id))
        ten = [ranked[int((i + 0.5) / 10 * len(ranked))] for i in range(10)] if len(ranked) >= 10 else ranked
        out += ["**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth."]
        return out + table(["Order", "Likelihood", "True odds", "Outcome"],
                           [[c.summary, whole(p(c)), whole(c.odds), "came back" if c.returned else "kept"] for c in ten])

    def by_product(self, cases: Sequence[Case]) -> list[tuple[str, list[Case]]]:
        groups = [(a, [c for c in cases if c.age == a]) for a in AGES]
        groups += [("replaces an earlier version", [c for c in cases if c.successor]),
                   ("no earlier version", [c for c in cases if not c.successor])]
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
            head = [what, f"`{a}` minus `{b}`", n := len(self.on("returned", a, b))]
            shown = [self.value(stat, a, b) for stat in (rank, auc, gap)] if n else []
            return head + ([cell(*v, signed) for v in shown] or ["not in this run"] * 3)

        header = ["What is added", "Comparison", "n", "Rank correlation", "AUROC", "Gap to true odds"]
        out = ["Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank "
               "correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no "
               "luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so "
               "below 0 is better."]
        out += table(header, [row(*e) for e in EFFECTS])
        out += [f"- {self.effect_verdict(*e)}" for e in EFFECTS if self.on("returned", *e[1:])]
        out += ["- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests "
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
        counted = {c: pair_test(self.on("atypical", c), c)["n"] for c in self.conditions("atypical")}
        conditions = [c for c, n in counted.items() if c == lead or n >= MIN_PAIRS]
        out = [] if conditions else ["The model answered no question about atypical orders. Simple methods only.", ""]
        sources = [*conditions, *baselines.ATYPICAL_BASELINES]

        def scored(s: str) -> list[Case]:
            return [c for c in self.on("atypical", s) if c.kind in ("atypical", *FITTING)]

        out += ["Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one "
                "it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.", "",
                "**The first table** holds all pairs where the ledger of the customer it fits shows some support for the item, a *hint*. "
                "\"Minus rule\" is the lead over *unusual share* on the same pairs."]
        groups = {"Only the fitting customer has a hint (clean)": lambda a, b: b.hinted and not a.hinted,
                  "Both have a hint": lambda a, b: b.hinted and a.hinted,
                  "The fitting customer has none": lambda a, b: not b.hinted}
        main, split = [], []
        for s in sources:
            pairs = pairs_of(self.on("atypical", s))
            hinted = [p for p in pairs if p[1].hinted]
            rate, edge = _pair_rate(hinted, s), _pair_rate(hinted, s, RULE)
            main.append([name(s), rate["n"], cell(rate["rate"], rate["ci"], pct), "-" if s == RULE else cell(edge["rate"], edge["ci"], _points)])
            rates = [_pair_rate([p for p in pairs if keep(*p)], s) for keep in groups.values()]
            split.append([name(s), *(cell(t["rate"], t["ci"], pct) + f", n={t['n']}" for t in rates)])
        out += table(["Source", "Pairs", "Unfitting customer rated higher", "Minus rule"], main)
        out += ["**The same by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get "
                "the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, "
                "because \"no hint\" resembles what the rule measures; that is why the first table keeps both kinds."]
        out += table(["Source", *groups], split)
        out += ["*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. "
                "*Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind "
                "of thing is partly what out of character means, so this rule is a strong opponent by construction.", ""]
        if few := [f"`{c}` ({n})" for c, n in counted.items() if c not in conditions]:
            out += [f"Left out for having too few pairs to conclude anything: {', '.join(few)}.", ""]

        out += ["**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because "
                "whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, "
                "so the product alone would give them away."]
        out += table(["Source", "n", "AUROC", "Minus rule"], [
            [name(s), len(scored(s)), cell(*estimate(scored(s), spots_atypical(s))),
             "-" if s == RULE else cell(*estimate(scored(s), minus(spots_atypical(s), spots_atypical(RULE))), signed)] for s in sources])
        if conditions:
            value, ci = estimate(scored(lead), minus(spots_atypical(lead), spots_atypical(RULE)))
            if value is not None:
                out += [f"Overall, `{lead}` {AGAINST_RULE[side(ci)]}: AUROC differs by {signed(value)} ({ci_text(ci, signed)}).", ""]
        out += self.by_novelty(sources)

        if conditions:
            out += ["**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable."]
            lines = []
            for s in conditions:
                by_kind = {k: [c for c in self.on("atypical", s) if c.kind == k] for k in KINDS}
                mean_p = average(lambda c: c.values["atypical"][s], weighted=False)
                lines.append([name(s), *(cell(*estimate(by_kind[k], mean_p), pct) + f", n={len(by_kind[k])}" for k in KINDS)])
            out += table(["Condition", *KINDS], lines) + self.kinds_verdict(lead)

        out += ["**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, "
                "medium 4-15, established 16 or more."]
        out += table(["Source", *TENURES], [[name(s), *(cell(*estimate([c for c in scored(s) if c.tenure == t], spots_atypical(s)))
                                                       for t in TENURES)] for s in sources])
        if conditions:
            part = lambda t: spots_atypical(lead).among(lambda c: c.tenure == t)  # noqa: E731
            value, ci = estimate(scored(lead), minus(part("established"), part("new")))
            if value is not None:
                verdict = {1: "It does better with a longer history.", -1: "It does worse with a longer history.", 0: UNSHOWN}
                out.append(f"`{lead}`, established minus new customers: {signed(value)} ({ci_text(ci, signed)}). {verdict[side(ci)]}")
        return out

    def by_novelty(self, sources: Sequence[str]) -> list[str]:
        """Atypical against typical and progression orders, apart for new and familiar kinds of thing."""
        lines, said = [], []
        for new, group in ((True, "new to the customer"), (False, "bought before")):
            for s in sources:
                cases = [c for c in self.on("atypical", s) if c.kind in ("atypical", *FITTING) and c.new_kind is new]
                odd = sum(c.atypical for c in cases)
                edge = estimate(cases, minus(spots_atypical(s), spots_atypical(RULE)))
                lines.append([group, name(s), f"{odd} / {len(cases) - odd}", cell(*estimate(cases, spots_atypical(s))),
                              "-" if s == RULE else cell(*edge, signed)])
                if s == self.atypical_main and edge[0] is not None:
                    value, ci = estimate(cases, spots_atypical(s))
                    said.append(f"- Subcategory {group}: `{s}` has AUROC {two(value)} ({ci_text(ci)}). {versus_guessing(ci)} "
                                f"It {AGAINST_RULE[side(edge[1])]} ({signed(edge[0])}, {ci_text(edge[1], signed)}).")
        out = ["**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by "
               "whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct "
               "answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from "
               "an odd one there takes some idea of the person."]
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
        for x in [*conditions, *baselines.RETURN_BASELINES, CEILING]:
            exact = x == CEILING  # its gap and rank correlation are 0 and 1 by definition
            lines.append([name(x), len(self.on("returned", x)), cell(*self.value(auc, x)), cell(*self.value(brier, x), num3),
                          "0 (reference)" if x == "store_rate" else cell(*self.value(skill, x), pct),
                          "0" if exact else cell(*self.value(gap, x)), "1" if exact else cell(*self.value(rank, x))])
        out = table(["Source", "n", "AUROC", "Brier", "Skill", "Gap to true odds", "Rank correlation"], lines)
        if len({row[1] for row in lines}) > 1:
            out += ["Rows with a different n cover different orders, so do not compare them here; the paired tables above do.", ""]
        out += [
            "- **Brier** is the average squared miss against the outcome; lower is better.",
            "- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.",
            "- Intervals resample customers, not orders, because one customer's orders are alike.",
            "- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few "
            "sales starts from the rate of the version it replaces, or else of its subcategory.",
            "- The true odds use hidden facts and are out of reach for everyone else.", ""]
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
            out.append(f"In `{s}`, {verdict} Each risk level covers a fifth of the scale from 0% to 100%, so the score "
                       "is turned into a chance in a straight line for the gap.")
        return out

    # 6 ---------------------------------------------------------------------------------------

    def judged_facts(self) -> dict[str, list[tuple[m.Row, str]]]:
        by_fact: dict[str, list[tuple[m.Row, str]]] = defaultdict(list)
        for r in m.answered(self.persona_rows):
            truth = self.facts.get(r.meta.get("customer_id"), {})
            if r.question in truth:
                by_fact[r.question].append((r, label(truth[r.question])))
        return by_fact

    def persona(self) -> list[str]:
        """What the model infers about the person from the ledger alone."""
        by_fact = self.judged_facts()
        if not by_fact:
            return ["No question about the customers themselves was answered in this run."]
        lines, tenures, better, worse = [], [], [], []
        for fact, pairs in by_fact.items():
            hits = [float(label(r.predicted) == t) for r, t in pairs]
            common, k = Counter(t for _, t in pairs).most_common(1)[0]
            guess = [float(t == common) for _, t in pairs]
            diff = m.paired_bootstrap(guess, hits)
            {1: better, -1: worse, 0: []}[side(diff["ci"])].append(fact)
            balanced, n_classes = balanced_accuracy(pairs)
            nouls = [(r.probs["true"], t == "true") for r, t in pairs if r.type == "noul"]
            area = area_ci = None
            if nouls:
                value = auroc_of(*zip(*nouls))
                area, area_ci = value([1] * len(nouls)), interval(value, range(len(nouls)))
            lines.append([fact, len(pairs), cell(m.mean(hits), m.wilson(sum(hits), len(hits)), pct), f"{pct(k / len(pairs))} ({'yes' if common == 'true' else 'no' if common == 'false' else common})",
                          cell(diff["diff"], diff["ci"], _points), f"{pct(balanced)} ({pct(1 / n_classes)})" if balanced is not None else "n/a",
                          cell(area, area_ci)])
            row = [fact]
            for t in TENURES:
                part = [(h, g) for (r, _), h, g in zip(pairs, hits, guess) if self.tenure.get(r.meta["customer_id"]) == t]
                row.append(f"{pct(m.mean([h for h, _ in part]))} vs {pct(m.mean([g for _, g in part]))}, n={len(part)}" if part else "n/a")
            tenures.append(row)
        out = ["Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, "
               "always saying \"no cat\" is right 90% of the time without looking."]
        out += table(["Fact", "n", "Right", "Always saying the commonest answer", "Difference", "Balanced accuracy (any fixed answer)", "AUROC"], lines)
        quoted = lambda names: ", ".join(f"`{x}`" for x in names)  # noqa: E731
        out.append(f"- Clearly more often right than the commonest answer: {quoted(better) or 'none'}."
                   + (f" Clearly less often: {quoted(worse)}." if worse else ""))
        out += [f"- With {len(by_fact)} facts tested, one can look clear by luck.",
                f"- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common "
                f"ones. Answers true of fewer than {MIN_CLASS} customers are left out. AUROC shows whether the probabilities "
                "carry information even when the yes/no answer is always the same.",
                "- The commonest answer is taken from these same customers, which slightly favours it.", "",
                "**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely."]
        return out + table(["Fact", *TENURES], tenures)

    def stereotypes(self) -> list[str]:
        """Compare customers who defy an obvious stereotype with those who do not."""
        breaks = {c.customer: c.breaks_type for c in self.cases.values()}
        out = [f"Some customers defy an obvious stereotype ({sum(breaks.values())} of {len(breaks)}). A model that leans on "
               "stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both."]
        found = []

        def verdict(what: str, diff: float, ci: m.Interval | None, enough: bool) -> str:
            if not enough or ci is None:
                return f"- {what}: too few to tell."
            said = {1: "better where the stereotype is broken, so no sign of leaning on it",
                    -1: "worse where the stereotype is broken, as leaning on it would look", 0: "no clear difference, which does not rule out leaning on it"}
            return f"- {what}: {said[side(ci)]} ({_points(diff)}, {ci_text(ci, _points)})."

        if lead := self.atypical_main:
            pairs = pairs_of(self.on("atypical", lead), hinted=True)
            defies = [a.breaks_type or b.breaks_type for a, b in pairs]
            groups = [[p for p, d in zip(pairs, defies) if d is want] for want in (True, False)]
            lines = []
            for x in (lead, RULE):
                rates = [_pair_rate(g, x) for g in groups]
                value = split_means(pair_wins(pairs, x), defies)
                diff = value([1] * len(pairs)) if pairs else None
                ci = None if diff is None else pair_interval(value, pairs)
                lines.append([name(x), *(cell(t["rate"], t["ci"], pct) + f", n={t['n']}" for t in rates), cell(diff, ci, _points)])
                if x == lead and pairs:
                    found.append(verdict("Pairs", diff, ci, min(map(len, groups)) >= MIN_ORDERS))
            out += ["", "**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its "
                    "two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder."]
            out += table(["Source", "Breaks a stereotype", "Does not", "Difference"], lines)

        lines = []
        by_fact = self.judged_facts()
        for fact in sorted(by_fact, key=lambda f: f != "gender"):
            pairs = by_fact[fact]
            hits = [float(label(r.predicted) == t) for r, t in pairs]
            defies = [breaks[r.meta["customer_id"]] for r, _ in pairs]
            groups = [[h for h, d in zip(hits, defies) if d is want] for want in (True, False)]
            value = split_means(hits, defies)
            diff, enough = value([1] * len(hits)), min(map(len, groups)) >= MIN_GROUP
            ci = interval(value, range(len(hits))) if enough else None
            lines.append([fact, *(cell(m.mean(g), m.wilson(sum(g), len(g)), pct) + f", n={len(g)}" for g in groups),
                          cell(diff, ci, _points) if enough else "too few to tell"])
            if fact == "gender":
                found.append(verdict("Gender", diff, ci, enough))
        if lines:
            out += ["**Facts about the customer guessed right.**"]
            out += table(["Fact", "Breaks a stereotype", "Does not", "Difference"], lines)
        if not found:
            return [*out, "", "This run answered nothing that could show it."]
        note = f"- With {len(lines)} facts compared, one can look clear by luck; gender is the one to judge by." if len(lines) > 1 else ""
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
            row = [f"{a} / {b}", f"{sizes[0]} / {sizes[1]}"]
            for get in (average(lambda c: c.values["returned"][s]), average(lambda c: c.odds), average(lambda c: float(c.returned))):
                row.append(" / ".join(pct(get(g)) for g in groups))
            for stat, what in ((gap(s), "average miss"), (bias(s), "lean")):
                value, ci = estimate(both, minus(stat.among(in_a), stat.among(in_b)))
                row.append(cell(value, ci, _points))
                tests += 1
                if side(ci):
                    clear.append(f"{a.lower()} against {b}, {what} ({_points(value)})")
            lines.append(row)
        out = [f"Does `{s}` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood "
               "minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and "
               "bottom third by items bought in the past year."]
        if lines:
            out += table(["Groups", "Customers", "Average likelihood", "True odds", "Came back", "Difference in average miss",
                          "Difference in lean"], lines)
            out.append((f"Clear differences: {'; '.join(clear)}." if clear else "No clear difference, which is not evidence that there is none.")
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

    def behaviour(self) -> list[str]:
        best = m.best_results(self.results)
        lines = []
        for c in dict.fromkeys([*ORDER, "persona", *(i.meta["condition"] for i in self.items)]):
            items = [i for i in self.items if i.meta["condition"] == c]
            if not items:
                lines.append([f"`{c}`", 0, *["not in this run"] * 5])
                continue
            got = [best[i.id] for i in items if i.id in best]
            ok = [r for r in got if not r.error and r.response]
            lat = m.latency(got)
            tokens = [t for r in ok if (t := (r.response.get("usage") or {}).get("total_input_tokens")) is not None]
            lines.append([f"`{c}`", len(items), len(ok), len(got) - len(ok), len(items) - len(got),
                          f"{lat['p50']:.0f} / {lat['p95']:.0f} ms (n={lat['n']})" if lat["n"] else "n/a",
                          f"{m.mean(tokens):,.0f}" if tokens else "n/a"])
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

    def build(self) -> str:
        mock = bool(self.meta.get("mock"))
        tag = " (MOCK, not evidence)" if mock else ""
        out = [f"# Shop simulation: {self.meta.get('model', 'model not recorded')}{tag}", ""]
        if mock:
            out += ["> **MOCK RUN. NOT EVIDENCE.** Every model answer below was made up by an offline stand-in. The model's "
                    "numbers show that the pipeline runs and say nothing about any real model.", ""]
        elif "mock" not in self.meta:
            out += ["> **Origin not recorded.** The run does not say whether these answers came from the real API. "
                    "Do not cite them.", ""]
        out += [f"Started {_when(self.meta.get('started'))}, finished {_when(self.meta.get('finished'))}.", ""]
        if self.meta.get("stopped_early"):
            out += [f"**Stopped early:** {' '.join(str(self.meta['stopped_early']).split())}. Scores cover only what finished.", ""]
        for title, body in (("Summary", self.summary), ("Likelihood against what happened", self.likelihood),
                            ("What helps: the customer's history or the product's track record?", self.effects),
                            ("Out-of-character orders", self.atypical),
                            ("What the model infers about the customer", self.persona),
                            ("Does it lean on stereotypes?", self.stereotypes),
                            ("Are errors spread evenly over customers?", self.evenness),
                            ("Does \"atypical\" feed the return estimate?", self.link),
                            ("All sources, all measures", self.comparison),
                            ("Errors, speed and tokens", self.behaviour), ("Limits", lambda: LIMITS)):
            out += [f"## {title}{tag}", "", *body(), ""]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n"


LIMITS = [
    "- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show "
    "accuracy on real returns.",
    "- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, "
    "incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it "
    "would do in a real one.",
    "- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.",
    "- **One run.** The service can change without notice, and other wording of the questions could score differently.",
    "- **Many comparisons.** With this many numbers, a few will look clear by luck.",
    "- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from; the "
    "model sees one customer at a time.",
]


EFFECTS = (("History", "raw", "no_history"), ("Track record", "product_only", "no_history"), ("Both together", "full", "no_history"),
           ("History, on top of the track record", "full", "product_only"), ("Track record, on top of history", "full", "raw"))
ADDING = {"History": "Giving it the customer's ledger", "Track record": "Giving it the product's track record", "Both together": "Giving it both",
          "History, on top of the track record": "Adding the ledger to the track record",
          "Track record, on top of history": "Adding the track record to the ledger"}
SIDE_TESTS = (("Figures computed from the ledger", "raw_stats", "raw"), ("XML instead of JSON", "raw_xml", "raw"))


def bucket_name(edges: tuple[float, float]) -> str:
    return f"{edges[0]:.0%} to {edges[1]:.0%}"


def buckets(cases: Sequence[Case], source: str) -> list[tuple[str, list[Case]]]:
    """Fixed ranges of likelihood, the lower edge included; empty ones are dropped."""
    groups = defaultdict(list)
    for c in cases:
        groups[min(bisect_right(BUCKETS, c.values["returned"][source]), len(BUCKETS) - 1)].append(c)
    return [(bucket_name(BUCKETS[i - 1:i + 1]), groups[i]) for i in sorted(groups)]


def whole(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def weighted_mean(xs: Sequence[float], weights: Sequence[float]) -> float | None:
    return mean_of(xs, weights)([1] * len(xs))


def num3(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.3f}"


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
                                 predictions[cid]["summary"], predictions[cid]["items_past_year"])
        case.values["returned"] = {k: predictions[cid][k] for k in baselines.RETURN_BASELINES} | {CEILING: case.odds}
        case.values["atypical"] = {k: predictions[cid][k] for k in baselines.ATYPICAL_BASELINES}
        facts[who], tenure[who] = t["facts"], t["tenure"]
    return cases, facts, tenure


def write_shop_report(run_dir: str | Path, shop_dir: str | Path = SHOP_DIR) -> Path:
    run_dir = Path(run_dir)
    meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
    if run_dir.resolve().name.startswith("mock-"):
        meta["mock"] = True
    report = Report(read_items(run_dir / "items.jsonl"), read_results(run_dir / "results.jsonl"), meta,
                    *load_cases(Path(shop_dir)))
    path = run_dir / "report.md"
    path.write_text(report.build(), encoding="utf-8")
    return path
