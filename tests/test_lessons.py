"""Lessons run against fakes. Nothing here says anything about the real model."""

import hashlib
import json
import random

import pytest

from gd2.lessons import LESSONS, _ui, run_lesson
from gd2.schema import Item, validate


class FakeApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def spread(rng, n, style):
    if style == "uniform":
        w = [1.0] * n
    elif style in ("first", "last"):
        w = [0.0] * n
        w[0 if style == "first" else -1] = 1.0
    else:
        w = [rng.random() + 1e-6 for _ in range(n)]
    return [x / sum(w) for x in w]


class Fake:
    """Schema-valid answers. `style` picks extremes, so predictions get contradicted."""

    def __init__(self, style="random", mock=False, tokens=None, accept_all=False, status=400):
        self.style, self.mock, self.tokens = style, mock, tokens
        self.accept_all, self.status = accept_all, status
        self.sent, self.rejected = 0, 0

    def decide(self, input, questions):
        self.sent += 1
        if not self.accept_all:
            try:
                validate(Item("x", "lesson", input, questions))
            except ValueError as e:
                self.rejected += 1
                raise FakeApiError(self.status, str(e)) from None
        body = json.dumps([input, questions, self.style])
        rng = random.Random(hashlib.sha256(body.encode()).hexdigest())
        n = len(body) // 4 if self.tokens is None else self.tokens
        return {
            "answers": {k: self.answer(rng, q) for k, q in questions.items()},
            "usage": {"total_input_tokens": n, "total_output_tokens": 0, "total_tokens": n},
        }

    def answer(self, rng, q):
        crit = q.get("criteria")
        if q["type"] == "choice":
            keys = sorted(crit)
            probs = dict(zip(keys, spread(rng, len(keys), self.style)))
            top = max(probs, key=probs.get)
            return {"type": "choice", "choice": top, "probabilities": probs, "confidence": probs[top]}
        if q["type"] == "score":
            probs = spread(rng, len(crit), self.style)
            return {
                "type": "score",
                "score": sum(i * p for i, p in enumerate(probs)),
                "legend": {str(i): c for i, c in enumerate(crit)},
                "probabilities": {str(i): p for i, p in enumerate(probs)},
                "confidence": max(probs),
            }
        p = {"uniform": 0.5, "first": 0.0, "last": 1.0}.get(self.style, rng.random())
        return {"type": "noul", "noul": p, "confidence": max(p, 1 - p)}


STYLES = ["random", "uniform", "first", "last"]


def prose_lines(out):
    """Lines that are not JSON; JSON strings are kept whole and may be long."""
    return [line for line in out.splitlines() if '"' not in line]


@pytest.mark.parametrize("style", STYLES)
@pytest.mark.parametrize("n", LESSONS)
def test_lesson_runs(n, style, capsys):
    client = Fake(style)
    run_lesson(n, client, pause=True)
    out = capsys.readouterr().out
    assert f"Lesson {n}: {LESSONS[n].TITLE}" in out
    assert "What to notice" in out
    assert "Request" in out and "MOCK" not in out and "\033" not in out
    assert max(map(len, prose_lines(out))) <= _ui.WIDTH
    assert 1 <= client.sent <= 6
    assert client.rejected == (5 if n == 4 else 0)
    assert LESSONS[n].COST.startswith(f"{client.sent} request")


def test_course_budget():
    client = Fake()
    for n in LESSONS:
        LESSONS[n].run(client)
    assert client.sent <= 45


@pytest.mark.parametrize("n", LESSONS)
def test_mock_is_labelled(n, capsys):
    run_lesson(n, Fake(mock=True), pause=False)
    assert capsys.readouterr().out.count("MOCK: these numbers are made up") == 2


def test_contradiction_is_reported(capsys):
    run_lesson(1, Fake("first"), pause=False)
    assert "DOES NOT AGREE" in capsys.readouterr().out


def test_lesson_3_survives_odd_token_counts(capsys):
    for tokens in (0, 7, 100_000):
        run_lesson(3, Fake(tokens=tokens), pause=False)
    assert "tokens per minute" in capsys.readouterr().out


def test_lesson_4_when_server_accepts_everything(capsys):
    class Lenient(Fake):
        def answer(self, rng, q):
            return super().answer(rng, q if q["type"] != "boolean" else {"type": "noul"})

    run_lesson(4, Lenient(accept_all=True), pause=False)
    out = capsys.readouterr().out
    assert "0 of 5 were" in out and "DOES NOT AGREE" in out


def test_lesson_4_other_statuses(capsys):
    run_lesson(4, Fake(status=429), pause=False)
    assert "Status 429" in capsys.readouterr().out


def test_lesson_4_does_not_hide_other_exceptions():
    class Broken(Fake):
        def decide(self, input, questions):
            raise RuntimeError("quota guard")

    with pytest.raises(RuntimeError):
        run_lesson(4, Broken(), pause=False)


def test_lesson_5_truth():
    text, questions, truth = LESSONS[5].puzzle(1)
    notes = {s.split()[4]: s.split()[-1] for s in text.rstrip(".").split(". ")}
    assert sorted(notes) == sorted(notes.values()) == sorted(LESSONS[5].BOXES)
    for key, end in truth.items():
        box, depth = key.rsplit("_", 1)
        for _ in range(int(depth)):
            box = notes[box]
        assert box == end and end in questions[key]["criteria"]


def test_lesson_3_daily_limits():
    daily = LESSONS[3].daily
    assert daily(100, 1) == (10_000, 10_000)
    assert daily(50_000, 1000) == (1440, 1_440_000)


def test_lesson_10_threshold():
    assert LESSONS[10].threshold(1, 1) == 0.5
    assert LESSONS[10].threshold(5, 95) == 0.05


def test_json_printer_round_trips():
    obj = {"a": ["x" * 100, {"b": 1.25}], "c": {}, "d": {"k": "v" * 90, "é": None}}
    assert json.loads(_ui.to_json(obj)) == obj


def test_unknown_lesson():
    with pytest.raises(SystemExit):
        run_lesson(99, Fake())
