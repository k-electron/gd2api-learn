"""Shared helpers for the generators. Every suite gets its own seeded Random."""

from __future__ import annotations

import json
import random
from typing import Any

from ..schema import Item


def seeded(suite: str) -> random.Random:
    return random.Random(f"gd2api-learn/{suite}/v1")


def noul(instructions: str, true: str | None = None, false: str | None = None) -> dict[str, Any]:
    q: dict[str, Any] = {"type": "noul", "instructions": instructions}
    if true and false:
        q["criteria"] = {"true_description": true, "false_description": false}
    return q


def choice(instructions: str, options: dict[str, str]) -> dict[str, Any]:
    return {"type": "choice", "instructions": instructions, "criteria": dict(options)}


def score(instructions: str, levels: list[str]) -> dict[str, Any]:
    return {"type": "score", "instructions": instructions, "criteria": list(levels)}


def est_tokens(item: Item) -> int:
    """Rough size: 4 characters per token over the input and the questions as JSON."""
    return (len(item.input) + len(json.dumps(item.questions, ensure_ascii=False))) // 4


def number(items: list[Item]) -> list[Item]:
    """Give unpaired items sequential ids in their final order."""
    for n, item in enumerate(items, 1):
        item.id = f"{item.suite}-{n:03d}"
    return items
