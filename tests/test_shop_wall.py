"""The wall between what the shop simulation knows and what the model is shown.

Runs on a small hand-written store, and on the generated one when it exists.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from gd2.client import estimate_tokens
from gd2.schema import ROOT, validate
from gd2.shop.view import (
    CONDITIONS, SAMPLE, STORE_DIR, TOKEN_LIMIT, VISIBLE_LINES, build, first_visible, history, load_store, make_store, to_json,
    to_xml, visible_orders,
)  # fmt: skip

TABLES = ("products", "customers", "orders", "returns", "checkouts", "product_months")
REAL_STORE = all((STORE_DIR / f"{t}.jsonl").exists() for t in TABLES)
SHOP_DIR = STORE_DIR.parent
TRUTH, PERSONAS = SHOP_DIR / "hidden" / "truth.jsonl", sorted((SHOP_DIR / "source").glob("personas_*.jsonl"))


# --- a small store ---------------------------------------------------------------------------


def product(sku, title, category, subcategory, price, listed_on="2021-01-05", replaces=None, ended=None, **attributes):
    return {"sku": sku, "title": title, "brand": "Velora", "category": category, "subcategory": subcategory,
            "price": price, "listed_on": listed_on, "attributes": attributes, "predecessor_sku": replaces,
            "discontinued_on": ended}  # fmt: skip


def month(sku, name, sold, returned_by_month=None, **reasons):
    returned = returned_by_month or {}
    return {"sku": sku, "month": name, "units_sold": sold, "units_returned": sum(returned.values()),
            "reasons": reasons, "returned_by_month": returned}  # fmt: skip


def line(line_id, sku, price, size=None, qty=1, discount=0):
    return {"line_id": line_id, "sku": sku, "size": size, "qty": qty, "unit_price": price, "discount_pct": discount}


def order(order_id, customer_id, ordered_at, *lines, gift=False, ship_to="home"):
    return {"order_id": order_id, "customer_id": customer_id, "ordered_at": ordered_at, "gift_option": gift,
            "ship_to": ship_to, "lines": list(lines)}  # fmt: skip


def checkout(checkout_id, customer_id, as_of, sku, price, size=None):
    item = {k: v for k, v in line("", sku, price, size).items() if k != "line_id"}
    return {"checkout_id": checkout_id, "customer_id": customer_id, "as_of": as_of, "gift_option": False,
            "ship_to": "home", "line": item}  # fmt: skip


SHOE, BOOT, PAN, SHIRT = "SPRT-RUNN-VELO-0142", "SPRT-HIKE-VELO-0077", "HOME-COOK-VELO-0009", "SPRT-TOPS-VELO-0301"
AS_OF = "2026-10-01"
SHOE2, SHOE3 = "SPRT-RUNN-VELO-0555", "SPRT-RUNN-VELO-0812"  # later versions of SHOE; the third has no sales yet


def small_tables():
    return {
        "products": [
            product(SHOE, "Road running shoe", "Sport", "Running", 90.0, ended="2026-08-31", colour="blue",
                    sizes=["38", "39", "40"]),
            product(BOOT, "Trail boot & gaiter", "Sport", "Hiking", 140.0, sizes=["39", "40"]),
            product(SHOE2, "Road running shoe V2", "Sport", "Running", 95.0, "2026-05-20", SHOE, sizes=["39"]),
            product(SHOE3, "Road running shoe V3", "Sport", "Running", 99.0, "2026-09-25", SHOE2, sizes=["39"]),
            product(PAN, "Cast-iron pan", "Home", "Cookware", 40.0, material="iron"),
            product(SHIRT, "Training top", "Sport", "Tops", 25.0, sizes=["S", "M"]),
        ],
        "customers": [
            {"customer_id": c, "account_opened": "2022-03-01", "region": "West", "loyalty_tier": "none",
             "marketing_opt_in": True} for c in ("c7f", "c2a", "c9e")
        ],  # fmt: skip
        "orders": [
            order("o3", "c7f", "2026-09-20", line("l1", SHOE + "-40", 85.0, "40", discount=5), line("l2", PAN, 40.0)),
            order("o1", "c7f", "2023-05-02", line("l1", SHOE + "-39", 90.0, "39"), line("l2", SHIRT + "-M", 25.0, "M")),
            order("o2", "c7f", "2024-12-11", line("l1", PAN, 40.0, qty=2), gift=True, ship_to="other"),
            order("o4", "c7f", AS_OF, line("l1", BOOT + "-39", 140.0, "39")),
            order("o5", "c2a", "2025-01-15", line("l1", SHOE + "-38", 90.0, "38")),
            order("o6", "c2a", "2026-11-02", line("l1", SHOE + "-38", 90.0, "38")),
            order("o7", "c9e", "2025-06-01", *(line(f"l{i}", SHOE + "-39", 88.0, "39") for i in range(4))),
        ],
        "returns": [
            {"order_id": "o1", "line_id": "l1", "returned_at": "2023-05-12", "reason": "too_small"},
            {"order_id": "o3", "line_id": "l1", "returned_at": "2026-10-04", "reason": "too_large"},
            {"order_id": "o5", "line_id": "l1", "returned_at": "2025-01-20", "reason": "changed_mind"},
        ],
        "checkouts": [
            checkout("k81", "c7f", AS_OF, SHOE + "-39", 90.0, "39"),
            checkout("k17", "c7f", AS_OF, BOOT + "-40", 140.0, "40"),
            checkout("k44", "c2a", "2026-09-05", PAN, 40.0),
            checkout("k90", "c2a", "2026-09-05", SHIRT + "-S", 25.0, "S"),
            checkout("k03", "c9e", "2025-05-01", SHOE + "-39", 90.0, "39"),
            checkout("k65", "c9e", "2025-05-01", PAN, 40.0),
            checkout("k22", "c7f", AS_OF, SHOE2 + "-39", 95.0, "39"),
            checkout("k38", "c7f", AS_OF, SHOE3 + "-39", 99.0, "39"),
        ],
        "product_months": [
            month(SHOE, "2024-06", 100, {"2024-06": 4, "2024-07": 6}, too_small=7, defective=3),
            month(SHOE, "2024-01", 50, {"2024-02": 3, "2024-03": 2}, too_small=5),  # sold 31 January
            month(SHOE, "2026-09", 8, {"2026-09": 1, "2026-10": 2}, changed_mind=3),
            month(SHOE2, "2026-06", 20, {"2026-06": 1, "2026-07": 1}, defective=2),
            month(SHOE2, "2026-08", 30, {"2026-09": 9, "2026-10": 1}, too_small=10),  # rated, but its reasons are open
            month(SHOE2, "2026-09", 40, {"2026-09": 3, "2026-10": 9}, too_small=12),
            month(SHOE2, "2026-10", 60, {"2026-10": 30}, too_small=30),
            *(month(sku, "2023-03", 200, {"2023-04": n}, defective=n) for sku, n in ((BOOT, 20), (PAN, 2), (SHIRT, 60))),
        ],
    }


HEAVY = [("2022-04-01", 7), ("2022-08-01", 3), ("2023-02-01", 10), ("2025-03-01", 45), ("2026-06-01", 50)]


def heavy_tables():
    """The small store, plus a customer whose ledger is too long to list. Only their first order has a SHOE."""
    t = small_tables()
    t["customers"].append(t["customers"][0] | {"customer_id": "c5h"})
    for n, (at, count) in enumerate([*HEAVY, (AS_OF, 60)]):
        lines = [line(f"l{i}", SHOE + "-39", 90.0, "39") if n == i == 0 else line(f"l{i}", PAN, 40.0) for i in range(count)]
        t["orders"].append(order(f"h{n}", "c5h", at, *lines))
    t["returns"].append({"order_id": "h0", "line_id": "l0", "returned_at": "2022-04-09", "reason": "too_small"})
    t["checkouts"] += [checkout("k71", "c5h", AS_OF, SHOE2 + "-39", 95.0, "39"), checkout("k29", "c5h", AS_OF, PAN, 40.0)]
    return t


def write_tables(path, tables):
    path.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        (path / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def read(path):
    return [json.loads(t) for t in path.read_text(encoding="utf-8").splitlines() if t.strip()]


def read_tables(path):
    return {t: read(path / f"{t}.jsonl") for t in TABLES}


def small_store(tmp_path, tables=None):
    return load_store(write_tables(tmp_path / "store", tables or small_tables()))


@pytest.fixture(scope="module", params=["small", pytest.param("real", marks=pytest.mark.skipif(
    not REAL_STORE, reason="data/shop/store has not been generated"))])  # fmt: skip
def world(request, tmp_path_factory):
    """(store directory, its items by condition)"""
    path = STORE_DIR
    if request.param == "small":
        path = write_tables(tmp_path_factory.mktemp("shop") / "store", heavy_tables())
    store = load_store(path)
    return path, {c: build(store, c) for c in CONDITIONS}


@pytest.fixture(scope="module")
def tables(world):
    """The raw rows of the same store. Tests must not change them."""
    return read_tables(world[0])


# Slow checks run on six customers spread over the store, one test each, so that workers share them.
SIXTHS = pytest.mark.parametrize("sixth", range(6))


def request_text(item):
    return json.dumps([item.input, item.questions], ensure_ascii=False)


def content(item):
    return json.loads(item.input)


# --- 1 and 4: only store/ is needed, and nothing in hidden/ matters -------------------------------

SEALED_BUILD = """
import hashlib, json, sys
from pathlib import Path

class Blocker:
    def find_spec(self, name, path=None, target=None):
        if name.startswith("gd2.shop.") and name != "gd2.shop.view":
            raise ImportError("wall: " + name)

def no_peeking(event, args):
    if event in ("open", "os.listdir", "os.scandir") and {"hidden", "source"} & set(Path(str(args[0])).parts):
        raise PermissionError("wall: " + str(args[0]))

sys.meta_path.insert(0, Blocker())
sys.addaudithook(no_peeking)
from gd2.shop.view import CONDITIONS, build, load_store
store = load_store(Path(sys.argv[1]))
for c in CONDITIONS:
    text = json.dumps([[i.id, i.input, i.questions, i.meta] for i in build(store, c)])
    print(c, hashlib.sha256(text.encode()).hexdigest())
"""


def sealed_digests(store_dir):
    done = subprocess.run([sys.executable, "-c", SEALED_BUILD, str(store_dir)], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def digests(items):
    out = ""
    for c, rows in items.items():
        text = json.dumps([[i.id, i.input, i.questions, i.meta] for i in rows])
        out += f"{c} {hashlib.sha256(text.encode()).hexdigest()}\n"
    return out


def test_builds_from_a_lone_store_directory(world, tmp_path):
    path, items = world
    shutil.copytree(path, tmp_path / "store")
    assert sealed_digests(tmp_path / "store") == digests(items)


def test_hidden_content_changes_nothing(tmp_path):
    store = write_tables(tmp_path / "store", small_tables())
    seen = set()
    for kind in ("typical", "atypical"):
        for side in ("hidden", "source"):
            write_tables(tmp_path / side, {"truth": [{"checkout_id": "k81", "kind": kind}]})
        seen.add(digests({c: build(load_store(store), c) for c in CONDITIONS}))
    assert len(seen) == 1


def test_view_never_mentions_the_other_side():
    code = (ROOT / "gd2" / "shop" / "view.py").read_text(encoding="utf-8")
    code = code.split('"""', 2)[2]  # the module docstring names what is off limits
    assert not re.search(r"simulate|truth|personas_|hidden|backstory|/ ?\"source", code)


# --- 2: the future is invisible -------------------------------------------------------------------


def moment(stamp):
    t = datetime.fromisoformat(stamp)
    return t.replace(tzinfo=None) - (t.utcoffset() or timedelta())


def without_future(tables, as_of):
    t = dict(tables)  # rows are shared, never changed in place
    t["orders"] = [o for o in t["orders"] if moment(o["ordered_at"]) < moment(as_of)]
    known = {o["order_id"] for o in t["orders"]}
    t["returns"] = [r for r in t["returns"] if r["order_id"] in known and moment(r["returned_at"]) < moment(as_of)]
    t["product_months"] = [with_returns(m, {k: n for k, n in m["returned_by_month"].items() if k < as_of[:7]})
                           for m in t["product_months"] if m["month"] < as_of[:7]]  # fmt: skip
    return t


def with_returns(row, returned_by_month):
    """The row as it would be booked with these returns. Reasons change only if the returns do."""
    n = sum(returned_by_month.values())
    reasons = row["reasons"] if returned_by_month == row["returned_by_month"] else {"no_reason_given": n}
    return row | {"units_returned": n, "returned_by_month": returned_by_month, "reasons": reasons}


def months_after(name, n):
    year, number = divmod(int(name[:4]) * 12 + int(name[5:7]) - 1 + n, 12)
    return f"{year}-{number + 1:02}"


def with_other_future(tables, customer_id, as_of):
    """Everything kept so far comes back just after as_of, and everyone buys the same thing."""
    t = without_future(tables, as_of)
    done = {(r["order_id"], r["line_id"]) for r in t["returns"]}
    t["returns"] += [
        {"order_id": o["order_id"], "line_id": x["line_id"], "returned_at": as_of, "reason": "defective"}
        for o in t["orders"] for x in o["lines"] if (o["order_id"], x["line_id"]) not in done
    ]  # fmt: skip
    bought = [c["line"] for c in t["checkouts"] if c["customer_id"] == customer_id]
    for n, c in enumerate(t["customers"]):
        t["orders"].append(order(f"future{n}", c["customer_id"], as_of, *(x | {"line_id": f"f{i}"} for i, x in enumerate(bought))))
        t["returns"].append({"order_id": f"future{n}", "line_id": "f0", "returned_at": "2027-01-01", "reason": "defective"})
    for i, m in enumerate(t["product_months"]):
        late = [k for k in (months_after(m["month"], n) for n in range(3)) if k >= as_of[:7]]
        if late:
            t["product_months"][i] = with_returns(m, m["returned_by_month"] | {late[0]: m["units_sold"] - m["units_returned"]})
    t["product_months"] += [month(p["sku"], months_after(as_of, n), 500, {months_after(as_of, n): 400}, defective=400)
                            for p in t["products"] for n in range(2)]  # fmt: skip
    return t


def requests_for(tables):
    store = make_store(tables)
    return json.dumps([[request_text(i) for i in build(store, c)] for c in CONDITIONS])


def one_customer(tables, sixth):
    """(tables with only this customer's checkouts, customer, as_of)"""
    moments = {c["customer_id"]: c["as_of"] for c in tables["checkouts"]}
    customer_id = sorted(moments)[sixth * len(moments) // 6]
    only = tables | {"checkouts": [c for c in tables["checkouts"] if c["customer_id"] == customer_id]}
    return only, customer_id, moments[customer_id]


def assert_same_requests(world, changed, customer_id):
    """A store with other facts must give every request about this customer that the real one gives."""
    mine = {c["checkout_id"] for c in changed["checkouts"]} | {customer_id}
    want = {i.id: request_text(i) for rows in world[1].values() for i in rows if set(i.meta.values()) & mine}
    assert {i.split("-")[0] for i in want} == set(CONDITIONS)
    store = make_store(changed)
    got = {i.id: request_text(i) for c in CONDITIONS for i in build(store, c)}
    assert {i: got[i] for i in want} == want, customer_id


@SIXTHS
@pytest.mark.parametrize("change", ["no future", "another future"])
def test_future_events_change_no_request(world, tables, sixth, change):
    only, customer_id, as_of = one_customer(tables, sixth)
    changed = without_future(only, as_of) if change == "no future" else with_other_future(only, customer_id, as_of)
    assert_same_requests(world, changed, customer_id)


def later(as_of, days):
    return (date.fromisoformat(as_of[:10]) + timedelta(days=days)).isoformat()


def withdrawn_later(tables, as_of):
    """Every product that is still sold gets withdrawn on or after as_of; planned withdrawals are cancelled."""
    for n, p in enumerate(tables["products"]):
        if p["discontinued_on"] is None:
            p["discontinued_on"] = later(as_of, n % 3)
        elif p["discontinued_on"] >= as_of[:10]:
            p["discontinued_on"] = None


def drop_later_launches(tables, as_of):
    """Take out every product launched after as_of, and with it any successor announced only later."""
    gone = {p["sku"] for p in tables["products"] if p["listed_on"] > as_of[:10]}
    tables["products"] = [p for p in tables["products"] if p["sku"] not in gone]
    tables["product_months"] = [m for m in tables["product_months"] if m["sku"] not in gone]


def successors_later(tables, as_of):
    """Every product without a successor gets one, launched after as_of."""
    replaced = {p["predecessor_sku"] for p in tables["products"]}
    tables["products"] += [
        p | {"sku": f"NEXT-GENN-NEXT-{n:04}", "title": p["title"] + " Successor", "listed_on": later(as_of, 1 + n % 40),
             "predecessor_sku": p["sku"], "discontinued_on": None}
        for n, p in enumerate(list(tables["products"])) if p["sku"] not in replaced
    ]  # fmt: skip


def shelf_grows_later(tables, as_of):
    """Badly returned newcomers, launched after as_of, join every subcategory."""
    shelves = {(p["category"], p["subcategory"]): p for p in tables["products"]}.values()
    for n, p in enumerate(shelves):
        for i in range(6):
            sku = f"LATE-SHLF-LATE-{n:03}{i}"
            tables["products"].append(p | {"sku": sku, "listed_on": later(as_of, 1 + i), "predecessor_sku": None})
            for ahead in range(2):  # even sales booked before the launch, such as pre-orders, stay out
                name = months_after(as_of, -ahead * 2)
                tables["product_months"].append(month(sku, name, 100, {name: 90}, defective=90))


@pytest.mark.parametrize("change", [withdrawn_later, drop_later_launches, successors_later, shelf_grows_later])
@pytest.mark.parametrize("sixth", (0, 2, 4))
def test_future_catalogue_facts_change_no_request(world, tables, change, sixth):
    only, customer_id, as_of = one_customer(tables, sixth)
    changed = without_future(only, as_of)  # so that nobody has ordered what is about to be removed
    changed |= {t: [dict(r) for r in changed[t]] for t in ("products", "product_months")}
    change(changed, as_of)
    assert_same_requests(world, changed, customer_id)


def test_catalogue_facts_do_show_once_they_are_past():
    """The same facts, a day before as_of, must change requests: the tests above are not vacuous."""
    base = small_tables()
    checkouts = [c for c in base["checkouts"] if c["as_of"] == AS_OF]
    before = requests_for(base | {"checkouts": checkouts})
    for change in (withdrawn_later, shelf_grows_later):
        tables = small_tables() | {"checkouts": checkouts}
        change(tables, later(AS_OF, -10))
        assert requests_for(tables) != before, change.__name__


def test_a_recent_return_is_still_unknown(tmp_path):
    shown = history(small_store(tmp_path), "c7f", AS_OF)
    assert set(shown) == {"order_history"}
    ledger = shown["order_history"]
    assert [o["date"] for o in ledger] == ["2023-05-02", "2024-12-11", "2026-09-20"]  # not the same-day o4
    assert ledger[0]["lines"][0]["returned"] == {"date": "2023-05-12", "reason": "too_small"}
    assert "returned" not in ledger[2]["lines"][0]
    assert ledger[1]["gift_option"] is True and ledger[1]["ship_to"] == "other" and ledger[1]["lines"][0]["qty"] == 2


# --- 3: only store fields and store values get through ---------------------------------------------

ALLOWED_KEYS = set("""
    today new_order customer earlier_orders first_order_date order_history customer_stats product_stats
    title brand category subcategory attributes replaces_earlier_version earlier_version
    earlier_version_of_new_order earlier_versions_of_new_order size variant qty list_price unit_price discount_pct
    gift_option ship_to account_opened region loyalty_tier marketing_opt_in date lines returned reason
    all_categories this_category this_subcategory sizes price orders returned_lines return_rate
    covers from to this_product name products products_with_a_rate days_since_launch discontinued_on units_sold
    too_recent_to_rate units_returned_so_far lifetime latest_3_rated_months units_rated units_returned
    top_return_reasons units product_return_rates percentile_10 percentile_50 percentile_90
    days_since_last_order bought_before this_item kept customer_median customer_max ratio_to_customer_median
""".split())
HIDDEN_FIELDS = set("""
    tags child_age defect_rate fit_bias consumable_days giftable interests persona persona_id kind
    atypical p_return cause pair_id tenure facts backstory return_habit impulsive gift_giver breaks_type
    income wealth standing thrift status brand_loyal novelty indecisive bulk burst why product_age has_predecessor
""".split())


def walk(node, key=None):
    """(key, scalar) for every leaf, and (key, None) for every object key."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield k, None
            yield from walk(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v, key)
    else:
        yield key, node


def test_every_key_and_text_comes_from_the_store(world, tables):
    _, items = world
    attribute_keys = {k for p in tables["products"] for k in p["attributes"]}
    assert not (attribute_keys | ALLOWED_KEYS) & HIDDEN_FIELDS
    known = {v for _, v in walk(tables) if isinstance(v, str)} | {k for m in tables["product_months"] for k in m["reasons"]}
    variants = {x["sku"].split("-", 4)[-1] for o in tables["orders"] for x in o["lines"]}
    variants |= {c["line"]["sku"].split("-", 4)[-1] for c in tables["checkouts"]}
    ids = {v for k, v in walk(tables) if v is not None and k in ("customer_id", "order_id", "line_id", "checkout_id", "sku")}
    for condition, rows in items.items():
        for item in rows if condition != "raw_xml" else ():  # the same content as raw
            for key, value in walk(content(item)):
                assert key in ALLOWED_KEYS or key in attribute_keys, key
                if isinstance(value, str):
                    is_day = re.fullmatch(r"\d{4}-\d\d(-\d\d)?", value)
                    assert is_day or value in known or value in variants, value
                    assert key == "region" or value not in ids, value


def test_each_condition_shows_only_its_parts(world):
    _, items = world
    track, ledger, figures = {"product_stats"}, {"customer", "order_history"}, {"customer_stats"}
    parts = {
        "no_history": set(), "product_only": track, "raw": ledger, "full": track | ledger | figures,
        "raw_stats": ledger | figures, "raw_xml": ledger, "persona": ledger,
    }  # fmt: skip
    for condition, keys in parts.items():
        shown = keys | {"today"} | ({"new_order"} if condition != "persona" else set())
        for item in items[condition]:
            got = set(content(item)) if condition != "raw_xml" else {c.tag for c in ET.fromstring(item.input)}
            windowed = got & {"earlier_orders"}
            assert got - windowed == shown and (not windowed or keys >= ledger)
            assert ("atypical" in item.questions) == (keys >= ledger and condition != "persona")
            named = set(re.findall(r"`(\w+)`", json.dumps(item.questions))) - {"returned"}
            assert named <= got and (condition == "persona" or named >= got - {"today"})
            assert ("earlier_orders" in named) == bool(windowed)


def phrases(text, n=5):
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


def leaks(text, secrets, ids):
    """Backstory phrases and hidden ids present in a request."""
    return (phrases(text) & secrets) | (set(re.findall(r"[A-Za-z0-9_-]+", text)) & ids)


GIVEAWAYS = r"simulat|persona\b|backstory|size_slip|progression|pair_id|test case|\btypical\b|\batypical\b"


def test_leak_detector_works():
    secrets = phrases("She took up trail running after her second child was born.")
    assert leaks("note: took up trail running after 2023", secrets, {"p001"})
    assert leaks('{"customer":"p001"}', secrets, {"p001"})
    assert not leaks("Trail running shoe, blue", secrets, {"p001"})


def test_no_hint_of_how_the_test_was_made(world):
    _, items = world
    wordings = set()
    for item in (i for rows in items.values() for i in rows):
        assert not re.search(GIVEAWAYS, item.input, re.I), item.id
        wordings.add(json.dumps(list(item.questions.values())))  # the model never sees question keys
        assert item.expected == {}
        assert set(item.meta) in ({"checkout_id", "condition"}, {"customer_id", "condition"})
    for wording in wordings:
        assert not re.search(GIVEAWAYS + "|synthetic", wording, re.I)  # listings may sell synthetic oil


@pytest.mark.skipif(not (REAL_STORE and TRUTH.exists() and PERSONAS), reason="needs the generated data")
def test_nothing_hidden_reaches_a_real_request(world, tables):
    path, items = world
    if path != STORE_DIR:
        pytest.skip("the small store has no hidden side")
    truth, personas = read(TRUTH), [p for f in PERSONAS for p in read(f)]
    prose = [p["backstory"] for p in personas] + [str(p.get("breaks_type") or "") for p in personas]
    prose += [t["why"] for f in (SHOP_DIR / "source").glob("traits*.jsonl") for t in read(f)]
    prose += [str(e.get("note") or "") for p in personas for e in p["timeline"]]
    listings = {x for p in tables["products"] for x in phrases(json.dumps(p, ensure_ascii=False))}
    secrets = set().union(*map(phrases, prose)) - listings
    ids = {p["id"] for p in personas} | {str(t["pair_id"]) for t in truth if t["pair_id"]}
    store_ids = {v for k, v in walk(tables) if v is not None and k and k.endswith("_id")}
    assert not store_ids & {p["id"] for p in personas}
    for item in (i for rows in items.values() for i in rows):
        assert not leaks(request_text(item), secrets, ids), item.id


# --- 5: stats, recomputed another way -------------------------------------------------------------


def recomputed(tables, c):
    """Same figures from the raw tables, without using view.py."""
    t = without_future(tables | {"product_months": []}, c["as_of"])
    products = {p["sku"]: p for p in t["products"]}
    of = lambda sku: next(products[sku[:n]] for n in range(len(sku), 0, -1) if sku[:n] in products)  # noqa: E731
    back = {(r["order_id"], r["line_id"]) for r in t["returns"]}
    rows = [(o, x, of(x["sku"]), (o["order_id"], x["line_id"]) in back) for o in t["orders"] for x in o["lines"]]
    item, me = of(c["line"]["sku"]), c["customer_id"]
    mine = [r for r in rows if r[0]["customer_id"] == me]
    same = lambda rs, *keys: [r for r in rs if all(r[2][k] == item[k] for k in keys)]  # noqa: E731

    def rate(rs):
        n, k = len(rs), len([r for r in rs if r[3]])
        return {"lines": n, "returned_lines": k} | ({"return_rate": round(k / n, 3)} if n else {})

    category, subcategory = same(mine, "category"), same(mine, "category", "subcategory")
    want = {
        "all_categories": {"orders": len([o for o in t["orders"] if o["customer_id"] == me])} | rate(mine),
        "this_category": {"bought_before": category != []} | rate(category),
        "this_subcategory": {"bought_before": subcategory != []} | rate(subcategory),
        "price": {"this_item": c["line"]["unit_price"]},
    }
    older, before = [], item["predecessor_sku"]
    while before:
        older, before = [*older, before], products[before]["predecessor_sku"]
    if older:
        bought = [r for r in mine if r[2]["sku"] in older]
        want["earlier_versions_of_new_order"] = {"bought_before": bought != []} | rate(bought)
    if mine:
        last = max(o["ordered_at"][:10] for o, *_ in mine)
        gap = date.fromisoformat(c["as_of"][:10]) - date.fromisoformat(last)
        want["all_categories"]["days_since_last_order"] = gap.days
        prices = sorted(x["unit_price"] for _, x, *_ in mine)
        middle = (prices[(len(prices) - 1) // 2] + prices[len(prices) // 2]) / 2
        want["price"] |= {"customer_median": round(middle, 2), "customer_max": prices[-1]}
        want["price"]["ratio_to_customer_median"] = round(c["line"]["unit_price"] / middle, 2)
    return want


def test_customer_stats_match_an_independent_recomputation(world, tables):
    _, items = world
    checkouts = {c["checkout_id"]: c for c in tables["checkouts"]}
    longest = sorted(items["full"], key=lambda i: "earlier_orders" not in content(i))  # those with a window first
    for item in [*longest[:30], *items["raw_stats"][:30]]:
        got = content(item)["customer_stats"]
        c = checkouts[item.meta["checkout_id"]]
        assert ("sizes" in got) == (c["line"]["size"] is not None)
        got.pop("sizes", None)
        assert got == recomputed(tables, c), item.id


def track_records(tables, as_of):
    """Per SKU: [units sold, rated, returned of those, recent, returned of those, last 3 rated months], from raw rows."""
    t, today = without_future(tables, as_of), as_of[:7]
    back = {(r["order_id"], r["line_id"]): r["returned_at"][:7] for r in t["returns"]}
    sold, returned = Counter(), Counter()
    for m in t["product_months"]:
        sold[m["sku"], m["month"]] += m["units_sold"]
        returned[m["sku"], m["month"]] += m["units_returned"]
    for o in t["orders"]:
        for x in o["lines"]:
            key = ("-".join(x["sku"].split("-")[:4]), o["ordered_at"][:7])
            sold[key] += x["qty"]
            if back.get((o["order_id"], x["line_id"]), today) < today:
                returned[key] += x["qty"]
    out = {p["sku"]: [] for p in t["products"]}
    for (sku, name), n in sorted(sold.items()):
        if name < today:
            out[sku].append((months_after(name, 1) < today, n, returned[sku, name]))
    return out


def closed_reasons(tables, today):
    """Units returned per (SKU, reason), for sales in months that no longer see returns in month `today`."""
    out = Counter()
    for m in tables["product_months"]:
        if months_after(m["month"], 2) < today:
            out.update({(m["sku"], reason): n for reason, n in m["reasons"].items() if n})
    back = {(r["order_id"], r["line_id"]): r for r in tables["returns"]}
    for o in tables["orders"]:
        for x in o["lines"] if months_after(o["ordered_at"], 2) < today else ():
            if (r := back.get((o["order_id"], x["line_id"]))) and r["returned_at"][:7] < today:
                out["-".join(x["sku"].split("-")[:4]), r["reason"]] += x["qty"]
    return out


def counted(months):
    n, back = sum(m[1] for m in months), sum(m[2] for m in months)
    return {"units_rated": n, "units_returned": back} | ({"return_rate": round(back / n, 3)} if n >= 30 else {})


def percentile(values, share):
    values, place = sorted(values), share * (len(values) - 1)
    low = int(place)
    return values[low] + (values[min(low + 1, len(values) - 1)] - values[low]) * (place - low)


def recomputed_shelf(tables, records, as_of, **same):
    skus = [p["sku"] for p in tables["products"] if p["listed_on"] <= as_of[:10] and same.items() <= p.items()]
    rated = {sku: [m for m in records[sku] if m[0]] for sku in skus}
    rates = [sum(m[2] for m in ms) / sum(m[1] for m in ms) for ms in rated.values() if sum(m[1] for m in ms) >= 30]
    out = {"products": len(skus), **counted([m for ms in rated.values() for m in ms]), "products_with_a_rate": len(rates)}
    if len(rates) >= 5:
        out["product_return_rates"] = {f"percentile_{p}": pytest.approx(percentile(rates, p / 100), abs=6e-4) for p in (10, 50, 90)}
    return out


def recomputed_product(product, months, as_of):
    out = {"days_since_launch": (date.fromisoformat(as_of[:10]) - date.fromisoformat(product["listed_on"])).days}
    if product["discontinued_on"] and product["discontinued_on"] < as_of[:10]:
        out["discontinued_on"] = product["discontinued_on"]
    out["units_sold"] = sum(m[1] for m in months)
    rated, recent = [m for m in months if m[0]], [m for m in months if not m[0]]
    if recent:
        out["too_recent_to_rate"] = {"units_sold": sum(m[1] for m in recent), "units_returned_so_far": sum(m[2] for m in recent)}
    if months:
        out["lifetime"] = counted(rated)
    if len(rated) > 3:
        out["latest_3_rated_months"] = counted(rated[-3:])
    return out


def test_product_stats_match_an_independent_recomputation(world, tables):
    _, items = world
    checkouts = {c["checkout_id"]: c for c in tables["checkouts"]}
    products = {p["sku"]: p for p in tables["products"]}
    records, reasons = {}, {}
    for alone, full in list(zip(items["product_only"], items["full"]))[:50]:
        got, c = content(alone)["product_stats"], checkouts[alone.meta["checkout_id"]]
        assert got == content(full)["product_stats"]
        now = c["as_of"]
        if now[:7] not in records:
            records[now[:7]] = track_records(tables, now[:7] + "-01")
            reasons[now[:7]] = closed_reasons(tables, now[:7])
        known, why = records[now[:7]], reasons[now[:7]]
        ordered = products["-".join(c["line"]["sku"].split("-")[:4])]
        assert got["covers"]["to"] == months_after(now, -1)
        for record, sku in ((got["this_product"], ordered["sku"]), (got.get("earlier_version", {}), ordered["predecessor_sku"])):
            top = sorted(((-n, reason) for (s, reason), n in why.items() if s == sku))[:3]
            assert record.pop("top_return_reasons", []) == [{"reason": reason, "units": -n} for n, reason in top], sku
        assert got["this_product"] == recomputed_product(ordered, known[ordered["sku"]], now)
        if before := products.get(ordered["predecessor_sku"]):
            want = {"title": before["title"]} | recomputed_product(before, known[before["sku"]], now)
            assert got["earlier_version"] == want
        assert ("earlier_version" in got) == (before is not None)
        category = {"category": ordered["category"]}
        subcategory = category | {"subcategory": ordered["subcategory"]}
        assert got["category"] == {"name": ordered["category"]} | recomputed_shelf(tables, known, now, **category)
        assert got["subcategory"] == {"name": ordered["subcategory"]} | recomputed_shelf(tables, known, now, **subcategory)


def test_product_stats_by_hand(tmp_path):
    got = {i.meta["checkout_id"]: content(i)["product_stats"] for i in build(small_store(tmp_path), "product_only")}
    assert got["k38"]["this_product"] == {"days_since_launch": 6, "units_sold": 0}  # launched, nothing sold
    v2 = {
        "days_since_launch": 134,
        "units_sold": 90,  # June, August and September; October is not over
        "too_recent_to_rate": {"units_sold": 40, "units_returned_so_far": 3},
        "lifetime": {"units_rated": 50, "units_returned": 11, "return_rate": 0.22},  # one August return is still to come
        "top_return_reasons": [{"reason": "defective", "units": 2}],  # August can still see returns
    }
    assert got["k22"]["this_product"] == v2
    assert got["k38"]["earlier_version"] == {"title": "Road running shoe V2"} | v2
    v1 = got["k22"]["earlier_version"]
    assert v1["discontinued_on"] == "2026-08-31"
    # 150 from other customers, 6 from the three we follow; o1 and o5 came back
    assert v1["lifetime"] == {"units_rated": 156, "units_returned": 17, "return_rate": 0.109}
    assert v1["too_recent_to_rate"] == {"units_sold": 9, "units_returned_so_far": 1}
    assert got["k81"]["category"]["products_with_a_rate"] == 4 and "product_return_rates" not in got["k81"]["category"]
    assert "discontinued_on" not in got["k03"]["this_product"]  # a year before it happened


def test_versions_are_shown_and_marked(tmp_path):
    raw = {i.meta["checkout_id"]: content(i) for i in build(small_store(tmp_path), "raw")}
    marked = {k: [x["title"] for o in c["order_history"] for x in o["lines"] if x.get("earlier_version_of_new_order")]
              for k, c in raw.items()}  # fmt: skip
    assert marked["k22"] == marked["k38"] == ["Road running shoe"] * 2  # also two generations back
    assert marked["k81"] == marked["k17"] == []
    assert raw["k81"]["new_order"]["replaces_earlier_version"] is False
    assert raw["k38"]["new_order"]["earlier_version"] == "Road running shoe V2"


def test_size_counts(tmp_path):
    stats = {i.meta["checkout_id"]: content(i)["customer_stats"] for i in build(small_store(tmp_path), "full")}
    assert stats["k81"]["sizes"] == {
        "this_item": "39",
        "kept": [{"size": "40", "lines": 1}],  # its return comes after as_of; size M is another system
        "returned": [{"size": "39", "lines": 1}],
    }
    assert stats["k90"]["sizes"] == {"this_item": "S", "kept": [], "returned": []}
    assert "sizes" not in stats["k44"]


def test_sizes_compare_only_within_a_system(tmp_path):
    tables = small_tables()
    tables["product_months"] = []
    tables["products"] += [
        product("CLTH-PANT-VELO-0001", "Slim Jeans", "Clothing", "Jeans", 50.0, department="womens"),
        product("CLTH-TOPS-VELO-0002", "Blouse", "Clothing", "Tops", 50.0, department="womens"),
        product("CLTH-TOPS-VELO-0003", "Oxford Shirt", "Clothing", "Tops", 50.0, department="mens"),
        product("SPRT-TOPS-VELO-0004", "Rain Jacket", "Sport", "Running", 50.0, department="unisex"),
    ]
    sizes = {"CLTH-PANT-VELO-0001": "L", "CLTH-TOPS-VELO-0002": "S", "CLTH-TOPS-VELO-0003": "XL", "SPRT-TOPS-VELO-0004": "M"}
    worn = [line(f"l{i}", f"{sku}-{size}", 50.0, size) for i, (sku, size) in enumerate(sizes.items())]
    tables["orders"] = [order("o1", "c7f", "2024-01-01", *worn)]
    tables["returns"] = []
    tables["checkouts"] = [checkout(sku, "c7f", AS_OF, f"{sku}-{size}", 50.0, size) for sku, size in sizes.items()]
    kept = {i.meta["checkout_id"][-1]: {e["size"] for e in content(i)["customer_stats"]["sizes"]["kept"]}
            for i in build(small_store(tmp_path, tables), "full")}  # fmt: skip
    assert kept == {"1": {"L"}, "2": {"S", "M"}, "3": {"XL", "M"}, "4": {"S", "XL", "M"}}


def test_size_counts_agree_with_the_ledger(world):
    """Every size counted appears in the customer's own ledger, that often at most, if all of it is listed."""
    _, items = world
    for item in items["raw_stats"]:
        c = content(item)
        if "sizes" not in c["customer_stats"] or "earlier_orders" in c:
            continue
        for key, sent_back in (("kept", False), ("returned", True)):
            ledger = Counter(str(x.get("size")) for o in c["order_history"] for x in o["lines"]
                             if ("returned" in x) == sent_back)  # fmt: skip
            assert all(0 < e["lines"] <= ledger[e["size"]] for e in c["customer_stats"]["sizes"][key]), item.id


# --- the window: long ledgers are cut to the latest whole orders ------------------------------------


@pytest.mark.parametrize("counts, first", [
    ([], 0), ([3, 4], 0), ([1, 99], 0), ([1, 99, 1], 1), ([7, 3, 10, 45, 50], 3), ([101], 1), ([5, 101, 2], 2),
])  # fmt: skip
def test_first_visible(counts, first):
    assert VISIBLE_LINES == 100 and first_visible(counts) == first


def test_window_holds_the_latest_whole_orders(world, tables):
    _, items = world
    checkouts = {c["checkout_id"]: c for c in tables["checkouts"]}
    as_of = {c["customer_id"]: c["as_of"] for c in checkouts.values()}
    past = {customer: [] for customer in as_of}
    for o in sorted(tables["orders"], key=lambda o: (moment(o["ordered_at"]), o["order_id"])):
        if o["customer_id"] in as_of and moment(o["ordered_at"]) < moment(as_of[o["customer_id"]]):
            past[o["customer_id"]].append((o["ordered_at"][:10], len(o["lines"])))
    for condition in ("raw", "full", "persona"):
        for item in items[condition]:
            got = content(item)
            orders = past[item.meta.get("customer_id") or checkouts[item.meta["checkout_id"]]["customer_id"]]
            listed = [(o["date"], len(o["lines"])) for o in got["order_history"]]
            older = orders[: len(orders) - len(listed)]
            assert older + listed == orders, item.id  # whole orders, and none missing in between
            assert sum(n for _, n in listed) <= VISIBLE_LINES
            assert not older or sum(n for _, n in listed) + older[-1][1] > VISIBLE_LINES  # no room for one more
            want = {"orders": len(older), "lines": sum(n for _, n in older), "first_order_date": older[0][0]} if older else None
            assert got.get("earlier_orders") == want, item.id


def test_a_long_ledger_by_hand(tmp_path):
    store = small_store(tmp_path, heavy_tables())
    raw, full = ({i.meta["checkout_id"]: content(i) for i in build(store, c)} for c in ("raw", "full"))
    assert [o["date"] for o in raw["k71"]["order_history"]] == ["2025-03-01", "2026-06-01"]
    assert raw["k71"]["earlier_orders"] == {"orders": 3, "lines": 20, "first_order_date": "2022-04-01"}
    seen = visible_orders(store, next(c for c in store.checkouts if c["checkout_id"] == "k71"))
    assert [o["order_id"] for o in seen] == ["h3", "h4"]
    # The shoe that new_order replaces was bought in an order too old to list: raw stays silent, full says so.
    assert '"earlier_version_of_new_order"' not in json.dumps(raw["k71"]) + json.dumps(full["k71"])
    bought = {"bought_before": True, "lines": 1, "returned_lines": 1, "return_rate": 1.0}
    assert full["k71"]["customer_stats"]["earlier_versions_of_new_order"] == bought
    assert full["k71"]["customer_stats"]["all_categories"]["lines"] == 115
    assert "earlier_versions_of_new_order" not in full["k29"]["customer_stats"]


def test_requests_stay_under_the_token_limit(world):
    for rows in world[1].values():
        assert max(estimate_tokens(i.request("m")) for i in rows) < TOKEN_LIMIT


# --- 6: valid requests, and the shape of each condition -------------------------------------------


def test_items_are_valid_and_unique(world):
    path, items = world
    n = len(read(path / "checkouts.jsonl"))
    want = dict.fromkeys(CONDITIONS, n) | dict.fromkeys(("raw_stats", "raw_xml"), min(n, SAMPLE))
    want["persona"] = len({c["customer_id"] for c in read(path / "checkouts.jsonl")})
    assert {c: len(rows) for c, rows in items.items()} == want
    for condition, rows in items.items():
        assert len({i.id for i in rows}) == len(rows)
        for item in rows:
            validate(item)
            assert item.suite == f"shop_{condition}"


def test_first_items_cover_the_same_checkouts(world):
    path, items = world
    everything = [i.meta["checkout_id"] for i in items["raw"]]
    for condition in CONDITIONS:
        if condition != "persona":
            rows = [i.meta["checkout_id"] for i in items[condition]]
            assert rows == everything[: len(rows)]
    customer = {c["checkout_id"]: c["customer_id"] for c in read(path / "checkouts.jsonl")}
    people = len(set(customer.values()))
    assert len({customer[k] for k in everything[:people]}) == people  # one each before anyone's second


def test_order_ignores_the_order_of_store_records(tmp_path):
    tables = small_tables()
    shuffled = {name: rows[::-1] for name, rows in tables.items()}
    a, b = small_store(tmp_path / "a", tables), small_store(tmp_path / "b", shuffled)
    assert [build(a, c) for c in CONDITIONS] == [build(b, c) for c in CONDITIONS]


def as_text(value):
    if isinstance(value, dict):
        return {k: as_text(v) for k, v in value.items()}
    if isinstance(value, list):
        return [as_text(v) for v in value]
    return value if isinstance(value, str) else json.dumps(value)


def parsed_like(node, shape):
    """Read an XML node back into the shape of the JSON it should equal."""
    if isinstance(shape, dict):
        assert len({c.tag for c in node}) == len(node), "repeated field"
        return {c.tag: parsed_like(c, shape.get(c.tag)) for c in node}
    if isinstance(shape, list):
        assert len(node) == len(shape)
        return [parsed_like(c, s) for c, s in zip(node, shape)]
    assert not len(node)
    return node.text or ""


def test_xml_says_the_same_as_json(world):
    _, items = world
    raw = {i.meta["checkout_id"]: i for i in items["raw"]}
    assert items["raw_xml"]
    for item in items["raw_xml"]:
        twin = raw[item.meta["checkout_id"]]
        assert parsed_like(ET.fromstring(item.input), content(twin)) == as_text(content(twin))
        assert item.questions == twin.questions


def test_xml_escapes_markup():
    tricky = {"title": 'A "5 < 6" & <b>', "attributes": {"note": "</request>"}}
    assert parsed_like(ET.fromstring(to_xml(tricky)), tricky) == json.loads(to_json(tricky)) == tricky


# --- the loader ----------------------------------------------------------------------------------


@pytest.mark.parametrize("table, change, message", [
    ("customers", lambda r: r.update(age=41), "unknown fields"),
    ("customers", lambda r: r.pop("region"), "missing fields"),
    ("products", lambda r: r.update(tags={}), "unknown fields"),
    ("orders", lambda r: r["lines"][0].update(kind="gift"), "unknown fields"),
    ("orders", lambda r: r.update(customer_id="nobody"), "unknown customer"),
    ("orders", lambda r: r["lines"][0].update(sku="A-B-C-1"), "unknown product"),
    ("returns", lambda r: r.update(line_id="l99"), "no such order line"),
    ("returns", lambda r: r.update(returned_at="2023-05-01"), "before its order"),
    ("returns", lambda r: r.update(reason="out_of_character"), "unknown reason"),
    ("checkouts", lambda r: r.update(atypical=True), "unknown fields"),
    ("checkouts", lambda r: r["line"].update(line_id="l1"), "unknown fields"),
    ("checkouts", lambda r: r.update(checkout_id="k17"), "duplicate"),
    ("products", lambda r: r.update(predecessor_sku="A-B-C-1"), "unknown predecessor"),
    ("products", lambda r: r.update(predecessor_sku=SHOE3), "loop"),
    ("product_months", lambda r: r.update(p_return=0.2), "unknown fields"),
    ("product_months", lambda r: r.update(units_returned=11), "disagree"),
    ("product_months", lambda r: r.update(units_sold=9), "more units returned"),
    ("product_months", lambda r: r.update(returned_by_month={"2024-09": 10}), "return window"),
    ("product_months", lambda r: r.update(month="2024-01", returned_by_month={"2024-01": 10}), "listed twice"),
])  # fmt: skip
def test_loader_rejects(tmp_path, table, change, message):
    tables = small_tables()
    change(tables[table][0])
    with pytest.raises(ValueError, match=message):
        small_store(tmp_path, tables)
