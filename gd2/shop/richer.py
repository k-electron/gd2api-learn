"""More columns for the GBM: what a good analyst would add from the store's records.

Every column is known when the line is ordered. Counts, days and prices are on a log scale, which changes nothing
for trees and helps a regression; None means there is nothing to measure. Not used, although the store has them:
loyalty tier and marketing choice, because the store keeps only today's value, which later purchases may have
changed, and the other lines of the same order, because a checkout has one line.
"""

from __future__ import annotations

import math
from bisect import bisect_left
from collections import defaultdict
from datetime import timedelta
from statistics import fmean, median
from typing import Any, Sequence

from gd2.shop import view
from gd2.shop.baselines import SETTLED, Line, return_rate
from gd2.shop.view import MIN_RATED_UNITS, RETURN_REASONS, Store, when

Value = float | None

KINDS = ("category_code", "subcategory_code", "region_code")  # numbers that stand for names
NAMES = (
    *KINDS, "month_of_year",
    # the customer
    "log_items", "log_returns", "raw_return_rate", "log_category_items", "log_category_returns", "category_return_rate",
    "log_subcategory_items", "log_subcategory_returns", "subcategory_return_rate", "log_days_since_order",
    "log_days_since_return", "log_orders_90d", "log_items_90d", "log_returns_90d", "log_orders_365d", "log_items_365d",
    "log_returns_365d", "log_account_days",
    # price
    "log_list_price", "log_list_price_ratio_subcategory", "log_usual_price", "log_highest_price", "usual_discount", "discount_over_usual",
    # size, among the customer's lines whose size can be compared
    "log_same_size_kept", "log_same_size_returned", "log_sized_kept", "log_sized_returned", "log_returned_for_size",
    # the product, all customers, full months only
    "log_product_days", "log_product_units", "log_product_returns", "product_rated_rate", "log_latest_units", "latest_rate",
    "latest_over_lifetime", *(f"reason_share: {r}" for r in sorted(RETURN_REASONS)),
    "shelf_rate_category", "shelf_percentile_category", "shelf_rate_subcategory", "shelf_percentile_subcategory",
    # the version before it
    "log_earlier_units", "earlier_rate", "log_earlier_bought", "log_earlier_sent_back",
)  # fmt: skip


def log_ratio(a: float, b: float) -> float:
    return math.log(max(a, 0.01) / max(b, 0.01))


def share(part: float, whole: float) -> Value:
    return part / whole if whole else None


def days(since: timedelta) -> float:
    return math.log1p(max(0.0, since / timedelta(days=1)))


class Richer:
    """The columns in NAMES for any line."""

    def __init__(self, store: Store) -> None:
        self.store = store
        codes = lambda names: {n: float(i) for i, n in enumerate(sorted(set(names)))}  # noqa: E731
        self.category = codes(p["category"] for p in store.products.values())
        self.subcategory = codes((p["category"], p["subcategory"]) for p in store.products.values())
        self.region = codes(c["region"] for c in store.customers.values())
        self.shelves: dict[Any, list[dict[str, Any]]] = defaultdict(list)
        for p in store.products.values():
            self.shelves[p["category"]].append(p)
            self.shelves[p["category"], p["subcategory"]].append(p)
        self.rated: dict[tuple[int, Any], tuple[Value, list[float]]] = {}

    def row(self, x: Line, mine: Sequence[Line], base: float) -> list[Value]:
        """`mine` holds the customer's earlier lines; `base`, the store-wide return rate, steadies small counts."""
        return [
            self.category[x.category], self.subcategory[x.subcategory], self.region[self.store.customers[x.customer]["region"]],
            float(x.at.month), *self.customer(x, mine, base), *self.price(x, mine), *self.size(x, mine), *self.product(x),
            *self.earlier_version(x, mine),
        ]  # fmt: skip

    def customer(self, x: Line, mine: Sequence[Line], base: float) -> list[Value]:
        back = [y for y in mine if y.returned_by(x.at)]
        settled = sum(y.at <= x.at - SETTLED or y.returned_by(x.at) for y in mine)
        out: list[Value] = [math.log1p(len(mine)), math.log1p(len(back)), share(len(back), settled)]
        prior = return_rate(mine, x.at, base)
        for level in ("category", "subcategory"):
            alike = [y for y in mine if getattr(y, level) == getattr(x, level)]
            prior = return_rate(alike, x.at, prior)  # each level starts from the one above
            out += [math.log1p(len(alike)), math.log1p(sum(y.returned_by(x.at) for y in alike)), prior]
        out.append(days(x.at - max(y.at for y in mine)) if mine else None)
        out.append(days(x.at - max(y.returned_at for y in back)) if back else None)
        for window in (timedelta(days=90), timedelta(days=365)):
            recent = [y for y in mine if y.at > x.at - window]
            out += [math.log1p(len({y.at for y in recent})), math.log1p(len(recent)),
                    math.log1p(sum(y.returned_at > x.at - window for y in back))]
        return [*out, days(x.at - when(self.store.customers[x.customer]["account_opened"]))]

    def price(self, x: Line, mine: Sequence[Line]) -> list[Value]:
        listed = x.product["price"]
        shelf = median(p["price"] for p in self.shelves[x.subcategory] if when(p["listed_on"]) <= x.at or p is x.product)
        out: list[Value] = [math.log(max(listed, 0.01)), log_ratio(listed, shelf)]
        if not mine:
            return out + [None] * 4
        paid, usual = [y.price for y in mine], fmean(y.discount for y in mine)
        return [*out, math.log(max(median(paid), 0.01)), math.log(max(max(paid), 0.01)), usual, x.discount - usual]

    def size(self, x: Line, mine: Sequence[Line]) -> list[Value]:
        if x.size is None:
            return [None] * 5
        sized = [y for y in mine if y.size is not None and view._same_size_system(x.product, x.size, y.product, y.size)]
        back = [y for y in sized if y.returned_by(x.at)]
        reasons = [self.store.returns[tuple(y.key.split("/"))]["reason"] for y in back]
        same, same_back = sum(y.size == x.size for y in sized), sum(y.size == x.size for y in back)
        return [math.log1p(n) for n in (same - same_back, same_back, len(sized) - len(back), len(back),
                                        sum(r in ("too_small", "too_large") for r in reasons))]

    def product(self, x: Line) -> list[Value]:
        month = view._month_number(x.at.isoformat())
        record = view._track_records(self.store, month)[x.product["sku"]]
        rate, (units, back) = share(record.rated[1], record.rated[0]), record.latest or record.rated
        latest = share(back, units)
        out = [days(x.at - when(x.product["listed_on"])), math.log1p(record.units), math.log1p(record.returned), rate,
               math.log1p(units), latest, None if rate is None or latest is None else latest - rate]
        out += [share(record.reasons[r], record.reasons.total()) for r in sorted(RETURN_REASONS)]
        for shelf in (x.category, x.subcategory):
            overall, rates = self.shelf(month, shelf)
            known = rates and rate is not None and record.rated[0] >= MIN_RATED_UNITS
            out += [overall, bisect_left(rates, rate) / len(rates) if known else None]
        return out

    def shelf(self, month: int, shelf: Any) -> tuple[Value, list[float]]:
        """Return rate of all sales in a category or subcategory, and the rates of its products with enough sales."""
        if (month, shelf) not in self.rated:
            known = view._track_records(self.store, month)
            rated = [known[p["sku"]].rated for p in self.shelves[shelf]]
            self.rated[month, shelf] = (share(sum(b for _, b in rated), sum(u for u, _ in rated)),
                                        sorted(b / u for u, b in rated if u >= MIN_RATED_UNITS))
        return self.rated[month, shelf]

    def earlier_version(self, x: Line, mine: Sequence[Line]) -> list[Value]:
        earlier = [p["sku"] for p in view.earlier_versions(self.store, x.product)]
        if not earlier:
            return [None] * 4
        units, back = view._track_records(self.store, view._month_number(x.at.isoformat()))[earlier[0]].rated
        bought = [y for y in mine if y.product["sku"] in earlier]
        return [math.log1p(units), share(back, units), math.log1p(len(bought)), math.log1p(sum(y.returned_by(x.at) for y in bought))]
