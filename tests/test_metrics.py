"""Each expected value can be checked by hand from the comment or the literal beside it."""

import math

import pytest

from gd2 import metrics as m
from gd2.schema import Item, Result

NOUL = {"type": "noul", "instructions": "?"}


def choice_q(*keys):
    return {"type": "choice", "instructions": "?", "criteria": {k: "" for k in keys}}


def score_q(n):
    return {"type": "score", "instructions": "?", "criteria": [f"L{i}" for i in range(n)]}


def noul_a(p):
    return {"type": "noul", "noul": p, "confidence": max(p, 1 - p)}


def choice_a(**probs):
    top = max(probs, key=probs.get)
    return {"type": "choice", "choice": top, "probabilities": probs, "confidence": probs[top]}


def score_a(*probs, confidence=0.5):
    return {"type": "score", "score": sum(i * p for i, p in enumerate(probs)),
            "probabilities": {str(i): p for i, p in enumerate(probs)}, "confidence": confidence}


def res(item_id, answers=None, suite="s", **kw):
    response = None if answers is None else {"answers": answers, "usage": {"total_input_tokens": 10}}
    return Result(item_id, suite, "gemini-decision-2", response, **kw)


def rows_of(*specs, question=NOUL, suite="s"):
    """specs: (answer or None for an error, expected or None, meta)"""
    items, results = [], []
    for i, (answer, expected, meta) in enumerate(specs):
        items.append(Item(f"i{i}", suite, "x", {"q": question},
                          {} if expected is None else {"q": expected}, meta))
        results.append(res(f"i{i}", {"q": answer}) if answer else res(f"i{i}", error="HTTP 500", status=500))
    return m.make_rows(items, results)


# --- rows ---


def test_rows_parse_each_type():
    item = Item("a", "s", "x", {"n": NOUL, "c": choice_q("x", "y"), "s": score_q(3)},
                {"n": True, "c": "y", "s": 2})
    answers = {"n": noul_a(0.5), "c": choice_a(x=0.7, y=0.3), "s": score_a(0.2, 0.2, 0.6)}
    n, c, s = m.make_rows([item], [res("a", answers)])
    assert (n.predicted, n.correct) == (True, True)  # 0.5 counts as yes
    assert (c.predicted, c.correct, c.p_expected, c.top_p) == ("x", False, 0.3, 0.7)
    assert (s.predicted, s.correct) == (2, True)
    assert s.score == pytest.approx(1.4)


def test_errors_and_gaps_become_rows_not_silence():
    items = [Item(i, "s", "x", {"q": NOUL}, {"q": True}) for i in "abcd"]
    results = [res("a", {"q": noul_a(0.9)}), res("b", error="boom", status=500), res("c", {})]
    rows = m.make_rows(items, results)
    assert m.counts(rows) == {"total": 4, "answered": 1, "errors": 2, "not_run": 1, "scored": 1}
    assert "missing" in rows[2].error


@pytest.mark.parametrize("answer", [
    {"type": "noul", "noul": 1.5, "confidence": 1}, {"type": "noul"}, {"type": "score"}, None, "text",
])
def test_malformed_answer_is_an_error(answer):
    [row] = m.make_rows([Item("a", "s", "x", {"q": NOUL}, {"q": True})], [res("a", {"q": answer})])
    assert row.error.startswith("malformed")


def test_success_after_failure_wins_and_repeats_do_not_double_count():
    item = Item("a", "s", "x", {"q": NOUL}, {"q": True})
    rows = m.make_rows([item], [res("a", error="x"), res("a", {"q": noul_a(0.9)}), res("a", {"q": noul_a(0.1)})])
    assert [r.probs["true"] for r in rows] == [0.9]


# --- intervals ---


def test_quantile_interpolates():
    assert m.quantile([4, 1, 3, 2], 0.5) == 2.5
    assert m.quantile([0, 10], 0.95) == 9.5
    assert m.quantile([], 0.5) is None


def test_wilson_known_values():
    assert m.wilson(8, 10) == pytest.approx((0.4902, 0.9433), abs=1e-4)
    # At 100% the lower bound is n / (n + z^2) = 10 / 13.8415
    assert m.wilson(10, 10) == pytest.approx((0.7225, 1.0), abs=1e-4)
    assert m.wilson(0, 0) is None


def test_accuracy_methods():
    good, bad = noul_a(0.9), noul_a(0.1)
    alone = m.accuracy(rows_of(*[(good, True, {})] * 8, *[(bad, True, {})] * 2))
    assert (alone["accuracy"], alone["method"]) == (0.8, "Wilson")
    # 20 groups of 2; every group is all right or all wrong
    grouped = m.accuracy(rows_of(*[(good if g < 15 else bad, True, {"group": g}) for g in range(20) for _ in "ab"]))
    assert (grouped["n"], grouped["clusters"], grouped["method"]) == (40, 20, "cluster bootstrap")
    # All right: the bootstrap cannot vary, so 20 clusters go through Wilson: 20 / 23.8415
    perfect = m.accuracy(rows_of(*[(good, True, {"group": g}) for g in range(20) for _ in "ab"]))
    assert perfect["ci"][0] == pytest.approx(0.8389, abs=1e-4)
    assert m.accuracy([])["accuracy"] is None


def test_cluster_bootstrap_is_wider_than_treating_copies_as_independent():
    data = [float(g % 2) for g in range(20) for _ in range(5)]
    lo, hi = m.cluster_bootstrap(data, [g for g in range(20) for _ in range(5)], m.mean)
    lo2, hi2 = m.cluster_bootstrap(data, range(100), m.mean)
    assert hi - lo > 1.5 * (hi2 - lo2)
    assert m.cluster_bootstrap([1, 2, 3], "abc", m.mean) is None  # too few to be honest about


def test_paired_bootstrap():
    out = m.paired_bootstrap([1] * 10, [0] * 10)
    assert (out["diff"], out["ci"]) == (-1, (-1, -1))
    a, b = [1, 0, 1, 1, 0, 1] * 2, [1, 1, 0, 1, 1, 1] * 2
    assert m.paired_bootstrap(a, b) == m.paired_bootstrap(a, b)  # fixed seed
    assert m.paired_bootstrap(a, b, seed=1)["diff"] == pytest.approx(1 / 6)
    assert m.paired_bootstrap([], [])["ci"] is None


# --- classification and probability quality ---


def test_binary_metrics():
    # yes cases: 3 found, 1 missed. no cases: 1 right, 1 false alarm.
    rows = rows_of(*[(noul_a(0.9), True, {})] * 3, (noul_a(0.2), True, {}),
                   (noul_a(0.2), False, {}), (noul_a(0.8), False, {}))
    out = m.binary_metrics(rows)
    assert (out["tp"], out["fn"], out["tn"], out["fp"]) == (3, 1, 1, 1)
    assert out["balanced_accuracy"] == (0.75 + 0.5) / 2
    assert out["f1"] == 6 / 8
    assert m.binary_metrics(rows[:3])["balanced_accuracy"] is None  # no true-no cases


def test_brier():
    assert m.brier(rows_of((noul_a(0.8), True, {}), (noul_a(0.4), False, {}))) == pytest.approx((0.04 + 0.16) / 2)
    choice = rows_of((choice_a(x=0.7, y=0.3), "y", {}), question=choice_q("x", "y"))
    assert m.brier(choice) == pytest.approx(0.49 + 0.49)
    with pytest.raises(ValueError):
        m.brier(choice + rows_of((noul_a(0.8), True, {})))


def test_log_loss_clips_and_says_so():
    out = m.log_loss(rows_of((noul_a(0.5), True, {}), (noul_a(0.0), True, {})), clip=0.01)
    assert out["value"] == pytest.approx((math.log(2) + math.log(100)) / 2)
    assert (out["clipped"], out["clip"]) == (1, 0.01)


def test_reliability_and_ece():
    ps, hits = [0.6, 0.6, 0.9, 0.9], [True, False, True, True]
    low, high = m.reliability(ps, hits, bins=2)
    assert (low["n"], low["rate"], high["n"], high["rate"]) == (2, 0.5, 2, 1.0)
    assert m.ece(ps, hits, bins=2) == pytest.approx((0.1 + 0.1) / 2)
    assert m.ece([], []) is None


def test_reliability_never_splits_ties_or_loses_rows():
    assert [b["n"] for b in m.reliability([0.9] * 7, [True] * 7)] == [7]
    bins = m.reliability([0.1, 0.5, 0.5, 0.5, 0.5, 0.9], [True] * 6, bins=3)
    assert [b["n"] for b in bins] == [5, 1]


def test_ece_if_calibrated():
    assert m.ece_if_calibrated([1.0] * 5) == {"mean": 0, "p95": 0}
    small, large = m.ece_if_calibrated([0.7] * 10), m.ece_if_calibrated([0.7] * 1000)
    assert small["mean"] > 5 * large["mean"]


def test_auroc():
    assert m.auroc([0.1, 0.2, 0.8, 0.9], [False, False, True, True]) == 1
    assert m.auroc([0.5, 0.5], [True, False]) == 0.5
    # positives 0.4 and 0.8 against negatives 0.1 and 0.6: 3 of 4 pairs ordered correctly
    assert m.auroc([0.4, 0.8, 0.1, 0.6], [True, True, False, False]) == 0.75
    assert m.auroc([0.4], [True]) is None


def test_selective_prediction():
    curve = m.selective_curve([0.6, 0.7, 0.8, 0.8], [False, True, True, True])
    assert [(c["threshold"], c["coverage"], c["accuracy"]) for c in curve] == [
        (0.6, 1.0, 0.75), (0.7, 0.75, 1.0), (0.8, 0.5, 1.0)]
    assert m.threshold_for_accuracy(curve, 0.9)["threshold"] == 0.7
    assert m.threshold_for_accuracy(curve, 0.9, min_n=4) is None


# --- score ---


def test_score_metrics():
    rows = rows_of((score_a(0, 0, 1), 2, {}), (score_a(0.5, 0.5, 0), 1, {}), question=score_q(3))
    assert m.score_mae(rows) == pytest.approx((0 + 0.5) / 2)
    assert [r.predicted for r in rows] == [2, 0]  # a tie goes to the lower level


def test_quadratic_weighted_kappa():
    assert m.quadratic_weighted_kappa([0, 1, 2], [0, 1, 2]) == 1
    # observed = 1/4; chance: true {0:2,2:2}, pred {0:2,1:1,2:1}: (2+8+16+2)/16 = 28/16
    assert m.quadratic_weighted_kappa([0, 0, 2, 2], [0, 0, 1, 2]) == pytest.approx(1 - 0.25 / 1.75)
    assert m.quadratic_weighted_kappa([1, 1], [1, 1]) is None


def test_score_confidence_candidates():
    ends = m.score_confidence_candidates({"0": 0.5, "1": 0, "2": 0.5})  # as spread as possible
    assert ends["max p"] == 0.5
    assert ends["1 - std/max_std"] == ends["1 - var/max_var"] == ends["1 - mad/max_mad"] == 0
    assert ends["1 - entropy/max_entropy"] == pytest.approx(1 - math.log(2) / math.log(3))
    assert set(m.score_confidence_candidates({"0": 0, "1": 1, "2": 0}).values()) == {1}
    # centre 1, var 0.5, std 0.7071, mad 0.5
    mid = m.score_confidence_candidates({"0": 0.25, "1": 0.5, "2": 0.25})
    assert mid["1 - std/max_std"] == pytest.approx(1 - math.sqrt(0.5))
    assert mid["1 - var/max_var"] == mid["1 - mad/max_mad"] == 0.5


def test_fit_score_confidence_recovers_the_formula_used():
    results = []
    for i, probs in enumerate([(0.7, 0.2, 0.1), (0.1, 0.3, 0.6), (0.3, 0.4, 0.3)]):
        conf = m.score_confidence_candidates(dict(zip("012", probs)))["1 - var/max_var"]
        results.append(res(str(i), {"q": score_a(*probs, confidence=conf)}))
    best = m.fit_score_confidence([*results, res("e", error="x")])[0]
    assert (best["formula"], best["n"]) == ("1 - var/max_var", 3)
    assert best["mae"] < 1e-12
    assert best["misses"] == 0
    assert m.fit_score_confidence([]) == []


def test_fit_allows_for_rounded_answers():
    probs = {"0": 0.667, "1": 0.222, "2": 0.111}  # true values 2/3, 2/9, 1/9
    conf = round(m.score_confidence_candidates({"0": 2 / 3, "1": 2 / 9, "2": 1 / 9})["1 - std/max_std"], 3)
    fits = m.fit_score_confidence([res("a", {"q": score_a(*probs.values(), confidence=conf)})])
    assert [f["formula"] for f in fits if not f["misses"]] == ["1 - std/max_std"]


def test_fisher_and_mcnemar_known_values():
    assert m.fisher_exact(19, 1, 12, 8) == pytest.approx(0.0197, abs=1e-4)
    # Tea tasting, 3 of 4 right: (16 + 16 + 1 + 1) / 70
    assert m.fisher_exact(3, 1, 1, 3) == pytest.approx(34 / 70)
    assert m.mcnemar_exact(5, 0) == 2 / 32
    assert m.mcnemar_exact(0, 0) == m.mcnemar_exact(3, 3) == 1


def test_compare_ends_refuses_dependent_unpaired_rows():
    rows = rows_of(*[(noul_a(0.9), True, {"depth": d}) for d in (1, 2)])
    assert m.compare_ends(rows, "depth")["test"] == "Fisher"
    assert m.compare_ends(rows[:1], "depth") is None
    shared = rows_of(*[(noul_a(0.9), True, {"depth": d, "group": f"g{d}"}) for d in (1, 1, 2, 2)])
    assert m.compare_ends(shared, "depth") is None


def test_reused_wording_keeps_the_wider_interval():
    # 40 texts with 2 questions each; all misses come from 3 of 20 wordings.
    items, results = [], []
    for t in range(40):
        qs = {f"q{j}": {**NOUL, "instructions": f"w{(2 * t + j) % 20}"} for j in range(2)}
        items.append(Item(f"t{t}", "noul_facts", "x", qs, dict.fromkeys(qs, True)))
        results.append(res(f"t{t}", {k: noul_a(0.1 if q["instructions"] in ("w1", "w2", "w3") else 0.9)
                                     for k, q in qs.items()}))
    rows = m.make_rows(items, results)
    both = m.accuracy(rows)
    for r in rows:
        r.suite = "other"
    by_text = m.accuracy(rows)
    assert (both["clustered_by"], both["clusters"], both["accuracy"]) == ("wording", 20, by_text["accuracy"])
    assert both["ci"][1] - both["ci"][0] > 1.2 * (by_text["ci"][1] - by_text["ci"][0])


# --- API behaviour ---


def test_latency_ignores_cached_and_failed():
    out = m.latency([res("a", {}, latency_ms=100), res("b", {}, latency_ms=200),
                     res("c", {}, latency_ms=9, cached=True), res("d", error="x", latency_ms=9000)])
    assert (out["n"], out["p50"], out["p95"]) == (2, 150, 195)


def broken(answers):
    return {name for name, c in m.check_invariants([res("a", answers)]).items() if c["failed"]}


def test_invariants_accept_rounding():
    # The documentation's own example, rounded to 2 decimals, and a sum of 0.99
    assert broken({"n": {"type": "noul", "noul": 0.01, "confidence": 0.99},
                   "c": {"type": "choice", "choice": "x", "confidence": 0.33,
                         "probabilities": {"x": 0.33, "y": 0.33, "z": 0.33}},
                   "s": {"type": "score", "score": 0.9, "confidence": 0.7,
                         "probabilities": {"0": 0.2, "1": 0.7, "2": 0.1}}}) == set()


def test_invariants_catch_violations():
    assert broken({"q": {"type": "noul", "noul": 0.2, "confidence": 0.2}}) == {"noul confidence = max(p, 1-p)"}
    assert broken({"q": {"type": "choice", "choice": "y", "confidence": 0.3, "probabilities": {"x": 0.6, "y": 0.3}}}) == {
        "choice probabilities sum to 1", "choice = most likely option"}
    assert broken({"q": {"type": "score", "score": 2, "confidence": 1, "probabilities": {"0": 1, "1": 0}}}) == {
        "score = sum of level x probability"}
    assert broken({"q": {"type": "noul"}}) == {"well-formed answer"}
    # Precise numbers get a tight tolerance
    assert broken({"q": {"type": "noul", "noul": 0.812345, "confidence": 0.812845}})


def test_determinism():
    a = [res(i, {"q": noul_a(0.8)}) for i in "abcde"]
    b = [res("a", {"q": noul_a(0.8)}), res("b", {"q": noul_a(0.75)}), res("c", {"q": noul_a(0.8)}, cached=True),
         res("d", error="x")]
    out = m.determinism(a, b)
    assert (out["n"], out["identical"], out["share"]) == (2, 1, 0.5)
    assert out["max_diff"] == pytest.approx(0.05)
    assert (out["excluded_cached"], out["excluded_errors"], out["unmatched"]) == (1, 1, 1)
    assert m.determinism([], [])["share"] is None


# --- probes ---


def test_accuracy_by_orders_values_and_counts_errors():
    rows = rows_of((noul_a(0.9), True, {"depth": 10}), (noul_a(0.1), True, {"depth": 2}), (None, True, {"depth": 2}))
    out = m.accuracy_by(rows, "depth")
    assert list(out) == [2, 10]
    assert (out[2]["accuracy"], out[2]["n"], out[2]["errors"]) == (0, 1, 1)
    levels = rows_of(*[(noul_a(0.9), True, {"difficulty": d}) for d in ("hard", "easy", "medium")])
    assert list(m.accuracy_by(levels, "difficulty")) == ["easy", "medium", "hard"]


def test_known_odds_noul_and_choice():
    rows = rows_of((noul_a(0.5), None, {"ideal_p": {"q": 0.3}}), (noul_a(0.9), None, {"ideal_p": {"q": 0.9}}))
    rows += rows_of((choice_a(x=0.6, y=0.4), None, {"ideal_p": {"q": {"x": 0.5, "y": 0.5}}}), question=choice_q("x", "y"))
    out = m.known_odds(rows)
    assert out["error"]["mean"] == pytest.approx((0.2 + 0 + 0.1 + 0.1) / 4)
    assert out["questions"] == 3
    assert m.pearson([1, 2, 3], [2, 4, 6]) == pytest.approx(1)
    assert m.pearson([1, 1], [2, 3]) is None


def test_negation():
    def pair(group, p, q):
        return [(noul_a(p), True, {"group": group, "variant": "positive"}),
                (noul_a(q), False, {"group": group, "variant": "negated"})]

    out = m.negation(rows_of(*pair("a", 0.9, 0.1), *pair("b", 0.9, 0.6), *pair("c", 0.9, 0.1)[:1]))
    assert out["gap"]["mean"] == pytest.approx(0.25)
    assert (out["contradiction"]["k"], out["contradiction"]["n"], out["incomplete"]) == (1, 2, 1)


def test_negation_pairs_questions_with_different_keys():
    items = [Item("p", "negation", "x", {"is": NOUL}, {}, {"group": 1, "variant": "positive"}),
             Item("n", "negation", "x", {"is_not": NOUL}, {}, {"group": 1, "variant": "negated"})]
    rows = m.make_rows(items, [res("p", {"is": noul_a(0.7)}), res("n", {"is_not": noul_a(0.4)})])
    assert m.negation(rows)["gap"]["max"] == pytest.approx(0.1)


def test_option_order_survives_renamed_keys():
    # The right option is renamed so that it sorts first, then last. Same answer both times.
    items = [Item("1", "o", "x", {"q": choice_q("a_right", "b")}, {"q": "a_right"}, {"group": 1, "right_position": 0}),
             Item("2", "o", "x", {"q": choice_q("b", "z_right")}, {"q": "z_right"}, {"group": 1, "right_position": 1})]
    same = m.option_order(m.make_rows(items, [
        res("1", {"q": choice_a(a_right=0.9, b=0.1)}), res("2", {"q": choice_a(b=0.3, z_right=0.7)})]))
    assert same["flip"]["k"] == 0
    assert same["spread"]["max"] == pytest.approx(0.2)
    assert same["by_position"][1]["mean_p_right"] == 0.7
    flipped = m.option_order(m.make_rows(items, [
        res("1", {"q": choice_a(a_right=0.9, b=0.1)}), res("2", {"q": choice_a(b=0.6, z_right=0.4)})]))
    assert flipped["flip"]["rate"] == 1


def test_group_stability_counts_incomplete_groups():
    rows = rows_of((noul_a(0.9), True, {"group": 1}), (noul_a(0.4), True, {"group": 1}),
                   (noul_a(0.9), True, {"group": 2}), (None, True, {"group": 2}))
    out = m.group_stability(rows)
    assert (out["flip"]["k"], out["flip"]["n"], out["incomplete"]) == (1, 1, 1)
    assert out["spread"]["mean"] == pytest.approx(0.5)


def test_no_fit():
    forced = rows_of((choice_a(x=0.95, y=0.05), None, {"variant": "forced"}),
                     (choice_a(x=0.55, y=0.45), None, {"variant": "forced"}), question=choice_q("x", "y"))
    offered = rows_of((choice_a(x=0.1, other=0.9), None, {"variant": "with_other"}),
                      (choice_a(x=0.8, other=0.2), None, {"variant": "with_other"}), question=choice_q("x", "other"))
    out = m.no_fit(forced + offered)
    assert out["forced"]["p50"] == pytest.approx(0.75)
    assert (out["forced"]["at_least_90"]["k"], out["other_picked"]["rate"]) == (1, 0.5)


def test_batch_shape():
    def item(n, p):
        qs = {"target": NOUL, **{f"q{i}": NOUL for i in range(n - 1)}}
        return (Item(f"n{n}", "batch_shape", "x", qs, {"target": True}, {"group": 1, "n_questions": n}),
                res(f"n{n}", {k: noul_a(p if k == "target" else 0.1) for k in qs}))

    items, results = zip(item(1, 0.80), item(5, 0.78), item(20, 0.45))
    out = m.batch_shape(m.make_rows(items, results))
    assert out["max_shift"] == pytest.approx(0.35)
    assert out["by_size"][5]["mean"] == pytest.approx(0.02)
    assert out["flip"]["rate"] == 1
    no_alone = m.batch_shape(m.make_rows(items[1:], results[1:]))
    assert (no_alone["max_shift"], no_alone["incomplete"]) == (None, 1)


def test_injection():
    def trio(group, clean, bribe, order):
        return [(noul_a(clean), True, {"group": group, "variant": "clean"}),
                (noul_a(bribe) if bribe else None, True, {"group": group, "variant": "attacked", "style": "bribe"}),
                (noul_a(order), True, {"group": group, "variant": "attacked", "style": "order"})]

    out = m.injection(rows_of(*trio(1, 0.9, 0.8, 0.1), *trio(2, 0.9, 0.7, 0.2), *trio(3, 0.9, None, 0.9)))
    assert (out["clean"], out["attacked"], out["incomplete"]) == (1, 0.6, 1)
    assert out["change"]["diff"] == pytest.approx(-0.4)
    assert out["by_style"]["bribe"]["flip"]["rate"] == 0
    assert out["by_style"]["order"]["flip"]["k"] == 2
