"""Requests about past purchases: what the store knew at the moment of each, and nothing newer. Nothing here is sent."""

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta

import httpx
import pytest
from test_shop_wall import (
    drop_later_launches, read_tables, shelf_grows_later, successors_later, with_other_future, withdrawn_later, without_future,
)  # fmt: skip

from gd2 import cli
from gd2 import run as run_module
from gd2.client import Client
from gd2.quota import Quota
from gd2.shop import baselines, live, score, view

FIRST_CHECKOUT = datetime(2026, 9, 2, 12, 6, 55)
CASES = range(8)


@pytest.fixture(scope="module")
def tables():
    """The raw rows of the real store. Tests must not change them."""
    return read_tables(view.STORE_DIR)


@pytest.fixture(scope="module")
def past():
    return live.past_requests()


@pytest.fixture(scope="module")
def lines(tables):
    """Order line key -> (order, line), from the raw rows."""
    return {f"{o['order_id']}/{x['line_id']}": (o, x) for o in tables["orders"] for x in o["lines"]}


def text(item):
    return json.dumps([item.id, item.input, item.questions, item.meta], ensure_ascii=False)


def content(item):
    return json.loads(item.input)


# --- which lines, and in what order ------------------------------------------------------------


def test_settled_lines_of_the_last_year(past, lines):
    keys = [i.meta["order_line"] for i in past]
    assert len(set(keys)) == len({i.id for i in past}) == 3000
    first, last = FIRST_CHECKOUT - timedelta(days=365), FIRST_CHECKOUT - timedelta(days=30)
    eligible = {k for k, (o, _) in lines.items() if first <= datetime.fromisoformat(o["ordered_at"]) <= last}
    assert len(eligible) == 4059 and set(keys) < eligible


def test_answers_can_be_matched_to_the_lines_of_the_baselines(past, lines):
    known = {x.key: x for x in baselines.lines_of(view.load_store())[0]}
    for item in past:
        x, (order, line) = known[item.meta["order_line"]], lines[item.meta["order_line"]]
        assert (x.customer, x.price, x.at) == (order["customer_id"], line["unit_price"], datetime.fromisoformat(order["ordered_at"]))
        assert content(item)["new_order"]["title"] == x.product["title"] and content(item)["today"] == order["ordered_at"][:10]


def test_the_choice_and_its_order_ignore_outcomes(past, tables):
    """Without any returns on record, the same lines are drawn in the same order."""
    store = view.make_store(tables | {"returns": []})
    pairs = sorted(live.past_lines(store), key=lambda p: live._shuffled(view.line_key(*p), live.PAST_SEED))[:3000]
    assert [view.line_key(*p) for p in pairs] == [i.meta["order_line"] for i in past]


def test_the_same_every_time_and_a_limit_takes_the_first(past):
    assert [text(i) for i in live.past_requests(40)] == [text(i) for i in past[:40]]


def test_any_first_part_is_a_random_sample(past, tables, lines):
    back = {f"{r['order_id']}/{r['line_id']}" for r in tables["returns"]}
    facts = [(i.meta["order_line"] in back, lines[i.meta["order_line"]][0]["ordered_at"] < "2026-03", "size" in content(i)["new_order"])
             for i in past]
    for n in (500, 1000, 2000):
        for part, whole in zip(zip(*facts[:n]), zip(*facts)):
            p = sum(whole) / 3000
            assert abs(sum(part) / n - p) < 3 * (p * (1 - p) * (1 / n - 1 / 3000)) ** 0.5  # drawn without replacement


# --- the same request as a test order gets -------------------------------------------------------


def test_worded_like_a_full_request(past):
    full = view.build(view.load_store(), "full")
    shapes = lambda items: {(tuple(content(i)), json.dumps(i.questions)) for i in items}  # noqa: E731
    assert shapes(past) <= shapes(full)
    keys = lambda items, *path: {k for i in items for k in _at(content(i), path)}  # noqa: E731
    for path in ((), ("new_order",), ("product_stats",), ("product_stats", "this_product"), ("customer",), ("customer_stats",),
                 ("customer_stats", "all_categories"), ("customer_stats", "price")):  # fmt: skip
        assert keys(past, *path) <= keys(full, *path), path
    for item in past:
        assert item.suite == "shop_past" and re.fullmatch(r"past-[0-9a-f]{12}", item.id)  # others start with their condition
        assert item.expected == {} and set(item.meta) == {"order_line", "condition"} and item.meta["condition"] == "full"


def _at(node, path):
    for key in path:
        node = node[key]
    return node


def test_a_checkout_put_in_as_a_past_order_gives_its_own_request():
    """The two ways to a request are one: only the ID and meta differ."""
    store = view.load_store()
    checkouts = {c["checkout_id"]: c for c in store.checkouts}
    for item in view.build(store, "full")[::30]:
        c = checkouts[item.meta["checkout_id"]]
        order = {k: c[k] for k in ("customer_id", "gift_option", "ship_to")} | {"order_id": "O1", "ordered_at": c["as_of"]}
        same = view.build_past(store, order, c["line"] | {"line_id": "L1"})
        assert (same.input, same.questions) == (item.input, item.questions)


# --- nothing from that moment or later -------------------------------------------------------------


def test_every_request_counts_only_what_came_before(past, tables, lines):
    """All 3,000: the ledger ends before the order, so the order and its other lines are out."""
    back = {(r["order_id"], r["line_id"]): r["returned_at"] for r in tables["returns"]}
    ledgers = defaultdict(list)
    for o in tables["orders"]:
        ledgers[o["customer_id"]].append(o)
    siblings = 0
    for item in past:
        order, _ = lines[item.meta["order_line"]]
        now, shown = order["ordered_at"], content(item)
        before = [o for o in ledgers[order["customer_id"]] if o["ordered_at"] < now]
        assert order not in before
        siblings += len(order["lines"]) > 1
        stats = shown["customer_stats"]["all_categories"]
        assert (stats["orders"], stats["lines"]) == (len(before), sum(len(o["lines"]) for o in before))
        assert stats["returned_lines"] == sum(back.get((o["order_id"], x["line_id"]), now) < now for o in before for x in o["lines"])
        earlier = shown.get("earlier_orders", {"orders": 0, "lines": 0})
        listed = shown["order_history"]
        assert earlier["orders"] + len(listed) == len(before)
        assert earlier["lines"] + sum(len(o["lines"]) for o in listed) == stats["lines"]
        assert Counter(o["date"] for o in listed) == Counter(sorted(o["ordered_at"][:10] for o in before)[earlier["orders"]:])
        assert shown["product_stats"]["covers"]["to"] < now[:7]
        assert shown["product_stats"]["this_product"]["days_since_launch"] >= 0
        assert max(re.findall(r"\b20\d\d-\d\d-\d\d\b", item.input)) <= now[:10] == shown["today"]
        assert not re.search(rf"{order['order_id']}|{order['customer_id']}|past-|order_line", item.input)
    assert siblings > 500


@pytest.fixture(scope="module")
def cases(past, tables, lines):
    """Lines spread over the sample, all with other lines in their order: half came back, half did not."""
    back = {f"{r['order_id']}/{r['line_id']}" for r in tables["returns"]}
    many = [i for i in past if len(lines[i.meta["order_line"]][0]["lines"]) > 1]
    returned, kept = ([i for i in many if (i.meta["order_line"] in back) is side] for side in (True, False))
    return [group[n * len(group) // 4] for n in range(4) for group in (returned, kept)]


def rebuilt(tables, order, line):
    return text(view.build_past(view.make_store(tables), order, line))


@pytest.mark.parametrize("n", CASES)
def test_its_own_return_changes_nothing(cases, tables, lines, n):
    item = cases[n]
    order, line = lines[item.meta["order_line"]]
    mine = lambda r: (r["order_id"], r["line_id"]) == (order["order_id"], line["line_id"])  # noqa: E731
    others = [r for r in tables["returns"] if not mine(r)]
    assert (len(others) < len(tables["returns"])) == (n % 2 == 0)
    at_once = {"order_id": order["order_id"], "line_id": line["line_id"], "returned_at": order["ordered_at"], "reason": "defective"}
    for returns in (others, [*others, at_once]):
        assert rebuilt(tables | {"returns": returns}, order, line) == text(item)


@pytest.mark.parametrize("n", CASES)
def test_the_future_changes_nothing(cases, tables, lines, n):
    """No later order, return, sale or launch, nor the order itself; then a very different future."""
    item = cases[n]
    order, line = lines[item.meta["order_line"]]
    now = order["ordered_at"]
    asked = {"customer_id": order["customer_id"], "line": {k: v for k, v in line.items() if k != "line_id"}, "as_of": now,
             "checkout_id": "K", "gift_option": False, "ship_to": "home"}  # fmt: skip
    gone = without_future(tables | {"checkouts": [asked]}, now)
    assert order not in gone["orders"] and len(gone["orders"]) < len(tables["orders"])
    other = with_other_future(tables | {"checkouts": [asked]}, order["customer_id"], now)
    catalogue = gone | {t: [dict(r) for r in gone[t]] for t in ("products", "product_months")}
    [drop_later_launches, withdrawn_later, successors_later, shelf_grows_later][n // 2](catalogue, now)
    for changed in (gone, other, catalogue):
        assert rebuilt(changed, order, line) == text(item)


def test_the_past_does_change_it(cases, tables, lines):
    """The tests above are not vacuous: an earlier return of the same customer shows."""
    item = cases[0]
    order, line = lines[item.meta["order_line"]]
    earlier = {o["order_id"] for o in tables["orders"] if o["customer_id"] == order["customer_id"] and o["ordered_at"] < order["ordered_at"]}
    returns = [r for r in tables["returns"] if r["order_id"] not in earlier]
    assert len(returns) < len(tables["returns"]) and rebuilt(tables | {"returns": returns}, order, line) != text(item)


# --- the run ----------------------------------------------------------------------------------------


def client(tmp_path, name, allowed=10**9):
    """Answers `allowed` requests and then refuses the key."""
    sent = []

    def handler(request):
        sent.append(1)
        if len(sent) > allowed:
            return httpx.Response(401, json={"error": {"message": "no"}})
        asked = json.loads(request.content)["questions"]
        answers = {k: {"type": "noul", "noul": 0.5, "confidence": 0.5} if q["type"] == "noul" else
                   {"type": "score", "score": 1.0, "confidence": 1, "probabilities": {"1": 1.0}} for k, q in asked.items()}  # fmt: skip
        return httpx.Response(200, json={"answers": answers, "usage": {"total_input_tokens": 9}})

    slept = []
    quota = Quota(tmp_path / f"{name}.sqlite", clock=lambda: 1.8e9 + sum(slept), sleep=slept.append)
    return Client(quota, tmp_path / name, transport=httpx.MockTransport(handler))


def test_a_stopped_run_continues_in_its_folder(tmp_path, monkeypatch, past, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(run_module, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(score, "write_shop_report", lambda *_: pytest.fail("no report for past purchases"))
    clients = iter([client(tmp_path, "a", 10), client(tmp_path, "b")])
    monkeypatch.setattr(cli, "make_client", lambda args: next(clients))
    cli.main(["shop", "eval", "--past", "--limit", "30"])
    (out,) = (tmp_path / "runs").iterdir()
    assert re.fullmatch(r"live-shop-past-\d{8}-\d{6}", out.name)
    meta = json.loads((out / "meta.json").read_text())
    assert (meta["answered"], meta["planned_items"], meta["finished"], meta["past"], meta["limit"]) == (10, 30, None, True, 30)
    cli.main(["shop", "report", "--run-dir", str(out)])
    assert "10 of 30 answered" in capsys.readouterr().out
    cli.main(["shop", "eval", "--run-dir", str(out)])
    meta = json.loads((out / "meta.json").read_text())
    results = run_module.read_answers(out / "results.jsonl")
    assert meta["finished"] and sorted(r.item_id for r in results) == sorted(i.id for i in past[:30])
    capsys.readouterr()
    for args in (["shop", "report", "--run-dir"], ["shop", "watch", "--to", str(tmp_path / "site"), "--run-dir"], ["report"]):
        cli.main([*args, str(out)])
        assert "30 of 30 answered" in capsys.readouterr().out
    assert sorted(p.name for p in out.iterdir()) == ["meta.json", "results.jsonl"] and not (tmp_path / "site").exists()
    assert [text(i) for i in live.items_of(out, meta)] == [text(i) for i in past[:30]]


def test_command_line_refuses_unclear_requests(tmp_path):
    for args, why in ((["plan", "--past", "--condition", "raw"], "leave --condition out"),
                      (["eval", "--mock", "--past", "--run-dir", str(tmp_path)], "leave them out")):  # fmt: skip
        with pytest.raises(SystemExit, match=why):
            cli.main(["shop", *args])


def test_the_run_on_the_test_orders_is_still_the_same():
    """The hash in meta.json of the finished live run."""
    want = "a6394831eb79ca8f3c55d3b6ede6cc967f25f13f87f07ece741be668fc39edc1"
    assert run_module.requests_hash(live.requests(), "gemini-decision-2") == want
