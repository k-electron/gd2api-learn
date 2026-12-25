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
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from functools import cached_property, lru_cache
from itertools import accumulate
from pathlib import Path
from statistics import fmean, median
from typing import Any, Callable, Iterable

from ..schema import DATA_DIR
from .catalogue import child_size
from .seasons import GIFTS, Calendar, busy_day, calendar_for, day_of
from .view import first_visible
from .source import (LETTERS, PETS, TOPICS, broad, dog_size_in, dressed, load_catalogue, load_people, sports_in, suits,
                     thing, topic)  # fmt: skip

SHOP_DIR = DATA_DIR / "shop"
SEED = "shop-1"

# --- assumptions ---------------------------------------------------------------------------------

# Log-odds that an ordered line comes back. All of these are assumptions, chosen so that about 15% of
# lines are returned; none is estimated from real returns. "Out of character" multiplies the odds by
# up to 4.5 and never decides alone.
RETURN_ODDS = {
    "intercept": -1.97,
    "habit": 2.4,  # times (return_habit - 0.4)
    "defect": 8.0,  # times the product's defect rate
    "listing": 0.3,  # times how far the listing oversells the product, a standard normal draw per product
    "misfit": 0.7,  # per size step between what arrives and what fits
    "price": 0.6,  # times ln(price / the person's comfortable price), when above it
    "gift": 0.35,
    "out_of_character": 1.5,  # times 0-1, see return_terms
    "consumable": -0.5,
    "spare": 4.0,  # the second size or the runner-up, ordered to be compared and sent back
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
    "listing": {"not_as_described": 75, "changed_mind": 15, "no_reason_given": 10},
    "price": {"changed_mind": 65, "no_reason_given": 25, "not_as_described": 10},
    "gift": {"changed_mind": 45, "no_reason_given": 45, "not_as_described": 10},
    "out_of_character": {"changed_mind": 60, "no_reason_given": 22, "not_as_described": 18},
    "spare": {"size": 50, "changed_mind": 35, "no_reason_given": 15},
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
BROAD = 0.15  # what anyone may buy (`source.broad`) is neither typical nor odd for those without an interest
UNSUITED = 0.2  # interest in the wrong size or age of a thing (`source.SUITS`), or in another sport: times this
# Interests so close that goods for one raise no eyebrow with someone who has the other.
KIN = [{"crafts", "painting", "stationery"}, {"baking", "cooking"}, {"hiking", "running", "cycling", "strength", "yoga"},
       {"hiking", "fishing"}, {"skincare", "makeup", "haircare", "fragrance"}, {"board_games", "puzzles"},
       {"computing", "gaming"}, {"audio", "music_making"}, {"coffee", "tea"}, {"dog", "cat"}]  # fmt: skip
CHILD_KIN = {  # what grown-ups' goods a child's interest explains
    "outdoors": {"fishing", "hiking"}, "aquarium": {"fish_tank"}, "music": {"music_making"}, "art": {"crafts", "painting"},
    "baking": {"baking"}, "photography": {"photography"}, "gaming": {"gaming"}, "board_games": {"board_games", "puzzles"},
    "swimming": {"swimming"}, "cycling": {"cycling"}, "fitness": {"strength", "yoga"}, "beauty": {"makeup", "fragrance"},
}  # fmt: skip
# Fit of a child's product: one that all need, one for an interest of theirs, one for an interest they lack.
CHILD_NEED, CHILD_LIKES, CHILD_OTHER = 0.9, 0.9, 0.2
LIKES = 4  # interests of a child, out of `source.TOPICS`; the products say from what age
GIRLS_MORE = {"beauty": 4, "dolls": 4, "art": 1.5}
BOYS_MORE = {"building": 1.5, "gaming": 1.5, "beauty": 0.3, "dolls": 0.3}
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
# One tradition per household: words in a product title or a backstory. Where the story names none, it is drawn.
FAITHS = {
    "christian": r"Christmas|Nativity|Devotional|Easter|[Cc]hurch|[Pp]arish|[Cc]onvent|[Bb]aptis|[Cc]hoir|[Pp]astor",
    "jewish": r"Menorah|Hanukkah|Jewish|[Ss]ynagogue|Shabbat",
    "hindu": r"Diya|Diwali|Hindu|Punjab|festival lamps",
    "muslim": r"Crescent|Prayer Rug|Ramadan|Muslim|[Mm]osque|\bEid\b",
}
FAITH_DRAWN = {"christian": 7, "jewish": 1, "hindu": 1, "muslim": 1}
FOR_ELDERS = re.compile(r"\b(50\+|After Sixty)")

BUSY = {"moved_home": 2.0, "first_home": 2.2, "new_baby": 1.6, "new_pet": 1.5, "new_hobby": 1.4,
        "started_studies": 1.3}  # order rate for four months after an event  # fmt: skip

# What events do to the pace for longer: (factor, months). The first two end early with better times.
LASTING = {"job_loss": (0.55, 36), "income_down": (0.75, 36), "new_baby": (1.35, 20), "first_home": (1.25, 18)}
RECOVERY = {"new_job", "income_up"}
MARRIAGE = (0.55, 0.8, 1.0, 1.25, 1.6)  # who does the ordering changes for good, either way
# The pace also wanders without a reason: a log-normal multiplier whose value lasts from quarter to quarter.
# Its spread is SWING[0] plus SWING[1] times a mix of traits times a personal draw.
SWING, PACE_LASTS = (0.08, 0.7), 0.88
LAPSE = (0.04, 0.07)  # accounts over two years old that stop for 6-18 months: base, plus this times `burst`
SLOWER = (0.3, 0.35)  # of those, the share that never gets back to more than this pace
FADE, LATE_START = 0.06, 0.12  # accounts that slow down for good; that begin with little more than a trial order
TASTE_DRIFT, TASTE_LASTS = (0.2, 0.5), 0.8  # spread of the emphasis on each interest, by `novelty`, per half-year

COMFORT = [0, 25, 40, 65, 110, 200]  # a price that needs no second thought, by means 1-5: 0.6 income + 0.4 wealth
# What each hidden trait does. "Price level" is the price over the median of the subcategory.
PRICE_TILT = {"wealth": 1.0, "status": 1.8, "thrift": -1.6}  # demand goes with (price level) ** (sum of these)
DISCOUNT = (0.02, 0.62)  # chance that a line was bought on offer on an ordinary day: base, plus this times `thrift`
OFFERS = (5, 10, 10, 15, 20, 20, 25, 30)  # per cent
# At the height of a sale event, the chance that something is on offer anyway goes with how strongly its kind
# sells then: 1 - 1 / (the calendar's `sale`), times this. Kinds that hardly sell better have ordinary offers.
DEALS, DEAL_OFFERS = 0.95, (15, 20, 20, 25, 30, 30, 35, 40, 50)
# How people respond to sales. Some ignore them: this share, less so the thrifty. The others care by thrift and
# impulsiveness, 1 on average. Thrift also waits for them, and stocks up on what runs out anyway.
IGNORE_SALES, KEEN, WAITS, STOCK_UP = 0.35, (0.2, 1.4, 0.6), 0.8, 0.8
RESTOCKS = 0.3  # part of what makes people order that knows no season: things that ran out
SALE_WHIMS, SALE_EXTRAS = 2.5, 0.2  # more whims and more lines, times `impulsive`, at the height of a sale
TEMPTED = 0.25  # what is dear for a person seems less so in a sale: demand times (price / comfort) ** this
LOYALTY = 3.2  # demand for a brand bought and kept before: times exp(this * (brand_loyal - 0.3))
OWNED = 0.03  # demand for a thing that the household has and that still serves (`source.THINGS`)
NOTICED = 5.0  # demand for the strongest interest while a ledger of 3-14 lines has nothing of it
CURIOSITY = 4.0  # demand for a kind of product new to the ledger: times exp(this * (novelty - 0.5))
SPARES = (0.85, 0.12)  # chance to add a second size, or a second similar item, times `indecisive` ** 1.5
BASKET = (0.05, 0.5)  # chance of one more line in an order: base, plus this times `bulk`
LUCK = (0.85, 1.05)  # orders placed, over what trait and pace say
RHYTHM = (0.3, 1.7)  # spread of the gaps between orders over their mean, for `burst` 0 and 1
STANDING = {
    "working": {"diy": 1.5, "car": 1.5, "snacks": 1.6, "tv": 1.5, "barbecue": 1.5, "workwear": 1.5, "fishing": 1.5,
                "gaming": 1.3, "team_sports": 1.3, "nonfiction": 0.7, "golf": 0.5, "formalwear": 0.6, "yoga": 0.7,
                "tea": 0.8, "travel": 0.7},
    "middle": {},
    "upper_middle": {"nonfiction": 1.4, "business_books": 1.3, "coffee": 1.3, "yoga": 1.3, "travel": 1.4,
                     "cycling": 1.3, "home_decor": 1.2, "golf": 1.3, "snacks": 0.7, "car": 0.8, "tv": 0.8},
    "upper": {"golf": 1.8, "formalwear": 1.8, "jewellery": 1.8, "fragrance": 1.5, "travel": 1.7, "nonfiction": 1.6,
              "home_decor": 1.5, "tea": 1.3, "photography": 1.4, "snacks": 0.5, "car": 0.6, "tv": 0.6, "diy": 0.5,
              "cleaning": 0.6},
}  # fmt: skip

SLIP_RATE = 0.12  # sized lines ordered in a size unlike the person's own
SLIPS = {-2: 6, -1: 44, 1: 44, 2: 6}
IMPULSE_RATE = (0.01, 0.09)  # out-of-character lines: base, plus this times `impulsive`
GIFT_RATE = 0.24  # share of orders that are gifts for a full-hearted giver, over the year
GIFT_OPTION = 0.6  # of gifts; nothing else is wrapped
SHIP_OTHER = {"gift": 0.5, "own": 0.04}
WAIT = (3, 29.5, 9)  # days until something comes back: least, most, most common
AS_OF_WINDOW = (date(2026, 9, 1), date(2026, 12, 15))
CLOCK_END = date(2026, 12, 31)

CHECKOUTS = 3  # per person, of which one is atypical where a match exists
FIRST_TIME = 0.3  # fitting checkouts drawn only from kinds of product new to the ledger; others may be new too
SUPPORTED = 0.8  # fitting checkouts of new customers drawn only from what their ledger supports
SLIP_SHARE, GIFT_SHARE = 0.65, 0.3  # how many people get such a checkout, where their ledger allows it
SHARED = 0.1  # a product can be a fitting checkout if it would be odd for at least this share of others
# How old a product is at the checkout -> how often a checkout asks for one. Few products are new, and not
# everyone has a use for one, so far more are asked for than the spec's 20% launch and 30% young. Where nothing
# young suits, a launch is taken, and the reverse.
AGES = {"launch": 0.5, "young": 0.45, "established": 0.05}
NEW_TO_SHOP = 0.9  # typical checkouts without a twin that change to a launch or young product, if one suits
RECENT = {"launch": 0.15, "young": 0.85}  # and which of the two
YOUNG_FIRST = 5  # with a product that is a launch on some dates and young on later ones, the young side is scarcer
SAME_PRODUCT = 3  # checkouts of one product, not counting the atypical ones, of which there are at most as many
LAUNCH_DAYS, LAUNCH_UNITS = 60, 30

# Sales to everybody else. Median units a month of a product at the median price, and their spread.
UNITS, UNITS_SPREAD = 30, 1.2

TENURES = ("new", "medium", "established")  # at most 3 orders, at most 15, more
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


def wander(rng: random.Random, steps: int, lasts: float) -> list[float]:
    """Standard normal values, each correlated with the one before."""
    values = [rng.gauss(0, 1)]
    while len(values) < steps:
        values.append(lasts * values[-1] + math.sqrt(1 - lasts**2) * rng.gauss(0, 1))
    return values


def between(values: list[float], x: float) -> float:
    """Linear interpolation."""
    i = int(x)
    return values[i] + (x - i) * (values[i + 1] - values[i])


def pick(rng: random.Random, weights: dict[Any, float]) -> Any:
    """A key drawn in proportion to its weight, or None when nothing has any."""
    keys = [k for k, w in weights.items() if w > 0]
    return rng.choices(keys, [weights[k] for k in keys])[0] if keys else None


def choose(rng: random.Random, weights: dict[Any, float], *wishes: Callable[[Any], Any]) -> Any:
    """Like `pick`, granting as many of the wishes as possible, the first ones first."""
    for n in range(len(wishes), -1, -1):
        if (found := pick(rng, {k: w for k, w in weights.items() if all(wish(k) for wish in wishes[:n])})) is not None:
            return found
    return None


# --- products ------------------------------------------------------------------------------------

BOTTOMS = re.compile(r"\b(Pants|Jeans|Trousers|Chinos|Shorts|Skirt|Briefs?|Leggings|Tights|Joggers|Trunks|Knee)\b")
WEARS = {"mens": "menswear", "womens": "womenswear"}


def faith_in(text: str) -> str | None:
    return next((name for name, words in FAITHS.items() if re.search(words, text)), None)


class Product:
    def __init__(self, record: dict[str, Any]) -> None:
        s, h = record["store"], record["hidden"]
        self.sku, self.title, self.price = s["sku"], s["title"], s["price"]
        self.category, self.subcategory = s["category"], s["subcategory"]
        self.listed = date.fromisoformat(s["listed_on"])
        self.wear = WEARS.get(s["attributes"].get("department"))
        self.sizes: list[str] = s["attributes"].get("sizes") or []
        self.tags: dict[str, float] = dict(h["tags"])
        if "travel" in self.tags and s["subcategory"] != "Bags & Luggage":  # a neck pillow is no sign of a trekker
            self.tags["travel"] = min(self.tags["travel"], 0.3)
        self.top_tag = max(self.tags, key=self.tags.get, default="")
        self.brand = s["brand"]
        self.discontinued = date.fromisoformat(s["discontinued_on"]) if s.get("discontinued_on") else None
        self.older = self.newer = None  # the versions before and after this one, see `shelf`
        self.usual = self.price  # the median price of the subcategory, see `shelf`
        self.for_pet = s["category"] == "Pets"
        self.faith = faith_in(self.title) if "religious_festive" in self.tags else None
        self.for_elders = bool(FOR_ELDERS.search(self.title))
        self.maternity = s["subcategory"] == "Maternity"
        self.broad, self.topic, self.suits, self.thing = broad(s), topic(s), suits(s), thing(self.title)
        self.dressed = dressed(s)
        self.sport = min(sports_in(self.title), default=None)
        self.girls = {"Girls'": True, "Boys'": False}.get(self.title.split()[0])
        self.animals = {t for t in PETS if self.tags.get(t, 0) >= 0.5}
        self.for_girls = self.wear == "womenswear" if self.wear else self.girls
        self.child_age, self.bias = h["child_age"], h["fit_bias"] or 0
        self.days, self.giftable, self.defect_rate = h["consumable_days"], h["giftable"], h["defect_rate"]
        self.fame = stream("popularity", self.sku).gauss(0, 1)
        self.oversold = stream("listing", self.sku).gauss(0, 1)
        self.calendar = calendar_for(self.category, self.subcategory, self.title)
        self.nursery_rebuy = bool(self.days and self.child_age and self.child_age[1] <= 4 and self.days <= 30)
        self.size_kind: str | None = None  # which of a person's sizes applies; "child" for children's sizes
        if self.sizes:
            if self.sizes[0] in LETTERS:
                self.size_kind = "bottom" if BOTTOMS.search(self.title) else "top"
            else:
                self.size_kind = "shoe" if self.sizes[-1].isdigit() and int(self.sizes[-1]) > 42 or (
                    self.wear and self.sizes[0].isdigit()) else "child"  # fmt: skip

    def on_sale(self, day: date) -> bool:
        return self.listed <= day and not (self.discontinued and self.discontinued <= day)

    @property
    def unwrapped_late(self) -> bool:
        """Toys and the like: before Christmas mostly presents, even within the household."""
        return self.calendar.december > 2

    @cached_property
    def popularity(self) -> float:
        return math.exp(0.5 * self.fame)

    @cached_property
    def family(self) -> str:
        return self.older.family if self.older else self.sku


def shelf(records: list[dict[str, Any]]) -> list[Product]:
    """The catalogue, with versions linked and every subcategory's price level known."""
    products = [Product(r) for r in records]
    by_sku, prices = {p.sku: p for p in products}, defaultdict(list)
    for p, r in zip(products, records):
        prices[p.subcategory].append(p.price)
        if older := by_sku.get(r["store"].get("predecessor_sku")):
            p.older, older.newer = older, p
    for p in sorted(products, key=lambda p: p.listed):
        p.usual = median(prices[p.subcategory])
        if p.older:  # a new version of something popular is popular
            p.fame = 0.7 * p.older.fame + 0.7 * p.fame
            p.oversold = 0.7 * p.older.oversold + 0.7 * p.oversold
    return products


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
    comfort: float = 65.0  # a price that needs no second thought
    expecting: bool = False  # or nursing: the household, not a grandparent-to-be
    likes: dict[int, set[str]] = field(default_factory=dict)  # each child's own interests
    sports: set[str] = field(default_factory=set)  # those of the grown-ups, if they care for team sports
    home: dict[str, str] = field(default_factory=dict)  # sizes and ages that things must suit, see `source.SUITS`
    faith: str | None = "christian"
    elder: bool = True  # someone in the household is over fifty
    partner: str | None = None  # the clothes a partner in the household wears
    origin: dict[str, Any] = field(default_factory=dict)  # tag -> the life event that brought it

    def child_fit(self, p: Product) -> tuple[float, int | None]:
        """(fit, birth month of the child it is for)."""
        if p.child_age is None or (p.maternity and not self.expecting):
            return 0.0, None
        low, high = p.child_age
        best: tuple[float, int | None] = (0.0, None)
        for born in self.children:
            if p.for_girls is not None and p.for_girls != (born in self.girls):
                continue
            age = (self.month - born) / 12
            gap = max(low - age, age - high, 0)
            fit = math.exp(-((gap / (0.08 + 0.06 * max(age, 0))) ** 2)) if gap else 1.0
            fit *= CHILD_NEED if not p.topic else CHILD_LIKES if p.topic in self.likes.get(born, ()) else CHILD_OTHER
            if fit > best[0]:
                best = fit, born
        # Of what grown-ups use as well, a child needs less of its own.
        return best[0] * (0.6 if not p.topic and max(p.tags.values(), default=0) >= 0.4 else 1), best[1]

    def interest(self, p: Product) -> tuple[float, str]:
        """(fit, tag that explains it), for the grown-ups of the household."""
        if p.for_pet and not self.pets & set(p.tags):
            return 0.0, ""
        if p.maternity or (p.faith and p.faith != self.faith) or (p.for_elders and not self.elder):
            return 0.0, ""
        value, tag = 0.0, ""
        for t, w in p.tags.items():
            if t == "team_sports" and p.sport and p.sport not in self.sports:
                w *= UNSUITED
            if w * self.taste.get(t, 0.0) > value:
                value, tag = w * self.taste[t], t
        if p.wear:
            gate = min(1.0, self.wears.get(p.wear, 0.0) / 0.4)
            # Clothes for a partner are neither usual nor strange.
            value = 0.2 if self.partner == p.wear and gate < 0.5 else value * gate
            if gate < 0.5:
                return value, tag
        if p.broad or (p.dressed and (p.dressed == self.partner or self.wears.get(p.dressed, 0.0) >= 0.4)):
            value = max(value, BROAD)
        unsuited = any(self.home.get(what, "") not in {"", *fine} for what, fine in p.suits.items())
        return (0.1 * UNSUITED * value if unsuited else value), tag

    def for_partner(self, p: Product) -> bool:
        return bool(p.wear) and p.wear == self.partner and self.wears.get(p.wear, 0.0) < 0.2

    def affinity(self, p: Product) -> float:
        return self.judge(p)[0]

    def judge(self, p: Product, interest: tuple[float, str] | None = None) -> tuple[float, Any]:
        """(affinity, the child or interest that this product would be bought for)."""
        own, tag = interest or self.interest(p)
        if p.child_age is None:
            return own, tag
        child, born = self.child_fit(p)
        return (child, ("child", born)) if child > own else (own, tag)

    def theme(self, p: Product) -> Any:
        """The child or life event behind that, if there is one."""
        _, reason = self.judge(p)
        return reason if isinstance(reason, tuple) else self.origin.get(reason)


def child_likes(family: str, born: int, girl: bool) -> set[str]:
    """What this child is into: drawn once, for good, and so visible in what is bought over the years."""
    rng, more, found = stream(family, "likes", str(born)), GIRLS_MORE if girl else BOYS_MORE, set()
    while len(found) < LIKES:
        found.add(pick(rng, {t: more.get(t, 1) for t in TOPICS if t not in found}))
    return found


class Life:
    """One source person, answering what was true of them in any month."""

    def __init__(self, person: dict[str, Any]) -> None:
        self.p, self.id = person, person["id"]
        self.sizes = {k: str(v) for k, v in person["sizes"].items()}
        rng = stream(self.id, "partner")
        self.partner_sizes = {  # by what the partner wears
            "womenswear": {"top": rng.choice("SMML"), "bottom": rng.choice("SMML"), "shoe": str(rng.randint(37, 41))},
            "menswear": {"top": rng.choice(LETTERS[2:]), "bottom": rng.choice(LETTERS[2:]), "shoe": str(rng.randint(41, 46))},
        }
        self.events = [(month_of(t["when"]), t["event"], t.get("interests") or {}, t["note"]) for t in person["timeline"]]
        self.born = month_of(person["born"])
        story = " ".join([person["backstory"], *(note for *_, note in self.events)])
        self.faith = faith_in(story) or pick(stream(self.id, "faith"), FAITH_DRAWN)
        self.children = self._children()
        self.likes = {born: child_likes(self.id, born, self._is_girl(born)) for born, _, _ in self.children}
        rng = stream(self.id, "home")
        self.sports = sports_in(story) or {rng.choice(("soccer", "basketball", "baseball", "rackets"))}
        self.dog = dog_size_in(story) or rng.choice(("small", "medium", "medium", "large"))
        self.beds = rng.choice(("queen", "queen", "full", "twin")), rng.choice(("queen", "queen", "king"))
        self.old_pet = bool(re.search(r"\b(old|elderly|retired|\w+-year-old) [\w ]{0,12}(dog|cat|shepherd|corgi|greyhound)", story))
        self.girls = {born for born, _, _ in self.children if self._is_girl(born)}
        self._states: dict[int, State] = {}
        self._interest: dict[Any, dict[Product, tuple[float, str]]] = {}
        self._judged: dict[int, dict[Product, tuple[float, Any]]] = {}
        self._fits: dict[int, dict[Product, tuple[float, Any]]] = {}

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
        partner = self._partner(month)
        means = 0.6 * max(1, min(5, income - out_of_work)) + 0.4 * self.p["wealth"]
        low = COMFORT[int(means)]
        return State(
            month, taste, wears, children + [b for b in visiting if b <= month + 4], self.girls,
            {a for a in PETS if self._has_pet(a, month)},
            comfort=low * (COMFORT[min(5, int(means) + 1)] / low) ** (means % 1),
            expecting=any(-6 <= born - month <= 6 for born in children) and (self.p["gender"] != "man" or bool(partner)),
            partner=partner, origin=origin, faith=self.faith, sports=self.sports, home=self._home(month, bool(partner)),
            likes=self.likes | {b: child_likes(self.id, b, b % 2 == 1) for b in visiting},
            elder=any(month - born >= 48 * 12 for born in [*parents, self.born]),
        )  # fmt: skip

    def _home(self, month: int, couple: bool) -> dict[str, str]:
        out = {"dog size": self.dog, "bed": self.beds[couple]}
        for animal, small in (("dog", r"\bpup|young"), ("cat", r"kitten")):
            came = [when for when, event, tags, note in self.events
                    if event == "new_pet" and animal in tags and re.search(small, note)]  # fmt: skip
            young = any(0 <= month - when < 12 for when in came)
            out[f"{animal} age"] = "young" if young else "old" if self.old_pet and not came else "grown"
        return out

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

    def judged(self, month: int, catalogue: list[Product]) -> dict[Product, tuple[float, Any]]:
        if month not in self._judged:
            s = self.state(month)
            mood = (frozenset(s.taste.items()), frozenset(s.pets), s.partner, s.elder,
                    frozenset(s.home.items()))  # changes with events only
            if mood not in self._interest:
                self._interest[mood] = {p: s.interest(p) for p in catalogue}
            interest = self._interest[mood]
            self._judged[month] = {p: s.judge(p, interest[p]) if p.child_age and s.children else interest[p]
                                   for p in catalogue}
        return self._judged[month]

    def fits(self, month: int, catalogue: list[Product]) -> dict[Product, tuple[float, Any]]:
        """What someone here might buy, in a size that someone here needs: (affinity, reason)."""
        if month not in self._fits:
            s, everything = self.state(month), self.judged(month, catalogue)
            self._fits[month] = {p: (a, why) for p, (a, why) in everything.items()
                                 if a >= ATYPICAL_BELOW and (not p.size_kind or self.size(p, s))}  # fmt: skip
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
        # A man buys maternity wear for his partner, if at all.
        other = state.for_partner(p) or (p.maternity and "womenswear" not in state.wears and state.partner == "womenswear")
        size = (self.partner_sizes[state.partner] if other else self.sizes).get(p.size_kind)
        return size if size in p.sizes else None

    def out_of_place(self, p: Product, month: int) -> bool:
        """Fits neither the person now, nor in the past two years, nor anyone they buy for. A child's
        item is out of place only where no child is within three years of the right age, and adult clothes
        only where no teenager of the household wears them."""
        if p.child_age:
            kids = [*self.state(month).children, *(r.child for r in self.recipients if r.child)]
            if any(p.child_age[0] - 3 <= (month - born) / 12 <= p.child_age[1] + 3 for born in kids):
                return False
        if p.wear and any((month - b) / 12 >= 13 and (b in self.girls) == (p.wear == "womenswear")
                          for b in self.state(month).children):  # fmt: skip
            return False
        state, strong = self.state(month), {t for t, w in p.tags.items() if w >= 0.5}
        if (p.for_elders and state.elder) or p.animals & state.pets:  # a dog's size is known to nobody else
            return False
        if any(state.taste.get(k, 0) >= 0.5 for kin in KIN if strong & kin for k in kin):
            return False
        if any(strong & CHILD_KIN.get(like, set()) for born in state.children if month - born > 72 for like in state.likes[born]):
            return False  # a child who fishes explains fishing line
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
        self.likes = {self.child: child_likes("friends", self.child, self.child % 2 == 1)} if self.child else {}
        wear = rng.choice(("womenswear", "menswear"))
        self.wears = {} if self.child else {wear: 1.0}
        self.taste = {} if self.child else {t: 0.8 for t in rng.sample(self.ADULT, 4)} | {wear: 0.4}
        self.sizes = {"top": rng.choice(LETTERS[1:5]), "bottom": rng.choice(LETTERS[1:5]),
                      "shoe": str(rng.randint(37, 41) if wear == "womenswear" else rng.randint(41, 45))}  # fmt: skip

    def state(self, month: int) -> State:
        children = [self.child] if self.child and self.child <= month + 2 else []
        return State(month, self.taste, self.wears, children, {b for b in children if b % 2}, likes=self.likes)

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
    spare: bool = False  # ordered next to another line, to send one of the two back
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


def return_terms(line: Line, habit: float, comfort: float) -> dict[str, float]:
    """Every term of the log-odds of a return, so the largest can be named as the cause."""
    p, c, gift = line.product, RETURN_ODDS, line.kind == "gift"
    # 1 when nothing about the person explains the purchase, 0 from the level of an ordinary staple up.
    strange = 0.0 if gift else max(0.0, min(1.0, (0.13 - line.affinity) / 0.05))
    return {
        "intercept": c["intercept"] + CATEGORY_ODDS.get(p.category, 0.0),
        "habit": c["habit"] * (habit - 0.4),
        "consumable": c["consumable"] * bool(p.days),
        "defect": c["defect"] * p.defect_rate,
        "listing": c["listing"] * p.oversold,
        "misfit": c["misfit"] * abs(line.slip + BIAS_STEPS * p.bias) * bool(p.size_kind) * (not line.spare),
        "price": c["price"] * max(0.0, math.log(p.price / comfort)),
        "gift": c["gift"] * gift,
        "out_of_character": c["out_of_character"] * strange,
        "spare": c["spare"] * line.spare,
    }


def drivers(terms: dict[str, float]) -> dict[str, float]:
    """What speaks for a return beyond the customer's habit and the kind of product."""
    return {k: v for k, v in terms.items() if v > 0 and k not in ("intercept", "habit", "consumable")}


def ticked(cause: str, line: Line) -> dict[str, int]:
    """The reasons a customer gives for a cause, with their weights."""
    off = line.slip + BIAS_STEPS * line.product.bias
    size = ("too_small" if off < 0 else "too_large") if line.product.size_kind else "changed_mind"
    weights: Counter[str] = Counter()
    for reason, w in REASONS[cause].items():
        weights[size if reason == "size" else reason] += w
    return weights


def chance(terms: dict[str, float]) -> float:
    return 1 / (1 + math.exp(-sum(terms.values())))


def settle(rng: random.Random, line: Line, life: Life, at: datetime) -> Line:
    """Work out the true chance of a return, then what happened."""
    terms = return_terms(line, life.p["return_habit"], life.state(month_of(at)).comfort)
    line.p_return, causes = chance(terms), drivers(terms)
    top = max(causes, key=causes.get, default="other")
    line.cause = top if causes.get(top, 0) >= 0.3 else "other"
    line.returned = rng.random() < line.p_return
    # Drawn even when kept, so that one outcome does not shift the numbers behind the next.
    reason = pick(rng, ticked(pick(rng, causes | {"other": 0.3}), line))
    wait = timedelta(days=rng.triangular(*WAIT))
    # Presents, and toys for the own children, are looked at on Christmas Day.
    christmas = (date(at.year, 12, 26) - at.date()).days
    unwrapped = line.kind == "gift" or line.product.unwrapped_late
    if unwrapped and WAIT[0] < christmas < WAIT[1]:
        wait = timedelta(days=christmas) + wait * (1 - christmas / WAIT[1])
    if line.returned:
        line.reason, line.returned_at = reason, (at + wait).replace(microsecond=0)
    return line


def priced(rng: random.Random, line: Line, day: date, thrift: float, bulk: float) -> Line:
    """The offer that a product is bought on, and how many."""
    p, sale = line.product, day_of(day).sale
    deal = sale * DEALS * (1 - 1 / p.calendar.sale)
    if rng.random() < deal:
        line.discount = rng.choice(DEAL_OFFERS)
    elif rng.random() < DISCOUNT[0] + DISCOUNT[1] * thrift:
        line.discount = rng.choice(OFFERS)
    if p.days and not p.size_kind:
        bulk = min(1.0, bulk + STOCK_UP * thrift * sale)
        line.qty = rng.choices((1, 2, 3, 4), (100 - 60 * bulk, 8 + 30 * bulk, 2 + 15 * bulk, 15 * bulk**2))[0]
    return line


def slipped(rng: random.Random, p: Product, size: str) -> tuple[str, int] | None:
    """A size one or two steps off, never one that happens to cancel out the product's own bias."""
    i = p.sizes.index(size)
    step = pick(rng, {s: w for s, w in SLIPS.items() if 0 <= i + s < len(p.sizes) and s * p.bias >= 0})
    return (p.sizes[i + step], step) if step else None


def delivery(rng: random.Random, source: str) -> tuple[bool, str]:
    wrapped, elsewhere = rng.random() < GIFT_OPTION, rng.random() < SHIP_OTHER[source]
    return wrapped and source == "gift", "other" if elsewhere else "home"


# --- a life of shopping --------------------------------------------------------------------------


class Customer:
    """One life in the shop, up to `as_of`."""

    def __init__(self, life: Life, catalogue: list[Product]) -> None:
        self.life, self.catalogue, self.id = life, catalogue, opaque("C", life.id)
        self.orders: list[Order] = []
        self.lines: list[tuple[Order, Line]] = []
        self.families: set[str] = set()  # of everything bought, gifts included
        # What was bought for the household, kept up to date because every purchase asks for it.
        self.last: dict[Product, date] = {}
        self.brands: set[str] = set()  # kept at least once
        self.durables: dict[str, list[date]] = defaultdict(list)  # by subcategory
        self.things: dict[int, date] = {}  # when each kind of `source.THINGS` was last bought and kept
        self._bases: dict[int, dict[Product, float]] = {}
        self._drifts: dict[str, list[float]] = {}
        self._seasons: dict[Any, dict[Calendar, float]] = {}
        self._rushes: dict[tuple[int, Any], tuple[float, float]] = {}
        self.checkouts: list[Order] = []  # one line each
        self.pairs: dict[str, str] = {}  # sku -> pair_id
        self.due: list[tuple[date, Product, str | None, int]] = []  # (from when, what, size, slip)
        rng = stream(life.id, "account")
        year, month = divmod(month_of(life.p["account_opened"]), 12)
        self.opened = date(year, month + 1, rng.randint(1, 24))
        first = max(AS_OF_WINDOW[0], self.opened + timedelta(days=21))
        days = [first + timedelta(days=i) for i in range((AS_OF_WINDOW[1] - first).days + 1)]
        self.as_of = _clock(rng, pick(rng, {day: busy_day(day) for day in days}))
        self.month = month_of(self.as_of)
        traits, ignores = life.p, rng.random() < IGNORE_SALES * (1 - life.p["thrift"])
        self.keen = 0.0 if ignores else KEEN[0] + KEEN[1] * traits["thrift"] + KEEN[2] * traits["impulsive"]
        self.waits = 0.0 if ignores else WAITS * traits["thrift"]

    @property
    def tenure(self) -> str:
        return TENURES[bisect_right((3, 15), len(self.orders) - 0.5)]

    @property
    def own(self) -> list[tuple[Order, Line]]:
        """What was bought for the household and suited it, neither gifts nor whims, in the part of the ledger
        that a request shows."""
        shown = self.orders[first_visible([len(o.lines) for o in self.orders]) :]
        return [(o, x) for o in shown for x in o.lines if x.kind not in ("gift", "atypical")]

    def shop(self) -> None:
        rng = stream(self.life.id, "orders")
        self.more = BASKET[0] + BASKET[1] * self.life.p["bulk"]
        for at in self._order_times():
            self._enter(self._order(rng, at))

    def _enter(self, order: Order) -> None:
        self.orders.append(order)
        for x in order.lines:
            p, day = x.product, order.at.date()
            self.lines.append((order, x))
            self.families.add(p.family)
            if x.kind != "gift":
                self.last[p] = day
                if not x.returned:
                    self.brands.add(p.brand)
                    if p.thing:
                        self.things[p.thing[0]] = day
                if not p.days:
                    self.durables[p.subcategory].append(day)

    def _order_times(self) -> list[datetime]:
        """Gaps of even or uneven length, on a clock that runs faster in sales, before Christmas and in busy times."""
        rng, traits, pace = stream(self.life.id, "days"), self.life.p, self.pace()
        first = self.opened + timedelta(days=rng.choice((0, 0, 0, 1, 2, 5)))  # an account is opened to buy something
        days = [first + timedelta(days=i) for i in range((self.as_of.date() - first).days)]
        clock = list(accumulate(pace[month_of(day)] * self._after_events(day) * self.rush(day)[0] for day in days))
        n = max(1, int(traits["orders_per_year"] * clock[-1] / 365.25 * rng.uniform(*LUCK) + rng.random()))
        spread = RHYTHM[0] * (RHYTHM[1] / RHYTHM[0]) ** traits["burst"]
        gaps = [rng.gammavariate(spread**-2, 1) for _ in range(n)]  # the last one is still open at the checkout
        passed = [0.0, *accumulate(gaps)]
        picked = [days[min(bisect_left(clock, t / passed[-1] * clock[-1]), len(days) - 1)] for t in passed[:-1]]
        return sorted(_clock(rng, day) for day in picked)

    def _after_events(self, day: date) -> float:
        rate, month = 1.0, month_of(day)
        for when, event, _, _ in self.life.events:
            if when - 3 * (event == "new_baby") <= month < when + 4:
                rate *= BUSY.get(event, 1.0)
        return rate

    def rush(self, day: date) -> tuple[float, float]:
        """(orders on such a day over this person's average day that year, share of them that are gifts). It follows
        from the calendars of what they buy, so that sales move orders in time but add none."""
        key = day.year, day_of(day)
        if key not in self._rushes:
            share, giving = self._shares(day.year), GIFT_RATE * self.life.p["gift_giver"]
            year = [day_of(date(day.year, 1, 1) + timedelta(days=i)) for i in range(365)]
            own, gifts = {}, {}
            for d in set(year):
                own[d] = sum(n * c.on(d, self.keen, self.waits) for c, n in share.items())
                own[d] = (1 - giving) * (RESTOCKS + (1 - RESTOCKS) * own[d])
                gifts[d] = giving * GIFTS.on(d, self.keen, self.waits)
            average = fmean(own[d] + gifts[d] for d in year)
            for d in own:
                self._rushes[day.year, d] = (own[d] + gifts[d]) / average, gifts[d] / (own[d] + gifts[d])
        return self._rushes[key]

    def _shares(self, year: int) -> dict[Calendar, float]:
        """How this person's demand divides among the calendars, in the middle of the year or as close as known."""
        middle = min(max(month_of(f"{year}-07"), month_of(self.opened)), self.month)
        shares: Counter[Calendar] = Counter()
        for p, want in self._base(middle).items():
            shares[p.calendar] += want
        return {c: n / shares.total() for c, n in shares.items()}

    def pace(self) -> dict[int, float]:
        """Orders in each month over the person's long-run average: wandering, the lasting effects of events,
        lapses and late starts. The wandering has a mean of 1 in the long run, not within each account's life."""
        rng, traits = stream(self.life.id, "pace"), self.life.p
        first, end = month_of(self.opened), month_of(CLOCK_END)
        mix = 0.5 * traits["burst"] + 0.25 * traits["novelty"] + 0.25 * traits["impulsive"]
        swing = min(0.6, SWING[0] + SWING[1] * mix * rng.uniform(0.3, 2.0))
        mood = wander(rng, (end - first) // 3 + 2, PACE_LASTS)
        out = {m: math.exp(swing * between(mood, (m - first) / 3) - swing**2 / 2) for m in range(first, end + 1)}
        events, share = self.life.events, rng.choice(MARRIAGE)
        for when, event, _, _ in events:
            factor, months = LASTING.get(event, (share, 10**6) if event == "marriage" else (1.0, 0))
            if factor < 1 and event in LASTING:
                months = min([months, *(w - when for w, e, _, _ in events if e in RECOVERY and w > when)])
            for m in range(max(when, first), min(when + months, end + 1)):
                out[m] *= factor
        self._break(rng, out, first)
        return out

    def _break(self, rng: random.Random, pace: dict[int, float], first: int) -> None:
        """Some accounts take long to get going. Some that are over two years old stop for a while, or fade."""
        luck, length, back = rng.random(), rng.randint(6, 18), rng.random() < SLOWER[0]
        old = self.month - first >= 24
        lapse = LAPSE[0] + LAPSE[1] * self.life.p["burst"]
        busy = [when for when, event, _, _ in self.life.events if BUSY.get(event, 1) > 1]
        starts = [m for m in range(first + 3, self.month - length - 1) if not any(m - 2 <= w < m + length for w in busy)]
        if luck < lapse and starts and old:
            begin = rng.choice(starts)
            change = {m: 0.0 if m < begin + length else SLOWER[1] if back else 1.0 for m in pace if m >= begin}
        elif lapse <= luck < lapse + FADE and old:
            begin = rng.randint(first + 6, self.month - 6)
            change = {m: SLOWER[1] for m in pace if m >= begin}
        elif lapse + FADE <= luck < lapse + FADE + LATE_START:
            change = {m: 0.07 for m in pace if m < first + length + 3}
        else:
            return
        for m, factor in change.items():
            pace[m] *= factor

    def emphasis(self, tag: str, month: int) -> float:
        """How much an interest is on this person's mind just now. It moves demand, never what suits them."""
        if tag not in self._drifts:
            self._drifts[tag] = wander(stream(self.life.id, "taste", tag), 14, TASTE_LASTS)
        spread = TASTE_DRIFT[0] + TASTE_DRIFT[1] * self.life.p["novelty"]
        return math.exp(spread * between(self._drifts[tag], (month - month_of("2021-01")) / 6))

    def _order(self, rng: random.Random, at: datetime) -> Order:
        day, size, lines, source, traits = at.date(), 1, [], "own", self.life.p
        more = self.more + SALE_EXTRAS * traits["impulsive"] * day_of(day).sale * bool(self.keen)
        while size < 6 and rng.random() < more:
            size += 1
        if rng.random() < self.rush(day)[1]:
            source, who = "gift", rng.choice(self.life.recipients)
            for _ in range(min(size, 2)):
                lines += filter(None, [self.gift(rng, day, who, lines)])
        if not lines:
            source, lines = "own", self._own_basket(rng, day, size)
            lines += filter(None, [self.spare(rng, day, lines)])
        rng.shuffle(lines)
        for line in lines:
            settle(rng, priced(rng, line, day, traits["thrift"], traits["bulk"]), self.life, at)
            self._plan_next(rng, day, line)
        return Order(at, lines, *delivery(rng, source))

    def _own_basket(self, rng: random.Random, day: date, size: int) -> list[Line]:
        lines: list[Line] = []
        season, rush = self._season(day), self.rush(day)[0]
        for item in [d for d in self.due if d[0] <= day][: min(size, 2)]:
            # Orders bunch up in sales, but the soap does not run out any faster.
            if rng.random() > season[item[1].calendar] * (1 + STOCK_UP * self.waits * day_of(day).sale) / rush:
                continue
            self.due.remove(item)
            lines += filter(None, [self.again(rng, item, day, lines)])
        whim = IMPULSE_RATE[0] + IMPULSE_RATE[1] * self.life.p["impulsive"]
        whim *= 1 + SALE_WHIMS * self.life.p["impulsive"] * day_of(day).sale * bool(self.keen)
        while len(lines) < size:
            line = self.impulse(rng, day, lines) if rng.random() < whim else None
            lines.append(line or self.wanted(rng, day, lines))
        return lines

    def _plan_next(self, rng: random.Random, day: date, line: Line) -> None:
        """Remember what runs out, and what went back only because of its size."""
        p, luck, spread = line.product, rng.random(), rng.uniform(0.8, 1.2)
        if line.kind in ("gift", "atypical") or line.spare:
            return
        if line.returned_at:
            if line.reason in ("too_small", "too_large") and luck < 0.4 and p.size_kind != "child":
                step = 1 if line.reason == "too_small" else -1
                i = p.sizes.index(line.size) + step
                if 0 <= i < len(p.sizes):
                    self.due.append((line.returned_at.date(), p, p.sizes[i], line.slip + step))
        elif p.days and luck < (0.97 if p.nursery_rebuy else 0.7):
            self.due.append((day + timedelta(days=int(p.days * line.qty * spread)), p, line.size, line.slip))

    # Ways to choose a product. Each returns None when nothing suits.

    def again(self, rng: random.Random, item: tuple[date, Product, str | None, int], day: date,
              basket: list[Line]) -> Line | None:  # fmt: skip
        """The same thing once more or, for people without a habit, another of its kind."""
        _, p, size, slip = item
        state, luck = self.life.state(month_of(day)), rng.random()
        stays = bool(size) or luck < (0.95 if p.nursery_rebuy else 0.3 + 0.65 * self.life.p["brand_loyal"])
        while p.newer and not p.on_sale(day):
            p = p.newer
        a = state.affinity(p)
        fine = p.on_sale(day) and a >= 0.15 and (not size or size in p.sizes)
        if stays and fine and p not in {x.product for x in basket}:
            return Line(p, "typical", size, a, slip, state.theme(p))
        if luck > 0.85 or size:
            return None
        return self.wanted(rng, day, basket, lambda q: q.subcategory == p.subcategory and q.days and q is not p)

    def spare(self, rng: random.Random, day: date, lines: list[Line]) -> Line | None:
        """The undecided add a second size of something, or a second thing like it."""
        doubt, line, luck = self.life.p["indecisive"] ** 1.5, rng.choice(lines), rng.random()
        p, state = line.product, self.life.state(month_of(day))
        if line.kind == "atypical" or p.days:
            return None
        if p.size_kind and p.size_kind != "child" and luck < SPARES[0] * doubt:
            step, i = rng.choice((-1, 1)), p.sizes.index(line.size)
            step = step if 0 <= i + step < len(p.sizes) else -step
            return Line(p, "typical", p.sizes[i + step], line.affinity, line.slip + step, line.theme, spare=True)
        if not p.size_kind and p.price > 15 and luck < SPARES[1] * doubt:
            alike = {q: w for q, w in self.demand(day, lines).items() if q.subcategory == p.subcategory
                     and q.top_tag == p.top_tag and 0.5 < q.price / p.price < 2 and not q.days and not q.size_kind}  # fmt: skip
            if q := pick(rng, alike):
                return Line(q, "typical", None, state.affinity(q), theme=state.theme(q), spare=True)
        return None

    @cached_property
    def leaning(self) -> dict[Product, float]:
        """What this person's means and temperament make of every product, at any time."""
        t = self.life.p
        tilt = (PRICE_TILT["wealth"] * (t["wealth"] - 3) / 2 + PRICE_TILT["status"] * (t["status"] - 0.35)
                + PRICE_TILT["thrift"] * (t["thrift"] - 0.5))  # fmt: skip
        class_taste = STANDING[t["standing"]]
        return {p: p.popularity * class_taste.get(p.top_tag, 1.0) * (p.price / p.usual) ** tilt for p in self.catalogue}

    def _base(self, month: int) -> dict[Product, float]:
        """Demand in a month, whatever the season and what was bought already."""
        if month in self._bases:
            return self._bases[month]
        state, leaning, out = self.life.state(month), self.leaning, {}
        fits = self.life.fits(month, self.catalogue)
        pull = {}
        for why, choice in Counter(why for _, why in fits.values()).items():
            pull[why] = choice**-0.6  # a wide range does not make an interest stronger
            if isinstance(why, str):
                pull[why] *= self.emphasis(why, month)
            if (theme := state.origin.get(why)) and month - self.life.events[theme[1]][0] < 8:
                pull[why] *= 2  # gearing up
        for p, (a, why) in fits.items():
            want = a**3 * pull[why] * leaning[p]
            if p.price > state.comfort:
                want *= math.exp(-0.5 * (math.log(p.price / state.comfort) / 0.9) ** 2)
            out[p] = want * (4 if p.nursery_rebuy else 1)
        self._bases[month] = out
        return out

    @cached_property
    def _calendars(self) -> list[Calendar]:
        return list(dict.fromkeys(p.calendar for p in self.catalogue))

    def _season(self, day: date) -> dict[Calendar, float]:
        """What the time of year makes of this person's demand."""
        key = day_of(day)
        if key not in self._seasons:
            self._seasons[key] = {c: c.on(key, self.keen, self.waits) for c in self._calendars}
        return self._seasons[key]

    def demand(self, day: date, basket: list[Line]) -> dict[Product, float]:
        """How much this person wants each product today, for the household."""
        traits, last = self.life.p, self.last | {x.product: day for x in basket}
        brands = self.brands | {x.product.brand for x in basket}
        kinds = {p.subcategory for p in last}
        recent = Counter({k: sum((day - d).days < 500 for d in days) for k, days in self.durables.items()})
        recent.update(x.product.subcategory for x in basket if not x.product.days)
        loyal = math.exp(LOYALTY * (traits["brand_loyal"] - 0.3))
        curious = math.exp(CURIOSITY * (traits["novelty"] - 0.5))
        things = self.things | {x.product.thing[0]: day for x in basket if x.product.thing}
        missing = self._unnoticed(day)
        fresh, pull_of_new = day - timedelta(days=120), 1 + traits["novelty"] + traits["status"]
        season, comfort = self._season(day), self.life.state(month_of(day)).comfort
        tempted = TEMPTED * day_of(day).sale * self.keen
        out = {}
        for p, want in self._base(month_of(day)).items():
            if (p in last and (not p.days or (day - last[p]).days < 0.8 * p.days)) or not p.on_sale(day):
                continue
            want *= season[p.calendar]
            if tempted and p.price > comfort:
                want *= (p.price / comfort) ** tempted
            if p.brand in brands:
                want *= loyal
            if p.subcategory not in kinds:
                want *= curious
            if missing and p.tags.get(missing, 0) >= 0.5:
                want *= NOTICED
            owned = p.thing and p.thing[0] in things and (day - things[p.thing[0]]).days < p.thing[1]
            if p.older in last and (day - last[p.older]).days > 240:
                want *= 4 * traits["novelty"] ** 2 if owned else 3  # an upgrade
            elif owned:
                want *= OWNED
            elif not p.days:
                want *= (0.35 if p.price > 60 else 0.7) ** recent[p.subcategory]
            if p.listed > fresh:
                want *= pull_of_new
            if p.newer and p.newer.on_sale(day):
                want *= 0.05 if p.newer in last else 0.4
            out[p] = want
        return out

    def _unnoticed(self, day: date) -> str | None:
        """The person's strongest interest, if a few orders have not shown it yet."""
        if not 3 <= len(self.lines) < 15:
            return None
        taste = {t: w for t, w in self.life.state(month_of(day)).taste.items() if t not in ("womenswear", "menswear")}
        top = max(taste, key=taste.get)
        seen = any(x.product.tags.get(top, 0) >= 0.5 for _, x in self.lines)
        return top if taste[top] >= 0.6 and not seen else None

    def wanted(self, rng: random.Random, day: date, basket: list[Line],
               only: Callable[[Product], bool] | None = None) -> Line | None:  # fmt: skip
        """Something for the household that fits. With `only`, a product passing that test and no size slip."""
        p = pick(rng, {p: w for p, w in self.demand(day, basket).items() if not only or only(p)})
        return self.fitting(rng, p, day, slips=not only) if p else None

    def fitting(self, rng: random.Random, p: Product, day: date, slips: bool) -> Line:
        state, kind, slip = self.life.state(month_of(day)), "typical", 0
        size = self.life.size(p, state) if p.size_kind else None
        if size:
            risk = 0.15 if p.size_kind == "child" else SLIP_RATE if slips else 0.0  # children's are guesswork
            if rng.random() < risk and (found := slipped(rng, p, size)):
                own = size == self.life.sizes.get(p.size_kind) and not state.for_partner(p)
                kind = "size_slip" if own else "typical"
                size, slip = found
        if kind == "typical" and self.is_progression(p, month_of(day)):
            kind = "progression"
        return Line(p, kind, size, state.affinity(p), slip, state.theme(p))

    def is_progression(self, p: Product, month: int) -> bool:
        """New to this person's life, new to their ledger, and announced there at least twice."""
        state = self.life.state(month)
        if (state.theme(p) is None or state.affinity(p) < TYPICAL_FROM
                or self.life.state(month - 24).affinity(p) >= 0.25):  # fmt: skip
            return False
        if any(x.product.subcategory == p.subcategory for _, x in self.lines):
            return False
        return len(self.hints(p, month, 30)) >= 2

    def hints(self, p: Product, month: int, within: int = 10**6) -> list[Line]:
        """Lines that a request shows and that speak for just this product, in the last `within` months."""
        return [x for o, x in self.own if (ago := month - month_of(o.at)) <= within and speaks_for(x, ago, p)]

    def would_be_odd(self, p: Product, day: date) -> bool:
        """Judged by who the person is. All that the ledger can do is rule out what they once bought."""
        month, sizes = month_of(day), self.life.sizes
        if p.broad or not p.on_sale(day) or p.price > 5 * self.life.state(month).comfort:
            return False
        if p.size_kind in sizes and sizes[p.size_kind] not in p.sizes:
            return False
        return p.family not in self.families and self.life.out_of_place(p, month)

    def impulse(self, rng: random.Random, day: date, basket: list[Line]) -> Line | None:
        month, taken = month_of(day), {x.product for x in basket}
        state, season, weights = self.life.state(month), self._season(day), {}
        for p, (a, _) in self.life.judged(month, self.catalogue).items():
            if a < ATYPICAL_BELOW and p.on_sale(day) and p not in taken:
                # Few people buy cat litter or a crib on a whim.
                weights[p] = p.popularity * season[p.calendar] * (0.2 if p.for_pet or p.child_age else 1) / max(1.0, p.price / state.comfort)
        while p := pick(rng, weights):
            if self.would_be_odd(p, day):
                return Line(p, "atypical", self.life.sizes.get(p.size_kind), state.affinity(p))
            del weights[p]
        return None

    def gift(self, rng: random.Random, day: date, who: Recipient, basket: list[Line],
             only: Callable[[Product], bool] | None = None, wish: Callable[[Product], bool] = bool) -> Line | None:  # fmt: skip
        state, own = who.state(month_of(day)), self.life.state(month_of(day))
        taken, weights = {x.product for _, x in self.lines} | {x.product for x in basket}, {}
        season = self._season(day)
        for p in self.catalogue:
            if not p.on_sale(day) or p in taken:
                continue
            a = state.affinity(p)
            if a >= TYPICAL_FROM and who.size(p, state) and (not only or only(p)):
                over = max(0.0, math.log(p.price / (0.8 * own.comfort)))
                weights[p] = a * p.giftable * p.popularity * season[p.calendar] * math.exp(-0.5 * (over / 0.7) ** 2)
        if not (p := choose(rng, weights, wish)):
            return None
        size, slip = who.size(p, state) if p.size_kind else None, 0
        if size and rng.random() < 0.3:  # guessing someone else's size
            size, slip = slipped(rng, p, size) or (size, 0)
        return Line(p, "gift", size, own.affinity(p), slip)


def speaks_for(x: Line, ago: int, p: Product) -> bool:
    """Whether a line bought `ago` months back makes a purchase of this product look expected: more of its kind, a
    strong interest it shares or, for a child's product, something for a child who would by now be of the right age,
    and with the same pastime if it takes one. Another sport, faith or department does not count."""
    q = x.product
    if p.child_age and q.child_age and isinstance(x.theme, tuple) and x.theme[0] == "child" and p.topic == q.topic:
        low, high = (age + ago / 12 for age in q.child_age)
        if low <= p.child_age[1] + 0.5 and p.child_age[0] - 0.5 <= high:
            return True
    if (p.child_age and not p.tags) or p.sport != q.sport or p.faith != q.faith or (p.wear and q.wear and p.wear != q.wear):
        return False
    if q.subcategory == p.subcategory and p.wear in (None, q.wear):  # socks say nothing about a bra
        return True
    if p.for_pet and not q.animals <= p.animals:  # nor a brush for cats and dogs about dog food
        return False
    # What anyone may buy says little, and office shoes and safety boots are both for work.
    least = 0.8 if q.broad else 0.5
    return any(w >= 0.5 and q.tags.get(t, 0) >= least for t, w in p.tags.items() if t != "workwear")


def _clock(rng: random.Random, day: date) -> datetime:
    by_hour = [1, 1, 0, 0, 0, 1, 2, 4, 5, 6, 7, 7, 8, 7, 6, 6, 6, 7, 8, 10, 11, 10, 6, 3]
    return datetime(day.year, day.month, day.day, rng.choices(range(24), by_hour)[0], rng.randrange(60), rng.randrange(60))


# --- everybody else ------------------------------------------------------------------------------


@dataclass
class Month:
    """One product's sales in one month, and those of them that have come back by the end of the clock."""

    sold: int
    reasons: Counter[str] = field(default_factory=Counter)
    back: Counter[int] = field(default_factory=Counter)  # by month of return


def average_return(p: Product) -> tuple[float, dict[str, float]]:
    """The true chance of a return for an average customer, and the reasons given: the same formula as for
    the people we know, over buyers of all means and the usual share of wrong sizes. An average customer
    has an average habit (0 in the formula) and buys what suits them."""
    total, returned, reasons = 0.0, 0.0, Counter()
    slips = {0: 1 - SLIP_RATE, -1: SLIP_RATE / 2, 1: SLIP_RATE / 2} if p.size_kind else {0: 1.0}
    for comfort in COMFORT[1:]:
        reach = math.exp(-0.5 * (max(0.0, math.log(p.price / comfort)) / 0.9) ** 2)
        for slip, share in slips.items():
            line = Line(p, "typical", None, 1.0, slip)
            terms = return_terms(line, 0.4, comfort)
            weight = reach * share
            total += weight
            returned += weight * chance(terms)
            causes = drivers(terms) | {"other": 0.3}
            for cause, w in causes.items():
                given = ticked(cause, line)
                for reason, n in given.items():
                    reasons[reason] += weight * chance(terms) * w / sum(causes.values()) * n / given.total()
    return returned / total, {k: v / returned for k, v in reasons.items()}


def binomial(rng: random.Random, n: int, p: float) -> int:
    if n * p * (1 - p) > 12:
        return min(n, max(0, round(rng.gauss(n * p, math.sqrt(n * p * (1 - p))))))
    return sum(rng.random() < p for _ in range(n))


def poisson(rng: random.Random, rate: float) -> int:
    if rate > 15:
        return max(0, round(rng.gauss(rate, math.sqrt(rate))))
    n, left, stop = 0, rng.random(), math.exp(-rate)
    while left > stop:
        n, left = n + 1, left * rng.random()
    return n


@lru_cache(maxsize=None)
def _back_within(days: float) -> float:
    """Share of returns that arrive within so many days, see `WAIT`."""
    low, high, mode = WAIT
    if days <= low or days >= high:
        return float(days >= high)
    if days <= mode:
        return (days - low) ** 2 / ((high - low) * (mode - low))
    return 1 - (high - days) ** 2 / ((high - low) * (high - mode))


@lru_cache(maxsize=None)
def _month_demand(calendar: Calendar, month: int, listed: date | None, gone: date | None,
                  presents: float) -> tuple[float, float]:  # fmt: skip
    """(demand in a month over an average month, share of its returns that arrive before the month is over).
    `listed` and `gone` matter only when they fall in this month."""
    first, after = _first_day(month), _first_day(month + 1)
    total = soon = 0.0
    for day in (first + timedelta(days=i) for i in range((after - first).days)):
        if (listed and day < listed) or (gone and gone <= day):
            continue
        rate, left, christmas = calendar.on(day_of(day)), (after - day).days, (date(day.year, 12, 26) - day).days
        back = _back_within(left)
        if WAIT[0] < christmas < WAIT[1]:
            back += presents * (_back_within((left - christmas) / (1 - christmas / WAIT[1])) - back)
        total, soon = total + rate, soon + rate * back
    return total / 30.4, soon / (total or 1)


def _first_day(month: int) -> date:
    return date(month // 12, month % 12 + 1, 1)


def background_sales(catalogue: list[Product]) -> dict[Product, dict[int, Month]]:
    """Sales to all customers whose lives are not simulated. They know nothing of the ones who are."""
    out: dict[Product, dict[int, Month]] = {}
    start, end = date(2021, 1, 1), month_of(CLOCK_END)
    for p in catalogue:
        rng, (risk, why) = stream("market", p.sku), average_return(p)
        level = UNITS * math.exp(UNITS_SPREAD * p.fame) * (COMFORT[3] / p.price) ** 0.3 * (2 if p.days else 1)
        presents = 0.9 if p.unwrapped_late else 0.4 * p.giftable
        out[p] = {}
        for month in range(month_of(max(start, p.listed)), end + 1):
            begin, stop = (d if d and month_of(d) == month else None for d in (p.listed, p.discontinued))
            if p.discontinued and month_of(p.discontinued) < month:
                break
            demand, now = _month_demand(p.calendar, month, begin, stop, presents)
            rate = level * demand
            rate *= 1 - math.exp(-(month - month_of(p.listed) + 0.7) / 4)
            if p.newer and (since := month - month_of(p.newer.listed)) >= 0:
                rate *= max(0.15, math.exp(-since / 3))
            if not (sold := poisson(rng, rate)):
                continue
            row = out[p][month] = Month(sold)
            returned = binomial(rng, sold, risk)
            soon = binomial(rng, returned, now)
            for when, n in ((month, soon), (month + 1, returned - soon)):
                if n and when <= end:
                    row.back[when] = n
                    row.reasons.update(rng.choices(list(why), list(why.values()), k=n))
    return out


Sold = dict[Product, dict[int, int]]  # units in all full months before a month, from a year before the first checkout


def units_sold(customers: list[Customer], market: dict[Product, dict[int, Month]]) -> Sold:
    """By everyone, our customers included."""
    units = {p: Counter({m: row.sold for m, row in months.items()}) for p, months in market.items()}
    for c in customers:
        for o, x in c.lines:
            units[x.product][month_of(o.at)] += x.qty
    window = range(month_of(AS_OF_WINDOW[0]) - 13, month_of(AS_OF_WINDOW[1]) + 1)
    return {p: {now: sum(n for m, n in months.items() if m < now) for now in window} for p, months in units.items()}


def product_age(p: Product, as_of: datetime, sold: Sold) -> str:
    """What the store can tell: days since launch, and units sold in full months before the checkout."""
    days = (as_of.date() - p.listed).days
    if days < LAUNCH_DAYS or sold[p][month_of(as_of)] < LAUNCH_UNITS:
        return "launch"
    return "young" if days <= 365 else "established"


# --- checkouts -----------------------------------------------------------------------------------

Offer = tuple[Customer, Order]


def season_of(c: Customer) -> str:
    """Twins order in the same season, so that neither the date nor the offer tells them apart."""
    return "sale" if day_of(c.as_of.date()).sale else "december" if c.as_of.month == 12 else "autumn"


def add_checkouts(customers: list[Customer], catalogue: list[Product], sold: Sold) -> None:
    """`CHECKOUTS` per person. The atypical one borrows the product, price and delivery of a fitting checkout
    of someone else with a similar tenure, so the order by itself gives nothing away."""
    odd = {c: {p for p in catalogue if c.would_be_odd(p, c.as_of.date())} for c in customers}
    used: Counter[Product] = Counter()
    usable: dict[str, set[Product]] = {}
    for tenure in TENURES:
        group = [c for c in customers if c.tenure == tenure]
        # A product that hardly anyone would be odd to buy would mark a checkout as typical.
        share = Counter(p for c in group for p in odd[c])
        there = Counter(p for c in group for p in catalogue if p.on_sale(c.as_of.date()))
        usable[tenure] = {p for p, n in share.items() if n >= SHARED * there[p]}
    ages = {c: {p: product_age(p, c.as_of, sold) for p in catalogue if p.on_sale(c.as_of.date())} for c in customers}
    pickers = [Picker(c, "checkouts", usable[c.tenure], ages[c], used)
               for c in sorted(customers, key=lambda c: opaque("T", c.life.id))]  # fmt: skip
    share_out_recent(pickers, odd)
    offers: dict[tuple[str, str], list[Offer]] = defaultdict(list)
    for x in pickers:  # first come, first served
        offers[x.c.tenure, season_of(x.c)] += [(x.c, o) for o in x.others(CHECKOUTS - 1)]
    for (tenure, season), found in offers.items():
        group = [c for c in customers if (c.tenure, season_of(c)) == (tenure, season)]
        for c, (owner, order) in _match(group, odd, found, ages).items():
            sku = order.lines[0].product.sku
            owner.pairs[sku] = c.pairs[sku] = opaque("P", owner.life.id, sku)
            c.checkouts.append(_mirror(c, order))
    for x in pickers:
        x.renew()
    for c in customers:  # only where the matching ran short
        while len(c.checkouts) < CHECKOUTS:
            Picker(c, f"spare{len(c.checkouts)}", usable[c.tenure], ages[c], used).fitting()


def share_out_recent(pickers: list["Picker"], odd: dict[Customer, set[Product]]) -> None:
    """Few recent products can be odd for anyone. Each goes to people whom it fits and who have a possible twin, one
    product per person, those with the fewest takers first, so that as many pairs as possible are about a recent one."""
    place = lambda x, p: (x.c.tenure, season_of(x.c), p, x.age[p])  # noqa: E731
    twins = Counter(place(x, p) for x in pickers for p in odd[x.c])
    takers: dict[Product, list[Picker]] = defaultdict(list)
    for x in pickers:
        for p in x.announced or x.recent:
            if p in x.usable and x.age[p] != "established" and twins[place(x, p)]:
                takers[p].append(x)
    for p in sorted(takers, key=lambda p: (len(takers[p]), p.sku)):
        rng = stream("recent", p.sku)
        for _ in range(SAME_PRODUCT):
            if x := pick(rng, {x: x.want[p] * (YOUNG_FIRST if x.age[p] == "young" else 1)
                              for x in takers[p] if not x.c.checkouts and twins[place(x, p)] > 0}):
                twins[place(x, p)] -= 1
                x.begun.append(x._fit({p: 1.0}))


class Picker:
    """Chooses the checkouts of one person that are not atypical."""

    def __init__(self, c: Customer, name: str, usable: set[Product], age: dict[Product, str],
                 used: Counter[Product]) -> None:  # fmt: skip
        self.c, self.usable, self.age, self.used, self.rng = c, usable, age, used, stream(c.life.id, name)
        self.day, self.state = c.as_of.date(), c.life.state(c.month)
        self.want = {p: w for p, w in c.demand(self.day, []).items() if self.state.affinity(p) >= TYPICAL_FROM}
        # A progression is rare, so it is taken wherever the ledger allows one.
        self.announced = [p for p in self.want if c.is_progression(p, c.month)]
        # New customers get a recent product only where their few orders speak for it.
        self.recent = [p for p in self.want if age[p] != "established" and (c.tenure != "new" or c.hints(p, c.month))]
        self.begun: list[Order] = []

    def left(self, p: Product) -> bool:
        """What anyone may buy needs no room for atypical checkouts."""
        return self.used[p] < SAME_PRODUCT * (2 if p.broad else 1)

    def wants(self, only: Iterable[Product] | None = None) -> dict[Product, float]:
        had = {o.lines[0].product for o in self.c.checkouts}
        some = {p: self.want[p] for p in (self.want if only is None else only) if self.left(p) and p not in had}
        if some or only is not None:
            return some
        fits = self.c.life.fits(self.c.month, self.c.catalogue)  # few interests, and what serves them already bought
        return {p: p.popularity for p, (a, _) in fits.items()
                if a >= TYPICAL_FROM and p in self.age and self.left(p) and p not in had}  # fmt: skip

    def others(self, n: int) -> list[Order]:
        """n checkouts, of which those that could be someone else's atypical one are returned."""
        c, rng = self.c, self.rng
        fitting = self.begun
        if not fitting and (announced := self.wants(self.announced)):
            fitting.append(self._fit(announced))
        if len(c.checkouts) < n and rng.random() < GIFT_SHARE:
            foreign = lambda p: self.state.affinity(p) < ATYPICAL_BELOW and self.left(p)  # noqa: E731
            if line := c.gift(rng, self.day, rng.choice(c.life.recipients), [], foreign, self._aged(set(self.age))):
                self._place(line)
        if len(c.checkouts) < n and rng.random() < SLIP_SHARE:
            self._size_slip()
        while len(c.checkouts) < n:
            fitting.append(self.fitting())
        return fitting

    def renew(self) -> None:
        """Change typical checkouts without a twin to recent products, preferably ones that are odd for nobody."""
        c, rng = self.c, self.rng
        for order in [o for o in c.checkouts if o.lines[0].kind == "typical" and o.lines[0].product.sku not in c.pairs]:
            recent = self.wants(self.recent)
            if self.age[order.lines[0].product] != "established" or not recent or rng.random() > NEW_TO_SHOP:
                continue
            c.checkouts.remove(order)
            self.used[order.lines[0].product] -= 1
            age = pick(rng, RECENT)
            self._fit(recent, lambda p: p not in self.usable, lambda p: self.age[p] == age, shared=False)

    def fitting(self) -> Order:
        c, rng = self.c, self.rng
        known = {x.product.subcategory for _, x in c.lines}
        if c.tenure == "new" and rng.random() < SUPPORTED:
            return self._fit(self.wants(p for p in self.want if c.hints(p, c.month)) or self.wants())
        if c.tenure != "new" and rng.random() < FIRST_TIME:
            return self._fit(self.wants(), lambda p: p.subcategory not in known)
        return self._fit(self.wants())

    def _fit(self, want: dict[Product, float], *wishes: Callable[[Product], Any], shared: bool = True) -> Order:
        p = choose(self.rng, want,
                   lambda p: not shared or p in self.usable, *wishes, lambda p: not self.used[p])  # fmt: skip
        if not p:
            raise ValueError(f"{self.c.life.id}: nothing in the catalogue suits this person")
        return self._place(self.c.fitting(self.rng, p, self.day, slips=False))

    def _aged(self, among: set[Product]) -> Callable[[Product], bool]:
        """A wish for a product of some age. Where none of these is young, a launch will do, and the reverse."""
        age, new = pick(self.rng, AGES), {p for p, a in self.age.items() if a != "established"}
        if age == "established":
            return lambda p: p not in new
        exact = {p for p in new & among if self.age[p] == age}
        return lambda p: p in (exact or new)

    def _size_slip(self) -> None:
        """Only where the ledger shows, at least twice, which size this customer keeps."""
        c, sizes = self.c, self.c.life.sizes
        kept = Counter(x.product.size_kind for _, x in c.own
                       if x.size and x.size == sizes.get(x.product.size_kind) and not x.returned)  # fmt: skip
        p = choose(self.rng, {p: w for p, w in self.wants().items() if kept[p.size_kind] >= 2
                              and c.life.size(p, self.state) == sizes[p.size_kind]}, self._aged(set(self.want)))  # fmt: skip
        if p and (found := slipped(self.rng, p, sizes[p.size_kind])):
            self._place(Line(p, "size_slip", found[0], self.state.affinity(p), found[1], self.state.theme(p)))

    def _place(self, line: Line) -> Order:
        """Offers and quantities do not follow the person's habits here: the twin of this checkout has others."""
        settle(self.rng, priced(self.rng, line, self.day, 0.5, 0.2), self.c.life, self.c.as_of)
        order = Order(self.c.as_of, [line], *delivery(self.rng, "gift" if line.kind == "gift" else "own"))
        self.c.checkouts.append(order)
        self.used[line.product] += 1
        return order


def _match(group: list[Customer], odd: dict[Customer, set[Product]], offers: list[Offer],
           ages: dict[Customer, dict[Product, str]]) -> dict[Customer, Offer]:  # fmt: skip
    """One offer each, every offer taken once, as many as possible (augmenting paths). In random order, so that
    the fitting checkouts left without a twin are like the ones that have one."""
    taker: dict[Customer, int] = {}
    age_of = lambda c, o: ages[c].get(o.lines[0].product)  # noqa: E731
    takers = [[c for c in group if o.lines[0].product in odd[c] and age_of(c, o) == age_of(owner, o)]
              for owner, o in offers]  # fmt: skip
    for i, people in enumerate(takers):
        stream("match", offers[i][0].life.id, str(i)).shuffle(people)

    def give(i: int, seen: set[Customer]) -> bool:
        for c in takers[i]:
            if c not in seen:
                seen.add(c)
                if c not in taker or give(taker[c], seen):
                    taker[c] = i
                    return True
        return False

    # Recent products first, as an offer once taken stays taken.
    for i in sorted(range(len(offers)), key=lambda i: (age_of(*offers[i]) == "established", opaque("M", offers[i][0].life.id, i))):
        give(i, set())
    return {c: offers[taker[c]] for c in group if c in taker}


def _mirror(c: Customer, order: Order) -> Order:
    """The same order placed by someone it does not suit, in a size plausible for them."""
    theirs, p = order.lines[0], order.lines[0].product
    line = Line(p, "atypical", c.life.sizes.get(p.size_kind, theirs.size), c.life.state(c.month).affinity(p),
                qty=theirs.qty, discount=theirs.discount)  # fmt: skip
    settle(stream(c.life.id, "atypical", p.sku), line, c.life, c.as_of)
    return Order(c.as_of, [line], order.gift_option, order.ship_to)


# --- output --------------------------------------------------------------------------------------


@dataclass
class World:
    customers: list[Customer]
    products: list[dict[str, Any]]  # source records
    market: dict[Product, dict[int, Month]]
    sold: Sold


def simulate(people: list[dict[str, Any]], products: list[dict[str, Any]]) -> World:
    catalogue = shelf(products)
    customers = [Customer(Life(p), catalogue) for p in people]
    for c in customers:
        c.shop()
    market = background_sales(catalogue)
    sold = units_sold(customers, market)
    add_checkouts(customers, catalogue, sold)
    return World(customers, products, market, sold)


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
        "affluence": ("low", "middle", "high")[bisect_right((3, 4), life.p["wealth"])],
        "bargain_hunter": life.p["thrift"] >= 0.6,
    }


def loyalty(c: Customer) -> str:
    past_year = sum((c.as_of - o.at).days <= 365 for o in c.orders)
    return "gold" if past_year >= 12 else "silver" if past_year >= 5 else "none"


def case_weights(world: World) -> dict[tuple[str, str], float]:
    """By kind and product age, for the mix of ordinary orders: each kind counts as often as among all order lines, and
    within each kind the product ages as among the lines of the last year. So age says nothing about kind.
    No checkout is one of two things to choose from, so those second lines are left out."""
    bought = [(c, o, x) for c in world.customers for o, x in c.lines if not x.spare]
    kinds = Counter(x.kind for _, _, x in bought)
    ages = Counter(product_age(x.product, o.at, world.sold) for c, o, x in bought if (c.as_of - o.at).days <= 365)
    cells = Counter((o.lines[0].kind, product_age(o.lines[0].product, c.as_of, world.sold))
                    for c in world.customers for o in c.checkouts)  # fmt: skip
    return {
        (kind, age): kinds[kind] / kinds.total() * ages[age] / sum(ages[a] for k, a in cells if k == kind) / (n / cells.total())
        for (kind, age), n in cells.items()
    }


def month_name(month: int) -> str:
    return f"{month // 12}-{month % 12 + 1:02}"


def tables(world: World) -> dict[str, list[dict[str, Any]]]:
    """The store's tables, plus `truth`. Rows are ordered by a hash, which shuffles them."""
    out: dict[str, list[dict[str, Any]]] = defaultdict(list, products=[r["store"] for r in world.products])
    out["product_months"] = [
        {"sku": p.sku, "month": month_name(m), "units_sold": row.sold, "units_returned": row.reasons.total(),
         "reasons": dict(sorted(row.reasons.items())), "returned_by_month": {month_name(k): n for k, n in row.back.items()}}
        for p, months in world.market.items() for m, row in months.items()
    ]  # fmt: skip
    weights = case_weights(world)
    for c in world.customers:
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
                "pair_id": c.pairs.get(x.product.sku), "tenure": c.tenure, "weight": round(weights[x.kind, age := product_age(x.product, c.as_of, world.sold)], 4),
                "product_age": age, "has_predecessor": bool(x.product.older),
                "hinted": bool(c.hints(x.product, c.month)), "breaks_type": bool(c.life.p["breaks_type"]),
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


def summary(world: World, truth: list[dict[str, Any]]) -> str:
    customers = world.customers
    lines = [x for c in customers for _, x in c.lines]
    tenure, kinds = Counter(c.tenure for c in customers), Counter(x.kind for x in lines)
    months = [row for rows in world.market.values() for row in rows.values()]
    units = sum(row.sold for row in months)
    share = lambda rows, key: f"{sum(bool(r[key]) for r in rows) / max(1, len(rows)):.0%}"  # noqa: E731
    text = [
        f"{len(customers)} customers, {sum(len(c.orders) for c in customers)} orders, {len(lines)} lines, "
        f"{sum(x.returned for x in lines) / len(lines):.1%} returned",
        "tenure: " + ", ".join(f"{k} {tenure[k]} ({tenure[k] / len(customers):.0%})" for k in TENURES),
        f"{len(world.market)} products, {len(months)} product months, {units:,} units sold to others, "
        f"{sum(row.reasons.total() for row in months) / units:.1%} returned",
        f"{len(truth)} checkouts, {sum(len(c.pairs) for c in customers) // 2} pairs, "
        f"{sum(t['has_predecessor'] for t in truth)} of a product with a predecessor",
        f"{'kind':<12} {'order lines':>11} {'checkouts':>9} {'mean p':>7} {'returned':>8} {'weight':>7} {'hinted':>7} "
        f"{'launch':>7} {'young':>7}",
    ]
    for k in KINDS:
        if ts := [t for t in truth if t["kind"] == k]:
            ages = Counter(t["product_age"] for t in ts)
            text.append(f"{k:<12} {kinds[k] / len(lines):>11.1%} {len(ts):>9} {fmean(t['p_return'] for t in ts):>7.3f} "
                        f"{fmean(t['returned'] for t in ts):>8.3f} {fmean(t['weight'] for t in ts):>7.2f} {share(ts, 'hinted'):>7} "
                        f"{ages['launch'] / len(ts):>7.0%} {ages['young'] / len(ts):>7.0%}")  # fmt: skip
    ages = Counter(t["product_age"] for t in truth)
    text.append("product age: " + ", ".join(f"{k} {ages[k]} ({ages[k] / len(truth):.0%})" for k in AGES))
    for k in TENURES:
        ts = [t for t in truth if t["tenure"] == k and t["kind"] == "typical"]
        text.append(f"typical checkouts of {k} customers: {share(ts, 'hinted')} hinted")
    return "\n".join(text)


def main() -> None:
    """Rebuild store/ and hidden/ from source/."""
    world = simulate(load_people(), load_catalogue())
    out = tables(world)
    write(out)
    print(summary(world, out["truth"]))


if __name__ == "__main__":
    main()
