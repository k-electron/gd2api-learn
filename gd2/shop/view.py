"""The wall: turns the store's own database into API requests. Reads `store/` and nothing else.

Never import simulate.py or source.py here, and never read `source/` or `hidden/`.
`python -m gd2.shop.view` prints token estimates per condition.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timezone
from functools import cache, cached_property
from itertools import chain
from pathlib import Path
from statistics import median, quantiles
from typing import Any

from ..schema import DATA_DIR, Item, validate

STORE_DIR = DATA_DIR / "shop" / "store"
TOKEN_LIMIT = 20_000
VISIBLE_LINES = 100  # a request lists the latest whole orders that fit; older ones are only counted

# What each condition shows besides `today` and, except for persona, `new_order`.
_PARTS = {
    "no_history": (),
    "product_only": ("product_stats",),
    "raw": ("customer", "order_history"),
    "full": ("product_stats", "customer", "order_history", "customer_stats"),
    "raw_stats": ("customer", "order_history", "customer_stats"),
    "raw_xml": ("customer", "order_history"),
    "persona": ("customer", "order_history"),
}
CONDITIONS = tuple(_PARTS)
_ON_A_SAMPLE = ("raw_stats", "raw_xml")
SAMPLE = 300  # both use the same first 300 checkouts: one per person while there are 300 people

MIN_RATED_UNITS = 30  # a track record below this shows counts and no rate
MIN_RATED_PRODUCTS = 5  # percentiles across fewer products than this would be made up
# Returns arrive within 30 days, so by the end of the month after the sale nearly all are in. A sale
# on 31 January can still come back on 1 March, hence 2 months for the last possible return.
MONTHS_TO_RATE = 1
MONTHS_TO_LAST_RETURN = 2

RETURN_REASONS = {
    "too_small", "too_large", "defective", "not_as_described",
    "changed_mind", "arrived_late", "no_reason_given",
}  # fmt: skip
FIELDS = {
    "products": "sku title brand category subcategory price listed_on attributes "
    "predecessor_sku discontinued_on",
    "customers": "customer_id account_opened region loyalty_tier marketing_opt_in",
    "orders": "order_id customer_id ordered_at gift_option ship_to lines",
    "returns": "order_id line_id returned_at reason",
    "checkouts": "checkout_id customer_id as_of gift_option ship_to line",
    "product_months": "sku month units_sold units_returned reasons returned_by_month",
}
CHECKOUT_LINE = "sku size qty unit_price discount_pct"
ORDER_LINE = "line_id " + CHECKOUT_LINE

Record = dict[str, Any]


@dataclass(frozen=True, eq=False)
class Store:
    products: dict[str, Record]
    customers: dict[str, Record]
    orders: list[Record]  # oldest first
    returns: dict[tuple[str, str], Record]  # by (order_id, line_id)
    checkouts: list[Record]
    product_months: list[Record]  # the store's other customers, per product and month of sale

    @cached_property
    def sales(self) -> dict[str, list[_Sale]]:
        """Every order line per customer, oldest first. The future is in here: filter by date."""
        out: dict[str, list[_Sale]] = {c: [] for c in self.customers}
        for o in self.orders:
            for line in o["lines"]:
                back = self.returns.get((o["order_id"], line["line_id"]))
                out[o["customer_id"]].append(_Sale(o, line, self.products[base_sku(line["sku"])], back))
        return out

    @cached_property
    def descriptions(self) -> dict[str, Record]:
        """What a ledger line says about each product."""
        return {sku: _ledger_description(p) for sku, p in self.products.items()}

    @cached_property
    def months(self) -> dict[str, list[_Month]]:
        return _months_by_product(self)

    @cached_property
    def first_month(self) -> str:
        """The first month with any sales on record."""
        return min([r["month"] for r in self.product_months] + [day(o["ordered_at"])[:7] for o in self.orders[:1]])

    @cached_property
    def track_records(self) -> dict[int, dict[str, _TrackRecord]]:
        """Filled by `_track_records`, once per month."""
        return {}

    @cached_property
    def shelves(self) -> dict[str, list[Record]]:
        """Products by category."""
        out: dict[str, list[Record]] = {}
        for p in self.products.values():
            out.setdefault(p["category"], []).append(p)
        return out


@dataclass(frozen=True)
class _Sale:
    """One order line, with its return if any."""

    order: Record
    line: Record
    product: Record
    returned: Record | None


# --- loading ---------------------------------------------------------------------------------


def load_store(path: Path = STORE_DIR) -> Store:
    """Read the store's tables. Raises ValueError on anything the spec does not list."""
    return make_store({name: list(_read(Path(path) / f"{name}.jsonl")) for name in FIELDS})


def make_store(tables: dict[str, list[Record]]) -> Store:
    """Check the rows of all tables, by table name, and put them together."""
    for name, fields in FIELDS.items():
        for number, record in enumerate(tables[name], 1):
            _check_fields(f"{name} row {number}", record, fields)
    products = _index("products", tables["products"], "sku")
    customers = _index("customers", tables["customers"], "customer_id")
    orders = _index("orders", tables["orders"], "order_id")
    _index("checkouts", tables["checkouts"], "checkout_id")

    for p in products.values():
        if not isinstance(p["attributes"], dict):
            raise ValueError(f"product {p['sku']}: attributes must be an object")
        _check_versions(p, products)
    for o in orders.values():
        where = f"order {o['order_id']}"
        _check_purchase(where, o, customers)
        when(o["ordered_at"])
        if not o["lines"]:
            raise ValueError(f"{where}: no lines")
        for line in o["lines"]:
            _check_line(where, line, ORDER_LINE, products)
        _index(where, o["lines"], "line_id")
    for c in tables["checkouts"]:
        where = f"checkout {c['checkout_id']}"
        _check_purchase(where, c, customers)
        when(c["as_of"])
        _check_line(where, c["line"], CHECKOUT_LINE, products)

    returns: dict[tuple[str, str], Record] = {}
    for r in tables["returns"]:
        key = (r["order_id"], r["line_id"])
        order = orders.get(r["order_id"])
        if order is None or all(line["line_id"] != r["line_id"] for line in order["lines"]):
            raise ValueError(f"return {key}: no such order line")
        if key in returns:
            raise ValueError(f"return {key}: line returned twice")
        if when(r["returned_at"]) < when(order["ordered_at"]):
            raise ValueError(f"return {key}: dated before its order")
        if r["reason"] not in RETURN_REASONS:
            raise ValueError(f"return {key}: unknown reason {r['reason']!r}")
        returns[key] = r

    _check_months(tables["product_months"], products)
    oldest_first = sorted(orders.values(), key=lambda o: (when(o["ordered_at"]), o["order_id"]))
    return Store(products, customers, oldest_first, returns, tables["checkouts"], tables["product_months"])


def _read(path: Path) -> Iterator[Record]:
    with path.open(encoding="utf-8") as f:
        yield from (json.loads(text) for text in f if text.strip())


@cache
def _names(fields: str) -> frozenset[str]:
    return frozenset(fields.split())


def _check_fields(where: str, record: Any, fields: str) -> None:
    want = _names(fields)
    got = record.keys() if isinstance(record, dict) else set()
    if got != want:
        raise ValueError(f"{where}: unknown fields {sorted(got - want)}, missing fields {sorted(want - got)}")


def _index(where: str, records: Iterable[Record], key: str) -> dict[str, Record]:
    out: dict[str, Record] = {}
    for r in records:
        if r[key] in out:
            raise ValueError(f"{where}: duplicate {key} {r[key]!r}")
        out[r[key]] = r
    return out


def _check_purchase(where: str, record: Record, customers: dict[str, Record]) -> None:
    if record["customer_id"] not in customers:
        raise ValueError(f"{where}: unknown customer {record['customer_id']!r}")
    if record["ship_to"] not in ("home", "other"):
        raise ValueError(f"{where}: unknown ship_to {record['ship_to']!r}")
    if not isinstance(record["gift_option"], bool):
        raise ValueError(f"{where}: gift_option must be true or false")


def _check_line(where: str, line: Any, fields: str, products: dict[str, Record]) -> None:
    _check_fields(where, line, fields)
    if base_sku(line["sku"]) not in products:
        raise ValueError(f"{where}: unknown product {line['sku']!r}")


def _check_versions(product: Record, products: dict[str, Record]) -> None:
    seen, sku = set(), product["sku"]
    while sku is not None:
        if sku not in products:
            raise ValueError(f"product {product['sku']}: unknown predecessor {sku!r}")
        if sku in seen:
            raise ValueError(f"product {product['sku']}: predecessors form a loop")
        seen.add(sku)
        sku = products[sku]["predecessor_sku"]


def _check_months(rows: list[Record], products: dict[str, Record]) -> None:
    seen = set()
    for r in rows:
        where, sold = f"product month {r['sku']} {r['month']}", _month_number(r["month"])
        if r["sku"] not in products:
            raise ValueError(f"{where}: unknown product")
        if (r["sku"], sold) in seen:
            raise ValueError(f"{where}: listed twice")
        seen.add((r["sku"], sold))
        if not r["reasons"].keys() <= RETURN_REASONS:
            raise ValueError(f"{where}: unknown reason in {sorted(r['reasons'])}")
        if not sum(r["reasons"].values()) == sum(r["returned_by_month"].values()) == r["units_returned"]:
            raise ValueError(f"{where}: reasons, returned_by_month and units_returned disagree")
        if not 0 <= r["units_returned"] <= r["units_sold"]:
            raise ValueError(f"{where}: more units returned than sold")
        if any(not 0 <= _month_number(m) - sold <= MONTHS_TO_LAST_RETURN for m in r["returned_by_month"]):
            raise ValueError(f"{where}: returns outside the return window")


@cache
def _month_number(month: str) -> int:
    """Months since year 0, from 2026-09 or any longer ISO date."""
    year, number = month[:7].split("-")
    return int(year) * 12 + int(number) - 1


def _month_name(number: int) -> str:
    return f"{number // 12}-{number % 12 + 1:02}"


def base_sku(sku: str) -> str:
    """SPRT-RUNN-VELO-0142-39 (a variant) -> SPRT-RUNN-VELO-0142 (the product)."""
    return "-".join(sku.split("-")[:4])


@cache
def when(stamp: str) -> datetime:
    """ISO date or time as naive UTC. A plain date means its midnight."""
    t = datetime.fromisoformat(stamp)
    return t.astimezone(timezone.utc).replace(tzinfo=None) if t.tzinfo else t


def day(stamp: str) -> str:
    return when(stamp).date().isoformat()


# --- what the store knew at a given moment -----------------------------------------------------


def _known_sales(store: Store, customer_id: str, as_of: str) -> list[_Sale]:
    """What the customer ordered before `as_of`, and had sent back by then."""
    now = when(as_of)
    known = []
    for s in store.sales[customer_id]:
        if when(s.order["ordered_at"]) >= now:
            break
        if s.returned and when(s.returned["returned_at"]) >= now:
            s = replace(s, returned=None)
        known.append(s)
    return known


def first_visible(line_counts: Sequence[int]) -> int:
    """Index of the oldest order a request lists, given the lines of each order, oldest first."""
    total, first = 0, len(line_counts)
    while first and total + line_counts[first - 1] <= VISIBLE_LINES:
        first -= 1
        total += line_counts[first]
    return first


def visible_orders(store: Store, checkout: Record) -> list[Record]:
    """The store's records of the past orders that a request about `checkout` lists, oldest first."""
    return _split(store, checkout["customer_id"], checkout["as_of"])[1]


def _split(store: Store, customer_id: str, as_of: str) -> tuple[list[Record], list[Record]]:
    """The customer's orders before `as_of`: too old to list, and listed."""
    known = {s.order["order_id"]: s.order for s in _known_sales(store, customer_id, as_of)}
    orders = list(known.values())
    first = first_visible([len(o["lines"]) for o in orders])
    return orders[:first], orders[first:]


def history(store: Store, customer_id: str, as_of: str, ordered: Record | None = None) -> Record:
    """`order_history`, and `earlier_orders` if some orders are too old to list.

    Fields at their usual value are left out. With `ordered`, the product of a new order, listed
    lines holding an earlier version of it are marked.
    """
    older, listed = _split(store, customer_id, as_of)
    versions = {p["sku"] for p in earlier_versions(store, ordered)} if ordered else set()
    entries = {o["order_id"]: _order_header(o) for o in listed}
    for s in _known_sales(store, customer_id, as_of):
        if s.order["order_id"] in entries:
            entry = _ledger_line(s, store.descriptions[s.product["sku"]])
            if s.product["sku"] in versions:
                entry["earlier_version_of_new_order"] = True
            entries[s.order["order_id"]]["lines"].append(entry)
    out: Record = {}
    if older:
        out["earlier_orders"] = {
            "orders": len(older),
            "lines": sum(len(o["lines"]) for o in older),
            "first_order_date": day(older[0]["ordered_at"]),
        }
    return out | {"order_history": list(entries.values())}


def earlier_versions(store: Store, product: Record) -> list[Record]:
    """The product's previous generations, latest first."""
    out = []
    while product["predecessor_sku"] is not None:
        product = store.products[product["predecessor_sku"]]
        out.append(product)
    return out


def _order_header(order: Record) -> Record:
    entry: Record = {"date": day(order["ordered_at"])}
    if order["gift_option"]:
        entry["gift_option"] = True
    if order["ship_to"] != "home":
        entry["ship_to"] = order["ship_to"]
    return entry | {"lines": []}


def _ledger_description(product: Record) -> Record:
    # Ledgers are most of the token cost. The sizes on offer say nothing about the customer, and
    # many other attributes only repeat the title.
    attributes = {k: v for k, v in product["attributes"].items() if k != "sizes" and not _says(product["title"], v)}
    return _describe(product, attributes)


def _ledger_line(s: _Sale, description: Record) -> Record:
    entry = description | _choices(s.line)
    if s.line["qty"] != 1:
        entry["qty"] = s.line["qty"]
    entry["unit_price"] = s.line["unit_price"]
    if s.line["discount_pct"]:
        entry["discount_pct"] = s.line["discount_pct"]
    if s.returned:
        entry["returned"] = {"date": day(s.returned["returned_at"]), "reason": s.returned["reason"]}
    return entry


def _says(title: str, value: Any) -> bool:
    plain = lambda text: str(text).lower().replace("'", "")  # noqa: E731
    return re.search(rf"(?<!\w){re.escape(plain(value))}(?!\w)", plain(title)) is not None


def _describe(product: Record, attributes: Record) -> Record:
    entry = {k: product[k] for k in ("title", "brand", "category", "subcategory")}
    attributes = {k: v for k, v in attributes.items() if v not in (None, "", [])}
    return entry | ({"attributes": attributes} if attributes else {})


def _choices(line: Record) -> Record:
    """The size, and the SKU's variant code when that is something else, such as a colour."""
    entry: Record = {}
    if line["size"] is not None:
        entry["size"] = line["size"]
    variant = line["sku"][len(base_sku(line["sku"])) + 1 :]
    if variant and variant != str(line["size"]):
        entry["variant"] = variant
    return entry


def ordered_product(store: Store, checkout: Record) -> Record:
    return store.products[base_sku(checkout["line"]["sku"])]


def new_order(store: Store, checkout: Record) -> Record:
    line, product = checkout["line"], ordered_product(store, checkout)
    earlier = earlier_versions(store, product)
    version: Record = {"replaces_earlier_version": bool(earlier)}
    if earlier:
        version["earlier_version"] = earlier[0]["title"]
    return {
        **_describe(product, product["attributes"]),
        **version,
        **_choices(line),
        "qty": line["qty"],
        "list_price": product["price"],
        "unit_price": line["unit_price"],
        "discount_pct": line["discount_pct"],
        "gift_option": checkout["gift_option"],
        "ship_to": checkout["ship_to"],
    }


# --- figures about the customer ----------------------------------------------------------------


def customer_stats(store: Store, checkout: Record) -> Record:
    """Figures over the customer's whole ledger, including orders too old to be listed."""
    as_of, line, product = checkout["as_of"], checkout["line"], ordered_product(store, checkout)
    mine = _known_sales(store, checkout["customer_id"], as_of)
    in_category = [s for s in mine if s.product["category"] == product["category"]]
    in_subcategory = [s for s in in_category if s.product["subcategory"] == product["subcategory"]]

    out: Record = {"all_categories": {"orders": len({s.order["order_id"] for s in mine}), **_rate(mine)}}
    if mine:
        gap = when(as_of).date() - when(mine[-1].order["ordered_at"]).date()
        out["all_categories"]["days_since_last_order"] = gap.days
    out["this_category"] = {"bought_before": bool(in_category), **_rate(in_category)}
    out["this_subcategory"] = {"bought_before": bool(in_subcategory), **_rate(in_subcategory)}
    if versions := [p["sku"] for p in earlier_versions(store, product)]:
        bought = [s for s in mine if s.product["sku"] in versions]
        out["earlier_versions_of_new_order"] = {"bought_before": bool(bought), **_rate(bought)}
    if line["size"] is not None:
        out["sizes"] = _sizes(mine, product, line["size"])
    out["price"] = _price(mine, line["unit_price"])
    return out


def _rate(sales: Iterable[_Sale]) -> Record:
    sales = list(sales)
    back = sum(s.returned is not None for s in sales)
    counts: Record = {"lines": len(sales), "returned_lines": back}
    return counts | ({"return_rate": round(back / len(sales), 3)} if sales else {})


def _price(mine: list[_Sale], now: float) -> Record:
    out: Record = {"this_item": now}
    if mine:
        paid = [s.line["unit_price"] for s in mine]
        typical = median(paid)
        out |= {"customer_median": round(typical, 2), "customer_max": max(paid)}
        if typical:
            out["ratio_to_customer_median"] = round(now / typical, 2)
    return out


# Listings do not say which garments are worn on the legs, but titles do.
_BOTTOMS = re.compile(
    r"\b(pants|trousers|jeans|chinos|shorts|leggings|joggers|skirt|tights|briefs|boxers|trunks|jammers|bibs?)\b", re.I
)


def _size_scale(product: Record, size: Any) -> str:
    text = str(size).upper()
    if re.fullmatch(r"\d*X*[SL]|M", text):
        return "letters, bottoms" if _BOTTOMS.search(product["title"]) else "letters, tops"
    return "numbers" if re.fullmatch(r"\d+(\.\d+)?", text) else "ages"


def _same_size_system(a: Record, size_a: Any, b: Record, size_b: Any) -> bool:
    """Men's, women's and children's sizes are kept apart; unisex goes with men's and women's."""
    if _size_scale(a, size_a) != _size_scale(b, size_b):
        return False
    departments = {p["attributes"].get("department") or "unisex" for p in (a, b)}
    return len(departments) == 1 or ("unisex" in departments and "kids" not in departments)


def _sizes(mine: list[_Sale], product: Record, size: Any) -> Record:
    kept: Counter[str] = Counter()
    returned: Counter[str] = Counter()
    for s in mine:
        if s.line["size"] is not None and _same_size_system(product, size, s.product, s.line["size"]):
            (returned if s.returned else kept)[str(s.line["size"])] += 1
    # Lists of pairs rather than {"39": 4}, because "39" is not a legal XML element name.
    pairs = lambda c: [{"size": k, "lines": n} for k, n in sorted(c.items())]  # noqa: E731
    return {"this_item": size, "kept": pairs(kept), "returned": pairs(returned)}


# --- the track record of products ----------------------------------------------------------------


@dataclass
class _Month:
    """One product's sales in one month, by any customer, and what came back of them. Holds the future."""

    number: int
    units: int = 0
    returned: Counter[int] = field(default_factory=Counter)  # by month of return
    reasons: Counter[str] = field(default_factory=Counter)  # not dated: see _track_record_of
    dated_reasons: list[tuple[int, str, int]] = field(default_factory=list)  # month of return, reason, units


def _months_by_product(store: Store) -> dict[str, list[_Month]]:
    """Per SKU, oldest first. Adds the customers whose single orders we hold to all the others."""
    months: dict[tuple[str, int], _Month] = {}

    def month_of(sku: str, number: int) -> _Month:
        key = (sku, number)
        if key not in months:
            months[key] = _Month(number)
        return months[key]

    for r in store.product_months:
        m = month_of(r["sku"], _month_number(r["month"]))
        m.units += r["units_sold"]
        for reason, units in r["reasons"].items():
            m.reasons[reason] += units
        for name, units in r["returned_by_month"].items():
            m.returned[_month_number(name)] += units
    for s in chain.from_iterable(store.sales.values()):
        units = s.line["qty"]
        m = month_of(s.product["sku"], _month_number(day(s.order["ordered_at"])))
        m.units += units
        if s.returned:
            back = _month_number(day(s.returned["returned_at"]))
            m.returned[back] += units
            m.dated_reasons.append((back, s.returned["reason"], units))

    out: dict[str, list[_Month]] = {sku: [] for sku in store.products}
    for (sku, _), m in sorted(months.items(), key=lambda pair: pair[0]):
        if m.units:
            out[sku].append(m)
    return out


@dataclass(frozen=True)
class _TrackRecord:
    """One product, from full months before some moment."""

    units: int
    returned: int  # so far, of all units
    rated: tuple[int, int]  # units old enough for returns to have arrived, and how many came back
    latest: tuple[int, int] | None  # the same for the latest 3 rated months, if there are more than 3
    reasons: Counter[str]


def _track_records(store: Store, today: int) -> dict[str, _TrackRecord]:
    """Per SKU, up to the month before month number `today`."""
    if today not in store.track_records:
        store.track_records[today] = {sku: _track_record_of(ms, today) for sku, ms in store.months.items()}
    return store.track_records[today]


def _track_record_of(months: list[_Month], today: int) -> _TrackRecord:
    """Reasons are booked per month of sale with no return date, so those of a month that can still
    see returns would give away the future. They are withheld until it is closed."""
    units = returned = 0
    rated: list[tuple[int, int]] = []
    reasons: Counter[str] = Counter()
    for m in months:
        if m.number >= today:
            break
        back = sum(n for month, n in m.returned.items() if month < today)
        units += m.units
        returned += back
        age = today - 1 - m.number  # full months since the month of sale
        if age >= MONTHS_TO_RATE:
            rated.append((m.units, back))
        if age >= MONTHS_TO_LAST_RETURN:
            reasons.update(m.reasons)
            for month, reason, n in m.dated_reasons:
                reasons[reason] += n if month < today else 0
    latest = _added(rated[-3:]) if len(rated) > 3 else None
    return _TrackRecord(units, returned, _added(rated), latest, reasons)


def _added(pairs: Iterable[tuple[int, int]]) -> tuple[int, int]:
    pairs = list(pairs)
    return sum(units for units, _ in pairs), sum(back for _, back in pairs)


def product_stats(store: Store, checkout: Record) -> Record:
    """How this product, the version before it, and its shelf have done, up to the last full month."""
    product, now = ordered_product(store, checkout), when(checkout["as_of"]).date()
    today = _month_number(now.isoformat())
    known = _track_records(store, today)
    shelf = [p for p in store.shelves[product["category"]] if when(p["listed_on"]).date() <= now]
    out: Record = {
        "covers": {"from": store.first_month, "to": _month_name(today - 1)},
        "this_product": _describe_record(product, known, now),
    }
    if earlier := earlier_versions(store, product):
        out["earlier_version"] = {"title": earlier[0]["title"], **_describe_record(earlier[0], known, now)}
    out["subcategory"] = {
        "name": product["subcategory"],
        **_spread([known[p["sku"]] for p in shelf if p["subcategory"] == product["subcategory"]]),
    }
    out["category"] = {"name": product["category"], **_spread([known[p["sku"]] for p in shelf])}
    return out


def _describe_record(product: Record, known: dict[str, _TrackRecord], now: date) -> Record:
    record = known[product["sku"]]
    out: Record = {"days_since_launch": (now - when(product["listed_on"]).date()).days}
    if (ended := product["discontinued_on"]) and when(ended).date() < now:
        out["discontinued_on"] = day(ended)
    out["units_sold"] = record.units
    if not record.units:
        return out
    units, back = record.rated
    if record.units > units:
        out["too_recent_to_rate"] = {"units_sold": record.units - units, "units_returned_so_far": record.returned - back}
    out["lifetime"] = _unit_rate(record.rated)
    if record.latest:
        out["latest_3_rated_months"] = _unit_rate(record.latest)
    if why := +record.reasons:
        top = sorted(why.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        out["top_return_reasons"] = [{"reason": k, "units": n} for k, n in top]
    return out


def _unit_rate(rated: tuple[int, int]) -> Record:
    units, back = rated
    out: Record = {"units_rated": units, "units_returned": back}
    return out | ({"return_rate": round(back / units, 3)} if units >= MIN_RATED_UNITS else {})


def _spread(records: list[_TrackRecord]) -> Record:
    """Totals over a group of products, and how their return rates are spread."""
    rates = [r.rated[1] / r.rated[0] for r in records if r.rated[0] >= MIN_RATED_UNITS]
    out = {"products": len(records), **_unit_rate(_added(r.rated for r in records))}
    out["products_with_a_rate"] = len(rates)
    if len(rates) >= MIN_RATED_PRODUCTS:
        cuts = quantiles(rates, n=10, method="inclusive")
        out["product_return_rates"] = {f"percentile_{p}": round(cuts[p // 10 - 1], 3) for p in (10, 50, 90)}
    return out


# --- questions -----------------------------------------------------------------------------------

_LEGENDS = {
    "order_history": "In `order_history`, `returned` marks a line that was sent back; every other line "
    "has been kept so far. A field left out means quantity 1, no discount, no gift option, or shipped home.",
    "product_stats": "`product_stats` covers all customers of the store. Its rates use only sales old "
    f"enough for returns to have arrived, and are given from {MIN_RATED_UNITS} units up.",
}
# Only for customers with more orders than a request lists.
_WINDOW_LEGENDS = {
    "order_history": "`order_history` lists only the most recent orders; `earlier_orders` counts the ones before.",
    "customer_stats": "`customer_stats` covers all of the customer's orders, including `earlier_orders`.",
}
_RETURNED = {
    "type": "noul",
    "instructions": "Will the customer return the item in `new_order`?",
    "criteria": {
        "true_description": "The customer sends the item back to the store, for any reason: the "
        "size, a fault, a mismatch with the listing, late arrival or a change of mind.",
        "false_description": "The customer keeps the item.",
    },
}
_RETURN_RISK = {
    "type": "score",
    "instructions": "How likely is the customer to return the item in `new_order`?",
    "criteria": [  # equal steps, so the score maps to a chance in a straight line
        "Very low: a 0% to 20% chance of a return",
        "Low: a 20% to 40% chance of a return",
        "Medium: a 40% to 60% chance of a return",
        "High: a 60% to 80% chance of a return",
        "Very high: an 80% to 100% chance of a return",
    ],
}
_ATYPICAL = {
    "type": "noul",
    "instructions": "Is `new_order` out of character for this customer, given `order_history`? "
    "When there are only a few past orders, judge by what those few suggest about the customer.",
    "criteria": {
        "true_description": "The item fits neither this customer nor anyone they appear to buy for: "
        "it is at odds with the interests, household, tastes and spending that `order_history` "
        "shows or points to.",
        "false_description": "The item fits the customer or someone they appear to buy for. In "
        "character too are: a new interest or life stage that `order_history` already points to, "
        "something new from a customer who often tries new things, and a usual kind of item in a "
        "different size.",
    },
}


def _yes_no(question: str, yes: str, no: str) -> Record:
    return {"type": "noul", "instructions": question,
            "criteria": {"true_description": yes, "false_description": no}}  # fmt: skip


def _child(ages: str) -> Record:
    return _yes_no(
        f"Judging by `order_history`, does a child aged {ages} live in the customer's household?",
        f"At least one child aged {ages} lives with the customer as of `today`.",
        "No child of that age lives with the customer, though one may visit or receive gifts.",
    )


def _pet(animal: str) -> Record:
    return _yes_no(
        f"Judging by `order_history`, does the customer have a {animal} as of `today`?",
        f"A {animal} lives with the customer now.",
        f"No {animal} lives with the customer now, though they may have had one before or buy for "
        "someone else's.",
    )


_EVENTS = {
    "new_baby": "A baby was born or adopted into the household.",
    "pregnancy_loss": "A pregnancy ended in loss.",
    "moved_home": "Moved to another home.",
    "first_home": "Moved into the first home of their own.",
    "new_job": "Started a new job.",
    "job_loss": "Lost their job.",
    "retirement": "Retired from work.",
    "marriage": "Got married.",
    "divorce": "Divorced or separated.",
    "bereavement": "Someone close to them died.",
    "new_pet": "Got a new pet.",
    "pet_died": "A pet died.",
    "new_hobby": "Took up a new hobby or interest.",
    "dropped_hobby": "Gave up a hobby or interest.",
    "injury_or_illness": "Had an injury or illness.",
    "started_studies": "Started a course of study.",
    "child_left_home": "A child moved out of the household.",
    "became_carer": "Began caring for a relative or another adult.",
    "income_up": "Their income rose clearly.",
    "income_down": "Their income fell clearly.",
    "none": "None of these happened in that period.",
}

_PERSONA_QUESTIONS = {
    "gender": {
        "type": "choice",
        "instructions": "Judging by `order_history`, what is the gender of the customer, "
        "the person who holds the account?",
        "criteria": {"woman": "A woman.", "man": "A man.", "nonbinary": "A nonbinary person."},
    },
    "age_band": {
        "type": "choice",
        "instructions": "Judging by `order_history`, how old is the customer, the person who holds "
        "the account, as of `today`?",
        "criteria": {
            "18-29": "18 to 29 years old.",
            "30-44": "30 to 44 years old.",
            "45-59": "45 to 59 years old.",
            "60+": "60 years old or older.",
        },
    },
    "affluence": {
        "type": "choice",
        "instructions": "Judging by `order_history`, how well off is the customer, counting savings "
        "and property as well as income?",
        "criteria": {
            "low": "Little or nothing to fall back on; money is tight.",
            "middle": "Comfortable, with some savings.",
            "high": "Wealthy, with plenty of savings or property.",
        },
    },
    "bargain_hunter": _yes_no(
        "Judging by `order_history`, is the customer a bargain hunter?",
        "They make a habit of waiting for discounts and choosing the cheaper of similar items.",
        "They buy when they want something, with little regard for discounts or cheaper options.",
    ),
    "child_under_5": _child("under 5"),
    "child_5_to_12": _child("5 to 12"),
    "teen": _child("13 to 17"),
    "has_dog": _pet("dog"),
    "has_cat": _pet("cat"),
    "recent_event": {
        "type": "choice",
        "instructions": "Judging by `order_history`, which of these is the most recent change in "
        "the customer's life during the 12 months before `today`?",
        "criteria": _EVENTS,
    },
}


def questions(condition: str, windowed: bool = False) -> dict[str, Record]:
    """The instructions name only what the request shows. `windowed`: it has `earlier_orders`."""
    parts = _PARTS[condition]
    if condition == "persona":
        return {k: _worded(q, "", ("order_history",), windowed) for k, q in _PERSONA_QUESTIONS.items()}
    basis = f" Judge from {_listing(('new_order', *parts))}."
    asked = (("returned", _RETURNED), ("return_risk", _RETURN_RISK))
    out = {k: _worded(q, basis, parts, windowed) for k, q in asked}
    if "order_history" in parts:
        out["atypical"] = _worded(_ATYPICAL, "", ("order_history",), windowed)
    return out


def _worded(question: Record, basis: str, parts: tuple[str, ...], windowed: bool) -> Record:
    legends = [_LEGENDS[p] for p in parts if p in _LEGENDS]
    if windowed:
        legends += [_WINDOW_LEGENDS[p] for p in parts if p in _WINDOW_LEGENDS]
    return question | {"instructions": " ".join([question["instructions"] + basis, *legends])}


def _listing(keys: tuple[str, ...]) -> str:
    *most, last = (f"`{k}`" for k in keys)
    return f"{', '.join(most)} and {last}" if most else last


# --- requests -----------------------------------------------------------------------------------


def build(store: Store, condition: str) -> list[Item]:
    """The items of one condition, in an order unrelated to the store files.

    The order is the same in every condition, so any first N cover the same checkouts. It deals out
    one checkout per customer, then a second one, so that any first N cover many customers.
    """
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}; expected one of {', '.join(CONDITIONS)}")
    if condition == "persona":
        return _build_persona(store)
    checkouts = _dealt(store.checkouts)
    if condition in _ON_A_SAMPLE:
        checkouts = checkouts[:SAMPLE]
    items = []
    for c in checkouts:
        content = _content(store, c, condition)
        items.append(_item(condition, content, "checkout_id", c["checkout_id"]))
    return items


def _dealt(checkouts: list[Record]) -> list[Record]:
    rounds: list[tuple[int, Record]] = []
    dealt: Counter[str] = Counter()
    for c in sorted(checkouts, key=lambda c: _digest(c["checkout_id"])):
        rounds.append((dealt[c["customer_id"]], c))
        dealt[c["customer_id"]] += 1
    return [c for _, c in sorted(rounds, key=lambda pair: pair[0])]  # stable, so hash order within a round


def _content(store: Store, checkout: Record, condition: str) -> Record:
    parts = _PARTS[condition]
    content = {"today": day(checkout["as_of"]), "new_order": new_order(store, checkout)}
    if "product_stats" in parts:
        content["product_stats"] = product_stats(store, checkout)
    if "order_history" in parts:
        ordered = ordered_product(store, checkout)
        content |= _known_customer(store, checkout["customer_id"], checkout["as_of"], ordered)
    if "customer_stats" in parts:
        content["customer_stats"] = customer_stats(store, checkout)
    return content


def build_past(store: Store, order: Record, line: Record) -> Item:
    """The `full` request about a past order line, as if it were a checkout at the moment it was ordered.

    Events at that moment are not shown, so the order itself and its other lines stay out.
    """
    checkout = {
        **{k: order[k] for k in ("customer_id", "gift_option", "ship_to")},
        "as_of": order["ordered_at"],
        "line": {k: line[k] for k in CHECKOUT_LINE.split()},
    }
    key = line_key(order, line)
    item = _item("full", _content(store, checkout, "full"), "order_line", key)
    return replace(item, id=f"past-{_digest(key)[:12]}", suite="shop_past")


def line_key(order: Record, line: Record) -> str:
    """Names an order line, in the same way as `Line.key` in baselines.py."""
    return f"{order['order_id']}/{line['line_id']}"


def _known_customer(store: Store, customer_id: str, as_of: str, ordered: Record | None = None) -> Record:
    record = {k: v for k, v in store.customers[customer_id].items() if k != "customer_id"}
    return {"customer": record, **history(store, customer_id, as_of, ordered)}


def _build_persona(store: Store) -> list[Item]:
    moments: dict[str, str] = {}
    for c in store.checkouts:
        if moments.setdefault(c["customer_id"], c["as_of"]) != c["as_of"]:
            raise ValueError(f"customer {c['customer_id']}: checkouts at different moments")
    items = []
    for customer_id in sorted(moments, key=_digest):
        as_of = moments[customer_id]
        content = {"today": day(as_of), **_known_customer(store, customer_id, as_of)}
        items.append(_item("persona", content, "customer_id", customer_id))
    return items


def _item(condition: str, content: Record, id_field: str, record_id: str) -> Item:
    item = Item(
        id=f"{condition}-{_digest(record_id)[:12]}",
        suite=f"shop_{condition}",
        input=to_xml(content) if condition == "raw_xml" else to_json(content),
        questions=questions(condition, windowed="earlier_orders" in content),
        meta={id_field: record_id, "condition": condition},
    )
    validate(item)
    return item


def _digest(record_id: str) -> str:
    return hashlib.sha256(record_id.encode()).hexdigest()


def to_json(content: Record) -> str:
    return json.dumps(content, ensure_ascii=False, separators=(",", ":"))


_ENTRY_NAMES = {"order_history": "order", "lines": "line"}


def to_xml(content: Record) -> str:
    """Same names and values as the JSON. List entries become repeated child elements."""
    return ET.tostring(_element("request", content), encoding="unicode")


def _element(name: str, value: Any) -> ET.Element:
    if not re.fullmatch(r"[A-Za-z_][\w.-]*", name):
        raise ValueError(f"{name!r} cannot be an XML element name")
    node = ET.Element(name)
    if isinstance(value, dict):
        node.extend(_element(k, v) for k, v in value.items())
    elif isinstance(value, list):
        node.extend(_element(_ENTRY_NAMES.get(name, "entry"), v) for v in value)
    else:
        node.text = value if isinstance(value, str) else json.dumps(value)
    return node


# --- command line -------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> None:
    from .. import MODEL
    from ..client import estimate_tokens

    parser = argparse.ArgumentParser(prog="python -m gd2.shop.view", description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=STORE_DIR)
    parser.add_argument("--show", type=int, metavar="N", help="print item N (from 0) instead of the table")
    parser.add_argument("--condition", choices=CONDITIONS, default="full", help="which condition --show uses")
    args = parser.parse_args(argv)
    store = load_store(args.store)

    if args.show is not None:
        item = build(store, args.condition)[args.show]
        print(f"{item.id}  {item.meta}\n\n{_pretty(item.input)}\n")
        print(json.dumps(item.questions, indent=2, ensure_ascii=False))
        return

    print(f"{'condition':<14}{'items':>6}{'est. tokens':>13}{'mean':>8}{'max':>8}")
    for condition in CONDITIONS:
        sizes = [estimate_tokens(item.request(MODEL)) for item in build(store, condition)]
        note = f"  OVER {TOKEN_LIMIT:,}: {sum(s > TOKEN_LIMIT for s in sizes)}" if max(sizes) > TOKEN_LIMIT else ""
        print(f"{condition:<14}{len(sizes):>6}{sum(sizes):>13,}{sum(sizes) // len(sizes):>8,}{max(sizes):>8,}{note}")


def _pretty(text: str) -> str:
    if text.startswith("<"):
        root = ET.fromstring(text)
        ET.indent(root)
        return ET.tostring(root, encoding="unicode")
    return json.dumps(json.loads(text), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
