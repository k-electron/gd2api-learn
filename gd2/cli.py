"""gd2 learn | data | plan | eval | shop | repeat | report | quota"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from . import MODEL
from .client import ApiError, AuthError, Client
from .quota import Quota, QuotaExceeded


def make_client(args):
    if getattr(args, "mock", False):
        from .mock import mock_client

        return mock_client()
    return Client(model=getattr(args, "model", MODEL))


def cmd_learn(args):
    from .lessons import LESSONS, run_lesson

    if args.lesson is None:
        for n, mod in LESSONS.items():
            print(f"{n:>2}  {mod.TITLE}  ({mod.COST})")
        print("\nRun one with: gd2 learn 1")
        return
    run_lesson(args.lesson, make_client(args), pause=not args.no_pause)


def cmd_data(args):
    from .suites import main

    main()


def cmd_plan(args):
    from .run import load

    show_plan(load(args.suite, args.limit), args.model)


def show_plan(items, model):
    from .run import plan

    p = plan(items, model)
    limits = Quota().limits
    minutes = max(p["requests"] / limits.rpm, p["est_tokens"] / limits.tpm)
    print(f"requests    {p['requests']:>9,}  ({p['requests'] / limits.rpd:.0%} of our daily cap {limits.rpd:,})")
    print(f"est. tokens {p['est_tokens']:>9,}  (overestimated on purpose)")
    print(f"time        ~{minutes:.0f} min at {limits.rpm} requests and {limits.tpm:,} tokens per minute")


def cmd_eval(args):
    from .run import load, run

    items = load(args.suite, args.limit)
    out = run(make_client(args), items, fresh=args.fresh)
    print(f"\nreport: {out / 'report.md'}")


def _seconds(text):
    from .shop.live import seconds

    try:
        return seconds(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError(e) from None


def cmd_shop(args):
    """The simulated shop. See docs/shop-spec.md."""
    if args.action == "build":
        from .shop.simulate import main as build

        return build()

    from .shop import live

    if args.action in ("report", "watch") and args.run_dir is None:
        raise SystemExit(f"gd2 shop {args.action} needs --run-dir")
    if args.past_run and args.action != "report":
        raise SystemExit("--past-run goes with gd2 shop report")
    if args.past and args.condition:
        raise SystemExit("--past always asks the `full` request; leave --condition out")
    if args.action == "watch" and args.to is None:
        raise SystemExit("gd2 shop watch needs --to")
    if args.action in ("report", "watch") and (summary := live.past_summary(args.run_dir)):
        if args.past_run:
            raise SystemExit("--run-dir and --past-run are swapped: --run-dir takes the run on the test orders")
        return print(summary)
    if args.action == "watch":
        return live.watch(args.run_dir, args.every, args.to)
    if args.action == "plan":
        items = live.past_requests(args.limit) if args.past else live.requests(args.condition, args.limit)
        return show_plan(items, MODEL)

    from .shop.score import write_shop_report

    if args.action == "eval":
        if args.run_dir and (args.condition or args.past or args.limit is not None):
            raise SystemExit("--run-dir continues a run with its own --condition, --past and --limit; leave them out")
        args.run_dir = live.evaluate(
            make_client(args), run_dir=args.run_dir, conditions=args.condition, limit=args.limit, past=args.past)
        if summary := live.past_summary(args.run_dir):
            return print(f"\n{summary}")
    report = write_shop_report(args.run_dir, past_run=args.past_run)
    if args.past_run and (gbm := json.loads(report.with_suffix(".json").read_text(encoding="utf-8"))["gbm"])["status"] == "waiting":
        print(f"No comparison with a GBM yet: {gbm['why']}. Give --past-run again once that has changed.")
    print(f"\nreport: {report}")


def cmd_repeat(args):
    """Send identical requests twice, bypassing the cache, and compare the answers."""
    from .metrics import determinism
    from .run import load

    client = make_client(args)
    items = load(args.suite, args.limit)
    with ThreadPoolExecutor(4) as pool:  # list() finishes pass 1 before pass 2 starts
        a, b = (list(pool.map(partial(client.ask, fresh=True, repeat=r), items)) for r in (1, 2))
    if client.mock:
        print("MOCK: these numbers are made up")
    print(json.dumps(determinism(a, b), indent=2))


def cmd_report(args):
    from .shop.live import past_summary

    if summary := past_summary(args.run_dir):
        return print(summary)
    if args.run_dir.resolve().name.startswith(("live-shop-", "mock-shop-")):
        from .shop.score import write_shop_report as write_report
    else:
        from .report import write_report

    write_report(args.run_dir)
    print(args.run_dir / "report.md")


def cmd_quota(args):
    print(json.dumps(Quota().usage(), indent=2))
    print("Counts only requests sent from this machine. Google counts per project.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="gd2", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help, *, suites=False, mock=False):
        s = sub.add_parser(name, help=help)
        s.set_defaults(fn=fn)
        if suites:
            s.add_argument("suite", nargs="*", help="suite names (default: all)")
            s.add_argument("--limit", type=int, help="first N items of each suite")
            # The free-tier limits in quota.py are only documented for these two.
            s.add_argument("--model", default=MODEL, choices=[MODEL, "gemini-decision-1"])
        if mock:
            s.add_argument("--mock", action="store_true", help="offline, made-up answers")
        return s

    s = add("learn", cmd_learn, "guided lessons", mock=True)
    s.add_argument("lesson", type=int, nargs="?")
    s.add_argument("--no-pause", action="store_true")
    add("data", cmd_data, "regenerate the synthetic datasets")
    add("plan", cmd_plan, "what an eval would cost; sends nothing", suites=True)
    s = add("eval", cmd_eval, "run suites and write a report", suites=True, mock=True)
    s.add_argument("--fresh", action="store_true", help="ignore cached answers")
    s = add("shop", cmd_shop, "simulated shop: will this order come back?", mock=True)
    s.add_argument("action", choices=["build", "plan", "eval", "report", "watch"])
    s.add_argument("--condition", action="append", help="no_history, product_only, raw, full, raw_stats, raw_xml or persona; repeatable")
    s.add_argument("--past", action="store_true", help="plan, eval: ask about 3,000 past purchases instead of the test orders")
    s.add_argument("--limit", type=int, help="first N requests of each condition, or of --past")
    s.add_argument("--run-dir", type=Path, help="run folder: eval continues it, report and watch read it, finished or not")
    s.add_argument("--past-run", type=Path, help="report: finished run on past purchases; adds the comparison with a GBM, to later reports too")
    s.add_argument("--every", type=_seconds, default="15m", help="watch: time between reports, such as 90s, 15m or 1h (default: %(default)s)")
    s.add_argument("--to", type=Path, help="watch: folder that gets report.json as results.json")
    add("repeat", cmd_repeat, "are identical requests answered identically?", suites=True, mock=True)
    s = add("report", cmd_report, "rebuild a report from saved results; sends nothing")
    s.add_argument("run_dir", type=Path)
    add("quota", cmd_quota, "usage so far on this machine")

    args = p.parse_args(argv)
    try:
        args.fn(args)
    except (ApiError, AuthError, QuotaExceeded) as e:
        raise SystemExit(f"{type(e).__name__}: {e}")
    except KeyboardInterrupt:
        raise SystemExit(130) from None
