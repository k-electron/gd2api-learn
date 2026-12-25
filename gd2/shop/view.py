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
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from functools import cache, cached_property
from pathlib import Path
from statistics import median
from typing import Any

from ..schema import DATA_DIR, Item, validate

STORE_DIR = DATA_DIR / "shop" / "store"
CONDITIONS = ("no_history", "raw", "raw_stats", "raw_xml", "persona")
MIN_PRODUCT_SALES = 5  # below this, a product's own return rate is noise, so only the count is given
TOKEN_LIMIT = 12_000

RETURN_REASONS = {
    "too_small", "too_large", "defective", "not_as_described",
    "changed_mind", "arrived_late", "no_reason_given",
}  # fmt: skip
FIELDS = {
    "products": "sku title brand category subcategory price listed_on attributes",
    "customers": "customer_id account_opened region loyalty_tier marketing_opt_in",
    "orders": "order_id customer_id ordered_at gift_option ship_to lines",
    "returns": "order_id line_id returned_at reason",
    "checkouts": "checkout_id customer_id as_of gift_option ship_to line",
}
CHECKOUT_LINE = "sku size qty unit_price discount_pct"
ORDER_LINE = "line_id " + CHECKOUT_LINE

Record = dict[str, Any]


@dataclass(frozen=True)
class Store:
    products: dict[str, Record]
    customers: dict[str, Record]
    orders: list[Record]  # oldest first
    returns: dict[tuple[str, str], Record]  # by (order_id, line_id)
    checkouts: list[Record]

    @cached_property
    def sales(self) -> list[_Sale]:
        """Every order line ever, oldest first. Only `_known_sales` may read this: it hides the future."""
        out = []
        for o in self.orders:
            for line in o["lines"]:
                back = self.returns.get((o["order_id"], line["line_id"]))
                out.append(_Sale(o, line, self.products[base_sku(line["sku"])], back))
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
    """Read the five store tables. Raises ValueError on anything the spec does not list."""
    tables = {name: list(_read(Path(path) / f"{name}.jsonl", fields)) for name, fields in FIELDS.items()}
    products = _index("products", tables["products"], "sku")
    customers = _index("customers", tables["customers"], "customer_id")
    orders = _index("orders", tables["orders"], "order_id")
    _index("checkouts", tables["checkouts"], "checkout_id")

    for p in products.values():
        if not isinstance(p["attributes"], dict):
            raise ValueError(f"product {p['sku']}: attributes must be an object")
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

    oldest_first = sorted(orders.values(), key=lambda o: (when(o["ordered_at"]), o["order_id"]))
    return Store(products, customers, oldest_first, returns, tables["checkouts"])


def _read(path: Path, fields: str) -> Iterator[Record]:
    with path.open(encoding="utf-8") as f:
        for number, text in enumerate(f, 1):
            if text.strip():
                record = json.loads(text)
                _check_fields(f"{path.name}:{number}", record, fields)
                yield record


def _check_fields(where: str, record: Any, fields: str) -> None:
    want = set(fields.split())
    got = set(record) if isinstance(record, dict) else set()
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


def _known_sales(store: Store, as_of: str) -> list[_Sale]:
    """What was ordered before `as_of`, and sent back by then. All history and stats start here."""
    now = when(as_of)
    known = []
    for s in store.sales:
        if when(s.order["ordered_at"]) >= now:
            break
        if s.returned and when(s.returned["returned_at"]) >= now:
            s = replace(s, returned=None)
        known.append(s)
    return known


def history(store: Store, customer_id: str, as_of: str) -> list[Record]:
    """The customer's ledger before `as_of`. Fields at their usual value are left out."""
    orders: dict[str, Record] = {}
    for s in _known_sales(store, as_of):
        if s.order["customer_id"] != customer_id:
            continue
        entry = orders.setdefault(s.order["order_id"], _order_header(s.order))
        entry["lines"].append(_ledger_line(s))
    return list(orders.values())


def _order_header(order: Record) -> Record:
    entry: Record = {"date": day(order["ordered_at"])}
    if order["gift_option"]:
        entry["gift_option"] = True
    if order["ship_to"] != "home":
        entry["ship_to"] = order["ship_to"]
    return entry | {"lines": []}


def _ledger_line(s: _Sale) -> Record:
    # The range of sizes on offer says nothing about the customer and is the longest attribute.
    attributes = {k: v for k, v in s.product["attributes"].items() if k != "sizes"}
    entry = _describe(s.product, attributes) | _choices(s.line)
    if s.line["qty"] != 1:
        entry["qty"] = s.line["qty"]
    entry["unit_price"] = s.line["unit_price"]
    if s.line["discount_pct"]:
        entry["discount_pct"] = s.line["discount_pct"]
    if s.returned:
        entry["returned"] = {"date": day(s.returned["returned_at"]), "reason": s.returned["reason"]}
    return entry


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


def new_order(store: Store, checkout: Record) -> Record:
    line = checkout["line"]
    product = store.products[base_sku(line["sku"])]
    return {
        **_describe(product, product["attributes"]),
        **_choices(line),
        "qty": line["qty"],
        "list_price": product["price"],
        "unit_price": line["unit_price"],
        "discount_pct": line["discount_pct"],
        "gift_option": checkout["gift_option"],
        "ship_to": checkout["ship_to"],
    }


# --- figures the store could compute -----------------------------------------------------------


def stats(store: Store, customer_id: str, checkout: Record) -> Record:
    as_of, line = checkout["as_of"], checkout["line"]
    product = store.products[base_sku(line["sku"])]
    everyone = _known_sales(store, as_of)
    mine = [s for s in everyone if s.order["customer_id"] == customer_id]
    in_category = [s for s in mine if s.product["category"] == product["category"]]
    in_subcategory = [s for s in in_category if s.product["subcategory"] == product["subcategory"]]

    out: Record = {"customer": {"orders": len({s.order["order_id"] for s in mine}), **_rate(mine)}}
    if mine:
        gap = when(as_of).date() - when(mine[-1].order["ordered_at"]).date()
        out["customer"]["days_since_last_order"] = gap.days
    out["customer_in_this_category"] = {"bought_before": bool(in_category), **_rate(in_category)}
    out["customer_in_this_subcategory"] = {"bought_before": bool(in_subcategory), **_rate(in_subcategory)}
    if line["size"] is not None:
        out["customer_sizes"] = _sizes(mine, product, line["size"])
    out["price"] = _price(mine, line["unit_price"])
    out["all_customers_this_category"] = _rate(s for s in everyone if s.product["category"] == product["category"])
    this_product = _rate(s for s in everyone if s.product is product)
    if this_product["lines"] < MIN_PRODUCT_SALES:
        this_product = {"lines": this_product["lines"]}
    out["all_customers_this_product"] = this_product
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


# --- questions -----------------------------------------------------------------------------------

_LEGEND = (
    "In `order_history`, `returned` marks a line that was sent back; every other line has been kept "
    "so far. A field left out means quantity 1, no discount, no gift option, or shipped home."
)
_RETURN_CONTEXT = (
    "Judge from `new_order` and from `customer`, `order_history` and `stats` where these are given."
)
_RETURNED = {
    "type": "noul",
    "instructions": f"Will the customer return the item in `new_order`? {_RETURN_CONTEXT}",
    "criteria": {
        "true_description": "The customer sends the item back to the store, for any reason: the "
        "size, a fault, a mismatch with the listing, late arrival or a change of mind.",
        "false_description": "The customer keeps the item.",
    },
}
_RETURN_RISK = {
    "type": "score",
    "instructions": f"How likely is the customer to return the item in `new_order`? {_RETURN_CONTEXT}",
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
        "false_description": "The item fits the customer or someone they appear to buy for. A new "
        "interest or life stage that `order_history` already points to is in character, and so is "
        "a usual kind of item in a different size.",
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

_CHECKOUT_QUESTIONS = {"returned": _RETURNED, "return_risk": _RETURN_RISK, "atypical": _ATYPICAL}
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


def _with_legend(questions: dict[str, Record]) -> dict[str, Record]:
    return {k: q | {"instructions": f"{q['instructions']} {_LEGEND}"} for k, q in questions.items()}


def questions(condition: str) -> dict[str, Record]:
    if condition == "no_history":
        return {k: q for k, q in _CHECKOUT_QUESTIONS.items() if k != "atypical"}
    return _with_legend(_PERSONA_QUESTIONS if condition == "persona" else _CHECKOUT_QUESTIONS)


# --- requests -----------------------------------------------------------------------------------


def build(store: Store, condition: str) -> list[Item]:
    """The items of one condition, in an order unrelated to the store files.

    The order is the same in every condition, so any first N cover the same checkouts.
    """
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}; expected one of {', '.join(CONDITIONS)}")
    if condition == "persona":
        return _build_persona(store)
    checkouts = sorted(store.checkouts, key=lambda c: _digest(c["checkout_id"]))
    if condition == "raw_xml":
        checkouts = checkouts[: round(len(checkouts) / 3)]
    items = []
    for c in checkouts:
        content = _content(store, c, condition)
        text = to_xml(content) if condition == "raw_xml" else to_json(content)
        items.append(_item(condition, text, "checkout_id", c["checkout_id"]))
    return items


def _content(store: Store, checkout: Record, condition: str) -> Record:
    content = {"today": day(checkout["as_of"]), "new_order": new_order(store, checkout)}
    if condition == "no_history":
        return content
    customer_id = checkout["customer_id"]
    content |= _known_customer(store, customer_id, checkout["as_of"])
    if condition == "raw_stats":
        content["stats"] = stats(store, customer_id, checkout)
    return content


def _known_customer(store: Store, customer_id: str, as_of: str) -> Record:
    record = {k: v for k, v in store.customers[customer_id].items() if k != "customer_id"}
    return {"customer": record, "order_history": history(store, customer_id, as_of)}


def _build_persona(store: Store) -> list[Item]:
    moments: dict[str, str] = {}
    for c in store.checkouts:
        if moments.setdefault(c["customer_id"], c["as_of"]) != c["as_of"]:
            raise ValueError(f"customer {c['customer_id']}: checkouts at different moments")
    items = []
    for customer_id in sorted(moments, key=_digest):
        as_of = moments[customer_id]
        content = {"today": day(as_of), **_known_customer(store, customer_id, as_of)}
        items.append(_item("persona", to_json(content), "customer_id", customer_id))
    return items


def _item(condition: str, text: str, id_field: str, record_id: str) -> Item:
    item = Item(
        id=f"{condition}-{_digest(record_id)[:12]}",
        suite=f"shop_{condition}",
        input=text,
        questions=questions(condition),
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
    parser.add_argument("--condition", choices=CONDITIONS, default="raw_stats", help="which condition --show uses")
    args = parser.parse_args(argv)
    store = load_store(args.store)

    if args.show is not None:
        item = build(store, args.condition)[args.show]
        print(f"{item.id}  {item.meta}\n\n{_pretty(item.input)}\n")
        print(json.dumps(item.questions, indent=2, ensure_ascii=False))
        return

    print(f"{'condition':<12}{'items':>6}{'est. tokens':>13}{'mean':>8}{'max':>8}")
    for condition in CONDITIONS:
        sizes = [estimate_tokens(item.request(MODEL)) for item in build(store, condition)]
        note = f"  OVER {TOKEN_LIMIT:,}: {sum(s > TOKEN_LIMIT for s in sizes)}" if max(sizes) > TOKEN_LIMIT else ""
        print(f"{condition:<12}{len(sizes):>6}{sum(sizes):>13,}{sum(sizes) // len(sizes):>8,}{max(sizes):>8,}{note}")


def _pretty(text: str) -> str:
    if text.startswith("<"):
        root = ET.fromstring(text)
        ET.indent(root)
        return ET.tostring(root, encoding="unicode")
    return json.dumps(json.loads(text), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
