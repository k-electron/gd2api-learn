"""The only way this repo talks to the Decisions API: quota-guarded, cached, no hidden retries."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
import threading
import time
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import httpx

from . import MODEL
from .quota import Quota, QuotaExceeded, next_reset
from .schema import STATE_DIR, Item, Result

HOST = "generativelanguage.googleapis.com"
URL = f"https://{HOST}/v1beta/decisions"
TIMEOUT_S = 30.0
MAX_TRANSIENT_RETRIES = 2  # 5xx, timeouts, dropped connections
MAX_RATE_LIMIT_RETRIES = 4  # 429

# Guesses, set high on purpose: Google does not document the per-question token overhead.
REQUEST_OVERHEAD = 32
QUESTION_OVERHEAD = 40  # measured at about 34 on 2026-12-25, on requests of 10 and 50 questions
OPTION_OVERHEAD = 4


class ApiError(Exception):
    """One request failed. `status` is the HTTP status, or 0 when no response arrived."""

    def __init__(self, message: str, status: int = 0):
        super().__init__(message)
        self.status = status


class AuthError(Exception):
    """No request can succeed until the key or network access is fixed.

    Deliberately not an ApiError, so per-item error handling cannot swallow it.
    """


@dataclass
class _Reply:
    response: dict[str, Any]
    ts: float
    latency_ms: float | None = None
    cached: bool = False


class Client:
    mock = False  # mock_client() sets this to True

    def __init__(
        self,
        quota: Quota | None = None,
        cache_dir: Path = STATE_DIR / "cache",
        model: str = MODEL,
        transport: httpx.BaseTransport | None = None,
        use_cache: bool = True,
    ):
        self.quota = quota or Quota()
        self.cache_dir = Path(cache_dir)
        self.model = model
        self.use_cache = use_cache
        self.sent = 0  # every attempt, including retries and failures
        self._sent_lock = threading.Lock()
        # trust_env stays on (the default) so HTTPS_PROXY and SSL_CERT_FILE are honoured.
        self._http = httpx.Client(transport=transport, timeout=TIMEOUT_S, follow_redirects=False)

    def ask(self, item: Item, *, fresh: bool = False, repeat: int = 0) -> Result:
        """Answer one item. API failures become Result.error; AuthError and QuotaExceeded raise."""
        result = Result(item.id, item.suite, self.model, response=None, ts=time.time())
        try:
            reply = self._fetch(item.request(self.model), fresh, repeat)
        except ApiError as e:
            result.error, result.status = str(e), e.status
            return result
        result.response, result.ts = reply.response, reply.ts
        result.latency_ms, result.cached = reply.latency_ms, reply.cached
        return result

    def decide(
        self, input: str | list, questions: dict[str, dict], *, fresh: bool = False, repeat: int = 0
    ) -> dict[str, Any]:
        """Return the raw API response, or raise ApiError."""
        request = {"model": self.model, "input": input, "questions": questions}
        return self._fetch(request, fresh, repeat).response

    def _fetch(self, request: dict, fresh: bool, repeat: int) -> _Reply:
        path = self.cache_dir / f"{cache_key(request, repeat)}.json"
        if self.use_cache and not fresh and (reply := _read_cache(path)):
            return reply
        reply = self._send(request)
        if self.use_cache:
            _write_cache(path, reply)
        return reply

    def _send(self, request: dict) -> _Reply:
        """POST with retries. Every attempt reserves quota, because Google may count it."""
        estimate = estimate_tokens(request)
        transient = rate_limited = 0
        while True:
            headers = {"x-goog-api-key": _api_key()}
            reservation = self.quota.reserve(estimate)
            with self._sent_lock:
                self.sent += 1
            start = time.perf_counter()
            try:
                http = self._http.post(URL, json=request, headers=headers)
            except httpx.RequestError as e:  # includes undecodable bodies, not just transport
                _raise_if_blocked_by_proxy(e)
                if transient >= MAX_TRANSIENT_RETRIES:
                    raise ApiError(_redact(f"{type(e).__name__}: {e}")) from e
                self.quota.sleep(2.0**transient)
                transient += 1
                continue
            latency_ms = (time.perf_counter() - start) * 1000

            if http.status_code == 200:
                response = _parse_success(http)
                tokens = (response.get("usage") or {}).get("total_input_tokens")
                if isinstance(tokens, int):
                    self.quota.settle(reservation, tokens)
                return _Reply(response, time.time(), latency_ms)

            error = _error_body(http)
            _raise_if_auth(http.status_code, error)
            failure = ApiError(_describe(http.status_code, error), http.status_code)
            if http.status_code == 429:
                self._back_off(http, error, rate_limited)
                if rate_limited >= MAX_RATE_LIMIT_RETRIES:
                    # Every other item would fail the same way, so end the run.
                    raise QuotaExceeded(f"Still rate limited after {rate_limited} retries: {failure}")
                rate_limited += 1
            elif http.status_code >= 500 and transient < MAX_TRANSIENT_RETRIES:
                self.quota.sleep(2.0**transient)
                transient += 1
            else:
                raise failure

    def _back_off(self, http: httpx.Response, error: dict, attempt: int) -> None:
        """Record a 429 in the shared ledger; the next reserve() of any process waits it out."""
        now = self.quota.clock()
        if _is_daily_limit(error):
            self.quota.block_until(next_reset(now))
            raise QuotaExceeded(f"Google says the daily limit is reached: {_describe(429, error)}")
        delay = _retry_delay(http, error, now)
        if delay is None:
            delay = min(60.0, 15.0 * 2**attempt)
        self.quota.block_until(now + max(delay, 1.0))


def estimate_tokens(request: dict) -> int:
    """Overestimate the input tokens of a text-only request.

    English averages over 4 characters per token; we assume 3. Digits and punctuation count as
    one token each, and other scripts as one token per UTF-8 byte.
    """
    total = REQUEST_OVERHEAD + _text_tokens(_input_text(request["input"]))
    for q in request["questions"].values():
        criteria = q.get("criteria") or {}
        texts = list(criteria)  # option keys or score levels; the model sees both
        if isinstance(criteria, dict):
            texts += criteria.values()
        total += QUESTION_OVERHEAD + OPTION_OVERHEAD * len(criteria)
        total += sum(_text_tokens(t or "") for t in (q.get("instructions"), *texts))
    return total


def _input_text(input: str | list) -> str:
    if isinstance(input, str):
        return input
    if any(block.get("type") != "text" for block in input):
        raise ValueError("only text input is supported: media tokens cannot be estimated here")
    return "".join(block["text"] for block in input)


def _text_tokens(text: str) -> int:
    plain = len(re.findall(r"[A-Za-z\s]", text, re.ASCII))
    return math.ceil(plain / 3) + len(text.encode("utf-8", "surrogatepass")) - plain


def cache_key(request: dict, repeat: int = 0) -> str:
    # Keys are not sorted: question order can shift scores (batch packing), so it must matter.
    canonical = json.dumps([request, repeat], separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _read_cache(path: Path) -> _Reply | None:
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        return _Reply(saved["response"], saved["ts"], cached=True)
    except (OSError, ValueError, KeyError, TypeError):
        return None  # missing or damaged: ask again


def _write_cache(path: Path, reply: _Reply) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write then rename, so a concurrent reader never sees half a file.
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, suffix=".tmp", delete=False, encoding="utf-8"
    ) as f:
        json.dump({"ts": reply.ts, "response": reply.response}, f)
    os.replace(f.name, path)


def _api_key() -> str:
    # In Claude Code cloud sessions the key is not in the environment: an egress proxy replaces
    # this header with the real key, so a placeholder is the right thing to send.
    key = os.environ.get("GEMINI_API_KEY", "").strip() or "placeholder-set-by-proxy"
    if not re.fullmatch(r"[\x21-\x7e]+", key):  # httpx would quote the bad key in its error
        raise AuthError("GEMINI_API_KEY contains spaces or non-ASCII characters; copy it again.")
    return key


def _redact(text: str) -> str:
    return text.replace(_api_key(), "[key]")


def _parse_success(http: httpx.Response) -> dict[str, Any]:
    try:
        body = http.json()
    except ValueError:
        body = None
    if not isinstance(body, dict) or not isinstance(body.get("answers"), dict):
        raise ApiError(f"HTTP 200 but no answers: {_redact(http.text[:300])}", 200)
    return body


def _error_body(http: httpx.Response) -> dict[str, Any]:
    try:
        error = http.json()["error"]
    except (ValueError, KeyError, TypeError):
        error = None
    return error if isinstance(error, dict) else {"message": _redact(http.text)[:500]}


def _details(error: dict) -> list[dict]:
    details = error.get("details")
    return [d for d in details if isinstance(d, dict)] if isinstance(details, list) else []


def _describe(status: int, error: dict) -> str:
    # `code` can be the number again or a word such as "safety"; keep any word.
    words = [str(c) for c in (error.get("status"), error.get("code")) if c and c != status]
    label = " ".join([f"HTTP {status}", *words])
    return _redact(f"{label}: {error.get('message') or '(no message)'}")


def _raise_if_auth(status: int, error: dict) -> None:
    bad_key = any(d.get("reason") == "API_KEY_INVALID" for d in _details(error)) or (
        status == 400 and "api key not valid" in str(error.get("message")).lower()
    )
    if status not in (401, 403) and not bad_key:
        return
    if os.environ.get("GEMINI_API_KEY", "").strip():
        fix = "Check GEMINI_API_KEY (free keys: https://aistudio.google.com/apikey)."
    else:
        fix = (
            "GEMINI_API_KEY is not set. Set it (free keys: https://aistudio.google.com/apikey), "
            f"or in a Claude Code cloud session save the key as a network secret for {HOST}, "
            "header x-goog-api-key."
        )
    raise AuthError(f"{fix} The server said: {_describe(status, error)}")


def _raise_if_blocked_by_proxy(e: httpx.RequestError) -> None:
    if isinstance(e, httpx.ProxyError) and str(e).startswith(("403", "407")):
        raise AuthError(
            f"The network proxy refused the connection ({e}). "
            f"Allow {HOST} in this environment's network settings."
        ) from e


def _is_daily_limit(error: dict) -> bool:
    """Trust the structured quota id when there is one; otherwise read the message."""
    quota_ids = [
        str(v.get("quotaId", ""))
        for d in _details(error)
        for v in d.get("violations") or []
        if isinstance(v, dict)
    ]
    text = " ".join(quota_ids).strip() or str(error.get("message", ""))
    return bool(re.search(r"per[\s_-]?day|daily", text, re.IGNORECASE))


def _retry_delay(http: httpx.Response, error: dict, now: float) -> float | None:
    """The longest wait the server asked for, or None if it did not say."""
    delays = []
    if header := http.headers.get("retry-after"):
        try:
            delays.append(float(header))
        except ValueError:
            try:
                delays.append(parsedate_to_datetime(header).timestamp() - now)
            except ValueError:
                pass
    for d in _details(error):
        if match := re.fullmatch(r"(\d+(?:\.\d+)?)s", str(d.get("retryDelay", ""))):
            delays.append(float(match[1]))
    return max((d for d in delays if math.isfinite(d)), default=None)
