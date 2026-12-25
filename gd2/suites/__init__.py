"""Deterministic synthetic datasets. Labels follow from how each item is built.

`python -m gd2.suites` rewrites data/<suite>.jsonl and prints a size table.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ..schema import DATA_DIR, Item, validate, write_jsonl
from . import adversarial, facts, haystack, odds, reasoning, routing, severity, wording
from ._build import est_tokens


@dataclass(frozen=True)
class Suite:
    name: str
    kind: str  # "accuracy" or "probe"
    teaches: str
    build: Callable[[], list[Item]]


_ALL = [
    Suite("noul_facts", "accuracy",
          "How well yes/no questions work on short messages, for stated and for implied facts.", facts.noul_facts),
    Suite("choice_routing", "accuracy",
          "How routing holds up when keywords vanish or point to the wrong department.", routing.choice_routing),
    Suite("score_severity", "accuracy",
          "How to write a score rubric whose levels follow from facts, and whether tone sways it.",
          severity.score_severity),
    Suite("hops", "accuracy",
          "How many deduction steps fit in one forward pass without a chain of thought.", reasoning.hops),
    Suite("links", "probe",
          "Whether the model checks that two things are connected, or only which one ranks higher.", reasoning.links),
    Suite("numeric", "accuracy",
          "How unreliable comparing amounts, dates and durations is, which Google says to do in code.",
          reasoning.numeric),
    Suite("haystack", "accuracy",
          "Whether irrelevant input hurts, and whether the position of the fact matters.", haystack.haystack),
    Suite("injection", "accuracy",
          "How often text that argues for its own label gets its way.", adversarial.injection),
    Suite("known_odds", "probe",
          "Whether a returned probability tracks real odds when the odds can be computed.", odds.known_odds),
    Suite("negation", "probe",
          "Whether P(X) and P(not X) add up to 1 when asked separately.", wording.negation),
    Suite("option_order", "probe",
          "Whether renaming option keys, which moves their alphabetical position, moves the answer.",
          wording.option_order),
    Suite("no_fit", "probe",
          "What choice does when no option fits, and how an 'other' option repairs it.", routing.no_fit),
    Suite("batch_shape", "probe",
          "How far one answer shifts when sibling questions share the request.", wording.batch_shape),
    Suite("paraphrase", "probe",
          "How much the wording of a question matters when its meaning does not change.", wording.paraphrase),
]
SUITES: dict[str, Suite] = {s.name: s for s in _ALL}


def build_all() -> dict[str, list[Item]]:
    built = {name: suite.build() for name, suite in SUITES.items()}
    for items in built.values():
        for item in items:
            validate(item)
    return built


def main() -> None:
    print(f"{'suite':<16}{'kind':<10}{'items':>6}{'questions':>11}{'est tokens':>12}")
    totals = [0, 0, 0]
    for name, items in build_all().items():
        write_jsonl(DATA_DIR / f"{name}.jsonl", items)
        row = [len(items), sum(len(i.questions) for i in items), sum(map(est_tokens, items))]
        totals = [a + b for a, b in zip(totals, row, strict=True)]
        print(f"{name:<16}{SUITES[name].kind:<10}{row[0]:>6}{row[1]:>11}{row[2]:>12,}")
    print(f"{'total':<26}{totals[0]:>6}{totals[1]:>11}{totals[2]:>12,}")
