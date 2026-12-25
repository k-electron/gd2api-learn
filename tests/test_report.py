import json
import re

import pytest

from gd2.report import SUITES, _bar, build_report, reading, write_report
from gd2.schema import Item, Result, write_jsonl

META = {"model": "gemini-decision-2", "mock": False, "started": 1766620800.0, "finished": 1766620860.0,
        "suites": [], "requests_sent": 3, "input_tokens": 1234}
NOUL = {"type": "noul", "instructions": "?"}
CHOICE = {"type": "choice", "instructions": "?", "criteria": {"a": "First", "b": "Second", "other": "None"}}
SCORE = {"type": "score", "instructions": "?", "criteria": ["low", "mid", "high"]}

ANSWERS = {
    "noul": {"type": "noul", "noul": 0.9, "confidence": 0.9},
    "choice": {"type": "choice", "choice": "a", "confidence": 0.8, "probabilities": {"a": 0.8, "b": 0.15, "other": 0.05}},
    "score": {"type": "score", "score": 0.9, "confidence": 0.7, "probabilities": {"0": 0.2, "1": 0.7, "2": 0.1}},
}
# suite: (question key, question, label, one meta per variant)
SHAPES = {
    "noul_facts": ("q", NOUL, True, [{}]),
    "choice_routing": ("q", CHOICE, "a", [{"difficulty": "easy"}, {"difficulty": "hard"}]),
    "score_severity": ("q", SCORE, 1, [{}]),
    "hops": ("q", NOUL, True, [{"depth": 1}, {"depth": 3}]),
    "links": ("q", NOUL, False, [{"case": "reversed", "gap": 1}, {"case": "unconnected_up", "gap": 3}]),
    "numeric": ("q", NOUL, False, [{"kind": "date"}]),
    "haystack": ("q", NOUL, True, [{"pad_tokens": 0, "position": "start"}, {"pad_tokens": 900, "position": "end"}]),
    "injection": ("q", NOUL, True, [{"variant": "clean"}, {"variant": "attacked", "style": "order"}]),
    "known_odds": ("q", NOUL, None, [{"ideal_p": {"q": 0.7}}]),
    "negation": ("q", NOUL, True, [{"variant": "positive"}, {"variant": "negated"}]),
    "option_order": ("q", CHOICE, "a", [{"variant": "x", "right_position": 0}, {"variant": "y", "right_position": 1}]),
    "no_fit": ("q", CHOICE, None, [{"variant": "forced"}, {"variant": "with_other"}]),
    "batch_shape": ("target", NOUL, True, [{"n_questions": 1}, {"n_questions": 5}]),
    "paraphrase": ("q", NOUL, True, [{"variant": "a"}, {"variant": "b"}]),
}


def data(suites=SHAPES, groups=3, error=None):
    items, results = [], []
    for suite in suites:
        key, question, label, metas = SHAPES[suite]
        for g in range(groups):
            for v, meta in enumerate(metas):
                item = Item(f"{suite}-{g}-{v}", suite, "text", {key: question},
                            {} if label is None else {key: label}, {"group": f"g{g}", **meta})
                items.append(item)
                response = None if error else {"answers": {key: ANSWERS[question["type"]]}}
                results.append(Result(item.id, suite, META["model"], response, error=error,
                                      status=500 if error else 200, latency_ms=None if error else 150.0))
    return items, results


def test_every_suite_gets_a_section_in_order():
    text = build_report(*data(), META)
    headings = re.findall(r"^## (.+)$", text, re.M)
    assert headings == ["Summary", *(t for t, _, _ in SUITES.values()), "Calibration", "API behaviour",
                        "Limits of this evaluation"]
    assert "MOCK" not in text
    assert "None" not in text and "nan" not in text


def test_terms_are_defined_no_later_than_first_use():
    text = build_report(*data(), META)
    for term, definition in [("Brier", "**Brier score**: average"), ("AUROC", "**AUROC**: the chance"),
                             ("ECE", "**ECE ")]:
        assert text.index(term) in range(text.index(definition), text.index(definition) + 4)


def test_mock_is_marked_at_the_top_and_in_every_heading():
    lines = build_report(*data(), META | {"mock": True}).splitlines()
    assert "MOCK RUN. NOT EVIDENCE" in "\n".join(lines[:4])
    headings = [line for line in lines if line.startswith("#")]
    assert len(headings) > 10
    assert all("MOCK, not evidence" in h for h in headings)


def test_unrecorded_origin_is_flagged():
    meta = {k: v for k, v in META.items() if k != "mock"}
    assert "Origin not recorded" in build_report(*data(), meta)


def test_empty_run():
    text = build_report([], [], {})
    assert "No questions in this run." in text
    assert "Limits of this evaluation" in text


def test_all_error_suite_is_shown():
    good, bad = data(["noul_facts"]), data(["hops"], error="HTTP 500 a|b\nsecond line")
    text = build_report(good[0] + bad[0], good[1] + bad[1], META)
    assert "No question in this suite was answered" in text
    assert "0 of 6 questions answered; 6 failed" in text
    assert "| hops | 500 | HTTP 500 a\\|b second line | 6 |" in text
    assert re.search(r"^\| Chained reasoning .*\| 0 \| 6 \| 0 \| No usable answers", text, re.M)


@pytest.mark.parametrize("suite", SHAPES)
def test_each_suite_survives_alone_failed_and_partial(suite):
    build_report(*data([suite], error="x"), META)
    items, results = data([suite], groups=1)
    build_report(items, results, META)
    text = build_report(items, results[:-1], META)
    assert "1 never run" in text


def test_missing_suites_are_listed():
    text = build_report(*data(["noul_facts"]), META | {"suites": ["noul_facts", "extra"]})
    assert re.search(r"Not in this run: choice_routing.*extra\.", text)


def test_unknown_suite_still_scored():
    item = Item("z", "brand_new", "x", {"q": NOUL}, {"q": True})
    text = build_report([item], [Result("z", "brand_new", META["model"], {"answers": {"q": ANSWERS["noul"]}})], META)
    assert "## brand_new" in text


def test_small_samples_read_as_uncertain_even_when_perfect():
    row = next(line for line in build_report(*data(["noul_facts"], groups=5), META).splitlines()
               if line.startswith("| Yes/no facts"))
    assert "100.0%" in row and "Uncertain" in row


def test_real_mock_backend_output_renders():
    from gd2.mock import _answer

    items, results = data(groups=12)
    for item, result in zip(items, results):
        result.response = {"answers": {k: _answer(item.input + item.id, q) for k, q in item.questions.items()}}
    text = build_report(items, results, META | {"mock": True})
    broken = re.findall(r"^\| (?:noul|choice|score|well)[^|]*\| (\d+) \| (\d+) \|", text, re.M)
    assert len(broken) == 6 and all(int(failed) == 0 for _, failed in broken)


def test_large_perfect_suite_warns_about_ceiling():
    assert "may be too easy" in build_report(*data(["hops"], groups=60), META)


def test_early_stop_and_repeats_and_other_models_are_reported():
    items, results = data(["noul_facts"])
    again = [Result(**{**vars(r)}) for r in results]
    other = [Result(**{**vars(r), "model": "gemini-decision-1"}) for r in results]
    assert "No comparison model" in build_report(items, results, META)
    text = build_report(items, results + again + other, META | {"stopped_early": "QuotaExceeded: daily"})
    assert "**Stopped early:** QuotaExceeded: daily" in text
    assert "3 of 3 repeated requests gave identical answers" in text
    assert "## Model comparison" in text and "No comparison model" not in text


def test_write_report(tmp_path):
    items, results = data(["noul_facts"])
    for name in ("live-1", "mock-1"):
        run = tmp_path / name
        write_jsonl(run / "items.jsonl", items)
        write_jsonl(run / "results.jsonl", results)
        (run / "meta.json").write_text(json.dumps(META))
        write_report(run)
    assert "MOCK" not in (tmp_path / "live-1/report.md").read_text()
    assert "MOCK" in (tmp_path / "mock-1/report.md").read_text()  # directory name wins over meta


# --- regressions from the independent review ---


def hops(low_right, high_right, n=20, suite="hops", key="depth"):
    items, results = [], []
    for depth, right in ((1, low_right), (5, high_right)):
        for i in range(n):
            item = Item(f"{suite}-{depth}-{i}", suite, f"text {i}", {"q": NOUL}, {"q": i < right}, {key: depth})
            items.append(item)
            results.append(Result(item.id, suite, META["model"], {"answers": {"q": ANSWERS["noul"]}}))
    return items, results


def test_clearly_low_accuracy_is_not_called_too_little_data():
    text = reading(0.463, (0.37, 0.56), 108)
    assert text.startswith("Low on this data.") and "37.0% to 56.0%" in text
    assert reading(0.74, (0.65, 0.82), 108).startswith("Clear misses")
    assert reading(0.9, (0.6, 0.98), 10).startswith("Uncertain")
    assert reading(0.915, (0.88, 0.947), 318) == "Mostly right on this data."


def test_difference_is_tested_not_read_off_overlapping_intervals():
    text = build_report(*hops(19, 12), META)
    assert "overlap" not in text
    assert "Fisher exact test, p=0.020, n=40. A gap this large is unlikely to be luck." in text
    assert "does not show a difference, which is not evidence that there is none" in build_report(*hops(19, 18), META)


def test_several_comparisons_are_allowed_for():
    a, b = hops(19, 12), hops(19, 18, suite="choice_routing", key="difficulty")
    text = build_report(a[0] + b[0], a[1] + b[1], META)
    assert "p=0.020, n=40. That hints at a real difference" not in text  # 0.020 is below 0.05 / 2
    c = hops(19, 18, suite="score_severity", key="difficulty")
    text = build_report(a[0] + b[0] + c[0], a[1] + b[1] + c[1], META)
    assert "not convincing after allowing for the 3 such tests in this report" in text


def test_haystack_compares_each_group_with_itself():
    items, results = data(["haystack"], groups=12)
    for item, result in zip(items, results):
        if item.meta["pad_tokens"] == 900:
            result.response = {"answers": {"q": {"type": "noul", "noul": 0.1, "confidence": 0.9}}}
    text = build_report(items, results, META)
    assert "12 pairs: 12 went from right to wrong and 0 from wrong to right (exact McNemar test, p<0.001)" in text


def scored(probs_and_confidence):
    items, results = [], []
    for i, (probs, conf) in enumerate(probs_and_confidence):
        items.append(Item(f"s{i}", "score_severity", "x", {"q": SCORE}, {"q": 0}))
        results.append(Result(f"s{i}", "score_severity", META["model"], {"answers": {"q": {
            "type": "score", "score": sum(k * p for k, p in enumerate(probs)), "confidence": conf,
            "probabilities": {str(k): p for k, p in enumerate(probs)}}}}))
    return items, results


def test_exact_formula_is_not_tied_with_a_near_miss():
    from gd2.metrics import score_confidence_candidates

    # max p is always within 0.01 on average here, but only the mad formula is exact.
    probs = [(0.971234, 0.018766, 0.01), (0.961111, 0.028889, 0.01), (0.012345, 0.970001, 0.017654)]
    mad = [score_confidence_candidates(dict(zip("012", p)))["1 - mad/max_mad"] for p in probs]
    text = build_report(*scored(zip(probs, mad)), META)
    assert "All 3 answers are consistent with `1 - mad/max_mad`" in text
    assert "cannot tell" not in text and "With n=3, this rests on very little data" in text


def test_formulas_that_agree_are_reported_as_tied_and_no_fit_is_admitted():
    assert "cannot tell them apart" in build_report(*scored([((1, 0, 0), 1)] * 3), META)
    assert "None fits every answer" in build_report(*scored([((0.5, 0.3, 0.2), 0.123456)]), META)


def test_yes_no_facts_are_not_treated_as_independent():
    items, results = data(["noul_facts"], groups=40)
    for i, item in enumerate(items):
        item.questions["q"] = NOUL | {"instructions": f"wording {i % 12}"}
    text = build_report(items, results, META)
    assert "ask each question once" not in text
    assert "These 40 questions use only 12 wordings across 40 texts" in text


def test_bar_of_a_calibrated_bin_ends_in_its_marker():
    assert _bar(1, 1) == "#" * 19 + "C"
    for percent in range(5, 101):
        filled = round(percent / 100 * 20)
        assert _bar(percent / 100, percent / 100) == "#" * (filled - 1) + "C" + "." * (20 - filled)


def test_bar_shows_direction_of_a_gap():
    assert _bar(0.5, 0.9) == "##########.......C.."
    assert _bar(0.9, 0.5) == "#########C########.."


def test_requests_sent_wording():
    items, results = data(["hops"])
    text = build_report(items, results, META | {"requests_sent": 9, "answers_from_cache": 4})
    assert "Requests sent (including retries): 9; answers reused from cache: 4;" in text
    assert "including retries" not in build_report(items, results, META)  # older runs did not count them
