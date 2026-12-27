from . import _ui as ui

TITLE = "What a probability means"
COST = "3 requests, ~500 tokens"

URNS = {"a": (9, 1), "b": (5, 5), "c": (2, 8)}
URN_TEXT = " ".join(f"Urn {u.upper()} holds {r} red and {b} blue balls." for u, (r, b) in URNS.items())
URN_TEXT += " One ball is drawn at random from each urn."
URN_QUESTIONS = {
    f"urn_{u}": {"type": "noul", "instructions": f"Is the ball drawn from urn {u.upper()} red?"} for u in URNS
}

MUG = "Sam ordered a blue mug on Monday. When it came he said it was fine, he guessed."
MUG_QUESTIONS = {
    "clear": {"type": "noul", "instructions": "Did Sam order a mug?"},
    "ambiguous": {"type": "noul", "instructions": "Is Sam happy with the mug?"},
    "unanswerable": {"type": "noul", "instructions": "Is Sam left-handed?"},
}

GIFT = "Hello, do you sell gift cards?"
OPTIONS = {
    "damaged": "The item arrived broken.",
    "late": "The item has not arrived.",
    "overcharged": "The bill is too high.",
}
PROBLEM = {"type": "choice", "instructions": "Which problem does the message report?"}
GIFT_QUESTIONS = {
    "forced": {**PROBLEM, "criteria": OPTIONS},
    "with_other": {**PROBLEM, "criteria": {**OPTIONS, "other": "None of these problems."}},
}


def run(client):
    ui.say("""
        Google calls these probabilities "calibrated". That is a claim about many answers: of all
        the times the model says 0.8, about 80% should be right. One answer can never confirm or
        refute it. But some questions have odds we know in advance, so we can start there.
    """)
    ui.heading("1. Known odds")
    a = ui.ask(client, URN_TEXT, URN_QUESTIONS)["answers"]
    odds = {f"urn_{u}": r / (r + b) for u, (r, b) in URNS.items()}
    ui.bars((k, a[k]["noul"], f"true odds {odds[k]:.1f}") for k in odds)
    worst = max(abs(a[k]["noul"] - odds[k]) for k in odds)
    ui.check(
        "if P(yes) works like real odds, each answer is within 0.1 of the truth",
        f"the largest gap is {worst:.3f}",
        worst <= 0.1,
    )
    ui.say("""
        This tests whether the model turns stated odds into a probability. It does not test
        whether its doubt about ordinary text is well judged. The eval looks at that.
    """)
    ui.pause()

    ui.heading("2. Clear, ambiguous, unanswerable")
    a = ui.ask(client, MUG, MUG_QUESTIONS)["answers"]
    p = {k: v["noul"] for k, v in a.items()}
    ui.bars(p.items())
    sure = {k: abs(v - 0.5) for k, v in p.items()}
    ui.check(
        "the clear question lands further from 0.5 than the ambiguous one",
        f"distance from 0.5: clear {sure['clear']:.3f}, ambiguous {sure['ambiguous']:.3f}",
        ui.compare(sure["clear"], sure["ambiguous"]),
    )
    u = p["unanswerable"]
    if sure["unanswerable"] < 0.15:
        reading = "close to the middle, so here a missing fact does look like doubt."
    elif u < 0.5:
        reading = """a lean to no. That cannot mean "the text says he is not": the text says nothing. It
        may reflect a common-sense guess, or treating "not stated" as no. We cannot tell which."""
    else:
        reading = "a lean to yes, although the text says nothing about it."
    ui.say(f"The unanswerable question got {u:.3f}: {reading}")
    ui.say("""
        A yes/no question has no way to answer "not stated". If that matters, ask it separately
        ("Does the text say which hand Sam uses?") or use a choice with a not_stated option.
    """)
    ui.pause()

    ui.heading("3. When no option fits")
    a = ui.ask(client, GIFT, GIFT_QUESTIONS)["answers"]
    for key in GIFT_QUESTIONS:
        print(f"\n  {key}", end="")
        ui.bars(a[key]["probabilities"].items())
    forced, other = a["forced"], a["with_other"]
    total = sum(forced["probabilities"].values())
    ui.check(
        "Google says a choice always spreads 100% over your options, even when none fit",
        f"forced adds up to {total:.3f}",
        abs(total - 1) < 0.011,
    )
    ui.check(
        "with an `other` option available, other wins",
        f"the choice is {other['choice']!r} with {other['confidence']:.3f}",
        other["choice"] == "other",
    )

    ui.heading("What to notice")
    ui.say(f"""
        Without `other`, the model reported the problem {forced['choice']!r} with confidence
        {forced['confidence']:.3f} for a message that reports no problem. A choice only compares your options with
        each other and cannot tell you whether any of them is good. Unless your options cover
        every case, add an `other`.
    """)
