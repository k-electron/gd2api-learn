"""Score a shop run against the simulator's truth and write report.md.

This is the only place where answers meet `data/shop/hidden/`. Nothing here feeds a prompt.
Every sentence with a number is generated from the data.
"""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache
from itertools import accumulate
from operator import add, itemgetter, mul
from pathlib import Path
from typing import Any, Callable, Hashable, Iterable, Sequence

from gd2 import metrics as m
from gd2.report import _points, _when, pct, span, table
from gd2.schema import DATA_DIR, Item, Result, read_items, read_results
from gd2.shop import baselines

SHOP_DIR = DATA_DIR / "shop"
CONDITIONS = ("raw", "no_history", "raw_stats", "raw_xml")  # the first one answered leads the prose
ORDER = ("no_history", "raw", "raw_stats", "raw_xml")
KINDS = ("typical", "progression", "gift", "size_slip", "atypical")
FITTING = ("typical", "progression")
RULE = "unusual_share"
TENURES = ("new", "medium", "established")
CEILING = "ceiling"
WIDE = 0.15
N_BOOT = 1000
RISK_LEVELS = 5
MIN_CLASS = 5  # answers rarer than this among customers are left out of balanced accuracy

NAMES = {"store_rate": "store-wide rate", "category_rate": "category rate", "customer_rate": "customer's own rate",
         "logistic": "logistic regression", CEILING: "ceiling (true odds)",
         "never_bought": "never bought this kind", "unusual_share": "unusual share"}


@dataclass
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
    values: dict[str, dict[str, float]] = field(default_factory=lambda: defaultdict(dict))


# --- statistics -------------------------------------------------------------------------------
#
# Intervals need every statistic a thousand times, on resampled customers. So a Stat does its slow work
# (sorting, reading fields) once per set of cases, and then only needs to know how many times each
# case was drawn. The draws are those of metrics.cluster_bootstrap, and so are the results.

Counts = Sequence[int]
Evaluator = Callable[[Counts], float | None]


def _dot(a: Iterable[float], b: Iterable[float]) -> float:
    return sum(map(mul, a, b))


def _pick(indexes: Sequence[int]) -> Callable[[Sequence[Any]], Sequence[Any]]:
    return itemgetter(*indexes) if len(indexes) > 1 else lambda xs: [xs[i] for i in indexes]


def _ranker(xs: Sequence[float]) -> Callable[[Counts], list[int]]:
    """Counts -> for each x, twice the number of draws below it, ties counting half."""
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

    def ranks(ns: Counts) -> list[int]:
        running = [0, *accumulate(ordered(ns))]
        return list(map(add, before(running), through(running)))
    return ranks


def auroc_of(ps: Sequence[float], hits: Sequence[bool]) -> Evaluator:
    below, yes, no = _ranker(ps), [int(h) for h in hits], [int(not h) for h in hits]

    def value(ns: Counts) -> float | None:
        positives, negatives = list(map(mul, ns, yes)), list(map(mul, ns, no))
        pairs = sum(positives) * sum(negatives)
        return _dot(positives, below(negatives)) / (2 * pairs) if pairs else None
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


@cache
def _draws(n_clusters: int, n_boot: int) -> list[list[int]]:
    """How often each cluster is drawn in each resample."""
    rng = random.Random(m.SEED)
    out = []
    for _ in range(n_boot):
        drawn = Counter(rng.choices(range(n_clusters), k=n_clusters))
        out.append([drawn[i] for i in range(n_clusters)])
    return out


def interval(value: Evaluator, clusters: Sequence[Hashable]) -> m.Interval | None:
    """Same result as metrics.cluster_bootstrap, faster."""
    number = {c: i for i, c in enumerate(dict.fromkeys(clusters))}
    if len(number) < m.MIN_BOOTSTRAP_CLUSTERS:
        return None
    spread = _pick([number[c] for c in clusters])
    values = [v for drawn in _draws(len(number), N_BOOT) if (v := value(spread(drawn))) is not None]
    return (m.quantile(values, 0.025), m.quantile(values, 0.975)) if values else None


@dataclass(frozen=True)
class Stat:
    """A number computed from cases. `prepare` returns its evaluator for one set of cases."""

    prepare: Callable[[Sequence[Case]], Evaluator]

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


def auc(source: str, question: str = "returned", target: str = "returned") -> Stat:
    return Stat(lambda cs: auroc_of([c.values[question][source] for c in cs], [getattr(c, target) for c in cs]))


def spots_atypical(source: str) -> Stat:
    return auc(source, "atypical", "atypical")


def rank(source: str, question: str = "returned") -> Stat:
    return Stat(lambda cs: spearman_of([c.values[question][source] for c in cs], [c.odds for c in cs]))


def average(value: Callable[[Case], float], weighted: bool = True) -> Stat:
    return Stat(lambda cs: mean_of([value(c) for c in cs], [c.weight if weighted else 1 for c in cs]))


def correlation(x: Callable[[Case], float], y: Callable[[Case], float]) -> Stat:
    def prepare(cs: Sequence[Case]) -> Evaluator:
        xs, ys = [x(c) for c in cs], [y(c) for c in cs]
        return lambda ns: _correlation(xs, ys, ns)
    return Stat(prepare)


def brier(source: str) -> Stat:
    return average(lambda c: (c.values["returned"][source] - c.returned) ** 2)


def gap(source: str) -> Stat:
    return average(lambda c: abs(c.values["returned"][source] - c.odds))


def bias(source: str) -> Stat:
    return average(lambda c: c.values["returned"][source] - c.odds)


def _combine(a: Stat, b: Stat, how: Callable[[float, float], float | None]) -> Stat:
    def prepare(cs: Sequence[Case]) -> Evaluator:
        left, right = a.prepare(cs), b.prepare(cs)

        def value(ns: Counts) -> float | None:
            x, y = left(ns), right(ns)
            return None if x is None or y is None else how(x, y)
        return value
    return Stat(prepare)


def minus(a: Stat, b: Stat) -> Stat:
    return _combine(a, b, lambda x, y: x - y)


def skill(source: str) -> Stat:
    return _combine(brier(source), brier("store_rate"), lambda x, reference: 1 - x / reference if reference else None)


def estimate(cases: Sequence[Case], stat: Stat) -> tuple[float | None, m.Interval | None]:
    """Value and 95% interval, resampling customers, because one customer's checkouts are alike."""
    value = stat(cases)
    return value, None if value is None else interval(stat.prepare(cases), [c.customer for c in cases])


def pair_test(cases: Sequence[Case], source: str, rival: str | None = None) -> dict[str, Any]:
    """Same product, one customer it does not fit and one it does: how often is the first rated
    more atypical? Ties count half. With a rival, the rate is the difference, source minus rival.
    A customer can be in several pairs on either side, so the interval is computed resampling each
    side in turn and the wider one is kept."""
    groups: dict[Any, list[Case]] = defaultdict(list)
    for c in cases:
        if c.pair is not None:
            groups[c.pair].append(c)

    def win(a: Case, b: Case, who: str) -> float:
        pa, pb = a.values["atypical"][who], b.values["atypical"][who]
        return 1.0 if pa > pb else 0.5 if pa == pb else 0.0

    pairs = [(a, b) for members in groups.values() for a in members if a.kind == "atypical"
             for b in members if b.kind in FITTING and b.customer != a.customer]
    wins = [win(a, b, source) - (win(a, b, rival) if rival else 0) for a, b in pairs]
    cis = [interval(mean_of(wins), [pair[side].customer for pair in pairs]) for side in (0, 1)] if pairs else [None]
    return {"n": len(pairs), "rate": m.mean(wins),
            "ci": None if None in cis else max(cis, key=lambda ci: ci[1] - ci[0])}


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
        sources = [*self.conditions("returned"), *baselines.RETURN_BASELINES, CEILING]
        lines = []
        for s in sources:
            exact = s == CEILING  # its gap and rank correlation are 0 and 1 by definition
            lines.append([name(s), len(self.on("returned", s)), cell(*self.value(auc, s)), cell(*self.value(brier, s), num3),
                          "0 (reference)" if s == "store_rate" else cell(*self.value(skill, s), pct),
                          "0" if exact else cell(*self.value(gap, s)), "1" if exact else cell(*self.value(rank, s))])
        out = ["How well each source predicts whether an order is returned. Brackets hold 95% intervals."]
        out += table(["Source", "n", "AUROC", "Brier", "Skill", "Gap to true odds", "Rank correlation with true odds"], lines)
        if len({row[1] for row in lines}) > 1:
            out += ["Rows with a different n cover different checkouts, so compare them with the paired table under "
                    "\"Does history help?\", not here.", ""]
        out += [
            "- **Source**: `no_history`, `raw`, `raw_stats` and `raw_xml` are the model, given no customer history, the full "
            "purchase ledger, the ledger plus computed figures, and the ledger as XML. The other rows are simple methods that "
            "use the same store data. The ceiling uses hidden facts and is out of reach for all of them.",
            "- **True odds**: the simulator gives every order its own chance of return, then draws the outcome. An order with "
            "30% odds may or may not come back, so outcomes contain luck. Comparing with the odds removes that luck.",
            "- **AUROC**: how often a returned order is rated above a kept one. 0.5 is guessing, 1 is perfect.",
            "- **Brier**: average squared miss against the outcome; lower is better. **Skill** is how much lower than always "
            "answering the store-wide rate: 0% is no gain, negative is worse.",
            "- **Gap to true odds**: average distance between the prediction and the true odds; 0 is perfect.",
            "- **Rank correlation**: do higher predictions go with higher true odds? 0 is no link, 1 is the same order.",
            "- **95% interval (CI)**: the range of values this much data leaves plausible. Customers, not orders, are resampled, "
            "because one customer's orders are alike.",
            "- Brier, skill and the gap are weighted so that each kind of order counts as often as it happens in the store. "
            "AUROC and rank correlation count every test order equally.", "", "**In short**", ""]
        return out + self.headlines()

    def headlines(self) -> list[str]:
        s = self.main
        if s is None:
            return ["- No return question was answered, so there is nothing to conclude about the model."]
        value, ci = self.value(auc, s)
        out = []
        if value is not None:
            top = auc(CEILING)(self.on("returned", s))
            out.append(f"- **Predicting returns.** `{s}` rates a returned order above a kept one {pct(value)} of the time "
                       f"({ci_text(ci, pct)}). {versus_guessing(ci)} Knowing the true odds gives {pct(top)}.")
        value, ci = self.value(rank, s, "logistic")
        if value is not None:
            verdict = {1: "The model does better than", -1: "The model does worse than",
                       0: "This run does not separate the model from"}[side(ci)]
            out.append(f"- **Against a simple method.** {verdict} a small logistic regression on the store's past orders: "
                       f"rank correlation with the true odds differs by {signed(value)} ({ci_text(ci, signed)}).")
        if lead := self.atypical_main:
            pairs = pair_test(self.on("atypical", lead), lead)
            if pairs["n"]:
                simple, edge = pair_test(self.on("atypical", lead), RULE), pair_test(self.on("atypical", lead), lead, RULE)
                verdict = {1: "The model beats", -1: "The model loses to", 0: "This run does not separate it from"}[side(edge["ci"])]
                rule = (f" {verdict} a simple rule, *unusual share*, which manages {pct(simple['rate'])} on the same pairs "
                        f"(difference {_points(edge['rate'])}, {ci_text(edge['ci'], _points)}).")
                out.append(f"- **Spotting out-of-character orders.** For the same product, `{lead}` rates the customer it does "
                           f"not fit as more atypical {pct(pairs['rate'])} of the time, where guessing gives 50% "
                           f"({ci_text(pairs['ci'], pct)}). {versus_guessing(pairs['ci'])}{rule}")
        if self.on("returned", "raw", "no_history"):
            out.append(f"- **Purchase history.** {self.history_verdict()}")
        value, ci = self.value(skill, s)
        worth = "" if value is None else " By Brier score they are " + {
            1: "better than", -1: "worse than", 0: "not clearly better or worse than"}[side(ci)] + (
            f" always answering the store-wide rate (skill {pct(value)}, {ci_text(ci, pct)}).")
        out.append(f"- **Size of the predictions.** {self.bias_verdict(s)}{worth}")
        return out

    # 2 ---------------------------------------------------------------------------------------

    def atypical(self) -> list[str]:
        conditions, lead = self.conditions("atypical"), self.atypical_main
        out = [] if conditions else ["The model answered no question about atypical orders. Simple methods only.", ""]
        sources = [*conditions, *baselines.ATYPICAL_BASELINES]

        def scored(s: str) -> list[Case]:
            return [c for c in self.on("atypical", s) if c.kind != "gift"]

        lines = []
        for s in sources:
            cases, pairs = scored(s), pair_test(self.on("atypical", s), s)
            against = ["-", "-"]
            if s != RULE:
                edge = pair_test(self.on("atypical", s), s, RULE)
                against = [cell(*estimate(cases, minus(spots_atypical(s), spots_atypical(RULE))), signed),
                           cell(edge["rate"], edge["ci"], _points)]
            lines.append([name(s), len(cases), cell(*estimate(cases, spots_atypical(s))), against[0],
                          pairs["n"], cell(pairs["rate"], pairs["ci"], pct), against[1]])
        out += ["Can it tell that an order does not fit the customer? AUROC leaves gifts out, because whether a gift is out of "
                "character is arguable. The pair test takes one product ordered by two customers, one it fits and one it does "
                "not, so knowing the product alone gives 50%. \"Minus rule\" is the lead over *unusual share* on the same orders."]
        out += table(["Source", "n", "AUROC", "Minus rule", "Pairs", "Unfitting customer rated higher", "Minus rule"], lines)
        out += ["*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. "
                "*Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind "
                "of thing is partly what out of character means, so this rule is a strong opponent by construction.", ""]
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

    # 3 ---------------------------------------------------------------------------------------

    def history_verdict(self) -> str:
        value, ci = self.value(rank, "raw", "no_history")
        if value is None:
            return "Adding the ledger cannot be judged: one of the two conditions gave the same answer throughout."
        said = {1: "The ledger helps the model predict returns", -1: "The ledger makes the return predictions worse",
                0: "This run does not show that the ledger helps the model predict returns"}[side(ci)]
        return (f"{said}: with it, rank correlation with the true odds changes by {signed(value)} "
                f"({ci_text(ci, signed)}).")

    def history(self) -> list[str]:
        lines = []
        for a, b in (("raw", "no_history"), ("raw_stats", "raw"), ("raw_xml", "raw")):
            n = len(self.on("returned", a, b))
            if not n:
                lines.append([f"`{a}` minus `{b}`", 0, *["not in this run"] * 5])
                continue
            shown = [self.value(stat, a, b) for stat in (rank, auc, gap, brier)]
            both = [c for c in self.on("atypical", a, b) if c.kind != "gift"]
            shown.append(estimate(both, minus(spots_atypical(a), spots_atypical(b))))
            formats = (signed, signed, signed, lambda x: f"{round(x, 3) + 0.0:+.3f}", signed)
            lines.append([f"`{a}` minus `{b}`", n, *(cell(*v, f) for v, f in zip(shown, formats))])
        out = ["Each row compares two conditions on the same checkouts. An interval that includes 0 means no clear difference. "
               "Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy; with five "
               "measures, one can look clear by luck. For AUROC and rank correlation, above 0 favours the first condition; for "
               "gap and Brier, below 0 does."]
        out += table(["Comparison", "n", "Rank correlation", "Returned AUROC", "Gap to true odds", "Brier", "Atypical AUROC"], lines)
        if self.on("returned", "raw", "no_history"):
            out.append(f"- {self.history_verdict()}")
        for a, what in (("raw_stats", "Adding computed figures to the ledger"), ("raw_xml", "Sending XML instead of JSON")):
            if self.on("returned", a, "raw"):
                value, ci = self.value(rank, a, "raw")
                verdict = {1: "improves the return predictions", -1: "makes the return predictions worse",
                           0: "makes no clear difference to the return predictions"}[side(ci)]
                if value is not None:
                    out.append(f"- {what} {verdict} ({signed(value)}, {ci_text(ci, signed)}).")
        out += ["- `no_history` was not asked about atypical orders, so it has no atypical score."]
        return out

    # 4 ---------------------------------------------------------------------------------------

    def bias_verdict(self, s: str) -> str:
        value, ci = self.value(bias, s)
        if value is None:
            return "The weights of these orders add up to 0, so the average cannot be computed."
        size = "slightly " if abs(value) < 0.02 else ""
        said = {1: f"`{s}` predictions are systematically {size}too high", -1: f"`{s}` predictions are systematically {size}too low",
                0: f"`{s}` predictions are not clearly too high or too low on average"}[side(ci)]
        return f"{said}: they average {_points(value)} from the true odds ({ci_text(ci, _points)})."

    def calibration(self) -> list[str]:
        conditions = self.conditions("returned")
        if not conditions:
            return ["No return question was answered."]
        lines = []
        for s in conditions:
            cs = self.on("returned", s)
            lines.append([name(s), len(cs), pct(average(lambda c: c.values["returned"][s])(cs)),
                          cell(*estimate(cs, average(lambda c: float(c.returned))), pct), pct(average(lambda c: c.odds)(cs)),
                          cell(*self.value(bias, s), _points)])
        out = ["When the model says 30%, do about 30% come back? Orders are weighted to the store's normal mix."]
        out += table(["Condition", "n", "Average prediction", "Actually returned", "True odds", "Prediction minus true odds"], lines)
        out += [f"- {self.bias_verdict(s)}" for s in conditions]

        s = self.main
        cs = self.on("returned", s)
        p = lambda c: c.values["returned"][s]  # noqa: E731
        bins = []
        for b in m.reliability([p(c) for c in cs], [c.returned for c in cs], bins=5):
            part = [c for c in cs if b["lo"] <= p(c) <= b["hi"]]
            bins.append([f"{pct(b['lo'])} to {pct(b['hi'])}", len(part), pct(average(p)(part)),
                         cell(*estimate(part, average(lambda c: float(c.returned))), pct), pct(average(lambda c: c.odds)(part))])
        out += ["", f"**`{s}` in detail.** Orders sorted by prediction and split into groups of about equal size. In a "
                "well-calibrated model the prediction matches the last two columns in every row."]
        out += table(["Predicted", "n", "Average prediction", "Actually returned", "True odds"], bins)

        lines, verdict = [], "the risk score was not answered."
        for c in conditions:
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

    # 5 ---------------------------------------------------------------------------------------

    def persona(self) -> list[str]:
        """What the model infers about the person from the ledger alone."""
        by_fact: dict[str, list[tuple[m.Row, str]]] = defaultdict(list)
        for r in m.answered(self.persona_rows):
            truth = self.facts.get(r.meta.get("customer_id"), {})
            if r.question in truth:
                by_fact[r.question].append((r, label(truth[r.question])))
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

    # 6 ---------------------------------------------------------------------------------------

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

    # 7 ---------------------------------------------------------------------------------------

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
        for title, body in (("Summary", self.summary), ("Out-of-character orders", self.atypical),
                            ("Does history help?", self.history), ("Are the return predictions the right size?", self.calibration),
                            ("What the model infers about the customer", self.persona),
                            ("Does \"atypical\" feed the return estimate?", self.link),
                            ("Errors, speed and tokens", self.behaviour), ("Limits", lambda: LIMITS)):
            out += [f"## {title}{tag}", "", *body(), ""]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n"


LIMITS = [
    "- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show "
    "accuracy on real returns.",
    "- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.",
    "- **One run.** The service can change without notice, and other wording of the questions could score differently.",
    "- **Many comparisons.** With this many numbers, a few will look clear by luck.",
    "- **The regression learned from the same rules it is scored on.** It has thousands of past orders to learn from; the "
    "model sees one customer at a time.",
]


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
                                 t["weight"], t["tenure"], t["pair_id"], predictions[cid]["never_bought"] > 0)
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
