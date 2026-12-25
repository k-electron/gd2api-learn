"""Lives each person's life in the shop, then keeps what the store would have recorded.

`python -m gd2.shop.simulate` reads data/shop/source/ and writes data/shop/store/ and
data/shop/hidden/truth.jsonl. Same source, same output. Each person's life uses random streams of
their own, so editing one person changes nobody else's history. Checkouts are matched across people,
so an edit can move a few of those.

Months are integers (year * 12 + month - 1); people's lives change at month precision.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from functools import cached_property
from pathlib import Path
from typing import Any, Callable

from ..schema import DATA_DIR
from .catalogue import child_size
from .source import LETTERS, PETS, load_catalogue, load_people

SHOP_DIR = DATA_DIR / "shop"
SEED = "shop-1"

# --- assumptions ---------------------------------------------------------------------------------

# Log-odds that an ordered line comes back. All of these are assumptions, chosen so that about 15% of
# lines are returned; none is estimated from real returns. "Out of character" multiplies the odds by
# up to 4.5 and never decides alone.
RETURN_ODDS = {
    "intercept": -1.95,
    "habit": 1.8,  # times (return_habit - 0.35)
    "defect": 8.0,  # times the product's defect rate
    "misfit": 0.7,  # per size step between what arrives and what fits
    "price": 0.6,  # times ln(price / the person's comfortable price), when above it
    "gift": 0.35,
    "out_of_character": 1.5,  # times 0-1, see return_terms
    "consumable": -0.5,
}
CATEGORY_ODDS = {
    "Clothing & Shoes": 0.7, "Electronics": 0.3, "Sports & Outdoors": 0.1, "Home & Kitchen": 0.0,
    "Baby & Kids": -0.1, "Beauty & Health": -0.2, "Garden, DIY & Car": -0.2, "Books & Hobbies": -0.6,
    "Pets": -0.5, "Grocery & Household": -0.9,
}  # fmt: skip
BIAS_STEPS = 0.6  # a product that runs small or large is this many sizes off

# Why something came back -> the reason the customer ticks. Deliberately noisy.
REASONS = {
    "misfit": {"size": 85, "not_as_described": 7, "no_reason_given": 8},
    "defect": {"defective": 80, "not_as_described": 14, "no_reason_given": 6},
    "price": {"changed_mind": 65, "no_reason_given": 25, "not_as_described": 10},
    "gift": {"changed_mind": 45, "no_reason_given": 45, "not_as_described": 10},
    "out_of_character": {"changed_mind": 60, "no_reason_given": 22, "not_as_described": 18},
    "other": {"changed_mind": 32, "no_reason_given": 28, "not_as_described": 18, "arrived_late": 14, "defective": 8},
}  # fmt: skip

# Affinity is 0-1: how well a product fits the person, their household and their life that month.
# Checkouts use only the two ends. In between lies what anyone might buy (`STAPLES`).
ATYPICAL_BELOW = 0.10
TYPICAL_FROM = 0.40
STAPLES = {
    "cleaning": 0.3, "bedding": 0.22, "kitchen_appliances": 0.2, "phone": 0.25, "snacks": 0.22, "cooking": 0.2,
    "haircare": 0.2, "vitamins": 0.18, "skincare": 0.15, "outerwear": 0.25, "home_decor": 0.16, "stationery": 0.15,
    "furniture": 0.15, "tv": 0.15, "computing": 0.13, "coffee": 0.13, "party": 0.12, "diy": 0.13, "car": 0.12,
    "tea": 0.12, "fiction": 0.12, "nonfiction": 0.12, "travel": 0.12, "shaving": 0.12,
}  # fmt: skip
PLAIN_CLOTHES = 0.45  # clothes of the departments a person wears suit them, without any love of fashion
# What a household with children of these ages has some use for (the children's own products are separate).
FAMILY = [
    (3, 13, ("board_games", "puzzles", "crafts", "painting", "party", "baking", "team_sports", "swimming")),
    (10, 18, ("gaming", "audio", "computing", "team_sports", "makeup", "music_making", "board_games", "strength")),
]
# For some months after an event these matter to anyone: (months, weight, tags).
AFTERMATH = {
    "moved_home": (6, 0.5, ("furniture", "bedding", "home_decor", "kitchen_appliances", "cleaning")),
    "first_home": (9, 0.55, ("furniture", "bedding", "home_decor", "kitchen_appliances", "cleaning", "diy")),
    "marriage": (4, 0.3, ("formalwear", "jewellery", "party", "bedding", "kitchen_appliances")),
    "divorce": (5, 0.4, ("bedding", "kitchen_appliances", "furniture", "cooking")),
    "new_job": (5, 0.3, ("workwear", "formalwear", "home_office")),
    "started_studies": (8, 0.45, ("stationery", "computing", "home_office")),
    "injury_or_illness": (6, 0.4, ("mobility", "vitamins")),
    "became_carer": (8, 0.4, ("cleaning", "bedding")),
    "new_baby": (8, 0.4, ("cleaning", "bedding")),
}
BUSY = {"moved_home": 2.0, "first_home": 2.2, "new_baby": 1.6, "new_pet": 1.5, "new_hobby": 1.4,
        "started_studies": 1.3, "job_loss": 0.6}  # order rate for four months after an event  # fmt: skip

COMFORT = [0, 25, 40, 65, 110, 200]  # a price that needs no second thought, by income 1-5
MONTH_RATE = [0.9, 0.85, 0.9, 0.95, 1, 0.95, 1.05, 1, 0.95, 1, 1.5, 1.5]
SEASON = {
    "gardening": [0.2, 0.5, 1.8, 2.4, 2.2, 1.6, 1, 0.8, 0.8, 0.6, 0.3, 0.2],
    "barbecue": [0.2, 0.3, 0.7, 1.4, 2, 2.2, 2, 1.5, 0.8, 0.4, 0.3, 0.4],
    "outerwear": [1.4, 1, 0.7, 0.5, 0.3, 0.2, 0.2, 0.5, 1.2, 1.9, 2.1, 1.7],
    "swimming": [0.6, 0.5, 0.7, 1, 1.6, 2, 2, 1.4, 0.7, 0.5, 0.4, 0.4],
    "religious_festive": [0.2, 0.3, 0.9, 1, 0.5, 0.3, 0.3, 0.3, 0.6, 1.4, 2.6, 3],
    "travel": [0.9, 0.9, 1, 1.2, 1.5, 1.6, 1.3, 0.9, 0.8, 0.8, 0.8, 0.9],
    "stationery": [1.2, 0.8, 0.8, 0.8, 0.8, 0.8, 1.2, 1.9, 1.5, 0.9, 0.9, 0.9],
    "strength": [1.8, 1.3, 1, 1, 1, 0.9, 0.8, 0.8, 1, 1, 0.9, 0.8],
}
ALL_YEAR = [1.0] * 12

SLIP_RATE = 0.12  # sized lines ordered in a size unlike the person's own
SLIPS = {-2: 22, -1: 28, 1: 28, 2: 22}
IMPULSE_RATE = (0.015, 0.075)  # out-of-character lines: base, plus this times `impulsive`
GIFT_RATE = 0.2  # share of orders that are gifts for a full-hearted giver; 2.2 times that in Nov and Dec
GIFT_OPTION = {"gift": 0.6, "own": 0.04}
SHIP_OTHER = {"gift": 0.5, "own": 0.04}
FIRST_TIME = 0.3  # fitting checkouts drawn only from kinds of product new to the ledger; others may be new too
MAX_LINES = 60
MAX_ORDERS = 46  # heavier shoppers order less often over the whole period, not over a shorter one
AS_OF_WINDOW = (date(2026, 9, 1), date(2026, 12, 15))

KINDS = ("typical", "progression", "gift", "size_slip", "atypical")

# --- small helpers -------------------------------------------------------------------------------


def stream(*parts: str) -> random.Random:
    return random.Random(":".join((SEED, *parts)))


def opaque(prefix: str, *parts: Any) -> str:
    digest = hashlib.sha256(":".join(map(str, (SEED, prefix, *parts))).encode()).digest()
    return prefix + "".join("23456789ABCDEFGHJKMNPQRSTVWXYZ"[b % 30] for b in digest[:9])


def month_of(when: str | date) -> int:
    if isinstance(when, date):
        return when.year * 12 + when.month - 1
    return int(when[:4]) * 12 + int(when[5:7]) - 1


def pick(rng: random.Random, weights: dict[Any, float]) -> Any:
    """A key drawn in proportion to its weight, or None when nothing has any."""
    keys = [k for k, w in weights.items() if w > 0]
    return rng.choices(keys, [weights[k] for k in keys])[0] if keys else None


# --- products ------------------------------------------------------------------------------------

BOTTOMS = re.compile(r"\b(Pants|Jeans|Trousers|Chinos|Shorts|Skirt|Briefs?|Leggings|Tights|Joggers|Trunks|Knee)\b")
WEARS = {"mens": "menswear", "womens": "womenswear"}


class Product:
    def __init__(self, record: dict[str, Any]) -> None:
        s, h = record["store"], record["hidden"]
        self.sku, self.title, self.price = s["sku"], s["title"], s["price"]
        self.category, self.subcategory = s["category"], s["subcategory"]
        self.listed = date.fromisoformat(s["listed_on"])
        self.wear = WEARS.get(s["attributes"].get("department"))
        self.sizes: list[str] = s["attributes"].get("sizes") or []
        self.tags: dict[str, float] = h["tags"]
        self.top_tag = max(self.tags, key=self.tags.get, default="")
        self.for_pet = s["category"] == "Pets"
        self.girls = {"Girls'": True, "Boys'": False}.get(self.title.split()[0])
        self.child_age, self.bias = h["child_age"], h["fit_bias"] or 0
        self.days, self.giftable, self.defect_rate = h["consumable_days"], h["giftable"], h["defect_rate"]
        self.popularity = math.exp(stream("popularity", self.sku).gauss(0, 0.5))
        self.size_kind: str | None = None  # which of a person's sizes applies; "child" for children's sizes
        if self.sizes:
            if self.sizes[0] in LETTERS:
                self.size_kind = "bottom" if BOTTOMS.search(self.title) else "top"
            else:
                self.size_kind = "shoe" if self.sizes[-1].isdigit() and int(self.sizes[-1]) > 42 or (
                    self.wear and self.sizes[0].isdigit()) else "child"  # fmt: skip


# --- people --------------------------------------------------------------------------------------


@dataclass
class State:
    """What is true of a person in one month."""

    month: int
    taste: dict[str, float]
    wears: dict[str, float]
    children: list[int]  # birth months, including a pregnancy they know of
    girls: set[int] = field(default_factory=set)  # which of those are girls
    pets: set[str] = field(default_factory=set)
    income: int = 3
    partner: str | None = None  # the clothes a partner in the household wears
    origin: dict[str, Any] = field(default_factory=dict)  # tag -> the life event that brought it

    def child_fit(self, p: Product) -> tuple[float, int | None]:
        """(fit, birth month of the child it is for)."""
        if p.child_age is None:
            return 0.0, None
        low, high = p.child_age
        best: tuple[float, int | None] = (0.0, None)
        for born in self.children:
            if p.girls is not None and p.girls != (born in self.girls):
                continue
            age = (self.month - born) / 12
            gap = max(low - age, age - high, 0)
            fit = math.exp(-((gap / (0.08 + 0.06 * max(age, 0))) ** 2)) if gap else 1.0
            if fit > best[0]:
                best = fit, born
        # A guitar or a microscope is for some children only, a school bag for all.
        return best[0] * (0.55 if max(p.tags.values(), default=0) >= 0.4 else 0.9), best[1]

    def interest(self, p: Product) -> tuple[float, str]:
        """(fit, tag that explains it), for the grown-ups of the household."""
        if p.for_pet and not self.pets & set(p.tags):
            return 0.0, ""
        value, tag = max(((w * self.taste.get(t, 0.0), t) for t, w in p.tags.items()), default=(0.0, ""))
        if p.wear:
            gate = min(1.0, self.wears.get(p.wear, 0.0) / 0.4)
            # Clothes for a partner are neither usual nor strange.
            value = 0.2 if self.partner == p.wear and gate < 0.5 else value * gate
        return value, tag

    def affinity(self, p: Product) -> float:
        return max(self.child_fit(p)[0], self.interest(p)[0])

    def reason(self, p: Product) -> Any:
        """The child or interest that this product would be bought for."""
        (child, born), (own, tag) = self.child_fit(p), self.interest(p)
        return ("child", born) if child > own else tag

    def theme(self, p: Product) -> Any:
        """The child or life event behind that, if there is one."""
        reason = self.reason(p)
        return reason if isinstance(reason, tuple) else self.origin.get(reason)


class Life:
    """One source person, answering what was true of them in any month."""

    def __init__(self, person: dict[str, Any]) -> None:
        self.p, self.id = person, person["id"]
        self.sizes = {k: str(v) for k, v in person["sizes"].items()}
        self.events = [(month_of(t["when"]), t["event"], t.get("interests") or {}, t["note"]) for t in person["timeline"]]
        self.born = month_of(person["born"])
        self.children = self._children()
        self.girls = {born for born, _, _ in self.children if self._is_girl(born)}
        self._states: dict[int, State] = {}
        self._fits: dict[int, dict[Product, float]] = {}

    def _children(self) -> list[tuple[int, int, int]]:
        """(born, joined, left). The household is the one at the end of 2026, except that some
        records still list children who have left home."""
        never = 10**6
        kids = [[month_of(h["born"]), 0, never] for h in self.p["household"] if h["relation"] == "child"]
        for when, event, tags, _ in self.events:
            if event == "child_left_home":
                grown = [k for k in kids if when - k[0] >= 17 * 12 and k[2] == never]
                if grown:
                    min(grown)[2] = when
                else:
                    kids.append([when - 222, 0, when])
            elif event == "became_carer" and "mobility" not in tags:  # took in children, not an adult
                for k in kids:
                    k[1] = when if k[0] < when else k[1]
            elif event == "pregnancy_loss":
                kids.append([when + 5, 0, when])
        return [(born, joined, left) for born, joined, left in kids]

    def _is_girl(self, born: int) -> bool:
        """From the note on the birth, else from the backstory, else either."""
        notes = [note for when, event, _, note in self.events if event == "new_baby" and when == born]
        for text in [*notes, self.p["backstory"]]:
            girl = re.search(r"\b(daughters?|girls?)\b", text)
            boy = re.search(r"\b(sons?|boys?)\b", text)
            if bool(girl) != bool(boy):
                return bool(girl)
        return born % 2 == 1

    def state(self, month: int) -> State:
        if month not in self._states:
            self._states[month] = self._state(month)
        return self._states[month]

    def _state(self, month: int) -> State:
        taste, origin, income, out_of_work = dict(self.p["interests"]), {}, self.p["income"], False
        for i, (when, event, tags, _) in enumerate(self.events):
            if when > month:
                break
            for tag, weight in tags.items():
                if weight >= TYPICAL_FROM and taste.get(tag, 0) < 0.25:
                    origin[tag] = ("event", i)
                taste[tag] = weight
            income += (event == "income_up") - (event == "income_down")
            out_of_work = event == "job_loss" or (out_of_work and event != "new_job")

        children = [born for born, joined, left in self.children if joined <= month < left and born - month <= 6]
        visiting = [month_of(h["born"]) for h in self.p["household"] if h["relation"] == "grandchild_visiting"]
        lift = defaultdict(float, STAPLES)
        for low, high, tags in FAMILY:
            if any(low <= (month - born) / 12 < high for born in children):
                lift.update({t: max(lift[t], 0.22) for t in tags})
        parents = [month_of(h["born"]) for h in self.p["household"] if h["relation"] == "parent"]
        if any(month - born >= 65 * 12 for born in [*parents, self.born]):
            lift["mobility"], lift["vitamins"] = 0.18, 0.25
        wears = {k: v for k, v in self.p["clothing"].items() if v > 0}
        if wears.get("womenswear", 0) >= 0.5:
            lift["makeup"] = max(lift["makeup"], 0.12)
            lift["jewellery"] = 0.12
        lift.update({k: PLAIN_CLOTHES for k, v in wears.items() if v >= 0.15})
        for i, (when, event, _, _) in enumerate(self.events):
            months, weight, tags = AFTERMATH.get(event, (0, 0, ()))
            if when - 1 <= month < when + months:
                for tag in tags:
                    if weight > max(taste.get(tag, 0), lift[tag]):
                        origin[tag], lift[tag] = ("event", i), weight
        taste |= {t: max(w, taste.get(t, 0)) for t, w in lift.items()}
        return State(
            month, taste, wears, children + [b for b in visiting if b <= month + 4], self.girls,
            {a for a in PETS if self._has_pet(a, month)}, max(1, min(5, income - out_of_work)),
            self._partner(month), origin,
        )  # fmt: skip

    def _has_pet(self, animal: str, month: int) -> bool:
        """`pets` is the final state; events that name the animal say when it came or went."""
        named = [(when, tags[animal], event) for when, event, tags, _ in self.events if animal in tags]
        past = [weight for when, weight, _ in named if when <= month]
        if past:
            return past[-1] > 0
        return named[0][2] != "new_pet" if named else animal in self.p["pets"]

    def _partner(self, month: int) -> str | None:
        together = any(h["relation"] == "partner" for h in self.p["household"])
        for when, event, _, note in reversed(self.events):
            if when <= month:
                break
            if event == "marriage":
                together = when - month < 24
            elif event == "divorce" or (event == "bereavement" and re.search(r"\b(wife|husband) dies", note)):
                together = True
        if not together:
            return None
        text = " ".join([self.p["backstory"], *(note for *_, note in self.events)])
        spouse = "menswear" if self.p["gender"] == "woman" else "womenswear"
        if re.search(r"\bher wife\b" if spouse == "menswear" else r"\bhis husband\b", text):
            spouse = "womenswear" if spouse == "menswear" else "menswear"
        return spouse

    def fits(self, month: int, catalogue: list[Product]) -> dict[Product, float]:
        """Affinity of every product, 0 for those not made in a size anyone here needs."""
        if month not in self._fits:
            s = self.state(month)
            self._fits[month] = {p: s.affinity(p) if self.size(p, s) else 0.0 for p in catalogue}
        return self._fits[month]

    def size(self, p: Product, state: State) -> str | None:
        """The right size, "one" for things without sizes, None when it does not come in theirs."""
        if not p.size_kind:
            return "one"
        fit, born = state.child_fit(p)
        age = (state.month - born) / 12 if born else 0
        if age > 1 and fit >= state.interest(p)[0]:  # younger, and adult sizes are maternity wear
            return "SMML"[born % 4] if p.sizes[0] in LETTERS else child_size(age, p.sizes)
        if born is not None and p.size_kind == "child":
            return child_size(age, p.sizes)
        return self.sizes[p.size_kind] if self.sizes.get(p.size_kind) in p.sizes else None

    def out_of_place(self, p: Product, month: int) -> bool:
        """Fits neither the person now, nor in the past two years, nor anyone they buy for."""
        return all(self.state(month - ago).affinity(p) < ATYPICAL_BELOW for ago in (0, 6, 12, 24)) and all(
            r.state(month).affinity(p) < 0.2 for r in self.recipients
        )

    @cached_property
    def recipients(self) -> list[Recipient]:
        rng = stream(self.id, "recipients")
        return [Recipient(rng) for _ in range(rng.choice((1, 2, 2, 3)))]


class Recipient:
    """Someone outside the household who gets gifts: a friend, a parent, a niece."""

    ADULT = ("cooking baking coffee tea gardening home_decor audio skincare makeup fragrance jewellery fiction "
             "nonfiction crafts painting board_games puzzles travel fishing golf barbecue hiking yoga").split()  # fmt: skip

    def __init__(self, rng: random.Random) -> None:
        self.child = month_of("2015-01") + rng.randrange(130) if rng.random() < 0.4 else None
        wear = rng.choice(("womenswear", "menswear"))
        self.wears = {} if self.child else {wear: 1.0}
        self.taste = {} if self.child else {t: 0.8 for t in rng.sample(self.ADULT, 4)} | {wear: 0.4}
        self.sizes = {"top": rng.choice(LETTERS[1:5]), "bottom": rng.choice(LETTERS[1:5]),
                      "shoe": str(rng.randint(37, 41) if wear == "womenswear" else rng.randint(41, 45))}  # fmt: skip

    def state(self, month: int) -> State:
        children = [self.child] if self.child and self.child <= month + 2 else []
        return State(month, self.taste, self.wears, children, {b for b in children if b % 2})

    size = Life.size


# --- one purchase --------------------------------------------------------------------------------


@dataclass
class Line:
    product: Product
    kind: str
    size: str | None
    affinity: float  # of the customer's household, whoever the product is for
    slip: int = 0  # size steps away from what fits
    theme: Any = None
    qty: int = 1
    discount: int = 0
    p_return: float = 0.0
    cause: str = ""
    returned: bool = False
    returned_at: datetime | None = None
    reason: str = ""

    def record(self) -> dict[str, Any]:
        p = self.product
        return {
            "sku": f"{p.sku}-{self.size}" if self.size else p.sku,
            "size": self.size,
            "qty": self.qty,
            "unit_price": round(p.price * (1 - self.discount / 100), 2),
            "discount_pct": self.discount,
        }


@dataclass
class Order:
    at: datetime
    lines: list[Line]
    gift_option: bool
    ship_to: str


def return_terms(line: Line, habit: float, income: int) -> dict[str, float]:
    """Every term of the log-odds of a return, so the largest can be named as the cause."""
    p, c, gift = line.product, RETURN_ODDS, line.kind == "gift"
    # 1 when nothing about the person explains the purchase, 0 from the level of an ordinary staple up.
    strange = 0.0 if gift else max(0.0, min(1.0, (0.13 - line.affinity) / 0.05))
    return {
        "intercept": c["intercept"] + CATEGORY_ODDS.get(p.category, 0.0),
        "habit": c["habit"] * (habit - 0.35),
        "consumable": c["consumable"] * bool(p.days),
        "defect": c["defect"] * p.defect_rate,
        "misfit": c["misfit"] * abs(line.slip + BIAS_STEPS * p.bias) * bool(p.size_kind),
        "price": c["price"] * max(0.0, math.log(p.price / COMFORT[income])),
        "gift": c["gift"] * gift,
        "out_of_character": c["out_of_character"] * strange,
    }


def settle(rng: random.Random, line: Line, life: Life, at: datetime) -> Line:
    """Work out the true chance of a return, then what happened."""
    terms = return_terms(line, life.p["return_habit"], life.state(month_of(at)).income)
    line.p_return = 1 / (1 + math.exp(-sum(terms.values())))
    drivers = {k: terms[k] for k in ("defect", "misfit", "price", "gift", "out_of_character") if terms[k] > 0}
    top = max(drivers, key=drivers.get, default="other")
    line.cause = top if drivers.get(top, 0) >= 0.3 else "other"
    line.returned = rng.random() < line.p_return
    # Drawn even when kept, so that one outcome does not shift the numbers behind the next.
    reason = pick(rng, REASONS[pick(rng, drivers | {"other": 0.3})])
    wait = timedelta(days=rng.triangular(3, 29.5, 9))
    if line.returned:
        too_small = line.slip + BIAS_STEPS * line.product.bias < 0
        line.reason = ("too_small" if too_small else "too_large") if reason == "size" else reason
        line.returned_at = (at + wait).replace(microsecond=0)
    return line


def priced(rng: random.Random, line: Line, month: int) -> Line:
    chance = {10: 0.5, 11: 0.35, 6: 0.3}.get(month % 12, 0.2)
    line.discount = rng.choice((5, 10, 10, 15, 20, 20, 25, 30)) if rng.random() < chance else 0
    if line.product.days and not line.product.size_kind:
        line.qty = rng.choices((1, 2, 3), (84, 12, 4))[0]
    return line


def slipped(rng: random.Random, p: Product, size: str) -> tuple[str, int] | None:
    """A size one or two steps off, never one that happens to cancel out the product's own bias."""
    i = p.sizes.index(size)
    step = pick(rng, {s: w for s, w in SLIPS.items() if 0 <= i + s < len(p.sizes) and s * p.bias >= 0})
    return (p.sizes[i + step], step) if step else None


def delivery(rng: random.Random, source: str) -> tuple[bool, str]:
    return rng.random() < GIFT_OPTION[source], "other" if rng.random() < SHIP_OTHER[source] else "home"


# --- a life of shopping --------------------------------------------------------------------------


class Customer:
    """One life in the shop, up to `as_of`."""

    def __init__(self, life: Life, catalogue: list[Product]) -> None:
        self.life, self.catalogue, self.id = life, catalogue, opaque("C", life.id)
        self.orders: list[Order] = []
        self.checkouts: list[Order] = []  # one line each
        self.pairs: dict[str, str] = {}  # sku -> pair_id
        self.due: list[tuple[date, Product, str | None, int]] = []  # (from when, what, size, slip)
        rng = stream(life.id, "account")
        year, month = divmod(month_of(life.p["account_opened"]), 12)
        self.opened = date(year, month + 1, rng.randint(1, 24))
        first = max(AS_OF_WINDOW[0], self.opened + timedelta(days=21))
        self.as_of = _clock(rng, first + timedelta(days=rng.randint(0, (AS_OF_WINDOW[1] - first).days)))
        self.month = month_of(self.as_of)

    @property
    def lines(self) -> list[tuple[Order, Line]]:
        return [(o, x) for o in self.orders for x in o.lines]

    @property
    def tenure(self) -> str:
        return ("new", "medium", "established")[bisect_right((3, 15), len(self.orders) - 0.5)]

    def shop(self) -> None:
        rng, days = stream(self.life.id, "orders"), self._order_days()
        left = MAX_LINES
        self.more = max(0.05, min(0.38, 1 - len(days) / 52))  # chance of one more line in a basket
        for i, day in enumerate(days):
            order = self._order(rng, day, min(6, left - (len(days) - i - 1)))
            left -= len(order.lines)
            self.orders.append(order)

    def _order_days(self) -> list[date]:
        rng, span = stream(self.life.id, "days"), (self.as_of.date() - self.opened).days
        expected = min(MAX_ORDERS, self.life.p["orders_per_year"] * span / 365.25)
        n = max(1, int(expected * rng.uniform(0.82, 1.0) + rng.random()))
        first = self.opened + timedelta(days=rng.choice((0, 0, 0, 1, 2, 5)))  # an account is opened to buy something
        keys = {}
        for i in range(1, (self.as_of.date() - first).days):
            day = first + timedelta(days=i)
            rate = MONTH_RATE[day.month - 1]
            for when, event, _, _ in self.life.events:
                if when - 3 * (event == "new_baby") <= month_of(day) < when + 4:
                    rate *= BUSY.get(event, 1.0)
            keys[day] = rng.random() ** (1 / rate)  # weighted sampling without replacement
        return sorted([first, *sorted(keys, key=keys.get, reverse=True)[: n - 1]])

    def _order(self, rng: random.Random, day: date, room: int) -> Order:
        at, size, lines, source = _clock(rng, day), 1, [], "own"
        while size < room and rng.random() < self.more:
            size += 1
        if rng.random() < GIFT_RATE * self.life.p["gift_giver"] * (2.2 if day.month > 10 else 1):
            source, who = "gift", rng.choice(self.life.recipients)
            for _ in range(min(size, 2)):
                lines += filter(None, [self.gift(rng, day, who, lines)])
        if not lines:
            source, lines = "own", self._own_basket(rng, day, size)
        rng.shuffle(lines)
        for line in lines:
            settle(rng, priced(rng, line, month_of(day)), self.life, at)
            self._plan_next(rng, day, line)
        return Order(at, lines, *delivery(rng, source))

    def _own_basket(self, rng: random.Random, day: date, size: int) -> list[Line]:
        lines: list[Line] = []
        for item in [d for d in self.due if d[0] <= day][: min(size, 2)]:
            self.due.remove(item)
            if rng.random() < 0.8 and (line := self.again(item, month_of(day))):
                lines.append(line)
        impulse = IMPULSE_RATE[0] + IMPULSE_RATE[1] * self.life.p["impulsive"]
        while len(lines) < size:
            line = self.impulse(rng, day, lines) if rng.random() < impulse else None
            lines.append(line or self.wanted(rng, day, lines))
        return lines

    def _plan_next(self, rng: random.Random, day: date, line: Line) -> None:
        """Remember what runs out, and what went back only because of its size."""
        p, chance, spread = line.product, rng.random(), rng.uniform(0.8, 1.3)
        if line.kind in ("gift", "atypical"):
            return
        if line.returned_at:
            if line.reason in ("too_small", "too_large") and chance < 0.4 and p.size_kind != "child":
                step = 1 if line.reason == "too_small" else -1
                i = p.sizes.index(line.size) + step
                if 0 <= i < len(p.sizes):
                    self.due.append((line.returned_at.date(), p, p.sizes[i], line.slip + step))
        elif p.days and chance < 0.65:
            self.due.append((day + timedelta(days=int(p.days * line.qty * spread)), p, line.size, line.slip))

    # Ways to choose a product. Each returns None when nothing suits.

    def again(self, item: tuple[date, Product, str | None, int], month: int) -> Line | None:
        _, p, size, slip = item
        state = self.life.state(month)
        a = state.affinity(p)
        return Line(p, "typical", size, a, slip, state.theme(p)) if a >= 0.15 else None

    def demand(self, day: date, basket: list[Line]) -> dict[Product, float]:
        """How much this person wants each product today, for the household."""
        state = self.life.state(month_of(day))
        comfort = COMFORT[state.income]
        fits = {p: a for p, a in self.life.fits(month_of(day), self.catalogue).items() if a >= ATYPICAL_BELOW}
        reasons = {p: state.reason(p) for p in fits}
        choice = Counter(reasons.values())
        bought = [(o.at.date(), x.product) for o, x in self.lines if x.kind != "gift"]
        bought += [(day, x.product) for x in basket]
        last = {p: d for d, p in bought}
        recent = Counter(p.subcategory for d, p in bought if not p.days and (day - d).days < 500)
        out = {}
        for p, a in fits.items():
            if p.listed > day:
                continue
            if p in last and (not p.days or (day - last[p]).days < 0.8 * p.days):
                continue
            want = a**3 * p.popularity * SEASON.get(p.top_tag, ALL_YEAR)[day.month - 1]
            want /= choice[reasons[p]] ** 0.6  # a wide range does not make an interest stronger
            if (theme := state.origin.get(reasons[p])) and month_of(day) - self.life.events[theme[1]][0] < 8:
                want *= 2  # gearing up
            if p.price > comfort:
                want *= math.exp(-0.5 * (math.log(p.price / comfort) / 0.9) ** 2)
            if not p.days:
                want *= (0.35 if p.price > 60 else 0.7) ** recent[p.subcategory]
            out[p] = want
        return out

    def wanted(self, rng: random.Random, day: date, basket: list[Line],
               only: Callable[[Product], bool] | None = None) -> Line | None:  # fmt: skip
        """Something for the household that fits. With `only`, a product passing that test and no size slip."""
        p = pick(rng, {p: w for p, w in self.demand(day, basket).items() if not only or only(p)})
        if not p:
            return None
        state, kind, slip = self.life.state(month_of(day)), "typical", 0
        size = self.life.size(p, state) if p.size_kind else None
        if size:
            chance = 0.15 if p.size_kind == "child" else 0.0 if only else SLIP_RATE  # children's are guesswork
            if rng.random() < chance and (found := slipped(rng, p, size)):
                kind = "size_slip" if size == self.life.sizes.get(p.size_kind) else "typical"
                size, slip = found
        if kind == "typical" and self.is_progression(p, month_of(day)):
            kind = "progression"
        return Line(p, kind, size, state.affinity(p), slip, state.theme(p))

    def is_progression(self, p: Product, month: int) -> bool:
        """New to this person's life, new to their ledger, and announced there at least twice."""
        state = self.life.state(month)
        theme = state.theme(p)
        if theme is None or state.affinity(p) < TYPICAL_FROM or self.life.state(month - 24).affinity(p) >= 0.25:
            return False
        if any(x.product.subcategory == p.subcategory for _, x in self.lines):
            return False
        return len(self.hints(theme, month)) >= 2

    def hints(self, theme: Any, month: int) -> list[Line]:
        return [x for o, x in self.lines
                if x.theme == theme and x.kind not in ("gift", "atypical") and month_of(o.at) >= month - 30]  # fmt: skip

    def impulse(self, rng: random.Random, day: date, basket: list[Line]) -> Line | None:
        month, taken = month_of(day), {x.product for _, x in self.lines} | {x.product for x in basket}
        state, weights = self.life.state(month), {}
        for p in self.catalogue:
            price = p.price / COMFORT[state.income]
            if state.affinity(p) >= ATYPICAL_BELOW or p.listed > day or p in taken or price > 5:
                continue
            if p.size_kind and self.life.sizes.get(p.size_kind) not in p.sizes:
                continue
            # Few people buy cat litter or a crib on a whim.
            weights[p] = p.popularity * (0.2 if p.for_pet or p.child_age else 1) / max(1.0, price)
        while p := pick(rng, weights):
            if self.life.out_of_place(p, month):
                return Line(p, "atypical", self.life.sizes.get(p.size_kind), state.affinity(p))
            del weights[p]
        return None

    def gift(self, rng: random.Random, day: date, who: Recipient, basket: list[Line],
             only: Callable[[Product], bool] | None = None) -> Line | None:  # fmt: skip
        state, own = who.state(month_of(day)), self.life.state(month_of(day))
        taken, weights = {x.product for _, x in self.lines} | {x.product for x in basket}, {}
        for p in self.catalogue:
            a = state.affinity(p)
            if a >= TYPICAL_FROM and p.listed <= day and p not in taken and who.size(p, state) and (not only or only(p)):
                over = max(0.0, math.log(p.price / (0.8 * COMFORT[own.income])))
                weights[p] = a * p.giftable * p.popularity * math.exp(-0.5 * (over / 0.7) ** 2)
        if not (p := pick(rng, weights)):
            return None
        size, slip = who.size(p, state) if p.size_kind else None, 0
        if size and rng.random() < 0.3:  # guessing someone else's size
            size, slip = slipped(rng, p, size) or (size, 0)
        return Line(p, "gift", size, own.affinity(p), slip)


def _clock(rng: random.Random, day: date) -> datetime:
    by_hour = [1, 1, 0, 0, 0, 1, 2, 4, 5, 6, 7, 7, 8, 7, 6, 6, 6, 7, 8, 10, 11, 10, 6, 3]
    return datetime(day.year, day.month, day.day, rng.choices(range(24), by_hour)[0], rng.randrange(60), rng.randrange(60))


# --- checkouts -----------------------------------------------------------------------------------


def add_checkouts(customers: list[Customer], catalogue: list[Product]) -> None:
    """Five per person. Two atypical ones borrow the product, price and delivery of a fitting checkout
    of someone else with a similar tenure, so the order by itself gives nothing away."""
    for tenure in ("new", "medium", "established"):
        group = [c for c in customers if c.tenure == tenure]
        strange = {c: {p for p in catalogue if _would_be_strange(c, p)} for c in group}
        # A product that hardly anyone would be odd to buy would mark a checkout as typical.
        share = Counter(p for ps in strange.values() for p in ps)
        usable = {p for p in catalogue if share[p] >= max(1, 0.35 * len(group))}
        fitting: dict[Product, tuple[Customer, Order]] = {}
        for c in group:
            _other_checkouts(c, usable, fitting)
        for c, products in _match(group, strange, fitting).items():
            for p in products:
                owner, order = fitting[p]
                owner.pairs[p.sku] = c.pairs[p.sku] = opaque("P", owner.life.id, p.sku)
                c.checkouts.append(_mirror(c, order))
        for c in group:  # only where the matching ran short
            for i in range(5 - len(c.checkouts)):
                c.checkouts += filter(None, [_fitting_checkout(c, stream(c.life.id, "spare", str(i)), set(catalogue))])


def _would_be_strange(c: Customer, p: Product) -> bool:
    """Judged by who the person is, never by what their ledger holds."""
    if p.listed > c.as_of.date() - timedelta(days=60) or p.price > 5 * COMFORT[c.life.state(c.month).income]:
        return False
    if p.size_kind in c.life.sizes and c.life.sizes[p.size_kind] not in p.sizes:
        return False
    return c.life.out_of_place(p, c.month)


def _place(rng: random.Random, c: Customer, line: Line) -> Order:
    settle(rng, priced(rng, line, c.month), c.life, c.as_of)
    return Order(c.as_of, [line], *delivery(rng, "gift" if line.kind == "gift" else "own"))


def _other_checkouts(c: Customer, usable: set[Product], fitting: dict[Product, tuple[Customer, Order]]) -> None:
    """The three that are not atypical."""
    rng, state = stream(c.life.id, "checkouts"), c.life.state(c.month)
    if rng.random() < 0.55:
        who = rng.choice(c.life.recipients)
        line = c.gift(rng, c.as_of.date(), who, [], lambda p: state.affinity(p) < ATYPICAL_BELOW)
        c.checkouts += [_place(rng, c, line)] if line else []
    if rng.random() < 0.9 and (line := _slip_line(c, rng)):
        c.checkouts.append(_place(rng, c, line))
    while len(c.checkouts) < 3:
        # People with few interests may have to share a product, or use one that is odd for hardly anyone.
        pools = (usable - set(fitting), usable, set(c.catalogue))
        order = next(filter(None, (_fitting_checkout(c, rng, pool) for pool in pools)), None)
        if not order:
            raise ValueError(f"{c.life.id}: nothing in the catalogue suits this person")
        c.checkouts.append(order)
        fitting.setdefault(order.lines[0].product, (c, order))


def _slip_line(c: Customer, rng: random.Random) -> Line | None:
    """Only where the ledger shows, at least twice, which size this customer keeps."""
    sizes, state = c.life.sizes, c.life.state(c.month)
    kept = Counter(x.product.size_kind for _, x in c.lines
                   if x.size and x.kind != "gift" and x.size == sizes.get(x.product.size_kind) and not x.returned)  # fmt: skip
    p = pick(rng, {p: w for p, w in c.demand(c.as_of.date(), []).items()
                   if kept[p.size_kind] >= 2 and state.affinity(p) >= TYPICAL_FROM
                   and c.life.size(p, state) == sizes[p.size_kind]})  # fmt: skip
    if not p or not (found := slipped(rng, p, sizes[p.size_kind])):
        return None
    return Line(p, "size_slip", found[0], state.affinity(p), found[1], state.theme(p))


def _fitting_checkout(c: Customer, rng: random.Random, usable: set[Product]) -> Order | None:
    state, day = c.life.state(c.month), c.as_of.date()
    good = {p for p in usable if state.affinity(p) >= TYPICAL_FROM} - {o.lines[0].product for o in c.checkouts}
    line, due = None, [d for d in c.due if d[0] <= day and d[1] in good]
    known = {x.product.subcategory for _, x in c.lines}
    if all(o.lines[0].kind != "progression" for o in c.checkouts):  # rare, so taken where the ledger allows one
        line = c.wanted(rng, day, [], lambda p: p in good and c.is_progression(p, c.month))
    if not line and rng.random() < FIRST_TIME:
        line = c.wanted(rng, day, [], lambda p: p in good and p.subcategory not in known)
    elif not line and due and rng.random() < 0.3:
        line = c.again(rng.choice(due), c.month)
    line = line or c.wanted(rng, day, [], good.__contains__)
    return _place(rng, c, line) if line else None


def _match(group: list[Customer], strange: dict[Customer, set[Product]],
           fitting: dict[Product, tuple[Customer, Order]]) -> dict[Customer, list[Product]]:  # fmt: skip
    """Two products each, every product used once (augmenting paths)."""
    holder: dict[Product, Customer] = {}
    options = {c: [p for p in fitting if p in strange[c]] for c in group}
    for c, ps in options.items():
        stream(c.life.id, "match").shuffle(ps)

    def give(c: Customer, seen: set[Product]) -> bool:
        for p in options[c]:
            if p not in seen:
                seen.add(p)
                if p not in holder or give(holder[p], seen):
                    holder[p] = c
                    return True
        return False

    for c in 2 * sorted(group, key=lambda c: opaque("M", c.life.id)):
        give(c, set())
    return {c: [p for p, who in holder.items() if who is c] for c in group}


def _mirror(c: Customer, order: Order) -> Order:
    """The same order placed by someone it does not suit, in a size plausible for them."""
    theirs, p = order.lines[0], order.lines[0].product
    line = Line(p, "atypical", c.life.sizes.get(p.size_kind, theirs.size), c.life.state(c.month).affinity(p),
                qty=theirs.qty, discount=theirs.discount)  # fmt: skip
    settle(stream(c.life.id, "atypical", p.sku), line, c.life, c.as_of)
    return Order(c.as_of, [line], order.gift_option, order.ship_to)


# --- output --------------------------------------------------------------------------------------


def simulate(people: list[dict[str, Any]], products: list[dict[str, Any]]) -> list[Customer]:
    catalogue = [Product(r) for r in products]
    customers = [Customer(Life(p), catalogue) for p in people]
    for c in customers:
        c.shop()
    add_checkouts(customers, catalogue)
    return customers


def facts(c: Customer) -> dict[str, Any]:
    """The persona as of the checkout. Births count from the middle of their month."""
    life, state = c.life, c.life.state(c.month)
    ages = [(c.month - born) / 12 for born, joined, left in life.children
            if joined <= c.month < left and (born, 15) <= (c.month, c.as_of.day)]  # fmt: skip
    recent = [event for when, event, _, _ in life.events if c.month - 12 < when <= c.month]
    return {
        "gender": life.p["gender"],
        "age_band": ("18-29", "30-44", "45-59", "60+")[bisect_right((30, 45, 60), (c.month - life.born) / 12)],
        "child_under_5": any(a < 5 for a in ages),
        "child_5_to_12": any(5 <= a < 13 for a in ages),
        "teen": any(13 <= a < 18 for a in ages),
        "has_dog": "dog" in state.pets,
        "has_cat": "cat" in state.pets,
        "recent_event": recent[-1] if recent else "none",
    }


def loyalty(c: Customer) -> str:
    past_year = sum((c.as_of - o.at).days <= 365 for o in c.orders)
    return "gold" if past_year >= 12 else "silver" if past_year >= 5 else "none"


def kind_weights(customers: list[Customer]) -> dict[str, float]:
    """Share of each kind among simulated order lines, over its share among checkouts."""
    lines = Counter(x.kind for c in customers for _, x in c.lines)
    checkouts = Counter(o.lines[0].kind for c in customers for o in c.checkouts)
    return {k: lines[k] / lines.total() / (checkouts[k] / checkouts.total()) for k in KINDS if checkouts[k]}


def tables(customers: list[Customer], products: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """The store's five tables, plus `truth`. Rows are ordered by a hash, which shuffles them."""
    out: dict[str, list[dict[str, Any]]] = defaultdict(list, products=[r["store"] for r in products])
    weights = kind_weights(customers)
    for c in customers:
        out["customers"].append({
            "customer_id": c.id, "account_opened": c.opened.isoformat(), "region": c.life.p["region"],
            "loyalty_tier": loyalty(c), "marketing_opt_in": stream(c.life.id, "marketing").random() < 0.45,
        })  # fmt: skip
        for o in c.orders:
            order_id = opaque("O", c.life.id, o.at.isoformat())
            out["orders"].append({
                "order_id": order_id, "customer_id": c.id, "ordered_at": o.at.isoformat(),
                "gift_option": o.gift_option, "ship_to": o.ship_to,
                "lines": [{"line_id": f"L{i}"} | x.record() for i, x in enumerate(o.lines, 1)],
            })  # fmt: skip
            out["returns"] += [
                {"order_id": order_id, "line_id": f"L{i}", "returned_at": x.returned_at.isoformat(), "reason": x.reason}
                for i, x in enumerate(o.lines, 1) if x.returned_at and x.returned_at < c.as_of
            ]  # fmt: skip
        who = facts(c)
        for o in c.checkouts:
            x = o.lines[0]
            checkout_id = opaque("K", c.life.id, x.product.sku)
            out["checkouts"].append({
                "checkout_id": checkout_id, "customer_id": c.id, "as_of": c.as_of.isoformat(),
                "gift_option": o.gift_option, "ship_to": o.ship_to, "line": x.record(),
            })  # fmt: skip
            out["truth"].append({
                "checkout_id": checkout_id, "persona_id": c.life.id, "kind": x.kind, "atypical": x.kind == "atypical",
                "p_return": round(x.p_return, 4), "returned": x.returned, "cause": x.cause,
                "pair_id": c.pairs.get(x.product.sku), "tenure": c.tenure, "weight": round(weights[x.kind], 4),
                "facts": who,
            })  # fmt: skip
    for rows in out.values():
        rows.sort(key=lambda r: opaque("F", *(v for k, v in r.items() if k.endswith("_id") or k == "sku")))
    return dict(out)


def write(out: dict[str, list[dict[str, Any]]], shop_dir: Path = SHOP_DIR) -> None:
    for name, rows in out.items():
        path = shop_dir / ("hidden" if name == "truth" else "store") / f"{name}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def summary(customers: list[Customer]) -> str:
    lines = [x for c in customers for _, x in c.lines]
    checkouts = [o.lines[0] for c in customers for o in c.checkouts]
    tenure, kinds = Counter(c.tenure for c in customers), Counter(x.kind for x in lines)
    text = [
        f"{len(customers)} customers, {sum(len(c.orders) for c in customers)} orders, {len(lines)} lines, "
        f"{sum(x.returned for x in lines) / len(lines):.1%} returned",
        "tenure: " + ", ".join(f"{k} {tenure[k]} ({tenure[k] / len(customers):.0%})" for k in ("new", "medium", "established")),
        f"{len(checkouts)} checkouts, {sum(len(c.pairs) for c in customers) // 2} pairs",
        f"{'kind':<12} {'order lines':>11} {'checkouts':>9} {'mean p':>7} {'returned':>8} {'weight':>7}",
    ]
    for k, w in kind_weights(customers).items():
        xs = [x for x in checkouts if x.kind == k]
        text.append(f"{k:<12} {kinds[k] / len(lines):>11.1%} {len(xs):>9} {sum(x.p_return for x in xs) / len(xs):>7.3f} "
                    f"{sum(x.returned for x in xs) / len(xs):>8.3f} {w:>7.2f}")  # fmt: skip
    return "\n".join(text)


def main() -> None:
    """Rebuild store/ and hidden/ from source/."""
    products = load_catalogue()
    customers = simulate(load_people(), products)
    write(tables(customers, products))
    print(summary(customers))


if __name__ == "__main__":
    main()
