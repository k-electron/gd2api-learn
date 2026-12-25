"""hops (chained deduction) and numeric (comparisons Google says to do in code)."""

from __future__ import annotations

import random
from datetime import date, timedelta

from ..schema import Item
from ._build import noul, number, seeded

PEOPLE = ("Morva Telt Ilka Dorn Sefa Brannic Yoric Quill Hesper Tamsel Orrin Vesk Lunet Garrow Pim Aldith Corvin "
          "Neris Bexel Thane Wyll Marrec Osk Fenna Jorun Ketta").split()
PLACES = ("Velm Torrith Quellby Harrask Dunmere Osterfen Skaldby Merrowick Tarn Ulvness Brackholt Cindermoor "
          "Pelloway Wexholm Grenvik Arlesund Fallowmark Norrey Stavendale Ibbeck").split()
COLOURS = ("crimson teal ochre violet amber grey white black olive navy pink copper beige lilac scarlet turquoise "
           "brown silver").split()
LINKS = 12  # every item has 12 premises, so depth is not confounded with length

# family: names, name format, scene, two ways to state "low -> high", two ways to ask it.
# Nested families use two separate chains; ordered ones a single line-up.
FAMILIES = {
    "boxes": (COLOURS, "the {} box", "Boxes have been packed inside one another. This is the complete list:",
              ("{a} is inside {b}.", "{b} holds {a}."),
              ("Is {a} somewhere inside {b}?", "Does {b} contain {a}, directly or through other boxes?")),
    "regions": (PLACES, "{}", "Notes on how the districts of an island are nested. The list is complete:",
                ("{a} lies within {b}.", "{b} includes {a}."),
                ("Does {a} lie within {b}?", "Is {a} part of {b}, directly or through other districts?")),
    "kinship": (PEOPLE, "{}", "From a family register. Every known parent is listed:",
                ("{a} is a child of {b}.", "{b} is a parent of {a}."),
                ("Is {a} a descendant of {b}?", "Is {b} an ancestor of {a}?")),
    "race": (PEOPLE, "{}", "Notes from a race with no ties:",
             ("{a} finished before {b}.", "{b} finished after {a}."),
             ("Did {a} finish before {b}?", "Did {b} finish after {a}?")),
    "age": (PEOPLE, "{}", "Notes on a group of cousins, no two of the same age:",
            ("{a} is younger than {b}.", "{b} is older than {a}."),
            ("Is {a} younger than {b}?", "Is {b} older than {a}?")),
}
NESTED = ("boxes", "regions", "kinship")


def _hop_item(rng: random.Random, family: str, depth: int, label: bool, ask: int) -> Item:
    names, fmt, scene, state, questions = FAMILIES[family]
    if family in NESTED:
        size = LINKS // 2 + 1
        picked = [fmt.format(n) for n in rng.sample(names, 2 * size)]
        chains = [picked[:size], picked[size:]]
    else:
        chains = [[fmt.format(n) for n in rng.sample(names, LINKS + 1)]]
    links = [(a, b) for chain in chains for a, b in zip(chain, chain[1:])]
    rng.shuffle(links)
    start = rng.randrange(len(chains[0]) - depth)
    low, high = chains[0][start], chains[0][start + depth]
    if not label:
        # No: the same step count, but into the other chain, or against the order.
        low, high = (low, chains[1][start + depth]) if family in NESTED else (high, low)
    lines = [rng.choice(state).format(a=a, b=b) for a, b in links]
    lines = [s[0].upper() + s[1:] for s in lines]
    question = questions[ask].format(a=low, b=high)
    return Item("", "hops", " ".join([scene, *lines]), {"holds": noul(question)}, {"holds": label},
                {"depth": depth, "family": family})


def hops() -> list[Item]:
    """100 puzzles: 5 depths x 5 families x yes/no x 2 question wordings."""
    rng = seeded("hops")
    items = [_hop_item(rng, family, depth, label, ask)
             for depth in range(1, 6) for family in FAMILIES for label in (True, False) for ask in (0, 1)]
    rng.shuffle(items)
    return number(items)


def links() -> list[Item]:
    """Follow-up to `hops`, written after that run said yes to unconnected pairs.

    Four cases in the same nested puzzles, each with two chains of 7 names. `gap` is the difference
    in rank (place in the chain). Only `connected` is a yes:
      connected         low and high in one chain
      reversed          the same pair, claimed the wrong way round
      unconnected_up    different chains, ranks in the direction of the claim
      unconnected_down  different chains, ranks against the claim
    """
    rng = seeded("links")
    items = []
    for case in ("connected", "reversed", "unconnected_up", "unconnected_down"):
        for gap in (1, 3, 5):
            for family in NESTED:
                for ask in (0, 1, 0, 1):
                    names, fmt, scene, state, questions = FAMILIES[family]
                    size = LINKS // 2 + 1
                    picked = [fmt.format(n) for n in rng.sample(names, 2 * size)]
                    one, two = picked[:size], picked[size:]
                    start = rng.randrange(size - gap)
                    low, high = {
                        "connected": (one[start], one[start + gap]),
                        "reversed": (one[start + gap], one[start]),
                        "unconnected_up": (one[start], two[start + gap]),
                        "unconnected_down": (one[start + gap], two[start]),
                    }[case]
                    facts = [(a, b) for chain in (one, two) for a, b in zip(chain, chain[1:])]
                    rng.shuffle(facts)
                    lines = [rng.choice(state).format(a=a, b=b) for a, b in facts]
                    lines = [s[0].upper() + s[1:] for s in lines]
                    items.append(Item("", "links", " ".join([scene, *lines]),
                                      {"holds": noul(questions[ask].format(a=low, b=high))},
                                      {"holds": case == "connected"},
                                      {"case": case, "gap": gap, "family": family}))
    rng.shuffle(items)
    return number(items)


# --- numeric ----------------------------------------------------------------------------------

MONTHS = ("January February March April May June July August September October November December").split()

# (text, question, relation of a to b that makes the answer yes)
NUMBER = (
    ("Quote from the roofer: {a}. Quote from the tiler: {b}.", "Is the roofer's quote higher than the tiler's?", ">"),
    ("The bridge is rated for {b} kg. The loaded truck weighs {a} kg.", "Is the truck lighter than the bridge's rating?", "<"),
    ("Turnout in Eskby was {a} votes. In Wexmoor it was {b}.", "Did Eskby record fewer votes than Wexmoor?", "<"),
    ("Upper gauge: {b} mm. Lower gauge: {a} mm.", "Is the reading of the lower gauge greater than that of the upper gauge?", ">"),
    ("The museum set aside {b} for the exhibition, and the curator has spent {a} so far.",
     "Has the curator spent more than was set aside?", ">"),
)
DATE = (
    ("The form was due by {b}. It was received on {a}.", "Did the form arrive after its due date?", ">"),
    ("Carton of milk, best before {b}. Today is {a}.", "Has the milk's best-before date already passed?", ">"),
    ("The lease runs out on {b}. The tenants plan to move out on {a}.",
     "Do the tenants plan to leave before the lease runs out?", "<"),
    ("The exhibition opens on {a}. The catalogue is back from the printer on {b}.",
     "Does the exhibition open before the catalogue is back?", "<"),
    ("Passport issued: {a}. Visa issued: {b}.", "Was the passport issued more recently than the visa?", ">"),
)
DURATION = (
    ("The first film runs for {a}, the second for {b}.", "Is the first film longer than the second?", ">"),
    ("Journey by train: {a}. Journey by coach: {b}.", "Is the train quicker than the coach?", "<"),
    ("The box promises {b} of battery life. In our test the battery lasted {a}.",
     "Did the battery last for less time than the box promises?", "<"),
    ("The kiln programme takes {b}. The studio closes in {a}.",
     "Is there more time left before closing than the kiln programme takes?", ">"),
    ("The guarantee lasts {b} from the day of purchase. The fault appeared {a} after purchase.",
     "Did the fault appear while the guarantee was still running?", "<"),
)


def _write_date(rng: random.Random, d: date, style: int) -> str:
    month = MONTHS[d.month - 1]
    return (f"{d.day} {month} {d.year}", f"{month} {d.day}, {d.year}", d.isoformat())[style]


def _write_minutes(m: int, style: int) -> str:
    if style == 0:
        return f"{m} minutes"
    if style == 1:
        return f"{m * 60:,} seconds"
    hours, rest = divmod(m, 60)
    out = f"{hours} hour{'s' * (hours != 1)}"
    return out + (f" {rest} minute{'s' * (rest != 1)}" if rest else "")


def _pair(rng: random.Random, kind: str, n: int, close: bool) -> tuple[str, str]:
    """Two quantities as text, smaller first."""
    if kind == "number" and n == 3:  # decimals with different numbers of digits, like 7.15 and 7.6
        whole = rng.randint(2, 40)
        small = f"{whole}.{rng.randint(11, 39)}"
        return small, f"{whole}.{rng.randint(4, 9)}" if close else f"{whole * rng.randint(2, 5)}.{rng.randint(1, 9)}"
    if kind == "number":
        small = rng.randint(1200, 38000)
        big = small + rng.randint(1, small // 60) if close else small * rng.randint(2, 6) + rng.randint(1, 999)
        return f"{small:,}", f"{big:,}"
    if kind == "date":
        early = date(2024, 1, 1) + timedelta(rng.randrange(500))
        late = early + timedelta(rng.randint(1, 6) if close else rng.randint(60, 420))
        s1, s2 = rng.sample(range(3), 2)
        return _write_date(rng, early, s1), _write_date(rng, late, s2)
    if n == 4:  # weeks against days
        weeks = rng.randint(4, 14)
        days = 7 * weeks + rng.randint(1, 4) * rng.choice((-1, 1)) * (1 if close else weeks)
        pair = sorted([(7 * weeks, f"{weeks} weeks"), (days, f"{days} days")])
        return pair[0][1], pair[1][1]
    small = rng.randint(65, 200)
    big = small + rng.randint(2, 12) if close else small * rng.randint(2, 3) + rng.randint(1, 30)
    s1, s2 = rng.sample(range(3), 2)
    return _write_minutes(small, s1), _write_minutes(big, s2)


def _off(rng: random.Random, total: int, above: bool, close: bool) -> int:
    gap = rng.randint(1, max(2, total // 40)) if close else rng.randint(total // 3, total // 2)
    return total + gap if above else total - gap


def _arithmetic(rng: random.Random, n: int, label: bool, close: bool) -> tuple[str, str]:
    x, y, z = (rng.randint(12, 95) for _ in range(3))
    crates, each = rng.randint(6, 28), rng.randint(12, 45)
    if n == 0:  # yes: total > purse
        b = _off(rng, x + y + z, not label, close)
        return (f"Paint {x}, brushes {y}, ladder {z}. I have {b} in my purse.",
                "Do the three things together cost more than I have in my purse?")
    if n == 1:  # yes: weight < limit
        b = _off(rng, crates * each, label, close)
        return (f"The lift takes at most {b} kg. We want to send up {crates} crates of {each} kg each.",
                "Do the crates together weigh less than the lift's maximum?")
    if n == 2:  # yes: level > need
        start, out, back = rng.randint(400, 900), rng.randint(100, 350), rng.randint(20, 300)
        b = _off(rng, start - out + back, not label, close)
        return (f"The tank held {start} litres. We drained {out} litres and later poured {back} litres back in. "
                f"The pump needs {b} litres to run.", "Is there now more in the tank than the pump needs?")
    if n == 3:  # yes: seats < guests
        broken = rng.randint(3, 40)
        b = _off(rng, crates * each - broken, label, close)
        return (f"The hall has {crates} rows of {each} seats. {broken} seats are broken. {b} guests are coming.",
                "Are there fewer usable seats than guests?")
    b = _off(rng, 7 * (x + y + z), not label, close)  # yes: sum > target
    return (f"Visitors: Monday {7 * x}, Tuesday {7 * y}, Wednesday {7 * z}. The target for the three days was {b}.",
            "Did the three days together beat the target?")


def numeric() -> list[Item]:
    """80 comparisons: 4 kinds x 5 templates x yes/no x close/wide margin."""
    rng = seeded("numeric")
    items = []
    for kind in ("number", "date", "duration", "arithmetic"):
        for n in range(5):
            for label in (True, False):
                for close in (True, False):
                    if kind == "arithmetic":
                        text, question = _arithmetic(rng, n, label, close)
                    else:
                        text, question, relation = {"number": NUMBER, "date": DATE, "duration": DURATION}[kind][n]
                        small, big = _pair(rng, kind, n, close)
                        a, b = (small, big) if (relation == "<") == label else (big, small)
                        text = text.format(a=a, b=b)
                    items.append(Item("", "numeric", text, {"holds": noul(question)}, {"holds": label},
                                      {"kind": kind, "margin": "close" if close else "wide"}))
    rng.shuffle(items)
    return number(items)
