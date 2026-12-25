"""What a competent analyst could predict quickly from the store's own database.

Reads the store through view.py, so it stays on the prompts' side of the wall. Every number for a
checkout uses orders placed, and returns received, before that checkout. The constants below were set
in advance, not tuned on results.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from operator import mul
from pathlib import Path
from statistics import median
from typing import Any, Sequence

from gd2.shop.view import STORE_DIR, base_sku, load_store, when

SETTLED = timedelta(days=30)  # an order this old without a return is counted as kept
SMOOTHING = 5  # a customer or product rate starts as this many orders at the store-wide rate
SHARE_SMOOTHING = 2  # the same, for what share of a customer's orders falls in a category
RIDGE = 10.0  # penalty on standardised weights

RETURN_BASELINES = ("store_rate", "category_rate", "customer_rate", "logistic")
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


def load(store_dir: Path = STORE_DIR) -> tuple[list[Line], list[Line]]:
    """(past order lines, checkouts), both oldest first."""
    store = load_store(store_dir)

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


def _sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-max(-35.0, min(35.0, z))))


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(map(mul, a, b))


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


def predict(store_dir: Path = STORE_DIR) -> dict[str, dict[str, float]]:
    """{checkout_id: {baseline: probability of return, or 0-1 rating of how unusual the order is}}.

    Store-wide rates, category rates and the regression are fixed at the earliest checkout, so they
    cannot include anything later. Customer and product figures run up to each checkout.
    """
    orders, checkouts = load(store_dir)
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

    model = Logistic([describe(x) for x in settled], [x.returned_by(cutoff) for x in settled])
    out = {}
    for c in checkouts:
        mine = [y for y in by_customer[c.customer] if y.at < c.at]
        first_kind = all(y.subcategory != c.subcategory for y in mine)
        first_category = all(y.category != c.category for y in mine)
        out[c.key] = {
            "store_rate": base,
            "category_rate": return_rate(by_category.get(c.category, []), cutoff, base),
            "customer_rate": return_rate(mine, c.at, base),
            "logistic": model.predict(describe(c)),
            "never_bought": (first_kind + first_category) / 2,
            "unusual_share": sum(_unusual_share(c, mine, sold[k], k) for k in sold) / 2,
        }
    return out
