from . import _ui as ui

TITLE = "What the model can see"
COST = "5 requests, ~600 tokens"

INPUT = "Dana drove to work this morning and parked behind the office."
GREEN = {"type": "noul", "instructions": "Is Dana's car green?"}
SIBLING = {"type": "noul", "instructions": "Dana's car is green. Did Dana drive to work?"}
TOLD = {"type": "noul", "instructions": "Dana's car is green. Is Dana's car green?"}

MUG = "The mug came a week late, and it was cracked."
MEANING = {
    "damaged": "The item is broken.",
    "late": "The item was slow to arrive.",
    "wrong_item": "It is not the item ordered.",
}
SMALL = 0.05  # changes below this we treat as noise


def choice(criteria):
    return {"type": "choice", "instructions": "What is the main problem?", "criteria": criteria}


def run(client):
    ui.say(f"""
        Google documents what the model reads and what it does not. We can test that from
        outside: change one thing, and see whether the answer moves. We call a change under
        {SMALL} small, because Google says sibling questions alone can cause small numeric shifts.
    """)

    ui.heading("1. Question keys")
    ui.say("""
        The text does not say what colour the car is. We ask the same question under three keys.
        One key claims the answer. If the model could read keys, that one should pull P(yes) up.
    """)
    r = {}
    for key in ("q1", "q7", "the_car_is_green"):
        first = key == "q1"
        r[key] = ui.ask(
            client, INPUT, {key: GREEN}, title=f"key {key}", request="full" if first else {"questions": {key: GREEN}},
            response=first,
        )
    p = {key: r[key]["answers"][key]["noul"] for key in r}
    tok = {key: r[key]["usage"]["total_input_tokens"] for key in r}
    ui.bars((key, p[key], f"{tok[key]} tokens") for key in p)
    base = p["q1"]
    noise, moved = abs(p["q7"] - base), abs(p["the_car_is_green"] - base)
    ui.check(
        "Google says the model never sees keys, so the misleading key changes nothing",
        f"it moved P(yes) by {moved:.3f}; the harmless rename q1 to q7 moved it by {noise:.3f}",
        True if moved < SMALL else None if noise >= SMALL else False,
    )
    same = tok["q1"] == tok["the_car_is_green"]
    ui.say(
        "The token count is a second clue: the long key cost "
        + ("no extra tokens, which fits." if same else f"{tok['the_car_is_green'] - tok['q1']:+d} tokens, so keys "
           "do seem to be counted, whether or not the model uses them.")
    )
    ui.pause()

    ui.heading("2. Sibling questions")
    ui.say("""
        Now the same question gets company. `trip` states the colour in its own instructions, and
        so does `told`. If questions cannot see each other, `q1` should not learn the colour, but
        `told` should use it, since that is its own text.
    """)
    a = ui.ask(client, INPUT, {"q1": GREEN, "trip": SIBLING, "told": TOLD}, title="with siblings")["answers"]
    ui.bars([("q1 alone", base), ("q1 + siblings", a["q1"]["noul"]), ("told", a["told"]["noul"])])
    shift = abs(a["q1"]["noul"] - base)
    ui.check(
        "Google says questions cannot see each other, so q1 barely moves",
        f"q1 moved by {shift:.3f}",
        shift < SMALL,
    )
    told_wins = ui.compare(a["told"]["noul"], a["q1"]["noul"])
    ui.check(
        "a fact in a question's own instructions does count, so told is well above q1",
        f"told is {a['told']['noul']:.3f}, q1 is {a['q1']['noul']:.3f}",
        told_wins,
    )
    ui.say(
        ("Both held here, which fits" if shift < SMALL and told_wins else "This run did not show both, but")
        + " Google's description: a fact in one question's instructions is for that question only. "
        "Put shared facts in the input."
    )
    ui.pause()

    ui.heading("3. Option keys")
    ui.say("""
        The options of a choice are different: Google says their keys ARE read, and are sorted
        alphabetically first, so the order in your JSON does not matter. Five versions of one
        question, in one request:
    """)
    ui.bullets(
        "names: descriptive keys, empty descriptions.",
        "names_reversed: the same, in reverse JSON order.",
        "described: descriptive keys and real descriptions.",
        "renamed: the same descriptions under numbered keys, which changes their sorted order.",
        "letters: keys a, b, c and empty descriptions, so there is nothing to go on.",
    )
    renamed = {"1": "wrong_item", "2": "late", "3": "damaged"}
    versions = {
        "names": choice({k: "" for k in MEANING}),
        "names_reversed": choice({k: "" for k in reversed(MEANING)}),
        "described": choice(MEANING),
        "renamed": choice({k: MEANING[m] for k, m in renamed.items()}),
        "letters": choice({"a": "", "b": "", "c": ""}),
    }
    a = ui.ask(client, MUG, versions)["answers"]
    probs = {k: v["probabilities"] for k, v in a.items()}
    probs["renamed"] = {m: probs["renamed"][k] for k, m in renamed.items()}

    def gap(x, y):
        return max(abs(probs[x][k] - probs[y][k]) for k in probs[x])

    ui.say("Side by side (`renamed` is translated back to the original names):")
    print(f"\n  {'':<15}" + "".join(f"{k:>12}" for k in MEANING))
    for v in ("names", "names_reversed", "described", "renamed"):
        print(f"  {v:<15}" + "".join(f"{probs[v][k]:>12.3f}" for k in MEANING))
    print(f"\n  {'':<15}" + "".join(f"{k:>12}" for k in "abc"))
    print(f"  {'letters':<15}" + "".join(f"{probs['letters'][k]:>12.3f}" for k in "abc"))

    ui.say(f"""
        If keys were invisible, the three options in `names` would look identical, like the ones in
        `letters`, where the top option got {max(probs['letters'].values()):.3f} with nothing to go on.
    """)
    wrong = probs["names"]["wrong_item"]
    ui.check(
        "keys are read: with only names to go on, wrong_item (which does not fit) gets under 1 in 3",
        f"wrong_item got {wrong:.3f}",
        ui.compare(1 / 3, wrong),
    )
    ui.check(
        "JSON order is irrelevant: reversing it changes almost nothing",
        f"largest change {gap('names', 'names_reversed'):.3f}",
        gap("names", "names_reversed") < SMALL,
    )

    ui.heading("What to notice")
    change = gap("described", "renamed")
    size = "small here, but it need not be" if change < SMALL else "not small"
    ui.say(f"""
        Renaming the keys, with descriptions unchanged, moved a probability by up to {change:.3f}. That
        is {size}. A rename changes two things at once, the words the model reads and the sorted
        position, and this test cannot tell them apart.
    """)
    ui.say("""
        Use option keys that say what they mean, and treat renaming one as a change to test again.
        One example per claim is a demonstration, not proof.
    """)
