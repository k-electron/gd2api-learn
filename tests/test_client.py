import json

import httpx
import pytest

from gd2 import client as client_module
from gd2.client import ApiError, AuthError, Client, estimate_tokens
from gd2.mock import mock_client
from gd2.quota import Quota, QuotaExceeded, next_reset
from gd2.schema import STATE_DIR, Item

NOW = 1_798_228_800.0  # 2026-12-25 12:00 Pacific
QUESTIONS = {
    "damaged": {"type": "noul", "instructions": "Did it arrive damaged?"},
    "queue": {
        "type": "choice",
        "instructions": "Which queue?",
        "criteria": {"billing": "Payments.", "Returns": ""},
    },
    "anger": {"type": "score", "instructions": "How upset?", "criteria": ["Calm", "Annoyed", "Furious"]},
}
ITEM = Item("i1", "s", "The mug arrived cracked.", QUESTIONS)
OK = {"answers": {"damaged": {"type": "noul", "noul": 0.9, "confidence": 0.9}}, "usage": {"total_input_tokens": 77}}


class Server:
    """Plays back scripted replies (the last one repeats) and records requests."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(reply, Exception):
            raise reply
        return reply


def error(status, message="nope", *, headers=None, details=(), code=None):
    body = {"error": {"code": code or status, "message": message, "details": list(details)}}
    return httpx.Response(status, json=body, headers=headers)


def ok():
    return httpx.Response(200, json=OK)


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret-key")


@pytest.fixture
def make(tmp_path):
    def make(*replies, **kwargs):
        slept = []
        clock = lambda: NOW + sum(slept)
        quota = Quota(tmp_path / "q.sqlite", clock=clock, sleep=slept.append)
        server = Server(*replies)
        c = Client(quota, tmp_path / "cache", transport=httpx.MockTransport(server), **kwargs)
        c.server, c.slept = server, slept
        c.counted = lambda: quota.usage()["day"]["requests"]
        return c

    return make


def test_only_mock_clients_say_mock(make):
    assert mock_client().mock is True
    assert make(ok()).mock is False


def test_success_sends_the_documented_request(make):
    c = make(ok())
    result = c.ask(ITEM)
    sent = c.server.requests[0]
    assert (sent.method, str(sent.url)) == ("POST", client_module.URL)
    assert sent.headers["x-goog-api-key"] == "secret-key"
    assert json.loads(sent.content) == ITEM.request("gemini-decision-2")
    assert list(json.loads(sent.content)["questions"]) == list(QUESTIONS)
    assert result.response == OK and result.error is None and result.status == 200
    assert not result.cached and result.latency_ms > 0 and result.ts > 0
    assert c.quota.usage()["day"] == {"requests": 1, "tokens": 77}


def test_cache_costs_nothing_and_survives_a_new_client(make):
    first = make(ok()).ask(ITEM)
    c = make(ok())
    again = c.ask(ITEM)
    assert again.cached and again.latency_ms is None
    assert (again.response, again.ts) == (first.response, first.ts)
    assert c.server.requests == [] and c.counted() == 1
    assert c.decide(ITEM.input, QUESTIONS) == OK
    assert c.server.requests == []


def test_cache_misses(make):
    c = make(ok())
    c.ask(ITEM)
    c.ask(ITEM, repeat=1)
    c.ask(ITEM, fresh=True)
    reordered = Item("i2", "s", ITEM.input, dict(reversed(QUESTIONS.items())))
    c.ask(reordered)
    c.model = "other-model"
    c.ask(ITEM)
    assert len(c.server.requests) == c.counted() == 5


def test_use_cache_false_and_damaged_cache_file(make, tmp_path):
    c = make(ok(), use_cache=False)
    c.ask(ITEM), c.ask(ITEM)
    assert len(c.server.requests) == 2 and not (tmp_path / "cache").exists()
    c = make(ok())
    c.ask(ITEM)
    (saved,) = (tmp_path / "cache").iterdir()
    saved.write_text("{")
    assert not c.ask(ITEM).cached


def test_key_is_never_written_to_disk_or_errors(make, tmp_path):
    c = make(ok(), error(400, "bad header secret-key"))
    c.ask(ITEM)
    assert "secret-key" not in c.ask(ITEM, repeat=1).error
    files = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert files and all(b"secret-key" not in p.read_bytes() for p in files)


def test_400_is_a_result_error_and_not_cached(make):
    c = make(error(400, "Input was blocked", code="safety"))
    result = c.ask(ITEM)
    assert result.status == 400 and result.response is None
    assert result.error == "HTTP 400 safety: Input was blocked"
    c.ask(ITEM)
    assert len(c.server.requests) == c.counted() == 2
    with pytest.raises(ApiError) as e:
        c.decide(ITEM.input, QUESTIONS)
    assert e.value.status == 400


@pytest.mark.parametrize(
    "reply",
    [
        error(401),
        error(403),
        error(400, "API key not valid.", details=[{"reason": "API_KEY_INVALID"}]),
    ],
)
def test_auth_errors_raise_once_with_a_fix(make, reply, monkeypatch):
    c = make(reply)
    with pytest.raises(AuthError, match="Check GEMINI_API_KEY"):
        c.ask(ITEM)
    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(AuthError, match="GEMINI_API_KEY is not set"):
        c.ask(ITEM)
    assert len(c.server.requests) == 2
    assert "placeholder" in c.server.requests[1].headers["x-goog-api-key"]


def test_malformed_key_is_reported_without_showing_it(make, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "abc def")
    with pytest.raises(AuthError) as e:
        make(ok()).ask(ITEM)
    assert "abc" not in str(e.value)


def test_proxy_refusal_is_fatal_but_proxy_overload_is_retried(make):
    with pytest.raises(AuthError, match="Allow generativelanguage"):
        make(httpx.ProxyError("403 Forbidden")).ask(ITEM)
    assert make(httpx.ProxyError("429 Too Many Requests"), ok()).ask(ITEM).error is None


@pytest.mark.parametrize("failure", [error(503), httpx.ReadTimeout("slow")])
def test_transient_failures_retry_twice_and_each_attempt_counts(make, failure):
    c = make(failure, failure, ok())
    assert c.ask(ITEM).response == OK
    assert len(c.server.requests) == c.counted() == 3
    c = make(failure)
    result = c.ask(ITEM, repeat=1)
    assert len(c.server.requests) == 3 and c.counted() == 6
    assert result.error and result.status == (503 if isinstance(failure, httpx.Response) else 0)


@pytest.mark.parametrize(
    "reply, wait",
    [
        (error(429, headers={"Retry-After": "42"}), 42),
        (error(429, headers={"Retry-After": "Fri, 25 Dec 2026 20:00:42 GMT"}), 42),
        (error(429, details=[{"@type": "x/google.rpc.RetryInfo", "retryDelay": "37.5s"}]), 37.5),
        (error(429), 15),
    ],
)
def test_429_waits_then_retries(make, reply, wait):
    c = make(reply, ok())
    result = c.ask(ITEM)
    assert sum(c.slept) == pytest.approx(wait)
    assert result.response == OK and c.counted() == 2
    assert result.latency_ms < 5_000  # excludes the wait


def test_429_blocks_other_clients_and_eventually_gives_up(make):
    c = make(error(429, headers={"Retry-After": "20"}))
    with pytest.raises(QuotaExceeded, match="Still rate limited"):
        c.ask(ITEM)
    assert len(c.server.requests) == c.counted() == 5
    assert c.quota.usage()["blocked_until"]


@pytest.mark.parametrize(
    "reply",
    [
        error(429, details=[{"violations": [{"quotaId": "RequestsPerDayPerProject-FreeTier"}]}]),
        error(429, "Limit of 10000 requests per day reached"),
    ],
)
def test_daily_429_stops_every_client_until_the_reset(make, reply):
    c = make(reply)
    with pytest.raises(QuotaExceeded, match="daily limit"):
        c.ask(ITEM)
    other = make(ok())
    with pytest.raises(QuotaExceeded):
        other.ask(ITEM)
    assert len(c.server.requests) == 1 and other.server.requests == []
    other.slept.append(next_reset(NOW) - NOW)
    assert other.ask(ITEM).error is None


def test_per_minute_429_that_mentions_days_in_prose_is_not_daily(make):
    details = [{"violations": [{"quotaId": "RequestsPerMinutePerProject"}]}]
    assert make(error(429, "See limits per day", details=details), ok()).ask(ITEM).error is None


@pytest.mark.parametrize(
    "reply",
    [
        httpx.Response(302, headers={"location": "https://example.com/"}),
        httpx.Response(200, text="<html>"),
        httpx.Response(200, json={"usage": {}}),
        httpx.Response(404, json=["odd"]),
    ],
)
def test_odd_responses_are_errors_and_redirects_are_not_followed(make, reply):
    c = make(reply)
    result = c.ask(ITEM)
    assert result.error and result.status == reply.status_code
    assert len(c.server.requests) == 1


def test_oversized_request_raises_before_sending(make):
    c = make(ok())
    with pytest.raises(QuotaExceeded, match="split"):
        c.ask(Item("big", "s", "word " * 40_000, QUESTIONS))
    assert c.server.requests == []


def test_estimate_is_conservative():
    empty = estimate_tokens({"input": "", "questions": {}})

    def text(s):
        return estimate_tokens({"input": s, "questions": {}}) - empty

    english = "The quick brown fox jumps over the lazy dog. " * 100
    assert len(english) / 4 < text(english) < len(english) / 2
    assert text("1234567890") == 10
    assert text("数据") >= 2 and text("🙂") >= 1
    assert text("ab") == estimate_tokens({"input": [{"type": "text", "text": "ab"}], "questions": {}}) - empty
    one = estimate_tokens({"input": "", "questions": {"a": QUESTIONS["queue"]}})
    two = estimate_tokens({"input": "", "questions": {"a": QUESTIONS["queue"], "b": QUESTIONS["queue"]}})
    assert two - one == one - empty > 24
    with pytest.raises(ValueError, match="text"):
        estimate_tokens({"input": [{"type": "image"}], "questions": {}})


def test_mock_answers_are_valid_and_deterministic():
    a, b = mock_client(), mock_client()
    result = a.ask(ITEM)
    assert a.mock and not Client.mock
    assert result.response == b.decide(ITEM.input, QUESTIONS)
    answers = result.response["answers"]
    assert list(answers) == list(QUESTIONS)
    assert 0 <= answers["damaged"]["noul"] <= 1
    queue, anger = answers["queue"], answers["anger"]
    assert list(queue["probabilities"]) == ["Returns", "billing"]  # UTF-8 byte order
    assert queue["probabilities"][queue["choice"]] == max(queue["probabilities"].values())
    assert anger["legend"] == {"0": "Calm", "1": "Annoyed", "2": "Furious"}
    assert anger["score"] == pytest.approx(sum(int(k) * p for k, p in anger["probabilities"].items()))
    for answer in (queue, anger):
        assert sum(answer["probabilities"].values()) == pytest.approx(1)
    assert result.response["usage"]["total_input_tokens"] > 0


@pytest.mark.parametrize(
    "questions, message",
    [
        ({}, "1-1000 questions"),
        ({"q": {"type": "choice", "instructions": "Which?"}}, "2-255 options"),
        ({"q": {"type": "score", "instructions": "How?", "criteria": ["one"]}}, "2-255 non-empty"),
        ({"q": {"type": "noul"}}, "missing instructions"),
        ({"bad key": QUESTIONS["damaged"]}, "bad question key"),
        ({"q": {"type": "essay", "instructions": "Write."}}, "unknown type"),
    ],
)
def test_mock_rejects_invalid_requests_like_the_api(questions, message):
    c = mock_client()
    result = c.ask(Item("bad", "s", "text", questions))
    assert result.status == 400 and result.response is None and message in result.error
    with pytest.raises(ApiError, match=message):
        c.decide("text", questions)


def test_mock_client_is_isolated_and_does_not_wait():
    c = mock_client()
    assert STATE_DIR not in c.quota.path.parents and STATE_DIR not in c.cache_dir.parents
    for i in range(400):  # over two minutes' worth of quota
        c.ask(ITEM, repeat=i)
    tmp = c.quota.path.parent
    assert tmp.exists()
    del c
    assert not tmp.exists()
