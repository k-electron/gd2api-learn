import json
import re

import pytest

from gd2.report import SUITES, build_report, write_report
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
    assert "may be too easy" in build_report(*data(["noul_facts"], groups=60), META)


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
