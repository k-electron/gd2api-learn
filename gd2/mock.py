"""Fake Decisions API for offline runs.

Answers are derived from a hash of the question. They are meaningless as evidence about the
real model: use them only to check that the pipeline runs.
"""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import tempfile
import threading
import time
import weakref
from pathlib import Path
from typing import Any

import httpx

from .client import Client, estimate_tokens
from .quota import Quota
from .schema import Item, validate


def mock_transport() -> httpx.MockTransport:
    return httpx.MockTransport(_handle)


def mock_client() -> Client:
    """A Client with a throwaway ledger and cache, so the real ones are never touched."""
    tmp = Path(tempfile.mkdtemp(prefix="gd2-mock-"))
    clock = _SkippingClock()
    quota = Quota(tmp / "quota.sqlite", clock=clock.now, sleep=clock.sleep)
    client = Client(quota=quota, cache_dir=tmp / "cache", transport=mock_transport())
    client.mock = True
    weakref.finalize(client, shutil.rmtree, tmp, ignore_errors=True)
    return client


class _SkippingClock:
    """Real time, except that sleeping jumps ahead, so quota waits cost nothing offline."""

    def __init__(self) -> None:
        self._skipped = 0.0
        self._lock = threading.Lock()

    def now(self) -> float:
        return time.time() + self._skipped

    def sleep(self, seconds: float) -> None:
        with self._lock:
            self._skipped += seconds


def _handle(http_request: httpx.Request) -> httpx.Response:
    request = json.loads(http_request.content)
    try:
        validate(Item("request", "mock", request["input"], request["questions"]))
    except ValueError as e:
        error = {"code": 400, "status": "INVALID_ARGUMENT", "message": f"MOCK validation: {e}"}
        return httpx.Response(400, json={"error": error})
    answers = {key: _answer(request["input"], q) for key, q in request["questions"].items()}
    tokens = estimate_tokens(request) * 2 // 3
    usage = {"total_input_tokens": tokens, "total_output_tokens": 0, "total_tokens": tokens}
    return httpx.Response(200, json={"answers": answers, "usage": usage})


def _answer(input: Any, question: dict[str, Any]) -> dict[str, Any]:
    seed = hashlib.sha256(json.dumps([input, question], sort_keys=True).encode()).digest()
    rng = random.Random(seed)
    if question["type"] == "noul":
        p = rng.random()
        return {"type": "noul", "noul": p, "confidence": max(p, 1 - p)}

    criteria = question["criteria"]
    is_choice = question["type"] == "choice"
    # The real API sorts option keys by UTF-8 bytes; score levels are numbered in order.
    keys = sorted(criteria, key=str.encode) if is_choice else [str(i) for i in range(len(criteria))]
    weights = [rng.expovariate(1) for _ in keys]
    probabilities = {k: w / sum(weights) for k, w in zip(keys, weights)}
    top = max(probabilities, key=probabilities.get)
    common = {"probabilities": probabilities, "confidence": probabilities[top]}
    if is_choice:
        return {"type": "choice", "choice": top, **common}
    return {
        "type": "score",
        "score": sum(int(k) * p for k, p in probabilities.items()),
        "legend": dict(zip(keys, criteria)),
        **common,
    }
