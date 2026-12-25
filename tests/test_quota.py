import multiprocessing
import random
import threading
from collections import Counter
from datetime import datetime

import pytest

from gd2.quota import (
    PACIFIC,
    PUBLISHED_RPD,
    PUBLISHED_RPM,
    PUBLISHED_TPM,
    WINDOW_S,
    Limits,
    Quota,
    QuotaExceeded,
    day_start,
    next_reset,
)


class Clock:
    def __init__(self, now):
        self.now = now
        self.slept = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        assert seconds > 0
        self.now += seconds
        self.slept += seconds


def pacific(*args):
    return datetime(*args, tzinfo=PACIFIC).timestamp()


NOON = pacific(2026, 12, 25, 12)


@pytest.fixture
def clock():
    return Clock(NOON)


@pytest.fixture
def quota(tmp_path, clock):
    return Quota(tmp_path / "q.sqlite", clock=clock, sleep=clock.sleep)


def assert_within_published(sent):
    """sent: [(ts, tokens)] in time order. Checks every 60 s trailing window and Pacific day."""
    first = tokens = 0
    for last, (ts, used) in enumerate(sent):
        tokens += used
        while sent[first][0] <= ts - 60:
            tokens -= sent[first][1]
            first += 1
        assert last - first + 1 <= PUBLISHED_RPM
        assert tokens <= PUBLISHED_TPM
    days = Counter(datetime.fromtimestamp(ts, PACIFIC).date() for ts, _ in sent)
    assert max(days.values()) <= PUBLISHED_RPD


@pytest.mark.parametrize("max_tokens", [50, 3_000, 40_000])
def test_never_exceeds_published_limits(quota, clock, max_tokens):
    rng = random.Random(max_tokens)
    sent = []
    for _ in range(3_000):
        estimate = rng.randint(1, max_tokens)
        actual = int(estimate * rng.uniform(0.4, 1.1))  # estimates are sometimes too low
        request_id = quota.reserve(estimate)
        sent.append((clock.now, actual))
        clock.now += rng.expovariate(20)
        quota.settle(request_id, actual)
    assert_within_published(sent)


def test_daily_cap_holds_over_several_days_including_dst(tmp_path, clock):
    quota = Quota(tmp_path / "q", Limits(rpd=500), clock, clock.sleep)
    clock.now = pacific(2026, 3, 6, 22)  # DST starts on the 8th
    per_day, refused = Counter(), 0
    while clock.now < pacific(2026, 3, 10):
        try:
            quota.reserve(10)
            per_day[datetime.fromtimestamp(clock.now, PACIFIC).day] += 1
            clock.now += 30
        except QuotaExceeded:
            refused += 1
            clock.now += 600
    assert refused
    assert per_day == {6: 240, 7: 500, 8: 500, 9: 500}


def test_limits_are_80_percent_and_capped():
    assert Limits() == Limits(rpm=160, tpm=40_000, rpd=8_000)
    Limits(PUBLISHED_RPM, PUBLISHED_TPM, PUBLISHED_RPD)
    for bad in ({"rpm": 201}, {"tpm": 50_001}, {"rpd": 10_001}, {"rpm": 0}):
        with pytest.raises(ValueError):
            Limits(**bad)


def test_waits_for_request_and_token_room(quota, clock):
    for _ in range(quota.limits.rpm):
        quota.reserve(1)
    assert clock.slept == 0
    quota.reserve(1)
    assert clock.slept == pytest.approx(WINDOW_S, abs=0.1)
    quota.reserve(39_999)
    assert clock.slept == pytest.approx(WINDOW_S, abs=0.1)
    quota.reserve(2)
    assert clock.slept == pytest.approx(2 * WINDOW_S, abs=0.1)


def test_settle_frees_or_takes_token_room(quota, clock):
    quota.settle(quota.reserve(40_000), 100)
    quota.settle(quota.reserve(100), 39_900)
    assert quota.usage()["minute"] == {"requests": 2, "tokens": 40_000}
    assert clock.slept == 0
    quota.reserve(1)
    assert clock.slept > 60


def test_oversized_request_is_refused_and_not_counted(quota, clock):
    with pytest.raises(QuotaExceeded, match="split"):
        quota.reserve(40_001)
    assert quota.usage()["day"]["requests"] == 0
    assert clock.slept == 0


def test_daily_cap_raises_without_sleeping_until_midnight(tmp_path, clock):
    quota = Quota(tmp_path / "q", Limits(rpd=3), clock, clock.sleep)
    clock.now = pacific(2026, 12, 25, 23, 50)
    for _ in range(3):
        quota.reserve(1)
    clock.now = pacific(2026, 12, 25, 23, 59, 59)
    with pytest.raises(QuotaExceeded, match="2026-12-26 00:00 PST"):
        quota.reserve(1)
    assert clock.slept == 0
    clock.now = pacific(2026, 12, 26)
    quota.reserve(1)
    assert quota.usage()["day"]["requests"] == 1


@pytest.mark.parametrize("month, day, hours", [(3, 8, 23), (11, 1, 25), (12, 25, 24)])
def test_day_boundaries_follow_dst(month, day, hours):
    start = pacific(2026, month, day)
    end = start + hours * 3600
    for ts in (start, start + 5 * 3600, end - 1):
        assert day_start(ts) == start
        assert next_reset(ts) == end
    assert day_start(end) == end


def test_ledger_persists_across_instances(tmp_path, clock):
    first = Quota(tmp_path / "q", Limits(rpd=2), clock, clock.sleep)
    first.reserve(5)
    first.block_until(clock.now + 30)
    second = Quota(tmp_path / "q", Limits(rpd=2), clock, clock.sleep)
    second.reserve(5)
    assert clock.slept == pytest.approx(30)
    assert second.usage()["day"] == {"requests": 2, "tokens": 10}
    with pytest.raises(QuotaExceeded):
        first.reserve(5)


def test_block_is_never_shortened_and_long_blocks_raise(quota, clock):
    quota.block_until(clock.now + 100)
    quota.block_until(clock.now + 10)
    assert quota.usage()["blocked_until"]
    quota.reserve(1)
    assert clock.slept == pytest.approx(100)
    assert quota.usage()["blocked_until"] is None
    quota.block_until(clock.now + 3600)
    with pytest.raises(QuotaExceeded, match="server told us"):
        quota.reserve(1)


def _reserve_until_refused(path, n):
    quota = Quota(path, Limits(rpd=50), clock=lambda: NOON)
    done = 0
    for _ in range(n):
        try:
            quota.reserve(1)
            done += 1
        except QuotaExceeded:
            pass
    return done


def test_concurrent_threads_cannot_overshoot(tmp_path):
    done = []
    threads = [
        threading.Thread(target=lambda: done.append(_reserve_until_refused(tmp_path / "q", 20)))
        for _ in range(8)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sum(done) == 50


def test_concurrent_processes_cannot_overshoot(tmp_path):
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        done = pool.starmap(_reserve_until_refused, [(tmp_path / "q", 20)] * 4)
    assert sum(done) == 50
