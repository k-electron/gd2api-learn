"""haystack: one fact, asked about with 0 to 10K tokens of unrelated text around it."""

from __future__ import annotations

import random

from ..schema import Item
from ._build import noul, seeded

FACTS = (  # (fact, question, answer); order interleaves yes and no
    ("The spring audit of the Calder archive found that two boxes were missing.",
     "Were any boxes missing from the Calder archive?", True),
    ("The Tamsin Prize was not awarded this year, because the jury could not agree.",
     "Was the Tamsin Prize awarded this year?", False),
    ("The Fennimore bell was recast in 1911 after it cracked.", "Has the Fennimore bell ever been recast?", True),
    ("The Merrow sank off Dunnet Point, and every soul on board got ashore alive.",
     "Did anyone die when the Merrow sank?", False),
    ("Tests of the water in Reservoir Nine showed that it is safe to swim in.",
     "Is Reservoir Nine safe for swimming?", True),
    ("The vaccine trial at Holm Clinic was stopped halfway because its freezer failed.",
     "Did the vaccine trial at Holm Clinic run to its planned end?", False),
    ("The code for the seed vault door was changed on Sunday night.", "Was the code for the seed vault door changed?", True),
    ("The statue of Queen Ildra is made of wood, painted to look like bronze.",
     "Is the statue of Queen Ildra made of bronze?", False),
    ("In August the comet Veyra will be bright enough to see with the naked eye.",
     "Can the comet Veyra be seen without a telescope in August?", True),
    ("The Harlan tunnel has room for bicycles but is too narrow for cars.", "Can cars use the Harlan tunnel?", False),
    ("The old Brannock map shows the lost well exactly where the diggers found it.",
     "Did the diggers find the lost well where the Brannock map shows it?", True),
    ("Nobody on the Skerrit expedition had ever climbed above the snow line before.",
     "Did the Skerrit expedition include someone who had climbed above the snow line before?", False),
)
POSITIONS = ("start", "middle", "end")
SIZES = (0, 1000, 4000)
BIG, BIG_GROUPS = 10000, 6

_SLOTS = {
    "n": ("Alba", "Bertil", "Cosima", "Dov", "Elke", "Florin", "Greta", "Hamid", "Ines", "Joost", "Kirsi", "Lorcan",
          "Mirela", "Nuno", "Oona", "Pavel"),
    "s": ("Mill Lane", "Bridge Street", "Church Row", "Station Road", "Orchard Close", "Hill Rise", "Quay Side",
          "Market Square", "Elm Walk", "Potter's Yard"),
    "d": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"),
    "k": ("three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "fifteen", "twenty"),
    "t": ("two", "three", "four", "five", "six", "seven", "half past two", "half past five", "half past six"),
    "f": ("plum cake", "onion tart", "bean stew", "rye bread", "pear crumble", "fish pie", "barley soup", "cheese scones"),
    "c": ("chess club", "knitting circle", "choir", "running group", "drama society", "book club", "garden club",
          "walking group", "quiz team"),
    "o": ("ladder", "kettle", "wheelbarrow", "sewing machine", "record player", "typewriter", "tent", "piano stool",
          "lawnmower", "birdcage"),
    "w": ("drizzle", "bright sun", "thick fog", "a stiff breeze", "sleet", "a light frost"),
}
_FILLER = (
    "{n} brought {f} to the {c} on {d}, and there was none left by {t}.",
    "The {c} meets on {d} at {t} in the room above the bakery on {s}.",
    "{n} of {s} has a {o} to give away to anyone who can carry it.",
    "Roadworks on {s} are expected to last {k} days.",
    "{n} and {n2} came joint second in the raffle and will share the {o}.",
    "We had {w} on {d}, which did not stop the {c} from meeting outside.",
    "Lost on {s}: a grey glove, left hand, last seen on {d}.",
    "{n} is looking for {k} volunteers to help repaint the benches on {s}.",
    "The recipe for {f} that {n} promised is pinned up next to the noticeboard on {s}.",
    "Bin collection on {s} moves to {d} for the next {k} weeks.",
    "{n} counted {k} swifts over {s} on {d} evening.",
    "The {c} thanks {n} for repairing the {o} without being asked.",
    "Anyone who borrowed the {o} from the {c} is asked to bring it back by {d}.",
    "{n} will give a talk about beekeeping on {d}; {k} chairs are still free.",
    "The café on {s} has added {f} to its menu, at the request of {n}.",
    "A parking space on {s} is free from {d}; ask {n} for details.",
    "{n} beat {n2} at table tennis on {d} by {k} points.",
    "After {k} years, {n} is handing the keys of the {c} to {n2}.",
    "The clock on {s} is running {k} minutes fast again.",
    "{n} spent {d} mending the fence behind {s} in {w}.",
    "Piano lessons for beginners: ring {n}, any {d} after {t}.",
    "The swap shelf on {s} now holds {k} novels, a jigsaw and a {o}.",
    "{n} wants to know who keeps leaving {f} on the doorstep.",
    "There are {k} names on the waiting list for an allotment behind {s}.",
    "{n2} asked the {c} for a loan of its {o}, and {n} said yes.",
    "The street party on {s} will go ahead on {d}, with {f} for everyone.",
    "On {d} {n} walked from {s} to the coast in {k} hours.",
    "The {c} is short of {k} tea cups after what happened on {d}.",
    "{n} has finished knitting scarf number {k} and is taking orders.",
    "Thanks to {n2}, the hedge on {s} is level for the first time in {k} years.",
    "The lights on {s} were out for {k} minutes on {d} because of {w}.",
    "{n} is teaching {n2} to make {f}; neighbours have been warned.",
    "A photograph of the {c} from {k} summers ago has turned up in a {o}.",
    "{n}'s cat was on the roof of number {k}, {s}, again on {d}.",
    "The next issue goes to print on {d}; send your notes to {n}.",
    "{n} would like to swap a {o} for {k} jars of honey.",
)


def _filler(rng: random.Random, chars: int) -> list[str]:
    """Unrelated newsletter sentences, none repeated. A longer list extends a shorter one."""
    out, seen, size = [], set(), 0
    while size < chars:
        slots = {k: rng.choice(v) for k, v in _SLOTS.items()}
        slots["n2"] = rng.choice([n for n in _SLOTS["n"] if n != slots["n"]])
        line = rng.choice(_FILLER).format(**slots)
        if line not in seen:
            seen.add(line)
            out.append(line)
            size += len(line) + 1
    return out


def _document(fact: str, filler: list[str], position: str) -> str:
    at = {"start": 0, "middle": len(filler) // 2, "end": len(filler)}[position]
    lines = [*filler[:at], fact, *filler[at:]]
    return "\n\n".join(" ".join(lines[i:i + 6]) for i in range(0, len(lines), 6))


def haystack() -> list[Item]:
    """12 facts at 0, 1K and 4K tokens of padding; 6 of them (each position x answer once) at 10K too."""
    rng = seeded("haystack")
    items = []
    for n, (fact, question, answer) in enumerate(FACTS):
        position = POSITIONS[n // 2 % 3]
        seed = rng.random()
        for pad in (*SIZES, BIG) if n < BIG_GROUPS else SIZES:
            filler = _filler(random.Random(seed), pad * 4)
            items.append(Item(f"haystack-g{n + 1:02d}-{pad}", "haystack", _document(fact, filler, position),
                              {"fact": noul(question)}, {"fact": answer},
                              {"group": f"g{n + 1:02d}", "pad_tokens": pad, "position": position}))
    return items
