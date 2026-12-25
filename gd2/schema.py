"""Shared data contract. Every other module depends on this file; keep it small."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RUNS_DIR = ROOT / "runs"
STATE_DIR = ROOT / ".gd2"  # git-ignored: quota ledger + response cache

QUESTION_KEY = re.compile(r"[A-Za-z0-9_-]{1,64}")


@dataclass
class Item:
    """One API request plus the answers we expect.

    expected[q] is a bool for noul, an option key for choice, an int level for score.
    Omit a question from `expected` when it has no single right answer (probe suites).
    meta holds suite-specific facts, e.g. {"group": "g1", "variant": "negated", "ideal_p": 0.7}.
    """

    id: str
    suite: str
    input: str
    questions: dict[str, dict[str, Any]]
    expected: dict[str, bool | str | int] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)

    def request(self, model: str) -> dict[str, Any]:
        return {"model": model, "input": self.input, "questions": self.questions}


@dataclass
class Result:
    """Outcome of one Item. `response` is the raw API JSON, or None when `error` is set."""

    item_id: str
    suite: str
    model: str
    response: dict[str, Any] | None
    error: str | None = None
    status: int = 200
    latency_ms: float | None = None  # network round trip; None when served from cache
    cached: bool = False
    ts: float = 0.0


def validate(item: Item) -> None:
    """Raise ValueError if the API would reject the item or a label is impossible."""

    def bad(msg: str) -> None:
        raise ValueError(f"{item.id}: {msg}")

    if not item.input:
        bad("empty input")
    if not 1 <= len(item.questions) <= 1000:
        bad("needs 1-1000 questions")
    for key, q in item.questions.items():
        if not QUESTION_KEY.fullmatch(key):
            bad(f"bad question key {key!r}")
        if not q.get("instructions"):
            bad(f"{key}: missing instructions")
        kind, crit = q.get("type"), q.get("criteria")
        if kind == "noul":
            if crit is not None and not set(crit) <= {"true_description", "false_description"}:
                bad(f"{key}: bad noul criteria")
        elif kind == "choice":
            if not isinstance(crit, dict) or not 2 <= len(crit) <= 255:
                bad(f"{key}: choice needs 2-255 options")
            if any(not k or k != k.strip() or len(k) > 128 for k in crit):
                bad(f"{key}: bad option key")
        elif kind == "score":
            if not isinstance(crit, list) or not 2 <= len(crit) <= 255 or not all(crit):
                bad(f"{key}: score needs 2-255 non-empty levels")
        else:
            bad(f"{key}: unknown type {kind!r}")
    for key, want in item.expected.items():
        if key not in item.questions:
            bad(f"expected has unknown question {key!r}")
        q = item.questions[key]
        ok = {
            "noul": lambda: isinstance(want, bool),
            "choice": lambda: want in q["criteria"],
            "score": lambda: type(want) is int and 0 <= want < len(q["criteria"]),
        }[q["type"]]()
        if not ok:
            bad(f"{key}: impossible label {want!r}")


def write_jsonl(path: Path, rows: Iterable[Item | Result]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(asdict(r), ensure_ascii=False) + "\n")


def _read(path: Path) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def read_items(path: Path) -> list[Item]:
    return [Item(**r) for r in _read(path)]


def read_results(path: Path) -> list[Result]:
    return [Result(**r) for r in _read(path)]
