"""What a competent analyst could predict quickly from the store's own database.

Reads the store through view.py, so it stays on the prompts' side of the wall. Every number for a
checkout uses orders placed, and returns received, before that checkout. The constants below were set
in advance, not tuned on results.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import accumulate
from operator import mul
from pathlib import Path
from statistics import median
from typing import Any, Callable, Sequence

from gd2.shop.view import STORE_DIR, Store, base_sku, load_store, visible_orders, when

SETTLED = timedelta(days=30)  # an order this old without a return is counted as kept
SMOOTHING = 5  # a customer or product rate starts as this many orders at the store-wide rate
SHARE_SMOOTHING = 2  # the same, for what share of a customer's orders falls in a category
PRODUCT_SMOOTHING = 25  # units at the predecessor's or subcategory's rate that a product starts with
FEW_UNITS = 30
RIDGE = 10.0  # penalty on standardised weights

RETURN_BASELINES = ("store_rate", "category_rate", "product_rate", "product_shrunk", "customer_rate",
                    "logistic", "logistic_full")
ATYPICAL_BASELINES = ("never_bought", "unusual_share")


@dataclass
class Line:
    """One ordered line, or a checkout. `returned_at` is None when no return is on record."""

    key: str
    customer: str
    at: datetime
    product: dict[str, Any]
    size: str | None
    qty: int
    price: float
    discount: float
    gift: bool
    elsewhere: bool
    returned_at: datetime | None = None

    @property
    def category(self) -> str:
        return self.product["category"]

    @property
    def subcategory(self) -> tuple[str, str]:
        return self.category, self.product["subcategory"]

    def sized_like(self, other: Line) -> bool:
        """Can the two sizes be compared? Not 39 with M, men's with women's, or anything for a
        child, who grows."""
        if self.size is None or other.size is None or self.size.isdigit() != other.size.isdigit():
            return False
        departments = {x.product["attributes"].get("department", "unisex") for x in (self, other)}
        return "kids" not in departments and len(departments - {"unisex"}) < 2

    def returned_by(self, now: datetime) -> bool:
        return self.returned_at is not None and self.returned_at < now


def lines_of(store: Store) -> tuple[list[Line], list[Line]]:
    """(past order lines, checkouts), both oldest first."""

    def line(key: str, order: dict[str, Any], row: dict[str, Any], at: str, back: dict[str, Any] | None = None) -> Line:
        return Line(key, order["customer_id"], when(at), store.products[base_sku(row["sku"])],
                    None if row["size"] is None else str(row["size"]), row["qty"], row["unit_price"],
                    row["discount_pct"], order["gift_option"], order["ship_to"] != "home",
                    when(back["returned_at"]) if back else None)

    orders = [line(f"{o['order_id']}/{row['line_id']}", o, row, o["ordered_at"],
                   store.returns.get((o["order_id"], row["line_id"])))
              for o in store.orders for row in o["lines"]]
    checkouts = [line(c["checkout_id"], c, c["line"], c["as_of"]) for c in store.checkouts]
    return orders, sorted(checkouts, key=lambda c: (c.at, c.key))


def smoothed(k: float, n: float, prior: float, strength: float = SMOOTHING) -> float:
    return (k + strength * prior) / (n + strength)


def return_rate(lines: Sequence[Line], now: datetime, prior: float) -> float:
    """Smoothed share returned, among lines old enough at `now` for their outcome to be known."""
    settled = [x for x in lines if x.at <= now - SETTLED]
    return smoothed(sum(x.returned_by(now) for x in settled), len(settled), prior)


def _month(at: datetime) -> int:
    return 12 * at.year + at.month


class TrackRecord:
    """What the store could count about each product, for full months before a given moment.

    Joins the monthly totals of all other customers with the order lines of the simulated ones. A sale
    counts once the calendar month after it has ended, and a return only once it has arrived.
    """

    def __init__(self, products: dict[str, dict[str, Any]], months: Sequence[dict[str, Any]],
                 lines: Sequence[Line], base: float) -> None:
        self.products, self.base = products, base
        self.siblings = defaultdict(list)
        for p in products.values():
            self.siblings[p["category"], p["subcategory"]].append(p["sku"])
        index = lambda month: 12 * int(month[:4]) + int(month[5:7])  # noqa: E731
        batches = [(row["sku"], index(row["month"]), row["units_sold"], [(index(k), n) for k, n in row["returned_by_month"].items()])
                   for row in months]
        batches += [(x.product["sku"], _month(x.at), x.qty, [(_month(x.returned_at), x.qty)] if x.returned_at else []) for x in lines]
        news = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # sku -> month in which it becomes known -> returned, sold
        for sku, sold_in, units, back in batches:
            news[sku][sold_in + 2][1] += units
            for month, n in back:
                news[sku][max(month + 1, sold_in + 2)][0] += n
        self.known = {}  # sku -> months, and the totals known from each month on
        for sku, by_month in news.items():
            ordered = sorted(by_month)
            self.known[sku] = ordered, *(list(accumulate((by_month[k][i] for k in ordered), initial=0)) for i in (0, 1))
        self.rates: dict[tuple[str, int], float] = {}

    def counts(self, sku: str, now: datetime) -> tuple[int, int]:
        """(units returned, units sold)."""
        months, returned, sold = self.known.get(sku, ([], [0], [0]))
        i = bisect_right(months, _month(now))
        return returned[i], sold[i]

    def rate(self, sku: str, now: datetime) -> float:
        """Shrunk towards the previous generation, or towards the subcategory when there is none."""
        key = sku, _month(now)
        if key not in self.rates:
            p = self.products[sku]
            if p["predecessor_sku"]:
                prior = self.rate(p["predecessor_sku"], now)
            else:
                counted = [self.counts(s, now) for s in self.siblings[p["category"], p["subcategory"]]]
                prior = smoothed(sum(k for k, _ in counted), sum(n for _, n in counted), self.base, PRODUCT_SMOOTHING)
            self.rates[key] = smoothed(*self.counts(sku, now), prior, PRODUCT_SMOOTHING)
        return self.rates[key]

    def features(self, x: Line) -> list[float]:
        rate, (_, units) = self.rate(x.product["sku"], x.at), self.counts(x.product["sku"], x.at)
        return [math.log(rate / (1 - rate)), math.log1p(units), float(units < FEW_UNITS),
                float(bool(x.product["predecessor_sku"]))]


def features(x: Line, mine: Sequence[Line], same_product: Sequence[Line], base: float,
             categories: Sequence[str]) -> list[float]:
    """Facts known when `x` is ordered. `mine` and `same_product` hold earlier lines only."""
    kept_sizes = [y.size for y in mine
                  if x.sized_like(y) and not y.returned_by(x.at)]
    usual_price = median(y.price for y in mine) if mine else x.price
    return [
        *(float(x.category == c) for c in categories[1:]),  # the first category is the reference
        return_rate(mine, x.at, base),
        return_rate(same_product, x.at, base),
        math.log1p(len(mine)),
        float(not mine),
        float(bool(mine) and all(y.category != x.category for y in mine)),
        float(bool(mine) and all(y.subcategory != x.subcategory for y in mine)),
        float(any(y.product["sku"] == x.product["sku"] and not y.returned_by(x.at) for y in mine)),
        math.log(max(x.price, 0.01)),
        math.log(max(x.price, 0.01) / max(usual_price, 0.01)),
        float(x.size is not None),
        float(bool(kept_sizes) and x.size not in kept_sizes),
        float(x.gift),
        float(x.elsewhere),
        x.discount,
        float(x.qty > 1),
    ]


def order_features(x: Line, categories: Sequence[str]) -> list[float]:
    """What the order itself shows, without the customer or the product's past."""
    return [*(float(x.category == c) for c in categories[1:]), math.log(max(x.price, 0.01)), float(x.size is not None),
            x.discount, float(x.qty > 1), float(x.gift), float(x.elsewhere)]


def _sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-max(-35.0, min(35.0, z))))


# math.sumprod is several times faster but needs Python 3.12.
_dot: Callable[[Sequence[float], Sequence[float]], float] = getattr(math, "sumprod", lambda a, b: sum(map(mul, a, b)))


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    rows = [[*r, y] for r, y in zip(a, b, strict=True)]
    n = len(rows)
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(rows[r][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        for r in range(i + 1, n):
            factor = rows[r][i] / rows[i][i]
            rows[r] = [u - factor * v for u, v in zip(rows[r], rows[i])]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (rows[i][n] - _dot(rows[i][i + 1:n], out[i + 1:])) / rows[i][i]
    return out


class Logistic:
    """Logistic regression with a ridge penalty, fitted by Newton's method."""

    def __init__(self, xs: Sequence[Sequence[float]], ys: Sequence[bool], ridge: float = RIDGE) -> None:
        columns = list(zip(*xs, strict=True))
        self.mean = [sum(c) / len(c) for c in columns]
        self.sd = [math.sqrt(sum((v - mu) ** 2 for v in c) / len(c)) or 1.0
                   for c, mu in zip(columns, self.mean)]
        z = [[1.0] * len(ys)] + [[(v - mu) / sd for v in c] for c, mu, sd in zip(columns, self.mean, self.sd)]
        k = len(z)
        penalty = [1e-6] + [ridge] * (k - 1)  # the intercept is left free
        self.weights = [0.0] * k
        for _ in range(25):
            ps = [_sigmoid(_dot(self.weights, row)) for row in zip(*z)]
            gradient = [_dot(z[i], [y - p for y, p in zip(ys, ps)]) - penalty[i] * self.weights[i] for i in range(k)]
            curvature = [p * (1 - p) for p in ps]
            hessian = [[0.0] * k for _ in range(k)]
            for i in range(k):
                scaled = list(map(mul, z[i], curvature))
                for j in range(i, k):
                    hessian[i][j] = hessian[j][i] = _dot(scaled, z[j])
                hessian[i][i] += penalty[i]
            step = _solve(hessian, gradient)
            self.weights = [w + s for w, s in zip(self.weights, step)]
            if max(map(abs, step)) < 1e-6:
                break

    def predict(self, x: Sequence[float]) -> float:
        z = [(v - mu) / sd for v, mu, sd in zip(x, self.mean, self.sd)]
        return _sigmoid(self.weights[0] + _dot(self.weights[1:], z))


def _grouped(lines: Sequence[Line], key: Any) -> dict[Any, list[Line]]:
    out: dict[Any, list[Line]] = defaultdict(list)
    for x in lines:
        out[key(x)].append(x)
    return out


def _unusual_share(x: Line, mine: Sequence[Line], store: Counter, level: str) -> float:
    """0.5 when the customer buys this kind of thing as often as other shoppers do; towards 1 when
    they shop a lot and never buy it; towards 0 when they buy it far more than others."""
    want = getattr(x, level)
    usual = smoothed(store[want], store.total(), 1.0, 1)
    own = smoothed(sum(getattr(y, level) == want for y in mine), len(mine), usual, SHARE_SMOOTHING)
    return usual / (usual + own)


def _summary(c: Line, mine: Sequence[Line], counted: tuple[int, int]) -> str:
    back, units = counted
    extra = "".join([f", size {c.size}" if c.size else "", ", as a gift" if c.gift else ""])
    product = f"{units:,} sold, {back / units:.0%} returned" if units else "no sales old enough to count"
    return (f"{c.product['title']} ({c.product['subcategory']}{extra}), ${c.price:,.2f}. Customer: {len(mine)} past item{'s' if len(mine) != 1 else ''}, "
            f"{sum(y.returned_by(c.at) for y in mine)} returned. Product: {product}.")


def predict(store_dir: Path = STORE_DIR) -> dict[str, dict[str, Any]]:
    """{checkout_id: {baseline: probability of return, or 0-1 rating of how unusual the order is}},
    plus facts about the order and the customer: `category`, `subcategory`, `product`, `order` (features of the
    order alone), `category_seen` (among the past orders that a request lists), `summary`, `items_past_year`.

    Store-wide rates, category rates and both regressions are fixed at the earliest checkout, so they
    cannot include anything later. Customer and product figures run up to each checkout.
    """
    store = load_store(store_dir)
    orders, checkouts = lines_of(store)
    if not checkouts:
        return {}
    cutoff = checkouts[0].at
    past = [x for x in orders if x.at < cutoff]
    settled = [x for x in past if x.at <= cutoff - SETTLED]
    if not settled:
        raise ValueError("no past orders old enough to learn from")
    base = sum(x.returned_by(cutoff) for x in settled) / len(settled)
    by_category = _grouped(settled, lambda x: x.category)
    categories = sorted(by_category)
    sold = {k: Counter(getattr(x, k) for x in past) for k in ("category", "subcategory")}
    by_customer = _grouped(orders, lambda x: x.customer)
    by_product = _grouped(orders, lambda x: x.product["sku"])

    def describe(x: Line) -> list[float]:
        return features(x, [y for y in by_customer[x.customer] if y.at < x.at],
                        [y for y in by_product[x.product["sku"]] if y.at < x.at], base, categories)

    track = TrackRecord(store.products, store.product_months, orders, base)
    known, outcomes = [describe(x) for x in settled], [x.returned_by(cutoff) for x in settled]
    model = Logistic(known, outcomes)
    full = Logistic([f + track.features(x) for f, x in zip(known, settled)], outcomes)
    seen = {c["checkout_id"]: {store.products[base_sku(row["sku"])]["category"] for o in visible_orders(store, c) for row in o["lines"]}
            for c in store.checkouts}
    out = {}
    for c in checkouts:
        mine = [y for y in by_customer[c.customer] if y.at < c.at]
        sku, described = c.product["sku"], describe(c)
        back, units = track.counts(sku, c.at)
        first_kind = all(y.subcategory != c.subcategory for y in mine)
        first_category = all(y.category != c.category for y in mine)
        out[c.key] = {
            "store_rate": base,
            "category_rate": return_rate(by_category.get(c.category, []), cutoff, base),
            "customer_rate": return_rate(mine, c.at, base),
            "product_rate": back / units if units else base,
            "product_shrunk": track.rate(sku, c.at),
            "logistic": model.predict(described),
            "logistic_full": full.predict(described + track.features(c)),
            "never_bought": (first_kind + first_category) / 2,
            "unusual_share": sum(_unusual_share(c, mine, sold[k], k) for k in sold) / 2,
            "category": c.category,
            "subcategory": c.subcategory,
            "product": sku,
            "order": order_features(c, categories),
            "category_seen": c.category in seen[c.key],
            "summary": _summary(c, mine, (back, units)),
            "items_past_year": sum(y.at > c.at - timedelta(days=365) for y in mine),
        }
    return out
