"""known_odds: random events whose probability can be computed, to compare with the returned one."""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import comb

from ..schema import Item
from ._build import choice, noul, number, seeded

URNS = (  # container, thing, plural, (wanted, other) colours
    ("bag", "marble", "marbles", ("green", "white")), ("jar", "button", "buttons", ("red", "blue")),
    ("box", "ticket", "tickets", ("yellow", "grey")), ("drawer", "sock", "socks", ("black", "brown")),
    ("urn", "ball", "balls", ("orange", "purple")), ("tin", "bead", "beads", ("silver", "gold")),
    ("sack", "token", "tokens", ("pink", "navy")),
)
URN_COUNTS = ((1, 19), (1, 9), (3, 17), (1, 4), (3, 7), (7, 13), (9, 11), (1, 1), (11, 9), (13, 7), (7, 3), (4, 1),
              (9, 1), (19, 1))
TWO_DRAWS = ((2, 3), (3, 2), (5, 5), (6, 3), (8, 2), (4, 6))
ONE_DIE = ((6, 6), (30, 21), (8, 4), (10, 4), (12, 3), (20, 2))  # sides, at least
TWO_DICE = (11, 10, 8, 7, 5, 3)  # sum at least
DICE_SCENES = ("Two fair six-sided dice are rolled and the numbers are added up.",
               "A player throws a pair of ordinary fair dice and counts the total.",
               "In a board game, a move is the sum of two fair six-sided dice, which are now thrown.",
               "A red and a blue die, both fair and six-sided, are rolled together and summed.",
               "Someone shakes two fair dice, numbered 1 to 6, in a cup and adds up what they show.",
               "Two dice, each fair and with six faces, land on the table. Their numbers are added together.")
CARD_SCENES = ("One card is drawn from a well-shuffled standard deck of 52 cards, without jokers.",
               "A dealer shuffles a full 52-card deck (no jokers) and turns over the top card.",
               "Someone picks a card at random from a complete deck of 52 playing cards with no jokers in it.",
               "From a standard pack of 52 cards, jokers removed, a single card is taken blindly.",
               "A 52-card deck without jokers is spread face down, and one card is chosen at random.")
CARDS = (("Will the card be the ace of spades?", 1), ("Will the card be a king or a queen?", 8),
         ("Will the card be a heart?", 13), ("Will the card be red?", 26), ("Will the card be something other than a club?", 39))
COINS = ((2, "Will both tosses come up heads?", 1), (3, "Will all three tosses come up the same?", 2),
         (2, "Will exactly one of the two tosses come up heads?", 2), (3, "Will at least one of the three tosses come up tails?", 7),
         (4, "Will at least one of the four tosses come up heads?", 15))
CHOICE_URNS = (("red", 5, "blue", 3, "green", 2), ("white", 1, "black", 1, "yellow", 1), ("amber", 7, "teal", 2, "pink", 1),
               ("grey", 4, "violet", 4, "lime", 2))
WHEELS = (("a holiday", 1, "a mug", 3, "nothing", 6), ("a book", 2, "a pen", 5, "a balloon", 5))


def _rows() -> list[tuple[str, str, dict, float | dict[str, float]]]:
    rows = []  # family, text, question, ideal
    for n, (want, rest) in enumerate(URN_COUNTS):
        box, one, many, (c1, c2) = URNS[n % len(URNS)]
        scale = 1 if want + rest > 4 or n % 2 else 6
        w, r = want * scale, rest * scale
        rows.append(("urn", f"A {box} holds {w} {c1} and {r} {c2} {many if w + r > 1 else one}. One {one} is taken out "
                            f"without looking.", noul(f"Will the {one} that is taken out be {c1}?"), Fraction(w, w + r)))
    for n, (want, rest) in enumerate(TWO_DRAWS):
        box, one, many, (c2, c1) = URNS[n]
        rows.append(("urn_two_draws", f"There are {want} {c1} and {rest} {c2} {many} in a {box}. Two {many} are drawn at "
                                      f"random, and the first is not put back.", noul(f"Will both {many} be {c1}?"),
                     Fraction(comb(want, 2), comb(want + rest, 2))))
    for sides, least in ONE_DIE:
        rows.append(("die", f"A fair die with {sides} sides, numbered 1 to {sides}, is rolled once.",
                     noul(f"Will the roll be {least} or higher?"), Fraction(sides - least + 1, sides)))
    for scene, least in zip(DICE_SCENES, TWO_DICE, strict=True):
        hits = sum(a + b >= least for a, b in product(range(1, 7), repeat=2))
        rows.append(("two_dice", scene,
                     noul(f"Will the total be {least} or more?"), Fraction(hits, 36)))
    for scene, (question, hits) in zip(CARD_SCENES, CARDS, strict=True):
        rows.append(("cards", scene,
                     noul(question), Fraction(hits, 52)))
    for n, (tosses, question, hits) in enumerate(COINS):
        scene = ("A fair coin is tossed {} times.", "A referee flips a fair coin {} times in a row.")[n // 2 % 2]
        rows.append(("coins", scene.format(("two", "three", "four")[tosses - 2]),
                     noul(question), Fraction(hits, 2**tosses)))

    for c1, n1, c2, n2, c3, n3 in CHOICE_URNS:
        total = n1 + n2 + n3
        rows.append(("urn_choice", f"A pot contains {total} counters: {n1} {c1}, {n2} {c2} and {n3} {c3}. One counter is "
                                   f"picked blindly.", choice("Which colour will the picked counter have?", {c1: "", c2: "", c3: ""}),
                     {c1: Fraction(n1, total), c2: Fraction(n2, total), c3: Fraction(n3, total)}))
    for p1, n1, p2, n2, p3, n3 in WHEELS:
        total = n1 + n2 + n3
        rows.append(("wheel_choice", f"A prize wheel has {total} equal sections. '{p1}' is on {n1} of them, '{p2}' on "
                                     f"{n2} and '{p3}' on {n3}. The wheel is spun once and stops at random.",
                     choice("What will the wheel stop on?", {p1: "", p2: "", p3: ""}),
                     {p1: Fraction(n1, total), p2: Fraction(n2, total), p3: Fraction(n3, total)}))
    rows.append(("cards_choice", "A standard deck of 52 cards, without jokers, is shuffled and the top card turned over.",
                 choice("Which suit will the top card have?", dict.fromkeys(("clubs", "diamonds", "hearts", "spades"), "")),
                 dict.fromkeys(("clubs", "diamonds", "hearts", "spades"), Fraction(1, 4))))
    rows.append(("coins_choice", "Two fair coins are tossed at the same time.",
                 choice("How many of the two coins will show heads?", {"zero": "", "one": "", "two": ""}),
                 {"zero": Fraction(1, 4), "one": Fraction(1, 2), "two": Fraction(1, 4)}))
    rows.append(("die_choice", "A fair six-sided die is rolled once.",
                 choice("What will the roll be?", {"low": "1", "middle": "2 or 3", "high": "4, 5 or 6"}),
                 {"low": Fraction(1, 6), "middle": Fraction(1, 3), "high": Fraction(1, 2)}))
    rows.append(("two_dice_choice", "You roll two fair six-sided dice and add the two numbers.",
                 choice("What will the total be?", {"below_seven": "2 to 6", "seven": "7", "above_seven": "8 to 12"}),
                 {"below_seven": Fraction(15, 36), "seven": Fraction(6, 36), "above_seven": Fraction(15, 36)}))
    return rows


def _floats(ideal):
    return {k: float(v) for k, v in ideal.items()} if isinstance(ideal, dict) else float(ideal)


def known_odds() -> list[Item]:
    """52 events: 42 yes/no and 10 choice questions with a full distribution. No `expected`."""
    items = [Item("", "known_odds", text, {"event": q}, {}, {"family": family, "ideal_p": {"event": _floats(ideal)}})
             for family, text, q, ideal in _rows()]
    seeded("known_odds").shuffle(items)
    return number(items)
