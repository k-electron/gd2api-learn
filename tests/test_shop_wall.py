"""The wall between what the shop simulation knows and what the model is shown.

Runs on a small hand-written store, and on the generated one when it exists.
"""

import copy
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

from gd2.schema import ROOT, validate
from gd2.shop.view import CONDITIONS, STORE_DIR, build, history, load_store, to_json, to_xml

REAL_STORE = all((STORE_DIR / f"{t}.jsonl").exists() for t in ("products", "customers", "orders", "returns", "checkouts"))
SHOP_DIR = STORE_DIR.parent
TRUTH, PERSONAS = SHOP_DIR / "hidden" / "truth.jsonl", sorted((SHOP_DIR / "source").glob("personas_*.jsonl"))


# --- a small store ---------------------------------------------------------------------------


def product(sku, title, category, subcategory, price, **attributes):
    return {"sku": sku, "title": title, "brand": "Velora", "category": category, "subcategory": subcategory,
            "price": price, "listed_on": "2021-01-05", "attributes": attributes}  # fmt: skip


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


def small_tables():
    return {
        "products": [
            product(SHOE, "Road running shoe", "Sport", "Running", 90.0, colour="blue", sizes=["38", "39", "40"]),
            product(BOOT, "Trail boot & gaiter", "Sport", "Hiking", 140.0, sizes=["39", "40"]),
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
        ],
    }


def write_tables(path, tables):
    path.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        (path / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def read(path):
    return [json.loads(t) for t in path.read_text(encoding="utf-8").splitlines() if t.strip()]


def read_tables(path):
    return {t: read(path / f"{t}.jsonl") for t in ("products", "customers", "orders", "returns", "checkouts")}


def small_store(tmp_path, tables=None):
    return load_store(write_tables(tmp_path / "store", tables or small_tables()))


@pytest.fixture(scope="module", params=["small", pytest.param("real", marks=pytest.mark.skipif(
    not REAL_STORE, reason="data/shop/store has not been generated"))])  # fmt: skip
def world(request, tmp_path_factory):
    """(store directory, its items by condition)"""
    path = STORE_DIR
    if request.param == "small":
        path = write_tables(tmp_path_factory.mktemp("shop") / "store", small_tables())
    store = load_store(path)
    return path, {c: build(store, c) for c in CONDITIONS}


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
    t = copy.deepcopy(tables)
    t["orders"] = [o for o in t["orders"] if moment(o["ordered_at"]) < moment(as_of)]
    known = {o["order_id"] for o in t["orders"]}
    t["returns"] = [r for r in t["returns"] if r["order_id"] in known and moment(r["returned_at"]) < moment(as_of)]
    return t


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
    return t


def test_future_events_change_no_request(world, tmp_path):
    path, _ = world
    tables = read_tables(path)
    moments = {c["customer_id"]: c["as_of"] for c in tables["checkouts"]}
    for customer_id in sorted(moments)[:: max(1, len(moments) // 12)]:
        only = tables | {"checkouts": [c for c in tables["checkouts"] if c["customer_id"] == customer_id]}
        as_of, seen = moments[customer_id], set()
        for variant in (only, without_future(only, as_of), with_other_future(only, customer_id, as_of)):
            store = small_store(tmp_path, variant)
            seen.add(json.dumps([[request_text(i) for i in build(store, c)] for c in CONDITIONS]))
        assert len(seen) == 1, customer_id


def test_a_recent_return_is_still_unknown(tmp_path):
    ledger = history(small_store(tmp_path), "c7f", AS_OF)
    assert [o["date"] for o in ledger] == ["2023-05-02", "2024-12-11", "2026-09-20"]  # not the same-day o4
    assert ledger[0]["lines"][0]["returned"] == {"date": "2023-05-12", "reason": "too_small"}
    assert "returned" not in ledger[2]["lines"][0]
    assert ledger[1]["gift_option"] is True and ledger[1]["ship_to"] == "other" and ledger[1]["lines"][0]["qty"] == 2


# --- 3: only store fields and store values get through ---------------------------------------------

ALLOWED_KEYS = set("""
    today new_order customer order_history stats
    title brand category subcategory attributes size variant qty list_price unit_price discount_pct
    gift_option ship_to account_opened region loyalty_tier marketing_opt_in date lines returned reason
    customer_in_this_category customer_in_this_subcategory customer_sizes price
    all_customers_this_category all_customers_this_product orders returned_lines return_rate
    days_since_last_order bought_before this_item kept customer_median customer_max ratio_to_customer_median
""".split())
HIDDEN_FIELDS = set("""
    tags child_age defect_rate fit_bias consumable_days giftable interests persona persona_id kind
    atypical p_return cause pair_id tenure facts backstory return_habit impulsive gift_giver breaks_type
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


def test_every_key_and_text_comes_from_the_store(world):
    path, items = world
    tables = read_tables(path)
    attribute_keys = {k for p in tables["products"] for k in p["attributes"]}
    assert not (attribute_keys | ALLOWED_KEYS) & HIDDEN_FIELDS
    known = {v for _, v in walk(tables) if isinstance(v, str)}
    variants = {x["sku"].split("-", 4)[-1] for o in tables["orders"] for x in o["lines"]}
    variants |= {c["line"]["sku"].split("-", 4)[-1] for c in tables["checkouts"]}
    ids = {v for k, v in walk(tables) if v is not None and k in ("customer_id", "order_id", "line_id", "checkout_id", "sku")}
    for condition in ("no_history", "raw", "raw_stats", "persona"):
        for item in items[condition]:
            for key, value in walk(content(item)):
                assert key in ALLOWED_KEYS or key in attribute_keys, key
                if isinstance(value, str):
                    is_day = re.fullmatch(r"\d{4}-\d\d-\d\d", value)
                    assert is_day or value in known or value in variants, value
                    assert key == "region" or value not in ids, value


def test_each_condition_shows_only_its_parts(world):
    _, items = world
    parts = {
        "no_history": {"today", "new_order"},
        "raw": {"today", "new_order", "customer", "order_history"},
        "raw_stats": {"today", "new_order", "customer", "order_history", "stats"},
        "persona": {"today", "customer", "order_history"},
    }
    for condition, keys in parts.items():
        assert all(set(content(i)) == keys for i in items[condition])
    assert all("atypical" not in i.questions for i in items["no_history"])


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
    for item in (i for rows in items.values() for i in rows):
        assert not re.search(GIVEAWAYS, item.input, re.I), item.id
        wording = json.dumps(list(item.questions.values()))  # the model never sees question keys
        assert not re.search(GIVEAWAYS + "|synthetic", wording, re.I)  # listings may sell synthetic oil
        assert item.expected == {}
        assert set(item.meta) in ({"checkout_id", "condition"}, {"customer_id", "condition"})


@pytest.mark.skipif(not (REAL_STORE and TRUTH.exists() and PERSONAS), reason="needs the generated data")
def test_nothing_hidden_reaches_a_real_request():
    truth, personas = read(TRUTH), [p for f in PERSONAS for p in read(f)]
    prose = [p["backstory"] for p in personas] + [str(p.get("breaks_type") or "") for p in personas]
    prose += [str(e.get("note") or "") for p in personas for e in p["timeline"]]
    listings = {x for p in read(STORE_DIR / "products.jsonl") for x in phrases(json.dumps(p, ensure_ascii=False))}
    secrets = set().union(*map(phrases, prose)) - listings
    ids = {p["id"] for p in personas} | {str(t["pair_id"]) for t in truth if t["pair_id"]}
    store_ids = {v for k, v in walk(read_tables(STORE_DIR)) if v is not None and k and k.endswith("_id")}
    assert not store_ids & {p["id"] for p in personas}
    store = load_store()
    for condition in CONDITIONS:
        for item in build(store, condition):
            assert not leaks(request_text(item), secrets, ids), item.id


# --- 5: stats, recomputed another way -------------------------------------------------------------


def recomputed(tables, c):
    """Same figures from the raw tables, without using view.py."""
    t = without_future(tables, c["as_of"])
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
        "customer": {"orders": len([o for o in t["orders"] if o["customer_id"] == me])} | rate(mine),
        "customer_in_this_category": {"bought_before": category != []} | rate(category),
        "customer_in_this_subcategory": {"bought_before": subcategory != []} | rate(subcategory),
        "price": {"this_item": c["line"]["unit_price"]},
        "all_customers_this_category": rate(same(rows, "category")),
        "all_customers_this_product": rate(same(rows, "sku")),
    }
    if want["all_customers_this_product"]["lines"] < 5:
        want["all_customers_this_product"] = {"lines": want["all_customers_this_product"]["lines"]}
    if mine:
        last = max(o["ordered_at"][:10] for o, *_ in mine)
        gap = date.fromisoformat(c["as_of"][:10]) - date.fromisoformat(last)
        want["customer"]["days_since_last_order"] = gap.days
        prices = sorted(x["unit_price"] for _, x, *_ in mine)
        middle = (prices[(len(prices) - 1) // 2] + prices[len(prices) // 2]) / 2
        want["price"] |= {"customer_median": round(middle, 2), "customer_max": prices[-1]}
        want["price"]["ratio_to_customer_median"] = round(c["line"]["unit_price"] / middle, 2)
    return want


def test_stats_match_an_independent_recomputation(world):
    path, items = world
    tables = read_tables(path)
    checkouts = {c["checkout_id"]: c for c in tables["checkouts"]}
    for item in items["raw_stats"][:60]:
        got = content(item)["stats"]
        c = checkouts[item.meta["checkout_id"]]
        assert ("customer_sizes" in got) == (c["line"]["size"] is not None)
        got.pop("customer_sizes", None)
        assert got == recomputed(tables, c), item.id


def test_size_counts(tmp_path):
    stats = {i.meta["checkout_id"]: content(i)["stats"] for i in build(small_store(tmp_path), "raw_stats")}
    assert stats["k81"]["customer_sizes"] == {
        "this_item": "39",
        "kept": [{"size": "40", "lines": 1}],  # its return comes after as_of; size M is another system
        "returned": [{"size": "39", "lines": 1}],
    }
    assert stats["k90"]["customer_sizes"] == {"this_item": "S", "kept": [], "returned": []}
    assert "customer_sizes" not in stats["k44"]


def test_sizes_compare_only_within_a_system(tmp_path):
    tables = small_tables()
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
    kept = {i.meta["checkout_id"][-1]: {e["size"] for e in content(i)["stats"]["customer_sizes"]["kept"]}
            for i in build(small_store(tmp_path, tables), "raw_stats")}  # fmt: skip
    assert kept == {"1": {"L"}, "2": {"S", "M"}, "3": {"XL", "M"}, "4": {"S", "XL", "M"}}


def test_size_counts_agree_with_the_ledger(world):
    """Every size counted appears in the customer's own ledger, that often at most."""
    _, items = world
    for item in items["raw_stats"]:
        c = content(item)
        if "customer_sizes" not in c["stats"]:
            continue
        for key, sent_back in (("kept", False), ("returned", True)):
            ledger = Counter(str(x.get("size")) for o in c["order_history"] for x in o["lines"]
                             if ("returned" in x) == sent_back)  # fmt: skip
            assert all(0 < e["lines"] <= ledger[e["size"]] for e in c["stats"]["customer_sizes"][key]), item.id


# --- 6: valid requests, and the shape of each condition -------------------------------------------


def test_items_are_valid_and_unique(world):
    path, items = world
    n = len(read(path / "checkouts.jsonl"))
    assert [len(items[c]) for c in CONDITIONS[:4]] == [n, n, n, round(n / 3)]
    for condition, rows in items.items():
        assert len({i.id for i in rows}) == len(rows)
        for item in rows:
            validate(item)
            assert item.suite == f"shop_{condition}"


def test_first_items_cover_the_same_checkouts(world):
    _, items = world
    order_of = {c: [i.meta["checkout_id"] for i in items[c]] for c in CONDITIONS[:4]}
    assert order_of["no_history"] == order_of["raw"] == order_of["raw_stats"]
    assert order_of["raw_xml"] == order_of["raw"][: len(order_of["raw_xml"])]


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
])  # fmt: skip
def test_loader_rejects(tmp_path, table, change, message):
    tables = small_tables()
    change(tables[table][0])
    with pytest.raises(ValueError, match=message):
        small_store(tmp_path, tables)
