"""Send items through the client and save everything needed to rebuild the report.

`run` is for the suites: one pass, saved at the end. `stream` is for the shop, whose full run takes hours: each
answer is on disk as soon as it arrives, and the same folder can be picked up again after any kind of stop.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import signal
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable, Iterator

from .client import AuthError, cache_key, estimate_tokens
from .quota import QuotaExceeded
from .report import write_report
from .schema import DATA_DIR, RUNS_DIR, Item, Result, read_items, write_jsonl

FAILURES_IN_A_ROW = 20  # an outage: stop, instead of spending the day's requests on it


def load(suites: list[str] | None, limit: int | None = None) -> list[Item]:
    """Load suites from data/. `limit` keeps the first N items of each suite."""
    available = {p.stem: p for p in sorted(DATA_DIR.glob("*.jsonl"))}
    names = list(dict.fromkeys(suites or available))  # a suite named twice runs once
    if unknown := set(names) - set(available):
        raise SystemExit(f"unknown suite(s) {sorted(unknown)}; have {list(available)}")
    return [item for name in names for item in read_items(available[name])[:limit]]


def plan(items: list[Item], model: str) -> dict[str, int]:
    """Worst-case cost: assumes nothing is served from cache."""
    return {
        "requests": len(items),
        "est_tokens": sum(estimate_tokens(i.request(model)) for i in items),
    }


def new_folder(client, name: str = "") -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    return RUNS_DIR / f"{'mock' if client.mock else 'live'}-{name}{stamp}"


def _ask_all(
    client, items: list[Item], keep: Callable[[int, Result], None], *,
    fresh: bool = False, repeat: int = 0, workers: int = 4, before: int = 0,
) -> BaseException | None:
    """Ask in order, handing each result to `keep` in the thread that got it. Returns what stopped it, if anything."""

    def one(n: int, item: Item) -> None:
        keep(n, client.ask(item, fresh=fresh, repeat=repeat))

    failure: BaseException | None = None
    pool = ThreadPoolExecutor(workers)
    futures = [pool.submit(one, n, i) for n, i in enumerate(items)]
    total = before + len(items)
    try:
        for done, future in enumerate(as_completed(futures), before + 1):
            future.result()
            if done % 50 == 0 or done == total:
                print(f"  {done}/{total}", flush=True)
    except BaseException as e:  # Ctrl-C too: never keep sending after a stop
        failure = e
    # Requests already in flight finish during the shutdown, and `keep` gets their answers.
    pool.shutdown(wait=True, cancel_futures=True)
    return failure


def _reason(failure: BaseException | None) -> str | None:
    return f"{type(failure).__name__}: {failure}" if failure else None


def _tokens(r: Result) -> int:
    return ((r.response or {}).get("usage") or {}).get("total_input_tokens") or 0


def run(client, items: list[Item], *, fresh: bool = False, repeat: int = 0, workers: int = 4) -> Path:
    started = time.time()
    out = new_folder(client)
    out.mkdir(parents=True, exist_ok=True)

    sent_before = client.sent
    done: dict[int, Result] = {}
    failure = _ask_all(client, items, done.__setitem__, fresh=fresh, repeat=repeat, workers=workers)
    results = [done[n] for n in sorted(done)]
    stopped = _reason(failure)

    live = [r for r in results if not r.cached]
    meta = {
        "model": client.model,
        "mock": client.mock,
        "started": started,
        "finished": time.time(),
        "suites": list(Counter(i.suite for i in items)),
        "planned_items": len(items),
        "stopped_early": stopped,
        "requests_sent": client.sent - sent_before,
        "answers_from_cache": len(results) - len(live),
        "input_tokens": sum(map(_tokens, live)),
    }
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    write_report(out)
    if stopped:
        print(f"\nSTOPPED EARLY after {len(results)}/{len(items)} items. {stopped}")
        print(f"Saved to {out}. Run the same command again to resume; answers so far are cached.")
    if failure and not isinstance(failure, (AuthError, QuotaExceeded)):
        raise failure
    return out


# --- runs that are saved answer by answer, and can be picked up again --------------------------


class Outage(Exception):
    """Many requests failed in a row."""


def write_atomic(path: Path, text: str) -> None:
    """Readers see the old file or the new one, never a part."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def answered(r: Result) -> bool:
    return bool(r.response) and not r.error


def read_answers(path: Path) -> list[Result]:
    """Results so far. The last line may be cut off, because its writer was killed or is still writing."""
    lines = path.read_bytes().split(b"\n") if path.exists() else []
    out = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            out.append(Result(**json.loads(line)))
        except ValueError:
            if n < len(lines):
                raise ValueError(f"{path}: line {n} is damaged") from None
    return out


def requests_hash(items: list[Item], model: str) -> str:
    """Identifies a set of requests, whatever their order."""
    lines = sorted(f"{i.id} {cache_key(i.request(model))}\n" for i in items)
    return hashlib.sha256("".join(lines).encode()).hexdigest()


class Journal:
    """The only writer of a run folder: appends each result to results.jsonl and keeps meta.json current."""

    def __init__(self, out: Path, client, items: list[Item], recipe: dict[str, Any]):
        self.out, self.client = out, client
        out.mkdir(parents=True, exist_ok=True)
        self.file = (out / "results.jsonl").open("a+b")
        try:
            fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SystemExit(f"another process is writing to {out}") from None
        meta, identity = out / "meta.json", requests_hash(items, client.model)
        old = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {}
        if old and (old.get("requests_hash"), old.get("mock")) != (identity, client.mock):
            raise SystemExit(
                f"{out} cannot be continued: its answers belong to other requests. The shop data, the code that "
                "words the requests, or --mock has changed since. Start a new run, or check out the commit it came from."
            )
        self._mend()
        self.lock, self.failed_in_a_row, self.sent_before = threading.Lock(), 0, client.sent
        self.good: set[str] = set()
        self.bad: set[str] = set()
        self.meta = {
            "model": client.model, "mock": client.mock, "started": time.time(), "updated": None, "finished": None,
            "suites": list(Counter(i.suite for i in items)), "planned_items": len(items), "answered": 0, "errors": 0,
            "stopped_early": None, "requests_sent": 0, "answers_from_cache": 0, "input_tokens": 0,
            "requests_hash": identity, **recipe,
        } | {k: old[k] for k in ("started", "updated", "finished") if k in old}
        sent = 0
        for r in read_answers(out / "results.jsonl"):
            self._count(r)
            sent += not r.cached
        self.sent_earlier = max(sent, old.get("requests_sent", 0))  # meta.json may be a moment older

    def _mend(self) -> None:
        """Give the file a clean end, so that the next line starts on its own."""
        self.file.seek(0)
        data = self.file.read()
        whole = data.rfind(b"\n") + 1
        if whole < len(data):
            try:
                json.loads(data[whole:])
                self.file.write(b"\n")
            except ValueError:
                self.file.truncate(whole)
            self.file.flush()

    def _count(self, r: Result) -> None:
        (self.good if answered(r) else self.bad).add(r.item_id)
        self.bad -= self.good
        self.meta["answers_from_cache"] += r.cached
        self.meta["input_tokens"] += 0 if r.cached else _tokens(r)

    def add(self, _: int, r: Result) -> None:
        with self.lock:
            self.file.write(json.dumps(asdict(r), ensure_ascii=False).encode() + b"\n")
            self.file.flush()
            self._count(r)
            self.meta["updated"] = time.time()
            self.save()
            if answered(r):
                self.failed_in_a_row = 0
            elif r.status != 400:  # which is about that one request, such as a safety block
                self.failed_in_a_row += 1
            if self.failed_in_a_row >= FAILURES_IN_A_ROW:
                raise Outage(f"{self.failed_in_a_row} requests failed in a row, the last with: {r.error}")

    def save(self, **more: Any) -> None:
        self.meta |= {
            "answered": len(self.good), "errors": len(self.bad),
            "requests_sent": self.sent_earlier + self.client.sent - self.sent_before, **more,
        }
        write_atomic(self.out / "meta.json", json.dumps(self.meta, indent=2) + "\n")


@contextmanager
def _sigterm_as_interrupt() -> Iterator[None]:
    if threading.current_thread() is not threading.main_thread():
        yield
        return

    def stop(*_: Any) -> None:
        raise KeyboardInterrupt("SIGTERM")

    before = signal.signal(signal.SIGTERM, stop)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, before)


def stream(client, items: list[Item], out: Path, recipe: dict[str, Any], *, workers: int = 4) -> None:
    """Ask for every item that `out` holds no answer to yet, retrying the failed ones.

    `recipe` goes into meta.json and must be enough to build the same items again. Raises KeyboardInterrupt
    when stopped by hand or by SIGTERM; other stops are recorded in meta.json and printed.
    """
    with _sigterm_as_interrupt():
        journal = Journal(out, client, items, recipe)
        with journal.file:
            todo = [i for i in items if i.id not in journal.good]
            if not todo and journal.meta["finished"]:
                return print(f"Nothing left to ask: {out} is complete.")
            journal.save(finished=None)
            print(f"{out}: {len(items) - len(todo)} of {len(items)} answered, {len(todo)} to go", flush=True)
            failure = _ask_all(client, todo, journal.add, workers=workers, before=len(items) - len(todo))
            journal.save(finished=None if failure else time.time(), stopped_early=_reason(failure))
    if failure:
        print(f"\nSTOPPED EARLY with {len(journal.good)}/{len(items)} answered. {_reason(failure)}")
        print(f"Continue with: gd2 shop eval --run-dir {out}{' --mock' if client.mock else ''}")
    elif journal.bad:
        print(f"{len(journal.bad)} requests failed. The same command with --run-dir {out} asks them again.")
    if failure and not isinstance(failure, (AuthError, QuotaExceeded, Outage)):
        raise failure
