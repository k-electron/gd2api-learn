"""Guided lessons. Each module has TITLE, COST and run(client)."""

from __future__ import annotations

from . import (
    _ui,
    l01_first_call,
    l02_three_types,
    l03_many_questions,
    l04_errors,
    l05_one_pass,
    l06_what_it_sees,
    l07_probability,
    l08_wording,
    l09_untrusted_input,
    l10_thresholds,
)

LESSONS = {
    1: l01_first_call,
    2: l02_three_types,
    3: l03_many_questions,
    4: l04_errors,
    5: l05_one_pass,
    6: l06_what_it_sees,
    7: l07_probability,
    8: l08_wording,
    9: l09_untrusted_input,
    10: l10_thresholds,
}


def run_lesson(n: int, client, pause: bool = True) -> None:
    if n not in LESSONS:
        raise SystemExit(f"No lesson {n}. Choose 1-{len(LESSONS)}.")
    lesson = LESSONS[n]
    _ui.configure(client, pause)
    _ui.heading(f"Lesson {n}: {lesson.TITLE}")
    print(f"Cost: {lesson.COST}")
    _ui.mock_banner()
    lesson.run(client)
    _ui.mock_banner()
    if n + 1 in LESSONS:
        print(f"\nNext: lesson {n + 1}, {LESSONS[n + 1].TITLE}")
