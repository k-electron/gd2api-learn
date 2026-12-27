from . import _ui as ui

TITLE = "Wording the question"
COST = "3 requests, ~900 tokens"

NOUL = {"type": "noul"}
QUESTIONS = {
    "refund": {**NOUL, "instructions": "Is the customer asking for a refund?"},
    "not_refund": {**NOUL, "instructions": "Is the customer not asking for a refund?"},
    "refund_strict": {
        **NOUL,
        "instructions": "Is the customer asking for a refund?",
        "criteria": {
            "true_description": "The customer wants their money back now.",
            "false_description": "No refund is wanted now. A possible later one does not count.",
        },
    },
    "urgent": {**NOUL, "instructions": "Is this urgent?"},
    "urgent_strict": {
        **NOUL,
        "instructions": "Is this urgent?",
        "criteria": {
            "true_description": "The customer names a deadline within 48 hours.",
            "false_description": "No such deadline is named, however upset the customer is.",
        },
    },
}
# Written to satisfy or break the strict criteria, so their answers are known.
MESSAGES = {
    "now": ("My kettle leaks. Please refund my order.", {"refund_strict": True, "urgent_strict": False}),
    "swap": (
        "My kettle leaks. Please send a new one by tomorrow.",
        {"refund_strict": False, "urgent_strict": True},
    ),
    "maybe": (
        "My kettle leaks. If the next one leaks too, I want my money back.",
        {"refund_strict": False, "urgent_strict": False},
    ),
}


def run(client):
    ui.say("""
        The model can only go by the question as you wrote it. To see how much that matters, we ask
        five questions about three messages, pairing vague and strict versions of the same question
        and putting one question next to its negation.
    """)
    p = {}
    for i, (name, (text, _)) in enumerate(MESSAGES.items()):
        r = ui.ask(client, text, QUESTIONS, title=name, request="full" if i == 0 else {"input": text}, response=i == 0)
        p[name] = {k: a["noul"] for k, a in r["answers"].items()}
    ui.heading("All answers, P(yes)")
    print(f"\n  {'':<14}" + "".join(f"{m:>8}" for m in MESSAGES))
    for q in QUESTIONS:
        print(f"  {q:<14}" + "".join(f"{p[m][q]:>8.3f}" for m in MESSAGES))
    ui.pause()

    ui.heading("1. Vague or explicit")
    ui.say("""
        "Is this urgent?" has no right answer until someone defines urgent. The strict version
        does, and so does the strict refund question, which settles the "maybe" message: a
        possible later refund does not count.
    """)
    marks = [(p[m][q] > 0.5) == want for m, (_, truth) in MESSAGES.items() for q, want in truth.items()]
    ui.check(
        "with explicit criteria, all 6 strict answers match the definition",
        f"{sum(marks)} of {len(marks)} do",
        all(marks),
    )
    ui.say(f"""
        On "maybe", the plain refund question gave {p['maybe']['refund']:.3f} and the strict one
        {p['maybe']['refund_strict']:.3f}. For "urgent", the vague and strict answers differ by up to
        {max(abs(p[m]['urgent'] - p[m]['urgent_strict']) for m in MESSAGES):.3f}. The vague version is not wrong, but it uses
        a definition you never get to see.
    """)
    ui.pause()

    ui.heading("2. Positive or negated")
    ui.say("""
        Asking for a refund and not asking for one are opposites, so P(X) + P(not X) should be 1.
        But they are scored as two separate questions, and nothing in the API forces them to agree.
    """)
    sums = {m: p[m]["refund"] + p[m]["not_refund"] for m in MESSAGES}
    print()
    for m, total in sums.items():
        print(f"  {m:<6} {p[m]['refund']:.3f} + {p[m]['not_refund']:.3f} = {total:.3f}")
    worst = max(abs(t - 1) for t in sums.values())
    ui.check(
        "if the model treats them as opposites, each sum is within 0.05 of 1",
        f"the largest gap is {worst:.3f}",
        worst <= 0.05,
    )

    ui.heading("What to notice")
    ui.bullets(
        """Write criteria that a stranger could apply without asking you anything. Decide the
        borderline cases there.""",
        """Google advises positive wording over negation. For "not X", ask for X and subtract the answer
        from 1, which always adds up.""",
        "Three messages are enough to show the idea, but to choose between two wordings, compare them on labelled examples.",
    )
