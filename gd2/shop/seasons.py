"""The shop's year: which kinds of product sell when, and the sale events, on the real dates of each year.

Used by the simulator only, for the simulated people and for everybody else alike. All numbers are our judgement.
A calendar gives the demand for its products on a day as a multiple of their average day over a year.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from statistics import fmean

SHAPES = {  # month by month, before sales and Christmas
    "flat": [0.8, 0.9, 0.95, 0.95, 1, 1, 1, 1, 1, 1, 1, 1],
    "even": [1.0] * 12,
    "computers": [0.8, 0.8, 0.85, 0.85, 0.9, 0.95, 1.1, 1.6, 1.3, 0.9, 1, 1],
    "school": [0.8, 0.6, 0.6, 0.6, 0.6, 0.6, 1.4, 3, 1.7, 0.7, 0.6, 0.6],
    "children": [0.8, 0.8, 1, 1, 0.9, 0.9, 1.1, 1.8, 1.4, 1, 0.9, 0.9],
    "stationery": [1.1, 0.8, 0.8, 0.8, 0.8, 0.8, 1.2, 1.9, 1.5, 0.9, 0.9, 0.9],
    "fitness": [1.9, 1.3, 1.1, 1, 1, 0.9, 0.8, 0.8, 0.9, 0.9, 0.8, 0.8],
    "health": [1.5, 1.1, 1, 0.9, 0.9, 0.9, 0.9, 0.9, 1, 1.05, 1, 0.9],
    "storage": [1.9, 1.2, 1, 1, 1, 0.9, 0.9, 1.5, 1.1, 0.8, 0.7, 0.7],
    "gardening": [0.2, 0.5, 1.8, 2.4, 2.2, 1.6, 1, 0.8, 0.8, 0.6, 0.3, 0.2],
    "barbecue": [0.2, 0.3, 0.7, 1.4, 2, 2.2, 2, 1.5, 0.8, 0.4, 0.3, 0.4],
    "outdoor": [0.6, 0.6, 0.9, 1.2, 1.5, 1.6, 1.5, 1.2, 0.9, 0.7, 0.6, 0.6],
    "swimming": [0.6, 0.5, 0.7, 1, 1.6, 2, 2, 1.4, 0.7, 0.5, 0.4, 0.4],
    "travel": [0.9, 0.9, 1, 1.2, 1.5, 1.6, 1.3, 0.9, 0.8, 0.8, 0.8, 0.9],
    "party": [0.7, 0.7, 0.8, 0.9, 1.3, 1.5, 1.3, 1, 0.9, 1, 1.1, 1.6],
    "christmas": [0.1, 0.05, 0.05, 0.05, 0.05, 0.05, 0.1, 0.2, 0.5, 1.6, 4, 5],
    "diwali": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.4, 0.8, 1.8, 3.8, 2.6, 0.8],
    "ramadan": [0.9, 2.4, 3, 2.4, 0.8, 0.6, 0.4, 0.4, 0.4, 0.4, 0.4, 0.5],
    "halloween": [0.7, 1, 0.8, 0.9, 0.7, 0.7, 0.7, 0.8, 1.7, 3.2, 0.6, 1],
    "snow": [2.4, 1.6, 0.5, 0.05, 0.02, 0.02, 0.02, 0.05, 0.2, 0.7, 2.2, 3],
    "leaves": [0.3, 0.3, 0.8, 1, 1, 0.9, 0.8, 0.8, 1.3, 2.2, 2, 0.7],
    "sun": [0.5, 0.5, 0.7, 1, 1.6, 2, 2, 1.5, 0.8, 0.5, 0.4, 0.4],
    "winter": [1.4, 1.1, 0.6, 0.25, 0.1, 0.05, 0.05, 0.15, 1, 1.9, 2.1, 1.6],
    "summer": [0.1, 0.2, 0.6, 1.3, 2.1, 2.4, 2.1, 1.3, 0.4, 0.15, 0.1, 0.1],
    "gifts": [0.5, 0.9, 0.7, 0.7, 1.1, 1, 0.7, 0.7, 0.8, 0.9, 1.1, 1.1],
}


@dataclass(frozen=True)
class Calendar:
    shape: str
    sale: float  # demand at the height of Black Friday over an ordinary day in November
    december: float  # from the 1st to the 20th

    def on(self, day: Day, keen: float = 1.0, waits: float = 0.3) -> float:
        """Demand on such a day over the average day, for someone who cares `keen` about sales (1 is average,
        0 not at all) and holds back this share of what they could buy cheaper soon."""
        return self._raw(day, keen, waits) / self._average()

    def _raw(self, day: Day, keen: float, waits: float) -> float:
        rate = SHAPES[self.shape][day.month - 1]
        if day.month == 12:
            rate *= self.december if day.before_christmas else min(1.0, 1.5 / self.december)
        if day.sale:
            rate *= 1 + (self.sale - 1) * day.sale * keen
        if day.sale_ahead:
            rate *= 1 - min(1.0, waits) * (1 - 1 / self.sale)
        return rate

    @lru_cache(maxsize=None)  # noqa: B019 - few calendars, which live as long as the program
    def _average(self) -> float:
        return fmean(self._raw(day_of(date(2025, 1, 1) + timedelta(days=i)), 1.0, 0.3) for i in range(365))


@dataclass(frozen=True)
class Day:
    """All that the calendars ask about a date."""

    month: int
    before_christmas: bool = False  # 1-20 December
    sale: float = 0.0  # strength of a sale event, 1 on Black Friday
    sale_ahead: bool = False


def thanksgiving(year: int) -> date:
    """The fourth Thursday of November."""
    first = date(year, 11, 1)
    return first + timedelta(days=(3 - first.weekday()) % 7 + 21)


@lru_cache(maxsize=None)
def sales(year: int) -> list[tuple[date, list[float]]]:
    """(first day, strength day by day) of the year's sale events: a week in July from the Monday next to the
    middle of the month, and Monday of Thanksgiving week to Cyber Monday."""
    july = date(year, 7, 12)
    july += timedelta(days=-july.weekday() % 7)
    return [(july, [0.35, 0.5, 0.5, 0.4, 0.35, 0.3, 0.3]),
            (thanksgiving(year) - timedelta(days=3), [0.6, 0.6, 0.65, 0.8, 1.0, 0.8, 0.8, 1.0])]  # fmt: skip


@lru_cache(maxsize=None)
def day_of(day: date) -> Day:
    strength, ahead = 0.0, False
    for first, course in sales(day.year):
        i = (day - first).days
        if 0 <= i < len(course):
            strength = course[i]
        ahead |= -18 <= i < 0
    return Day(day.month, day.month == 12 and day.day <= 20, strength, ahead)


GIFTS = Calendar("gifts", 3.0, 3.0)  # when presents are bought, whatever they are

# Calendars by category, then by subcategory, then by words in the title, then for single titles; the last that applies counts.
CATEGORIES = {
    "Electronics": Calendar("flat", 6.8, 1.6),
    "Home & Kitchen": Calendar("flat", 3.8, 1.4),
    "Beauty & Health": Calendar("flat", 3.7, 1.6),
    "Clothing & Shoes": Calendar("flat", 2.8, 1.3),
    "Baby & Kids": Calendar("flat", 2.0, 1.1),
    "Books & Hobbies": Calendar("flat", 2.4, 1.8),
    "Sports & Outdoors": Calendar("flat", 2.8, 1.3),
    "Garden, DIY & Car": Calendar("flat", 2.5, 1.2),
    "Grocery & Household": Calendar("even", 1.15, 1.1),
    "Pets": Calendar("even", 1.2, 1.1),
}
SUBCATEGORIES = {
    "Computers & Accessories": Calendar("computers", 6.5, 1.4),
    "Storage & Laundry": Calendar("storage", 3.0, 1.0),
    "Party & Seasonal": Calendar("party", 2.5, 1.0),
    "Fragrance": Calendar("flat", 3.8, 2.5),
    "Health & Mobility Aids": Calendar("flat", 1.5, 1.0),
    "Personal & Oral Care": Calendar("even", 2.0, 1.1),
    "Vitamins & Supplements": Calendar("health", 1.8, 0.9),
    "Coats & Jackets": Calendar("winter", 2.8, 1.2),
    "Work & Safety Clothing": Calendar("flat", 1.6, 1.0),
    "Jewelry & Watches": Calendar("flat", 3.0, 2.4),
    "Bags & Luggage": Calendar("travel", 2.8, 1.3),
    "Maternity": Calendar("even", 1.5, 1.0),
    "Baby & Preschool Toys": Calendar("flat", 3.7, 2.4),
    "Games & Building Toys": Calendar("flat", 3.7, 2.8),
    "Games & Puzzles": Calendar("flat", 3.4, 2.6),
    "Diapers & Bathing": Calendar("even", 1.3, 1.0),
    "Feeding": Calendar("even", 1.4, 1.0),
    "Kids' Clothing": Calendar("children", 2.6, 1.2),
    "Kids' Shoes": Calendar("children", 2.4, 1.1),
    "School & Study": Calendar("school", 1.8, 1.2),
    "Office & Stationery": Calendar("stationery", 1.8, 1.0),
    "Gardening": Calendar("gardening", 1.4, 1.0),
    "Lawn & Outdoor Living": Calendar("gardening", 1.8, 1.0),
    "Grills & Outdoor Cooking": Calendar("barbecue", 2.8, 1.3),
    "Strength Training": Calendar("fitness", 3.2, 1.0),
    "Yoga & Pilates": Calendar("fitness", 2.6, 1.1),
    "Running": Calendar("fitness", 2.6, 1.1),
    "Swimming": Calendar("swimming", 1.6, 1.0),
    "Camping & Hiking": Calendar("outdoor", 2.8, 1.4),
    "Cycling": Calendar("outdoor", 2.6, 1.3),
    "Golf": Calendar("outdoor", 2.4, 1.6),
    "Fishing": Calendar("outdoor", 2.0, 1.4),
}
WORDS = [  # (words, shape), for clothes, bedding and the like
    (re.compile(r"\b(Coat|Puffer|Snowsuit|Snow Boots|Mittens|Beanie|Sweater|Cardigan|Pullover|Hoodie|Winter|Flannel|"
                r"Corduroy|Robe|Slippers|Fleece|Cashmere|Wool|Merino|Ankle Boots|Heated|Weighted Blanket|Comforter)\b"),
     "winter"),
    (re.compile(r"\b(Sundress|Shorts|Linen|Sandals|Swim\w*|Jammers|Short Sleeve|Sleeveless|Sun Hat|Cooling Viscose)\b"),
     "summer"),
    (re.compile(r"\b(Backpack|Lunch Box)\b"), "school"),
]  # fmt: skip
TITLES = [  # single products whose year is not that of their kind
    (re.compile(r"Christmas Tree|Nativity|Menorah"), Calendar("christmas", 1.6, 1.0)),
    (re.compile(r"Diya Lamps"), Calendar("diwali", 1.2, 1.0)),
    (re.compile(r"Crescent Moon|Prayer Rug"), Calendar("ramadan", 1.2, 1.0)),
    (re.compile(r"Fun Size Candy"), Calendar("halloween", 1.1, 1.2)),
    (re.compile(r"Chocolate Assortment|Truffles|Snack Box"), Calendar("gifts", 1.5, 2.4)),
    (re.compile(r"Snow Shovel"), Calendar("snow", 1.4, 1.0)),
    (re.compile(r"Leaf Blower"), Calendar("leaves", 2.2, 1.0)),
    (re.compile(r"Bird Feeder|Indoor Herb Garden|Houseplant|Indoor Putting Mat"), Calendar("flat", 2.0, 1.6)),
    (re.compile(r"Karaoke"), Calendar("gifts", 3.5, 2.4)),
    (re.compile(r"Sunscreen"), Calendar("sun", 1.6, 0.9)),
    (re.compile(r"Flea and Tick"), Calendar("outdoor", 1.2, 1.0)),
    (re.compile(r"Flip Flops|Cropped Tank|Quick-Dry Shorts"), Calendar("summer", 1.8, 0.9)),
    (re.compile(r"Bubble Machine|Backyard|Basketball Hoop|Baseball Glove|Pickleball"), Calendar("outdoor", 2.4, 1.4)),
    (re.compile(r"Combat Boots|Chelsea Boots|Moc Toe Boots|Bib Overalls"), Calendar("winter", 2.2, 1.0)),
    (re.compile(r"Rain Jacket|Trucker Jacket"), Calendar("flat", 2.6, 1.1)),
    (re.compile(r"Indoor Trainer"), Calendar("fitness", 3.2, 1.2)),
]  # fmt: skip
WORDS_APPLY = {"Clothing & Shoes", "Kids' Clothing", "Kids' Shoes", "Baby Clothing", "Bedding & Bath", "School & Study"}


def calendar_for(category: str, subcategory: str, title: str) -> Calendar:
    for words, own in TITLES:
        if words.search(title):
            return own
    calendar = SUBCATEGORIES.get(subcategory, CATEGORIES[category])
    if {category, subcategory} & WORDS_APPLY:
        for words, shape in WORDS:
            if words.search(title):
                return Calendar(shape, calendar.sale, calendar.december)
    return calendar


def busy_day(day: date) -> float:
    """How busy the whole shop is, over an average day."""
    return fmean(c.on(day_of(day)) for c in CATEGORIES.values())
