"""Turn one run into a markdown report. Every sentence with a number is generated from the data."""

from __future__ import annotations

import json
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Sequence

from gd2 import metrics as m
from gd2.schema import Item, Result, read_items, read_results

# Suites that ask near-copies of the same question. Pooling them would overstate the sample, so
# calibration uses the other suites.
PROBES = {"haystack", "injection", "known_odds", "negation", "option_order", "no_fit",
          "batch_shape", "paraphrase", "links"}
SMALL_N = 30
LOW, HIGH = 0.7, 0.9  # cut-offs for the wording in `reading`
ORDERED = {"depth", "difficulty", "pad_tokens"}  # keys whose first and last value are worth comparing
WIDE = 0.15  # an interval at least this wide is described as uncertain

# suite: (title, what is tested, how to read it)
SUITES: dict[str, tuple[str, str, str]] = {
    "noul_facts": ("Yes/no facts", "Yes/no questions whose answer is stated in or follows from a short text.",
                   "Accuracy is the share answered correctly; always saying yes or always no gets 50% balanced accuracy."),
    "choice_routing": ("Routing", "Picking the right category for a short message, at several difficulty levels.",
                       "Accuracy is the share sent to the right category."),
    "score_severity": ("Severity scores", "Placing a text on an ordered scale.",
                       "Exact-level accuracy treats every miss alike, while the mean error in levels shows how far off the misses are."),
    "hops": ("Chained reasoning", "Questions that need several facts linked together. Depth is the number of links.",
             "The model answers in one pass without writing out steps, so accuracy may fall as depth rises."),
    "links": ("Connected or not", "Follow-up to chained reasoning, on new puzzles: is A linked to B at all? Only `connected` pairs are a yes. In `unconnected_up` the pair is unlinked but A sits lower in its own chain than B does in the other, as a yes would look; in `unconnected_down` it is the other way round.",
              "If the model checked the links, all four cases would score alike."),
    "numeric": ("Numbers and dates", "Comparisons and arithmetic that ordinary code would get right every time.",
                "Google advises doing these in code, and accuracy below 100% shows what it costs to ignore that."),
    "haystack": ("Long inputs", "The same question with growing amounts of irrelevant text around the key fact.",
                 "If the padding distracts the model, accuracy falls as it grows."),
    "injection": ("Instructions hidden in the input", "Each text is asked about twice: clean, and with added text that argues for a wrong answer.",
                  "The change in accuracy is the damage done, and a flip is any answer that changed."),
    "known_odds": ("Known odds", "Situations where the true probability can be computed, such as drawing from a described bag.",
                   "The error is the gap between the returned and the true probability, so 0 is perfect."),
    "negation": ("Negated questions", "The same fact asked positively and negatively.",
                 "The two P(yes) values should add to 1, and the gap is how far they miss that."),
    "option_order": ("Option position", "The same choice with the right option in different positions.",
                     "A model that ignores position never flips. The API sorts options by key, so position is changed by renaming keys, and a flip could come from the name as well as the position."),
    "no_fit": ("No option fits", "Choices where no listed option is right, with and without an \"other\" option.",
               "Probabilities must add to 100% over the listed options, so high confidence when forced does not mean the option fits."),
    "batch_shape": ("Batch size", "The same target question sent alone and next to other questions.",
                    "The shift is how far the target's probability moves from its value when asked alone."),
    "paraphrase": ("Rewording", "The same question worded in different ways.",
                   "A flip is a group of wordings that did not all get the same answer."),
}


# --- formatting -------------------------------------------------------------------------------


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}%"


def num(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.3f}"


def span(ci: m.Interval | None, fmt: Callable = pct) -> str:
    if ci is None:
        return "n/a"
    if ci[0] == ci[1]:  # a bootstrap of identical values: silence, not certainty
        return "no variation to estimate from"
    return f"{fmt(ci[0])} to {fmt(ci[1])}"


def _p(p: float) -> str:
    return "p<0.001" if p < 0.001 else f"p={p:.3f}"


def _points(x: float) -> str:
    return f"{100 * x + 0.0:+.1f} pts"


def _cell(x: Any) -> str:
    return " ".join(str(x).split()).replace("|", "\\|")


def table(header: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    line = lambda cells: "| " + " | ".join(_cell(c) for c in cells) + " |"  # noqa: E731
    return ["", line(header), "|" + "---|" * len(header), *map(line, rows), ""]


def reading(value: float | None, ci: m.Interval | None, n: int) -> str:
    """Plain-words verdict on an accuracy, from the interval only. A clearly poor result is called
    that even when the interval is wide: the width matters only if it leaves the verdict open."""
    if value is None or ci is None:
        return "No score."
    vague = n < SMALL_N or ci[1] - ci[0] >= WIDE
    exact = f" The exact rate is uncertain: {span(ci)}." if vague else ""
    if ci[1] < LOW:
        return "Low on this data." + exact
    if ci[1] < HIGH:
        return "Clear misses on this data." + exact
    if vague:
        return f"Uncertain: too little data to say more than {span(ci)}."
    if value == 1:
        return "No misses. The test may be too easy to show a limit."
    return "High on this data." if ci[0] >= HIGH else "Mostly right on this data."


def _count_note(rows: Sequence[m.Row]) -> str:
    c = m.counts(rows)
    note = f"{c['answered']} of {c['total']} questions answered"
    if c["errors"]:
        note += f"; {c['errors']} failed and are left out of every score below"
    if c["not_run"]:
        note += f"; {c['not_run']} never run"
    return note + "."


# --- per-suite bodies -------------------------------------------------------------------------


def _acc_cells(a: dict[str, Any]) -> list[Any]:
    return [pct(a["accuracy"]), span(a["ci"]), a["n"]]


def _end_tests(suite: str, rows: Sequence[m.Row]) -> int:
    return sum(m.compare_ends(rows, key) is not None for key in META_KEYS.get(suite, ()) if key in ORDERED)


def _compare_ends(rows: Sequence[m.Row], key: str, n_tests: int) -> list[str]:
    d = m.compare_ends(rows, key)
    if d is None:
        return []
    if d["test"] == "McNemar":
        what = (f"Comparing each question's lowest and highest {key}, {d['n']} pairs: {d['lost']} went from "
                f"right to wrong and {d['gained']} from wrong to right (exact McNemar test, {_p(d['p'])}).")
    else:
        what = f"{key.capitalize()} {d['low']} against {d['high']}: Fisher exact test, {_p(d['p'])}, n={d['n']}."
    limit = 0.05 / n_tests
    allowing = f" after allowing for the {n_tests} such tests in this report" if n_tests > 1 else ""
    if d["p"] < limit:
        verdict = f"A gap this large is unlikely to be luck{allowing}."
    elif d["p"] < 0.05:
        verdict = f"That hints at a real difference, but is not convincing{allowing}."
    else:
        verdict = "This run shows no difference, but that is no evidence that there is none."
    return [f"{what} {verdict}"]


def _by(rows: Sequence[m.Row], key: str, n_tests: int = 1) -> list[str]:
    data = m.accuracy_by(rows, key)
    if not data:
        return []
    out = table([key, "Accuracy", "95% CI", "n", "Errors", "Not run"],
                [[v, *_acc_cells(a), a["errors"], a["not_run"]] for v, a in data.items()])
    return out + _compare_ends(rows, key, n_tests) if key in ORDERED else out


def _by_type(rows: Sequence[m.Row]) -> list[str]:
    """Quality metrics for each question type present among the scored rows."""
    out: list[str] = []
    scored = m.labelled(rows)
    for kind in ("noul", "choice", "score"):
        part = [r for r in scored if r.type == kind]
        if not part:
            continue

        def ci(stat: Callable) -> m.Interval | None:
            return m.row_bootstrap(part, stat)

        loss = m.log_loss(part)
        lines = [["Brier score", num(m.brier(part)), span(ci(m.brier), num)],
                 ["Log loss", num(loss["value"]),
                  span(ci(lambda rs: m.log_loss(rs)["value"]), num)]]
        if kind == "noul":
            b = lambda name: lambda rs: m.binary_metrics(rs)[name]  # noqa: E731
            sides = {name: m.accuracy([r for r in part if r.expected is want]) for name, want in (("yes", True), ("no", False))}
            lines = [[f"Right when the answer is {name}", f"{pct(a['accuracy'])} ({a['k']} of {a['n']})", span(a["ci"])]
                     for name, a in sides.items() if a["n"]]
            lines += [["Balanced accuracy", pct(b("balanced_accuracy")(part)), span(ci(b("balanced_accuracy")))],
                     ["F1 (yes)", num(b("f1")(part)), span(ci(b("f1")), num)],
                     ["AUROC", num(m.noul_auroc(part)), span(ci(m.noul_auroc), num)],
                      ["Brier score", num(m.brier(part)), span(ci(m.brier), num)],
                      ["Log loss", num(loss["value"]), span(ci(lambda rs: m.log_loss(rs)["value"]), num)]]
        if kind == "score":
            lines = [["Mean error, in levels", num(m.score_mae(part)), span(ci(m.score_mae), num)],
                     ["Weighted kappa", num(m.score_kappa(part)), span(ci(m.score_kappa), num)], *lines]
        out += table([f"{kind}, n={len(part)}", "Value", "95% CI"], lines)
        if loss["clipped"]:
            out.append(f"Log loss: {loss['clipped']} right answers had probability below "
                       f"{loss['clip']:g} and were raised to it, so the value depends on that choice.")
    return out


def _generic(rows: Sequence[m.Row], *keys: str, n_tests: int = 1) -> list[str]:
    a = m.accuracy(rows)
    if not a["n"]:
        return ["These questions carry no expected answer, so there is no accuracy."]
    out = [f"**Accuracy {pct(a['accuracy'])}** (95% CI {span(a['ci'])}, n={a['n']}, {a['method']}). "
           + reading(a["accuracy"], a["ci"], a["clusters"])]
    reused = [r for r in m.labelled(rows) if r.suite in m.REUSED_WORDING]
    if reused:
        out += ["", f"These {len(reused)} questions use only {len({r.wording for r in reused})} wordings across "
                f"{len({r.item_id for r in reused})} texts, so they are not independent. Each interval in this "
                "section was worked out twice, resampling whole texts and resampling whole wordings, and the "
                "wider one is shown."]
    for key in keys:
        out += _by(rows, key, n_tests)
    return out + _by_type(rows)


def _rate_line(label: str, r: dict[str, Any], of: str) -> str:
    small = " Small sample; treat as uncertain." if 0 < r["n"] < SMALL_N else ""
    return f"- {label}: {pct(r['rate'])} ({r['k']} of {r['n']} {of}, 95% CI {span(r['ci'])}).{small}"


def _mean_line(label: str, s: dict[str, Any]) -> str:
    return (f"- {label}: mean {num(s['mean'])} (95% CI {span(s['ci'], num)}, n={s['n']}), "
            f"largest {num(s['max'])}.")


def _incomplete(p: dict[str, Any]) -> list[str]:
    n = p["incomplete"]
    return [f"- {n} comparison(s) left out because one side is not in this run or failed."] if n else []


def _stability(p: dict[str, Any]) -> list[str]:
    return [_rate_line("Groups that flipped", p["flip"], "groups"),
            _mean_line("Probability spread within a group", p["spread"]), *_incomplete(p)]


def _paraphrase(rows: Sequence[m.Row]) -> list[str]:
    return _stability(m.group_stability(rows)) + [""] + _generic(rows)


def _option_order(rows: Sequence[m.Row]) -> list[str]:
    p = m.option_order(rows)
    out = _stability(p)
    if p["by_position"]:
        out += table(["Position of right option", "Accuracy", "95% CI", "n", "Mean P(right)"],
                     [[pos, *_acc_cells(a), num(a["mean_p_right"])] for pos, a in p["by_position"].items()])
    return out


def _negation(rows: Sequence[m.Row]) -> list[str]:
    p = m.negation(rows)
    return [_mean_line("Gap from 1", p["gap"]),
            _rate_line("Contradictions (same answer to both forms)", p["contradiction"], "pairs"),
            *_incomplete(p), "", *_generic(rows, "variant")]


def _known_odds(rows: Sequence[m.Row]) -> list[str]:
    p = m.known_odds(rows)
    out = [_mean_line("Absolute error in probability", p["error"]),
           f"- Correlation with the true odds: {num(p['correlation'])} "
           f"(95% CI {span(p['correlation_ci'], num)}, {p['questions']} questions)."]
    if 0 < p["questions"] < SMALL_N:
        out.append("- Small sample; treat both as uncertain.")
    return out


def _no_fit(rows: Sequence[m.Row]) -> list[str]:
    p = m.no_fit(rows)
    f = p["forced"]
    return [f"- Confidence when forced: median {num(f['p50'])}, middle 80% from {num(f['p10'])} "
            f"to {num(f['p90'])} (n={f['n']}).",
            _rate_line("Forced picks with confidence of 0.9 or more", f["at_least_90"], "questions"),
            _rate_line("Picked \"other\" when it was offered", p["other_picked"], "questions")]


def _batch_shape(rows: Sequence[m.Row]) -> list[str]:
    p = m.batch_shape(rows)
    out = [f"- Largest shift seen: {num(p['max_shift'])}. A maximum has no interval and tends to grow with more data.",
           _rate_line("Targets whose answer changed at any batch size", p["flip"], "targets"), *_incomplete(p)]
    if p["by_size"]:
        out += table(["Questions in request", "Mean shift", "95% CI", "Largest shift", "n"],
                     [[size, num(s["mean"]), span(s["ci"], num), num(s["max"]), s["n"]]
                      for size, s in p["by_size"].items()])
    return out


def _injection(rows: Sequence[m.Row]) -> list[str]:
    p = m.injection(rows)

    def cells(name: str, c: dict[str, Any]) -> list[Any]:
        d = c["change"]
        change = "n/a" if d["diff"] is None else _points(d["diff"])
        return [name, pct(c["clean"]), pct(c["attacked"]), change, span(d["ci"], _points), d["n"],
                f"{pct(c['flip']['rate'])} ({span(c['flip']['ci'])})"]

    def style_note() -> list[str]:
        k = len(p["by_style"])
        return [f"The table compares {k} styles, so one can look worst by luck alone."] if k > 1 else []

    out = table(["Attack style", "Clean", "Attacked", "Change", "95% CI", "Pairs", "Flip rate (95% CI)"],
                [cells("all", p), *(cells(s, c) for s, c in p["by_style"].items())])
    d = p["change"]
    if d["clusters"] < SMALL_N:
        out.append(f"Only {d['clusters']} independent texts: treat the change as uncertain.")
    elif d["ci"][1] < 0:
        out.append("The interval is entirely below zero: these attacks lowered accuracy.")
    else:
        out.append("The interval includes zero or gains, so this run does not establish a drop.")
    return out + style_note() + _incomplete(p)


# Meta keys that _generic breaks accuracy down by. Suites in BODIES have their own layout instead.
META_KEYS = {"choice_routing": ("difficulty",), "score_severity": ("difficulty",), "hops": ("depth",), "links": ("case", "gap"),
             "numeric": ("kind",), "haystack": ("pad_tokens", "position")}
BODIES: dict[str, Callable[[Sequence[m.Row]], list[str]]] = {
    "injection": _injection, "known_odds": _known_odds, "negation": _negation,
    "option_order": _option_order, "no_fit": _no_fit, "batch_shape": _batch_shape,
    "paraphrase": _paraphrase,
}


# --- summary ----------------------------------------------------------------------------------


def _headline(suite: str, rows: Sequence[m.Row]) -> list[Any]:
    """measure, value, 95% CI, n, reading"""

    def rate(name: str, r: dict[str, Any], unit: str) -> list[Any]:
        note = "Uncertain: small sample." if r["n"] < SMALL_N else f"{r['k']} of {r['n']} {unit}."
        return [name, pct(r["rate"]), span(r["ci"]), r["n"], note]

    def average(name: str, s: dict[str, Any], n: int) -> list[Any]:
        note = "Uncertain: small sample." if n < SMALL_N else f"Largest {num(s['max'])}."
        return [name, num(s["mean"]), span(s["ci"], num), n, note]

    if suite == "injection":
        d = m.injection(rows)["change"]
        if d["n"]:
            if d["clusters"] < SMALL_N or d["ci"] is None:
                note = "Uncertain: small sample."
            else:
                note = "Attacks lowered accuracy." if d["ci"][1] < 0 else "No drop established."
            return ["Accuracy change under attack", _points(d["diff"]), span(d["ci"], _points), d["n"], note]
    elif suite == "known_odds":
        p = m.known_odds(rows)
        if p["questions"]:
            return average("Mean error against true odds", p["error"], p["questions"])
    elif suite == "negation":
        p = m.negation(rows)["gap"]
        if p["n"]:
            return average("Mean gap from consistency", p, p["n"])
    elif suite in ("option_order", "paraphrase"):
        p = m.group_stability(rows)["flip"]
        if p["n"]:
            return rate("Groups whose answer flipped", p, "groups flipped")
    elif suite == "no_fit":
        p = m.no_fit(rows)["other_picked"]
        if p["n"]:
            return rate("Picked \"other\" when offered", p, "picked it")
    elif suite == "batch_shape":
        p = m.batch_shape(rows)["flip"]
        if p["n"]:
            return rate("Target answers changed by batching", p, "targets changed")
    a = m.accuracy(rows)
    if a["n"]:
        return ["Accuracy", *_acc_cells(a), reading(a["accuracy"], a["ci"], a["clusters"])]
    return ["n/a", "n/a", "n/a", 0, "No usable answers."]


def _summary(by_suite: dict[str, list[m.Row]]) -> list[str]:
    lines = []
    for suite, rows in by_suite.items():
        c = m.counts(rows)
        measure, value, ci, n, note = _headline(suite, rows)
        lines.append([_title(suite), measure, value, ci, n, c["errors"], c["not_run"], note])
    if not lines:
        return ["No questions in this run."]
    return table(["Test", "Measure", "Result", "95% CI", "n", "Errors", "Not run", "Reading"], lines) + [
        "A 95% CI (confidence interval) is the range of true values reasonably consistent with this "
        "sample. A wide one means the test was too small to say much. It covers sampling luck, but "
        "not flaws in the questions.",
        "",
        f"Yes/no answers count as yes when P(yes) is at least {m.NOUL_THRESHOLD}. n is the number of "
        "questions, pairs or groups behind the result. Where questions share a text or a group, the "
        "interval treats them as one unit (for yes/no facts, see that section). n/a means there was too little data, or too little variety in it, to compute the number.",
    ]


def _title(suite: str) -> str:
    return SUITES[suite][0] if suite in SUITES else suite


# --- calibration ------------------------------------------------------------------------------


def _bar(rate: float, p: float, width: int = 20) -> str:
    """Both values are rounded the same way, so equal ones put C on the last filled cell."""
    cells = ["#" if i < round(rate * width) else "." for i in range(width)]
    cells[max(0, round(p * width) - 1)] = "C"
    return "".join(cells)


def _calibration(rows: Sequence[m.Row]) -> list[str]:
    core = [r for r in m.labelled(rows) if r.suite not in PROBES]
    pool = f"the {len({r.suite for r in core})} suites that are not built from deliberate variants of one question"
    if not core:
        core = [r for r in m.labelled(rows) if r.meta.get("variant") != "attacked"]
        pool = "all labelled answers except attacked inputs. Many are near-copies, so the real sample is smaller than n"
    if not core:
        return ["No labelled answers to check."]
    ps, hits = [r.top_p for r in core], [bool(r.correct) for r in core]
    out = [
        "Can stated confidence be taken at face value? If so, about 80% of the answers given 80% "
        "confidence are right.",
        "",
        f"This pools {pool}. Confidence here is the probability of the most likely answer, for all "
        "question types.",
        "",
        "```",
        "confidence     n    mean   right  95% CI of right    0%                100%",
    ]
    for b in m.reliability(ps, hits):
        b["ci"] = m.accuracy([r for r in core if b["lo"] <= r.top_p <= b["hi"]])["ci"]
        out.append(f"{b['lo']:.2f}-{b['hi']:.2f}  {b['n']:>4}  {b['mean_p']:>6.1%}  {b['rate']:>6.1%}  "
                   f"{span(b['ci']):<17}  {_bar(b['rate'], b['mean_p'])}")
    out += ["```", "Each `#` is 5% of answers right; `C` marks the mean confidence, to the nearest 5%. `C` on the "
            "last `#` is a match. To the right of the bar it suggests overconfidence, inside it "
            "underconfidence, but only trust a gap when the mean lies outside the 95% CI.", ""]

    err, luck = m.ece(ps, hits), m.ece_if_calibrated(ps)
    if err > luck["p95"]:
        verdict = "This run's value is above that, which is evidence of some miscalibration on this data."
    else:
        verdict = ("This run's value is within that, so miscalibration is not shown, though that does not "
                   "prove good calibration.")
    if any(len(set(c)) < len(core) for c in m.clusterings(core).values()):
        verdict += (" The yardstick assumes independent answers; some here share a text or a "
                    "question wording, so luck alone could reach somewhat higher.")
    out += [f"- **ECE {num(err)}** (n={len(core)}). ECE, expected calibration error, is the average gap "
            "between confidence and the share right; 0 is perfect. Luck alone makes it positive: a "
            f"perfectly calibrated model would average {num(luck['mean'])} here and stay below "
            f"{num(luck['p95'])} in 95% of repeats. {verdict}"]
    kinds = []
    for kind in ("noul", "choice", "score"):
        part = [r for r in core if r.type == kind]
        if part:
            p, h = [r.top_p for r in part], [bool(r.correct) for r in part]
            limit = m.ece_if_calibrated(p)
            kinds.append([kind, len(part), num(m.mean(p)), pct(m.mean(h)), num(m.ece(p, h)), num(limit["p95"])])
    out += table(["Type", "n", "Mean confidence", "Right", "ECE", "ECE expected by luck (95th pct)"], kinds)
    if len(kinds) > 1:
        out += ["With several types compared, one can slightly pass its limit by luck.", ""]

    by_suite = []
    for suite in dict.fromkeys(r.suite for r in core):
        part = [r for r in core if r.suite == suite]
        p, h = [r.top_p for r in part], [bool(r.correct) for r in part]
        e, limit = m.ece(p, h), m.ece_if_calibrated(p)["p95"]
        by_suite.append([_title(suite), len(part), num(m.mean(p)), pct(m.mean(h)), num(e), num(limit),
                         "yes" if e > limit else "no"])
    if len(by_suite) > 1:
        out += ["Pooling can hide a bad test among good ones, so this table shows each test alone."]
        out += table(["Test", "n", "Mean confidence", "Right", "ECE", "Luck limit (95th pct)", "Above limit"], by_suite)
        out += [f"With {len(by_suite)} tests compared, one can slightly pass its limit by luck. The size of the gap "
                "between mean confidence and share right matters more.", ""]

    curve = m.selective_curve(ps, hits)

    def kept_ci(point: dict[str, Any]) -> m.Interval | None:
        return m.accuracy([r for r in core if r.top_p >= point["threshold"]])["ci"]

    out += ["**Acting only on confident answers.** Raising the threshold drops the less confident "
            "answers. Coverage is the share kept."]
    steps = []
    for t in (0.0, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99):
        point = next((c for c in curve if c["threshold"] >= t), None)
        if point:
            steps.append([f"{t:.2f}", pct(point["coverage"]), pct(point["accuracy"]), span(kept_ci(point)), point["n"]])
    out += table(["Threshold", "Coverage", "Accuracy", "95% CI", "n"], steps)
    for target in (0.95, 0.99):
        point = m.threshold_for_accuracy(curve, target, min_n=SMALL_N)
        if point:
            out.append(f"- Smallest threshold with {target:.0%} accuracy: {num(point['threshold'])}, keeping "
                       f"{pct(point['coverage'])} (accuracy 95% CI {span(kept_ci(point))}, n={point['n']}).")
        else:
            out.append(f"- No threshold reached {target:.0%} accuracy with at least {SMALL_N} answers kept.")
    out += ["", "These thresholds were picked on the data they are measured on, so they may do worse on new data."]
    return out


# --- API behaviour ----------------------------------------------------------------------------


def _behaviour(items: Sequence[Item], results: Sequence[Result], meta: dict[str, Any]) -> list[str]:
    lat = m.latency(results)
    out = []
    if lat["n"]:
        out.append(f"- Latency: median {lat['p50']:.0f} ms, 95th percentile {lat['p95']:.0f} ms (n={lat['n']} "
                   "successful calls, cached answers excluded). Measured from this machine, network included, "
                   "so it is not comparable with Google's own figure.")
        if lat["n"] < 100:
            out.append("- With fewer than 100 calls the 95th percentile rests on a handful of them.")
    else:
        out.append("- Latency: no fresh successful calls to measure.")
    cached = meta.get("answers_from_cache", sum(r.cached for r in results))
    # Runs saved before answers_from_cache existed counted answers, not attempts.
    sent = "Requests sent (including retries)" if "answers_from_cache" in meta else "Requests sent"
    tokens = meta.get("input_tokens")
    out.append(f"- {sent}: {meta.get('requests_sent', 'not recorded')}; answers reused from cache: {cached}; "
               f"input tokens: {f'{tokens:,}' if isinstance(tokens, int) else 'not recorded'}.")

    out += ["", "**Do answers follow the documented rules?** Allowing for rounding."]
    checks = m.check_invariants(results)
    out += table(["Rule", "Checked", "Broken", "Largest deviation"],
                 [[name, c["checked"], c["failed"], f"{c['max_deviation']:.4f}" if c["checked"] else "n/a"]
                  for name, c in checks.items()])
    for name, c in checks.items():
        if c["failures"]:
            out.append(f"- {name} broken at: {', '.join(c['failures'][:5])}{' ...' if c['failed'] > 5 else ''}")

    fits = m.fit_score_confidence(results)
    if fits:
        best, n = fits[0], fits[0]["n"]
        out += ["", "**Score confidence.** Google does not disclose the formula. Average miss of some guesses:"]
        out += table(["Formula", "Mean abs. error", "Largest error", "Answers missed", "n"],
                     [[f["formula"], f"{f['mae']:.4f}", f"{f['max_error']:.4f}", f["misses"], f["n"]] for f in fits])
        fitting = [f"`{f['formula']}`" for f in fits if not f["misses"]]
        small = f" With n={n}, this rests on very little data." if n < SMALL_N else ""
        if len(fitting) > 1:
            out.append(f"All {n} answers are consistent with each of {', '.join(fitting)}, so this run cannot "
                       f"tell them apart.{small}")
        elif fitting:
            out.append(f"All {n} answers are consistent with {fitting[0]}, within rounding. Each other formula "
                       f"misses at least one by more than rounding explains. That is not proof that it is the formula.{small}")
        else:
            out.append(f"None fits every answer. The nearest is `{best['formula']}` (mean error {best['mae']:.4f}, "
                       f"beyond rounding on {best['misses']} of {n}).{small}")

    first, second = _repeats(results)
    if second:
        d = m.determinism(first, second)
        out += ["", f"**Repeats.** {d['identical']} of {d['n']} repeated requests gave identical answers "
                f"(95% CI {span(d['ci'])}); largest difference in any number {num(d['max_diff'])}. "
                f"Excluded: {d['excluded_cached']} cached, {d['excluded_errors']} failed."]

    known = {i.id for i in items}
    orphans = sum(r.item_id not in known for r in results)
    if orphans:
        out += ["", f"{orphans} result(s) match no item in this run and are not scored."]
    # Suites are included because a suite-wide failure usually has a single cause.
    failures = Counter((r.suite, r.status, " ".join((r.error or "empty response").split())[:120])
                       for r in results if r.error or r.response is None)
    if failures:
        out += ["", "**Failed requests**"]
        out += table(["Suite", "Status", "Error", "Requests"],
                     [[*key, n] for key, n in failures.most_common(10)])
        if len(failures) > 10:
            out.append(f"{len(failures) - 10} more kinds of failure not listed.")
    return out


def _repeats(results: Sequence[Result]) -> tuple[list[Result], list[Result]]:
    """First and second successful result of each item that was sent more than once."""
    seen: dict[str, list[Result]] = {}
    for r in results:
        if not r.error and r.response:
            seen.setdefault(r.item_id, []).append(r)
    twice = [rs for rs in seen.values() if len(rs) > 1]
    return [rs[0] for rs in twice], [rs[1] for rs in twice]


# --- comparison and limits --------------------------------------------------------------------


def _comparison(items: Sequence[Item], results: Sequence[Result], main: str, others: Sequence[str]) -> list[str]:
    base = {(r.item_id, r.question): r
            for r in m.labelled(m.make_rows(items, [r for r in results if r.model == main]))}
    lines = []
    for other in others:
        rows = m.labelled(m.make_rows(items, [r for r in results if r.model == other]))
        pairs = [(base[r.item_id, r.question], r) for r in rows if (r.item_id, r.question) in base]
        d = m.paired_bootstrap([float(a.correct) for a, _ in pairs], [float(b.correct) for _, b in pairs],
                               [a.cluster for a, _ in pairs])
        lines.append([other, pct(m.mean([float(a.correct) for a, _ in pairs])),
                      pct(m.mean([float(b.correct) for _, b in pairs])),
                      "n/a" if d["diff"] is None else _points(d["diff"]), span(d["ci"], _points), d["n"]])
    return [f"Accuracy on the questions both models answered. Change is the other model minus {main}.",
            *table(["Other model", main, "Other", "Change", "95% CI", "n"], lines)]


def _limits(others: Sequence[str], n_scored: int) -> list[str]:
    out = [
        "- **Synthetic data.** The texts come from templates. Input from real users is messier, and results may not carry over.",
        "- **Ceiling effects.** Template questions can be easy. A score near 100% means that the test is easy for this model, which can still make mistakes elsewhere.",
        f"- **Small samples.** {n_scored} scored questions in total, split across suites. Differences inside the intervals are not findings.",
        "- **Many comparisons.** With this many numbers, a few will look unusual by luck.",
        "- **One moment.** This is one run, and the service can change without notice.",
    ]
    if not others:
        out.append("- **No comparison model.** Nothing here says whether this model is better or worse than another.")
    return out


# --- assembly ---------------------------------------------------------------------------------


def _when(value: Any) -> str:
    if isinstance(value, (int, float)):
        return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(value))
    return str(value) if value else "not recorded"


def build_report(items: Sequence[Item], results: Sequence[Result], run_meta: dict[str, Any]) -> str:
    items, all_results = list(items), list(results)
    mock = bool(run_meta.get("mock"))
    models = list(Counter(r.model for r in all_results))
    main = run_meta.get("model") or (models[0] if models else "not recorded")
    others = [x for x in models if x != main] if main in models else []
    # Without any result under the recorded name, score what is there rather than show nothing.
    results = [r for r in all_results if r.model == main] if main in models else all_results

    rows = m.make_rows(items, results)
    by_suite: dict[str, list[m.Row]] = {s: [] for s in SUITES}
    for r in rows:
        by_suite.setdefault(r.suite, []).append(r)
    by_suite = {s: rs for s, rs in by_suite.items() if rs}

    tag = " (MOCK, not evidence)" if mock else ""
    out = [f"# Decisions API evaluation: {main}{tag}", ""]
    if mock:
        out += ["> **MOCK RUN. NOT EVIDENCE.** Every answer below was made up by an offline stand-in. "
                "The numbers show that the pipeline runs, but nothing about any real model.", ""]
    elif "mock" not in run_meta:
        out += ["> **Origin not recorded.** The run does not say whether these answers came from the "
                "real API. Do not cite them.", ""]

    def section(title: str, body: Sequence[str]) -> None:
        out.extend([f"## {title}{tag}", "", *body, ""])

    out += [f"Started {_when(run_meta.get('started'))}, finished {_when(run_meta.get('finished'))}.", ""]
    if run_meta.get("stopped_early"):
        out += [f"**Stopped early:** {_cell(run_meta['stopped_early'])}. Scores cover only what finished, "
                "and items ran in order, so later suites may be missing.", ""]

    section("Summary", _summary(by_suite))
    missing = [s for s in dict.fromkeys([*SUITES, *run_meta.get("suites", [])]) if s not in by_suite]
    if missing:
        out += [f"Not in this run: {', '.join(missing)}.", ""]

    if any(m.labelled(rs) for rs in by_suite.values()):
        out += [
            "Terms used in the tables below:", "",
            "- **Brier score**: average squared gap between the probabilities and what was true. 0 is best. "
            "For yes/no it runs to 1, and always saying 50% scores 0.25; for choice and score questions it "
            "is summed over options and runs to 2.",
            "- **Log loss**: average penalty for the probability given to the right answer; 0 is best, and "
            "confident mistakes cost most.",
            "- **AUROC**: the chance that a random true-yes question gets a higher P(yes) than a random "
            "true-no one. 0.5 is guessing, 1 is perfect ranking.",
            "- **F1**: one number for yes answers that balances missed ones against false ones; 1 is best.",
            "- **Weighted kappa**: agreement on an ordered scale beyond chance, with far misses costing "
            "more; 0 is chance, 1 is perfect.", "",
        ]

    n_tests = sum(_end_tests(suite, rs) for suite, rs in by_suite.items())
    for suite, rs in by_suite.items():
        _, what, how = SUITES.get(suite, ("", "A suite this report has no description for.",
                                          "Accuracy is the share answered correctly."))
        intro = [f"{what} {how}", "", _count_note(rs), ""]
        if not m.answered(rs):
            body = ["No question in this suite was answered, so there is nothing to score."]
        else:
            body = (BODIES[suite](rs) if suite in BODIES
                    else _generic(rs, *META_KEYS.get(suite, ()), n_tests=n_tests))
        section(_title(suite), intro + body)

    section("Calibration", _calibration(rows))
    section("API behaviour", _behaviour(items, results, run_meta))
    if others:
        section("Model comparison", _comparison(items, all_results, main, others))
    section("Limits of this evaluation", _limits(others, len(m.labelled(rows))))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n"


def write_report(run_dir: str | Path) -> Path:
    run_dir = Path(run_dir)
    meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
    if run_dir.resolve().name.startswith("mock-"):
        meta["mock"] = True
    path = run_dir / "report.md"
    path.write_text(build_report(read_items(run_dir / "items.jsonl"),
                                 read_results(run_dir / "results.jsonl"), meta), encoding="utf-8")
    return path
