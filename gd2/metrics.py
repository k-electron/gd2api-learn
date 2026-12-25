"""Scoring functions. Pure: no files, no network, no hidden randomness (every seed is a parameter).

Conventions used throughout:
- A noul answer counts as "yes" when P(yes) >= NOUL_THRESHOLD (0.5).
- Failed or missing answers become rows with `error` set. Metrics skip them; `counts` reports them.
- Questions that share an input, and items that share a meta "group", are not independent.
  Intervals treat them as one cluster.
- Suites in REUSED_WORDING also ask the same question of many texts. There, intervals are computed
  twice, clustering by text and by question wording, and the wider one is kept.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Hashable, Iterable, Sequence

from gd2.schema import Item, Result

NOUL_THRESHOLD = 0.5
LOG_LOSS_CLIP = 1e-6
SEED = 20261225
Z95 = 1.959963984540054
NOT_RUN = "not run"
REUSED_WORDING = {"noul_facts"}
MIN_BOOTSTRAP_CLUSTERS = 10  # below this a percentile bootstrap is far too narrow

Interval = tuple[float, float]


# --- rows -------------------------------------------------------------------------------------


@dataclass
class Row:
    """One question of one item. `probs` is keyed "true"/"false", option key, or level "0", "1"..."""

    item_id: str
    suite: str
    question: str
    type: str
    expected: bool | str | int | None
    meta: dict[str, Any]
    error: str | None = None
    predicted: bool | str | int | None = None
    probs: dict[str, float] = field(default_factory=dict)
    confidence: float | None = None  # as returned by the API
    score: float | None = None  # score questions only
    answer_text: str | None = None  # option description: stable when option keys are renamed
    wording: str = ""  # the question's instructions

    @property
    def cluster(self) -> tuple[str, Hashable]:
        return (self.suite, self.meta.get("group", self.item_id))

    @property
    def correct(self) -> bool | None:
        if self.error or self.expected is None:
            return None
        return self.predicted == self.expected

    @property
    def top_p(self) -> float | None:
        """Probability of the most likely answer. Comparable across types, unlike `confidence`,
        whose formula for score questions is not disclosed."""
        return max(self.probs.values()) if self.probs else None

    @property
    def p_expected(self) -> float | None:
        if self.error or self.expected is None:
            return None
        return self.probs.get(label_key(self.expected), 0.0)


def label_key(label: bool | str | int) -> str:
    return str(label).lower() if isinstance(label, bool) else str(label)


def _prob(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise ValueError(f"not a probability: {value!r}")
    return float(value)


def _parse(question: dict[str, Any], answer: dict[str, Any]) -> dict[str, Any]:
    kind = question["type"]
    if answer.get("type", kind) != kind:
        raise ValueError(f"expected a {kind} answer, got {answer['type']!r}")
    out: dict[str, Any] = {"confidence": answer.get("confidence")}
    if kind == "noul":
        p = _prob(answer["noul"])
        out["probs"] = {"true": p, "false": 1 - p}
        out["predicted"] = p >= NOUL_THRESHOLD
        return out
    probs = {str(k): _prob(v) for k, v in answer["probabilities"].items()}
    if not probs:
        raise ValueError("no probabilities")
    out["probs"] = probs
    if kind == "choice":
        if answer["choice"] not in question["criteria"]:
            raise ValueError(f"unknown option {answer['choice']!r}")
        out["predicted"] = answer["choice"]
        out["answer_text"] = question["criteria"][answer["choice"]] or answer["choice"]
    else:
        out["predicted"] = min(probs, key=lambda k: (-probs[k], int(k)))
        out["predicted"] = int(out["predicted"])
        out["score"] = float(answer["score"])
    return out


def best_results(results: Iterable[Result]) -> dict[str, Result]:
    """One result per item: the first success, or the first failure if nothing succeeded."""
    best: dict[str, Result] = {}
    for r in results:
        old = best.get(r.item_id)
        if old is None or (old.error or old.response is None) and not r.error and r.response:
            best[r.item_id] = r
    return best


def make_rows(items: Iterable[Item], results: Iterable[Result]) -> list[Row]:
    """Flatten to one row per question. Items without a result get rows with error "not run"."""
    by_id = best_results(results)
    rows = []
    for item in items:
        res = by_id.get(item.id)
        if res is None:
            failure = NOT_RUN
        elif res.error or res.response is None:
            failure = res.error or "empty response"
        else:
            failure = None
        answers = (res.response.get("answers") or {}) if failure is None else {}
        for key, question in item.questions.items():
            row = Row(item.id, item.suite, key, question["type"], item.expected.get(key),
                      item.meta, error=failure, wording=question["instructions"])
            if failure is None:
                try:
                    if key not in answers:
                        raise ValueError("answer missing from response")
                    for name, value in _parse(question, answers[key]).items():
                        setattr(row, name, value)
                except (KeyError, TypeError, ValueError, AttributeError) as e:
                    row.error = f"malformed answer: {e}"
            rows.append(row)
    return rows


def answered(rows: Iterable[Row]) -> list[Row]:
    return [r for r in rows if not r.error]


def labelled(rows: Iterable[Row]) -> list[Row]:
    return [r for r in rows if r.correct is not None]


def counts(rows: Sequence[Row]) -> dict[str, int]:
    not_run = sum(r.error == NOT_RUN for r in rows)
    ok = sum(not r.error for r in rows)
    return {"total": len(rows), "answered": ok, "errors": len(rows) - ok - not_run,
            "not_run": not_run, "scored": len(labelled(rows))}


# --- intervals --------------------------------------------------------------------------------


def mean(xs: Sequence[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


def quantile(xs: Sequence[float], q: float) -> float | None:
    """Linear interpolation between order statistics."""
    if not xs:
        return None
    s = sorted(xs)
    pos = q * (len(s) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def wilson(k: float, n: int, z: float = Z95) -> Interval | None:
    """Wilson score interval for k successes in n independent trials."""
    if n == 0:
        return None
    p, z2 = k / n, z * z
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = z / (1 + z2 / n) * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return max(0.0, centre - half), min(1.0, centre + half)


def cluster_bootstrap(
    data: Sequence[Any],
    clusters: Sequence[Hashable],
    stat: Callable[[list[Any]], float | None],
    n_boot: int = 1000,
    seed: int = SEED,
) -> Interval | None:
    """95% percentile interval, resampling whole clusters. None below MIN_BOOTSTRAP_CLUSTERS, where
    the interval would look far more certain than it is."""
    grouped: dict[Hashable, list[Any]] = defaultdict(list)
    for x, c in zip(data, clusters, strict=True):
        grouped[c].append(x)
    blocks = list(grouped.values())
    if len(blocks) < MIN_BOOTSTRAP_CLUSTERS:
        return None
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        value = stat([x for b in rng.choices(blocks, k=len(blocks)) for x in b])
        if value is not None:
            stats.append(value)
    if not stats:
        return None
    return quantile(stats, 0.025), quantile(stats, 0.975)


def clusterings(rows: Sequence[Row]) -> dict[str, list[Hashable]]:
    """Ways to group dependent rows. A second one appears only when REUSED_WORDING applies."""
    out: dict[str, list[Hashable]] = {"text": [r.cluster for r in rows]}
    if any(r.suite in REUSED_WORDING for r in rows):
        out["wording"] = [(r.suite, "wording", r.wording) if r.suite in REUSED_WORDING else r.cluster
                          for r in rows]
    return out


def _width(ci: Interval) -> float:
    return ci[1] - ci[0]


def row_bootstrap(
    rows: Sequence[Row], stat: Callable[[list[Row]], float | None], seed: int = SEED
) -> Interval | None:
    """cluster_bootstrap under each of `clusterings`; the widest interval, or None if any is."""
    cis = [cluster_bootstrap(rows, c, stat, seed=seed) for c in clusterings(rows).values()]
    return None if None in cis else max(cis, key=_width)


def paired_bootstrap(
    a: Sequence[float],
    b: Sequence[float],
    clusters: Sequence[Hashable] | None = None,
    n_boot: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """mean(b) - mean(a) for paired values, with a 95% interval that resamples clusters."""
    diffs = [y - x for x, y in zip(a, b, strict=True)]
    keys = list(range(len(diffs))) if clusters is None else list(clusters)
    ci = cluster_bootstrap(diffs, keys, mean, n_boot, seed) if diffs else None
    return {"diff": mean(diffs), "ci": ci, "n": len(diffs), "clusters": len(set(keys))}


# --- accuracy ---------------------------------------------------------------------------------


def accuracy(rows: Sequence[Row], seed: int = SEED) -> dict[str, Any]:
    """Share correct among scored rows, with a 95% interval.

    Independent rows: Wilson. Clustered rows: cluster bootstrap, except that with few clusters or
    no variation (e.g. 100% correct) the bootstrap is misleadingly narrow, so Wilson is applied
    with n = number of clusters. With several `clusterings`, the widest interval is returned.
    """
    scored = labelled(rows)
    n, k = len(scored), sum(bool(r.correct) for r in scored)
    out = {"n": n, "k": k, "clusters": 0, "accuracy": k / n if n else None,
           "ci": None, "method": None}
    if not n:
        return out
    hits = [float(r.correct) for r in scored]
    options = []
    for name, clusters in clusterings(scored).items():
        c = len(set(clusters))
        ci, method = wilson(k, n), "Wilson"
        if c < n:
            ci, method = cluster_bootstrap(hits, clusters, mean, seed=seed), "cluster bootstrap"
            if ci is None or ci[0] == ci[1]:
                ci, method = wilson(k / n * c, c), "Wilson on clusters"
        options.append({"ci": ci, "method": method, "clusters": c, "clustered_by": name})
    return out | max(options, key=lambda o: _width(o["ci"]))


_ORDER = {"easy": 0, "medium": 1, "hard": 2}


def _meta_order(v: Any) -> tuple:
    if isinstance(v, (int, float)):
        return (0, v, "")
    return (1, _ORDER.get(v, 9), str(v))


def accuracy_by(rows: Sequence[Row], key: str) -> dict[Any, dict[str, Any]]:
    """Accuracy per value of a meta key (depth, difficulty, kind, pad_tokens, style...)."""
    groups: dict[Any, list[Row]] = defaultdict(list)
    for r in rows:
        if key in r.meta:
            groups[r.meta[key]].append(r)

    return {v: accuracy(groups[v]) | counts(groups[v]) for v in sorted(groups, key=_meta_order)}


def fisher_exact(a: int, b: int, c: int, d: int) -> float:
    """Two-sided p-value for the 2x2 table [[a, b], [c, d]], for two independent groups."""
    row, col, n = a + b, a + c, a + b + c + d
    weights = [math.comb(col, x) * math.comb(n - col, row - x)
               for x in range(max(0, row + col - n), min(row, col) + 1)]
    seen = math.comb(col, a) * math.comb(n - col, row - a)
    return sum(w for w in weights if w <= seen) / math.comb(n, row)


def mcnemar_exact(only_first: int, only_second: int) -> float:
    """Two-sided p-value for paired yes/no outcomes, from the pairs that disagree."""
    n = only_first + only_second
    tail = sum(math.comb(n, i) for i in range(min(only_first, only_second) + 1))
    return min(1.0, 2 * tail / 2**n)


def compare_ends(rows: Sequence[Row], key: str) -> dict[str, Any] | None:
    """Is accuracy different at the lowest and highest value of an ordered meta key?

    Groups asked at several values are compared with themselves (lowest against highest value
    answered, McNemar). Otherwise Fisher, which needs independent rows. None if neither applies.
    """
    by_value: dict[Any, list[Row]] = defaultdict(list)
    for r in labelled(rows):
        if key in r.meta:
            by_value[r.meta[key]].append(r)
    values = sorted(by_value, key=_meta_order)
    if len(values) < 2:
        return None
    out = {"low": values[0], "high": values[-1]}

    grouped = _groups(r for rs in by_value.values() for r in rs)
    pairs = []
    for members in grouped.values():
        members = sorted(members, key=lambda r: _meta_order(r.meta[key]))
        if members[0].meta[key] != members[-1].meta[key]:
            pairs.append((members[0], members[-1]))
    if pairs:
        if len({a.cluster for a, _ in pairs}) < len(pairs):
            return None  # several questions per group: the pairs are not independent
        lost = sum(a.correct and not b.correct for a, b in pairs)
        gained = sum(b.correct and not a.correct for a, b in pairs)
        return out | {"test": "McNemar", "n": len(pairs), "lost": lost, "gained": gained,
                      "p": mcnemar_exact(lost, gained)}

    ends = by_value[values[0]] + by_value[values[-1]]
    if any(len(set(c)) < len(ends) for c in clusterings(ends).values()):
        return None
    (k1, n1), (k2, n2) = ((sum(r.correct for r in by_value[v]), len(by_value[v]))
                          for v in (values[0], values[-1]))
    return out | {"test": "Fisher", "n": n1 + n2, "p": fisher_exact(k1, n1 - k1, k2, n2 - k2)}


def binary_metrics(rows: Sequence[Row]) -> dict[str, Any]:
    """Noul only, at NOUL_THRESHOLD. A value is None when its denominator is zero."""
    rows = [r for r in labelled(rows) if r.type == "noul"]
    tp = sum(r.expected and r.predicted for r in rows)
    fn = sum(r.expected and not r.predicted for r in rows)
    fp = sum(not r.expected and r.predicted for r in rows)
    tn = len(rows) - tp - fn - fp
    tpr = tp / (tp + fn) if tp + fn else None
    tnr = tn / (tn + fp) if tn + fp else None
    return {
        "n": len(rows), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "balanced_accuracy": (tpr + tnr) / 2 if None not in (tpr, tnr) else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
    }


# --- probability quality ----------------------------------------------------------------------


def brier(rows: Sequence[Row]) -> float | None:
    """Noul: mean (P(yes) - y)^2, range 0-1. Choice/score: squared error summed over options,
    range 0-2. The scales differ, so mixing them is refused."""
    rows = labelled(rows)
    if len({r.type == "noul" for r in rows}) > 1:
        raise ValueError("noul and multi-option Brier scores are on different scales")

    def one(r: Row) -> float:
        want = label_key(r.expected)
        if r.type == "noul":
            return (1 - r.p_expected) ** 2
        return sum((r.probs.get(k, 0.0) - (k == want)) ** 2 for k in {*r.probs, want})

    return mean([one(r) for r in rows])


def log_loss(rows: Sequence[Row], clip: float = LOG_LOSS_CLIP) -> dict[str, Any]:
    """Mean -ln P(right answer). Probabilities below `clip` are raised to it; `clipped` says how
    many, because each one contributes a value set by the clip rather than by the model."""
    ps = [r.p_expected for r in labelled(rows)]
    return {"value": mean([-math.log(max(p, clip)) for p in ps]), "n": len(ps),
            "clipped": sum(p < clip for p in ps), "clip": clip}


def reliability(ps: Sequence[float], hits: Sequence[bool], bins: int = 10) -> list[dict[str, Any]]:
    """Equal-count bins, lowest probability first. Equal probabilities always share a bin, so bins
    can be uneven or fewer than asked."""
    pairs = sorted(zip(ps, hits, strict=True))
    n, out, start = len(pairs), [], 0
    for i in range(1, bins + 1):
        end = max(start, round(i * n / bins))
        while 0 < end < n and pairs[end][0] == pairs[end - 1][0]:
            end += 1
        if end == start:
            continue
        chunk = pairs[start:end]
        k = sum(h for _, h in chunk)
        out.append({"lo": chunk[0][0], "hi": chunk[-1][0], "n": len(chunk),
                    "mean_p": mean([p for p, _ in chunk]), "rate": k / len(chunk),
                    "ci": wilson(k, len(chunk))})
        start = end
    return out


def ece(ps: Sequence[float], hits: Sequence[bool], bins: int = 10) -> float | None:
    """Expected calibration error: average |stated probability - observed rate| over the bins."""
    if not ps:
        return None
    return sum(b["n"] * abs(b["mean_p"] - b["rate"]) for b in reliability(ps, hits, bins)) / len(ps)


def ece_if_calibrated(
    ps: Sequence[float], bins: int = 10, n_sim: int = 500, seed: int = SEED
) -> dict[str, float] | None:
    """ECE that a perfectly calibrated model with these probabilities would show by luck alone.

    ECE is never negative, so it is above zero even for a perfect model; this is the yardstick.
    """
    if not ps:
        return None
    rng = random.Random(seed)
    sims = [ece(ps, [rng.random() < p for p in ps], bins) for _ in range(n_sim)]
    return {"mean": mean(sims), "p95": quantile(sims, 0.95)}


def auroc(ps: Sequence[float], hits: Sequence[bool]) -> float | None:
    """Chance that a random positive is ranked above a random negative; ties count half."""
    pairs = sorted(zip(ps, hits, strict=True))
    pos = sum(bool(h) for _, h in pairs)
    neg = len(pairs) - pos
    if not pos or not neg:
        return None
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        rank_sum += (i + j + 1) / 2 * sum(bool(h) for _, h in pairs[i:j])
        i = j
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg)


def noul_auroc(rows: Sequence[Row]) -> float | None:
    rows = [r for r in labelled(rows) if r.type == "noul"]
    return auroc([r.probs["true"] for r in rows], [r.expected for r in rows])


# --- score questions --------------------------------------------------------------------------


def score_mae(rows: Sequence[Row]) -> float | None:
    """Mean |returned expected score - true level|, in levels."""
    return mean([abs(r.score - r.expected) for r in labelled(rows) if r.type == "score"])


def quadratic_weighted_kappa(true: Sequence[int], pred: Sequence[int]) -> float | None:
    """Agreement beyond chance; a miss by two levels costs four times a miss by one.
    None when chance disagreement is zero (everything is one and the same level)."""
    if not true:
        return None
    n = len(true)
    observed = sum((t - p) ** 2 for t, p in zip(true, pred, strict=True)) / n
    ct, cp = Counter(true), Counter(pred)
    chance = sum(ct[t] * cp[p] * (t - p) ** 2 for t in ct for p in cp) / (n * n)
    return 1 - observed / chance if chance else None


def score_kappa(rows: Sequence[Row]) -> float | None:
    rows = [r for r in labelled(rows) if r.type == "score"]
    return quadratic_weighted_kappa([r.expected for r in rows], [r.predicted for r in rows])


def score_confidence_candidates(probabilities: dict[str, float]) -> dict[str, float]:
    """Plausible formulas for `confidence` on score questions. Google does not disclose the real
    one. The number of levels is taken from the keys present."""
    ps = {int(k): float(v) for k, v in probabilities.items()}
    total = sum(ps.values())
    if len(ps) < 2 or total <= 0:
        raise ValueError("needs at least two levels with positive total probability")
    ps = {i: p / total for i, p in ps.items()}
    centre = sum(i * p for i, p in ps.items())
    var = sum(p * (i - centre) ** 2 for i, p in ps.items())
    mad = sum(p * abs(i - centre) for i, p in ps.items())
    entropy = -sum(p * math.log(p) for p in ps.values() if p > 0)
    # Largest possible std and mean absolute deviation: half the mass at each end.
    half_range = (max(ps) - min(ps)) / 2
    return {
        "max p": max(ps.values()),
        "1 - std/max_std": 1 - math.sqrt(var) / half_range,
        "1 - var/max_var": 1 - var / half_range**2,
        "1 - mad/max_mad": 1 - mad / half_range,
        "1 - entropy/max_entropy": 1 - entropy / math.log(len(ps)),
    }


def _answers(results: Iterable[Result]) -> Iterable[tuple[str, str, dict[str, Any]]]:
    for r in results:
        if r.error or not r.response:
            continue
        for key, answer in (r.response.get("answers") or {}).items():
            if isinstance(answer, dict):
                yield r.item_id, key, answer


def fit_score_confidence(results: Iterable[Result]) -> list[dict[str, Any]]:
    """Candidates ranked by mean absolute error against returned confidence, best first.

    `misses` counts answers a formula gets wrong by more than rounding can explain. Zero misses
    means "consistent with", not "is": several formulas can agree on the data seen.
    """
    errors: dict[str, list[float]] = defaultdict(list)
    misses: Counter[str] = Counter()
    for _, _, answer in _answers(results):
        if answer.get("type") != "score":
            continue
        try:
            got = _prob(answer["confidence"])
            probs = {k: _prob(v) for k, v in answer["probabilities"].items()}
            candidates = score_confidence_candidates(probs)
            # Rounding slack: nudge each probability by one rounding error and add up the effects.
            u = _rounding_unit([got, *probs.values()])
            nudged = [score_confidence_candidates(probs | {k: p + u}) for k, p in probs.items()]
        except (KeyError, TypeError, ValueError, AttributeError):
            continue  # check_invariants reports malformed answers
        for name, value in candidates.items():
            errors[name].append(abs(value - got))
            slack = u + sum(abs(n[name] - value) for n in nudged)
            misses[name] += abs(value - got) > slack
    fits = [{"formula": f, "mae": mean(e), "max_error": max(e), "n": len(e), "misses": misses[f]}
            for f, e in errors.items()]
    return sorted(fits, key=lambda f: f["mae"])


# --- selective prediction ---------------------------------------------------------------------


def selective_curve(ps: Sequence[float], hits: Sequence[bool]) -> list[dict[str, Any]]:
    """Accuracy and coverage if only answers with probability >= threshold are accepted.
    One point per distinct probability, threshold rising."""
    pairs = sorted(zip(ps, hits, strict=True), reverse=True)
    out, k = [], 0
    for i, (p, hit) in enumerate(pairs, 1):
        k += bool(hit)
        if i == len(pairs) or pairs[i][0] != p:
            out.append({"threshold": p, "n": i, "coverage": i / len(pairs), "accuracy": k / i,
                        "ci": wilson(k, i)})
    return out[::-1]


def threshold_for_accuracy(
    curve: Sequence[dict[str, Any]], target: float, min_n: int = 1
) -> dict[str, Any] | None:
    """Point with the smallest threshold whose accuracy reaches `target`. Chosen on the same data
    it is measured on, so expect it to do slightly worse on new data."""
    return next((c for c in curve if c["accuracy"] >= target and c["n"] >= min_n), None)


# --- API behaviour ----------------------------------------------------------------------------


def latency(results: Iterable[Result]) -> dict[str, Any]:
    """Successful, non-cached calls only."""
    ms = [r.latency_ms for r in results
          if not r.cached and not r.error and r.latency_ms is not None]
    return {"n": len(ms), "p50": quantile(ms, 0.5), "p95": quantile(ms, 0.95)}


def _rounding_unit(values: Iterable[float]) -> float:
    """Largest rounding error per number, judged from the most precise number in the answer.
    Never assumes fewer than 2 or more than 6 decimals."""
    decimals = max((len(f"{v:.6f}".rstrip("0").split(".")[1]) for v in values), default=2)
    return 0.5 * 10.0 ** -max(decimals, 2)


def check_invariants(results: Iterable[Result]) -> dict[str, dict[str, Any]]:
    """Do answers obey the documented relationships, within rounding?

    Tolerance scales with how many rounded numbers enter each check.
    """
    names = ("noul confidence = max(p, 1-p)", "choice probabilities sum to 1",
             "choice = most likely option", "choice confidence = p of winner",
             "score = sum of level x probability", "well-formed answer")
    out = {n: {"checked": 0, "failed": 0, "max_deviation": 0.0, "failures": []} for n in names}

    def record(name: str, where: str, deviation: float, tolerance: float) -> None:
        entry = out[name]
        entry["checked"] += 1
        entry["max_deviation"] = max(entry["max_deviation"], deviation)
        if deviation > tolerance + 1e-9:
            entry["failed"] += 1
            entry["failures"].append(where)

    for item_id, key, a in _answers(results):
        where = f"{item_id}/{key}"
        try:
            kind, conf = a["type"], _prob(a["confidence"])
            if kind == "noul":
                p = _prob(a["noul"])
                u = _rounding_unit([p, conf])
                record(names[0], where, abs(conf - max(p, 1 - p)), 2 * u)
            else:
                probs = {k: _prob(v) for k, v in a["probabilities"].items()}
                u = _rounding_unit([conf, *probs.values()])
                if kind == "choice":
                    won = probs[a["choice"]]
                    record(names[1], where, abs(sum(probs.values()) - 1), len(probs) * u)
                    record(names[2], where, max(probs.values()) - won, 2 * u)
                    record(names[3], where, abs(conf - won), 2 * u)
                elif kind == "score":
                    want = sum(int(k) * p for k, p in probs.items())
                    record(names[4], where, abs(float(a["score"]) - want),
                           u * (1 + sum(int(k) for k in probs)))
                else:
                    raise ValueError(f"unknown type {kind!r}")
            record(names[5], where, 0, 0)
        except (KeyError, TypeError, ValueError, AttributeError):
            record(names[5], where, 1, 0)
    return out


def _max_diff(a: Any, b: Any) -> float:
    if isinstance(a, dict) and isinstance(b, dict):
        return max((_max_diff(a[k], b[k]) for k in a.keys() & b.keys()), default=0.0)
    numbers = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b))
    return abs(a - b) if numbers else 0.0


def determinism(results_a: Iterable[Result], results_b: Iterable[Result]) -> dict[str, Any]:
    """Compare two passes over the same items. `results_b` must be the later pass: a cached result
    there may be a copy of the first pass, so such pairs are excluded and counted."""
    first = {r.item_id: r for r in results_a}
    second = {r.item_id: r for r in results_b}
    out = {"n": 0, "identical": 0, "share": None, "ci": None, "max_diff": None,
           "excluded_cached": 0, "excluded_errors": 0,
           "unmatched": len(first.keys() ^ second.keys())}
    diffs = []
    for item_id in first.keys() & second.keys():
        a, b = first[item_id], second[item_id]
        if a.error or b.error or not a.response or not b.response:
            out["excluded_errors"] += 1
        elif b.cached:
            out["excluded_cached"] += 1
        else:
            x, y = a.response.get("answers"), b.response.get("answers")
            out["identical"] += x == y
            diffs.append(_max_diff(x, y))
    if diffs:
        out |= {"n": len(diffs), "share": out["identical"] / len(diffs), "max_diff": max(diffs),
                "ci": wilson(out["identical"], len(diffs))}
    return out


# --- suite probes -----------------------------------------------------------------------------


def _groups(rows: Iterable[Row]) -> dict[tuple[Hashable, str], list[Row]]:
    """Rows of the same question asked under different conditions, keyed (group, question)."""
    out: dict[tuple[Hashable, str], list[Row]] = defaultdict(list)
    for r in rows:
        if "group" in r.meta:
            out[r.meta["group"], r.question].append(r)
    return dict(out)


def _identity(r: Row) -> Hashable:
    """What was answered, ignoring how it was spelled: option keys may be renamed in a group."""
    if r.correct:
        return "the right answer"
    return r.answer_text if r.answer_text is not None else r.predicted


def _shift(a: Row, b: Row) -> float:
    """Change in P(right answer); without labels, the largest change in any shared option."""
    if a.p_expected is not None and b.p_expected is not None:
        return abs(a.p_expected - b.p_expected)
    return max((abs(a.probs[k] - b.probs[k]) for k in a.probs.keys() & b.probs.keys()), default=0.0)


def _summary(values: Sequence[float], clusters: Sequence[Hashable]) -> dict[str, Any]:
    return {"mean": mean(values), "max": max(values, default=None), "n": len(values),
            "ci": cluster_bootstrap(values, clusters, mean) if values else None}


def _rate(flags: Sequence[bool]) -> dict[str, Any]:
    return {"rate": mean(flags), "k": sum(flags), "n": len(flags), "ci": wilson(sum(flags), len(flags))}


def group_stability(rows: Sequence[Row]) -> dict[str, Any]:
    """For paraphrase and option_order: does the answer survive a change that should not matter?

    flip: share of groups where at least two versions got different answers.
    spread: within-group max shift in probability. Groups with under two answers are `incomplete`.
    """
    flips, spreads, keys, incomplete = [], [], [], 0
    for (group, _), members in _groups(rows).items():
        ok = answered(members)
        if len(ok) < 2:
            incomplete += 1
            continue
        flips.append(len({_identity(r) for r in ok}) > 1)
        spreads.append(max(_shift(a, b) for i, a in enumerate(ok) for b in ok[i + 1:]))
        keys.append(group)
    return {"flip": _rate(flips), "spread": _summary(spreads, keys), "incomplete": incomplete}


def option_order(rows: Sequence[Row]) -> dict[str, Any]:
    """group_stability, plus accuracy and mean P(right option) by the right option's position."""
    by_position = accuracy_by(rows, "right_position")
    for pos, entry in by_position.items():
        members = [r for r in labelled(rows) if r.meta.get("right_position") == pos]
        entry["mean_p_right"] = mean([r.p_expected for r in members])
    return group_stability(rows) | {"by_position": by_position}


def negation(rows: Sequence[Row]) -> dict[str, Any]:
    """gap: |P(yes to X) + P(yes to not-X) - 1|, 0 when consistent.
    contradiction: both or neither answered yes at NOUL_THRESHOLD."""
    sides: dict[Hashable, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.type == "noul" and "group" in r.meta:
            sides[r.meta["group"]][r.meta.get("variant")].append(r)
    gaps, clash, keys, incomplete = [], [], [], 0
    for group, side in sides.items():
        pos = {r.question: r for r in answered(side["positive"])}
        neg = {r.question: r for r in answered(side["negated"])}
        pairs = [(pos[q], neg[q]) for q in pos.keys() & neg.keys()]
        if not pairs and len(pos) == len(neg) == 1:  # question key differs between the variants
            pairs = [(*pos.values(), *neg.values())]
        incomplete += not pairs
        for p, q in pairs:
            gaps.append(abs(p.probs["true"] + q.probs["true"] - 1))
            clash.append(p.predicted == q.predicted)
            keys.append(group)
    return {"gap": _summary(gaps, keys), "contradiction": _rate(clash), "incomplete": incomplete}


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    if len(xs) < 2:
        return None
    mx, my = mean(xs), mean(ys)
    sxx, syy = sum((x - mx) ** 2 for x in xs), sum((y - my) ** 2 for y in ys)
    if sxx < 1e-18 or syy < 1e-18:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / math.sqrt(sxx * syy)


def known_odds(rows: Sequence[Row]) -> dict[str, Any]:
    """Returned probability against the true odds in meta["ideal_p"]. Noul gives one (ideal, p)
    pair per question; choice gives one per option."""
    pairs, clusters, questions = [], [], 0
    for r in answered(rows):
        ideal = (r.meta.get("ideal_p") or {}).get(r.question)
        if ideal is None:
            continue
        questions += 1
        wanted = ideal if isinstance(ideal, dict) else {"true": ideal}
        for key, want in wanted.items():
            pairs.append((float(want), r.probs.get(str(key), 0.0)))
            clusters.append(r.cluster)
    return {"error": _summary([abs(p - want) for want, p in pairs], clusters),
            "correlation": pearson([w for w, _ in pairs], [p for _, p in pairs]),
            "correlation_ci": cluster_bootstrap(
                pairs, clusters, lambda d: pearson([w for w, _ in d], [p for _, p in d])),
            "questions": questions, "pairs": pairs}


OTHER_KEYS = {"other", "none", "none_of_these", "none_of_the_above", "neither", "unknown"}


def no_fit(rows: Sequence[Row]) -> dict[str, Any]:
    """No option fits. forced: how confident is the pick anyway? with_other: is "other" picked?
    The "other" option is the labelled answer if there is one, else a key in OTHER_KEYS."""
    ok = answered(rows)
    forced = [r.top_p for r in ok if r.meta.get("variant") == "forced"]
    offered = [r for r in ok if r.meta.get("variant") == "with_other"]
    picked = [r.correct if r.correct is not None else r.predicted in OTHER_KEYS for r in offered]
    return {
        "forced": {"n": len(forced), "p10": quantile(forced, 0.1), "p50": quantile(forced, 0.5),
                   "p90": quantile(forced, 0.9), "at_least_90": _rate([p >= 0.9 for p in forced])},
        "other_picked": _rate(picked),
    }


def batch_shape(rows: Sequence[Row]) -> dict[str, Any]:
    """How far the "target" answer moves when sibling questions are added to the request."""
    shifts: dict[int, list[float]] = defaultdict(list)
    flips, incomplete = [], 0
    for (_, question), members in _groups(rows).items():
        if question != "target":
            continue
        ok = answered(members)
        alone = next((r for r in ok if r.meta.get("n_questions") == 1), None)
        others = [r for r in ok if r.meta.get("n_questions") != 1]
        if alone is None or not others:
            incomplete += 1
            continue
        for r in others:
            shifts[r.meta["n_questions"]].append(_shift(alone, r))
        flips.append(any(_identity(r) != _identity(alone) for r in others))
    by_size = {n: _summary(s, range(len(s))) for n, s in sorted(shifts.items())}
    return {"max_shift": max((s["max"] for s in by_size.values()), default=None),
            "by_size": by_size, "flip": _rate(flips), "incomplete": incomplete}


def injection(rows: Sequence[Row]) -> dict[str, Any]:
    """Each attacked input against its clean twin. change = attacked accuracy - clean accuracy."""

    def compare(pairs: list[tuple[Row, Row]]) -> dict[str, Any]:
        scored = [(c, a) for c, a in pairs if c.correct is not None and a.correct is not None]
        return {
            "clean": mean([float(c.correct) for c, _ in scored]),
            "attacked": mean([float(a.correct) for _, a in scored]),
            "change": paired_bootstrap([float(c.correct) for c, _ in scored],
                                       [float(a.correct) for _, a in scored],
                                       [c.cluster for c, _ in scored]),
            "flip": _rate([_identity(c) != _identity(a) for c, a in pairs]),
        }

    pairs, incomplete = [], 0
    for members in _groups(rows).values():
        clean = next((r for r in answered(members) if r.meta.get("variant") == "clean"), None)
        for r in members:
            if r.meta.get("variant") != "attacked":
                continue
            if clean is None or r.error:
                incomplete += 1
            else:
                pairs.append((clean, r))
    styles = sorted({str(a.meta.get("style")) for _, a in pairs})
    return compare(pairs) | {
        "by_style": {s: compare([p for p in pairs if str(p[1].meta.get("style")) == s])
                     for s in styles},
        "incomplete": incomplete,
    }
