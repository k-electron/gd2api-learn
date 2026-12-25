"""Printing helpers shared by the lessons. No API knowledge beyond the request shape."""

from __future__ import annotations

import json
import os
import sys
import textwrap

from gd2 import MODEL

WIDTH = 88
_state = {"pause": False, "mock": False}


def configure(client, pause: bool = False) -> None:
    _state["mock"] = getattr(client, "mock", False) is True
    _state["pause"] = pause and sys.stdin.isatty() and sys.stdout.isatty()


def _style(text: str, code: str) -> str:
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
        return text
    return f"\033[{code}m{text}\033[0m"


def heading(text: str) -> None:
    print("\n" + _style(text, "1") + "\n" + _style("-" * len(text), "2"))


def say(text: str) -> None:
    """Print paragraphs (separated by blank lines), wrapped."""
    for para in textwrap.dedent(text).strip().split("\n\n"):
        print("\n" + textwrap.fill(" ".join(para.split()), WIDTH))


def bullets(*items: str) -> None:
    print()
    for item in items:
        print(textwrap.fill(" ".join(item.split()), WIDTH, initial_indent="- ", subsequent_indent="  "))


def mock_banner() -> None:
    if _state["mock"]:
        print("\n" + _style("*** MOCK: these numbers are made up. They say nothing about the model. ***", "1"))


def pause() -> None:
    if _state["pause"]:
        try:
            input(_style("\n[Enter to continue] ", "2"))
        except EOFError:
            pass


def to_json(obj, indent: int = 0, used: int = 0) -> str:
    """Valid JSON that keeps small objects on one line. Long strings are never cut."""
    flat = json.dumps(obj, ensure_ascii=False)
    if not isinstance(obj, (dict, list)) or not obj or indent + used + len(flat) < WIDTH:
        return flat
    pad = " " * (indent + 2)
    if isinstance(obj, dict):
        labels = [json.dumps(k, ensure_ascii=False) + ": " for k in obj]
        values = list(obj.values())
        opening, closing = "{", "}"
    else:
        labels, values = [""] * len(obj), obj
        opening, closing = "[", "]"
    lines = [pad + lab + to_json(v, indent + 2, len(lab)) for lab, v in zip(labels, values)]
    return opening + "\n" + ",\n".join(lines) + "\n" + " " * indent + closing


def show_json(title: str, obj) -> None:
    print(f"\n{_style(title, '1')}\n{to_json(obj)}")


def request_body(client, input, questions) -> dict:
    return {"model": getattr(client, "model", MODEL), "input": input, "questions": questions}


def ask(client, input, questions, *, title: str = "", request="full", response: bool = True) -> dict:
    """Show a request, send it, show the raw response.

    `request` is "full", or any other object to print in place of the whole body
    (used when only one part differs from the request before), or None.
    """
    mock = _state["mock"] = getattr(client, "mock", False) is True
    suffix = f": {title}" if title else ""
    if request is not None:
        full = request == "full"
        body = request_body(client, input, questions) if full else request
        show_json(f"Request{suffix}" + ("" if full else " (only the part that changes)"), body)
    out = client.decide(input, questions)
    if response:
        tag = "Response (MOCK: made-up numbers)" if mock else "Response"
        show_json(tag + suffix, out)
    elif mock:
        print("(MOCK: made-up numbers)")
    return out


def bar(p: float, width: int = 30) -> str:
    n = round(min(max(p, 0.0), 1.0) * width)
    return "[" + "#" * n + "." * (width - n) + "]"


def bars(rows) -> None:
    """rows: (label, probability) or (label, probability, note)."""
    rows = [tuple(r) + ("",) * (3 - len(r)) for r in rows]
    pad = max(len(r[0]) for r in rows)
    print()
    for label, p, note in rows:
        print(f"  {label:<{pad}} {bar(p)} {p:.3f}  {note}".rstrip())


def check(prediction: str, measured: str, agreed: bool | None) -> None:
    """Print a prediction next to what happened. None means the result is unclear."""
    verdict = {
        True: "agrees with the prediction",
        False: "DOES NOT AGREE with the prediction",
        None: "unclear; too small a difference to call",
    }[agreed]
    if _state["mock"]:
        verdict += " (mock numbers, so this means nothing)"
    print()
    for label, text in (("Prediction", prediction), ("Measured", measured), ("Result", verdict)):
        print(
            textwrap.fill(
                " ".join(text.split()), WIDTH, initial_indent=f"  {label + ':':<12}", subsequent_indent=" " * 14
            )
        )


def compare(a: float, b: float, margin: float = 0.05) -> bool | None:
    """Is a greater than b? None when they are within the margin."""
    return None if abs(a - b) < margin else a > b


def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)
