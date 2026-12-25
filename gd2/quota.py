"""Free-tier guard: a ledger of every request sent from this machine.

It can only count what goes through it. Google counts per project, so requests sent from
another machine or tool on the same project are invisible here.
"""

from __future__ import annotations

import sqlite3
import time
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

from .schema import STATE_DIR

PUBLISHED_RPM = 200
PUBLISHED_TPM = 50_000
PUBLISHED_RPD = 10_000

PACIFIC = ZoneInfo("America/Los_Angeles")  # Google resets the daily count at midnight here

# Longer than a minute because a request reaches Google a little after we record it, and we do
# not know how Google aligns its own window.
WINDOW_S = 65.0
# Estimates are often settled downwards while we wait, so look again at least this often.
MAX_NAP_S = 5.0
# A server-imposed block longer than this raises instead of sleeping.
MAX_BLOCK_WAIT_S = 300.0


class QuotaExceeded(Exception):
    """Waiting a minute will not help: daily cap reached, or a request too big to ever fit."""


@dataclass(frozen=True)
class Limits:
    """Our own caps: 80% of the published free tier, to absorb estimate and timing errors."""

    rpm: int = PUBLISHED_RPM * 8 // 10
    tpm: int = PUBLISHED_TPM * 8 // 10
    rpd: int = PUBLISHED_RPD * 8 // 10

    def __post_init__(self) -> None:
        published = {"rpm": PUBLISHED_RPM, "tpm": PUBLISHED_TPM, "rpd": PUBLISHED_RPD}
        for name, cap in published.items():
            if not 1 <= getattr(self, name) <= cap:
                raise ValueError(f"{name} must be between 1 and the free-tier limit {cap}")


def day_start(ts: float) -> float:
    """Timestamp of the Pacific midnight at or before `ts`."""
    return _midnight(datetime.fromtimestamp(ts, PACIFIC))


def next_reset(ts: float) -> float:
    """Timestamp of the next Pacific midnight. DST days last 23 or 25 hours."""
    return _midnight(datetime.fromtimestamp(ts, PACIFIC) + timedelta(days=1))


def _midnight(day: datetime) -> float:
    return datetime(day.year, day.month, day.day, tzinfo=PACIFIC).timestamp()


def _pacific(ts: float) -> str:
    return datetime.fromtimestamp(ts, PACIFIC).strftime("%Y-%m-%d %H:%M %Z")


class Quota:
    def __init__(
        self,
        path: Path = STATE_DIR / "quota.sqlite",
        limits: Limits = Limits(),
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.path = Path(path)
        self.limits = limits
        self.clock = clock
        self.sleep = sleep
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS requests"
                " (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, tokens INTEGER NOT NULL)"
            )
            db.execute("CREATE INDEX IF NOT EXISTS requests_ts ON requests (ts)")
            db.execute("CREATE TABLE IF NOT EXISTS blocks (until REAL NOT NULL)")

    def reserve(self, est_tokens: int) -> int:
        """Record one request, first sleeping until it fits. Call it before every send."""
        if est_tokens < 0:
            raise ValueError("est_tokens must not be negative")
        if est_tokens > self.limits.tpm:
            raise QuotaExceeded(
                f"one request of ~{est_tokens:,} tokens exceeds the budget of "
                f"{self.limits.tpm:,} tokens per minute; split it"
            )
        while True:
            request_id, wait = self._try_reserve(est_tokens)
            if request_id is not None:
                return request_id
            self.sleep(min(wait, MAX_NAP_S))

    def settle(self, request_id: int, actual_tokens: int) -> None:
        """Replace the estimate with the real count. The request itself is never refunded."""
        with closing(self._connect()) as db:
            db.execute("UPDATE requests SET tokens = ? WHERE id = ?", (actual_tokens, request_id))

    def block_until(self, ts: float) -> None:
        """Make every process using this ledger wait until `ts`. Never shortens a block."""
        with closing(self._connect()) as db:
            db.execute("INSERT INTO blocks VALUES (?)", (ts,))

    def usage(self) -> dict:
        with closing(self._connect()) as db:
            now = self.clock()
            minute, day = (
                dict(zip(("requests", "tokens"), _totals(db, since)))
                for since in (now - WINDOW_S, day_start(now))
            )
            blocked = _blocked_until(db)
        return {
            "minute": minute,
            "day": day,
            "limits": asdict(self.limits),
            "day_resets": _pacific(next_reset(now)),
            "blocked_until": _pacific(blocked) if blocked > now else None,
        }

    def _connect(self) -> sqlite3.Connection:
        # One short-lived connection per operation keeps this safe across threads and forks.
        return sqlite3.connect(self.path, timeout=60, isolation_level=None)

    def _try_reserve(self, est_tokens: int) -> tuple[int | None, float]:
        """Return (id, 0) when recorded, else (None, seconds to wait)."""
        with closing(self._connect()) as db:
            # Take the write lock before reading, so no other process can use the same room.
            # Closing the connection without COMMIT rolls back.
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            if _totals(db, day_start(now))[0] >= self.limits.rpd:
                raise QuotaExceeded(
                    f"daily budget of {self.limits.rpd:,} requests is used up; "
                    f"resets {_pacific(next_reset(now))}"
                )
            wait = _blocked_until(db) - now
            if wait > MAX_BLOCK_WAIT_S:
                raise QuotaExceeded(f"the server told us to stop until {_pacific(now + wait)}")
            if wait <= 0:
                wait = self._window_wait(db, now, est_tokens)
            if wait > 0:
                return None, wait
            db.execute("DELETE FROM requests WHERE ts < ?", (now - 7 * 86400,))
            cur = db.execute("INSERT INTO requests (ts, tokens) VALUES (?, ?)", (now, est_tokens))
            db.execute("COMMIT")
            return cur.lastrowid, 0.0

    def _window_wait(self, db: sqlite3.Connection, now: float, est_tokens: int) -> float:
        """Seconds until enough old requests leave the window for this one to fit."""
        rows = db.execute(
            "SELECT ts, tokens FROM requests WHERE ts > ? ORDER BY ts", (now - WINDOW_S,)
        ).fetchall()
        requests = len(rows)
        tokens = sum(used for _, used in rows)
        wait = 0.0
        for ts, used in rows:
            if requests < self.limits.rpm and tokens + est_tokens <= self.limits.tpm:
                break
            requests -= 1
            tokens -= used
            wait = ts + WINDOW_S - now + 0.001  # clear float rounding at the window edge
        return wait


def _totals(db: sqlite3.Connection, since: float) -> tuple[int, int]:
    return db.execute(
        "SELECT COUNT(*), COALESCE(SUM(tokens), 0) FROM requests WHERE ts >= ?", (since,)
    ).fetchone()


def _blocked_until(db: sqlite3.Connection) -> float:
    return db.execute("SELECT COALESCE(MAX(until), 0) FROM blocks").fetchone()[0]
