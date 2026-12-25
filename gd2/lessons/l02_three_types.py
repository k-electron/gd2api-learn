from . import _ui as ui

TITLE = "Three question types, checked by hand"
COST = "1 request, ~250 tokens"

INPUT = "The mug arrived cracked. This is the second time. Not impressed."
QUESTIONS = {
    "damaged": {"type": "noul", "instructions": "Did the item arrive damaged?"},
    "queue": {
        "type": "choice",
        "instructions": "Which queue should handle this message?",
        "criteria": {
            "billing": "Payments and invoices.",
            "replacements": "Damaged or wrong items.",
            "shipping": "Late or lost parcels.",
        },
    },
    "anger": {
        "type": "score",
        "instructions": "How upset is the customer?",
        "criteria": ["Calm", "Annoyed", "Furious"],
    },
}
ROUNDING = 0.011  # the API may round what it returns


def run(client):
    ui.say("One input, three kinds of question:")
    ui.bullets(
        "noul: yes or no. Returns P(yes).",
        "choice: pick one of your options. Returns a probability for each option.",
        "score: a scale from low to high. Returns a probability for each level, and their average.",
    )
    answers = ui.ask(client, INPUT, QUESTIONS)["answers"]
    ui.pause()

    ui.say("""
        Google documents how most of these numbers relate. We recompute them from the response,
        allowing 0.01 for rounding.
    """)

    ui.heading("noul")
    a = answers["damaged"]
    p = a["noul"]
    ui.check(
        f"confidence = max(p, 1 - p) = {max(p, 1 - p):.4g}",
        f"confidence = {a['confidence']:.4g}",
        abs(max(p, 1 - p) - a["confidence"]) < ROUNDING,
    )

    ui.heading("choice")
    a = answers["queue"]
    probs = a["probabilities"]
    ui.bars(probs.items())
    total, top = sum(probs.values()), max(probs, key=probs.get)
    ui.check("probabilities add up to 1", f"sum = {total:.4g}", abs(total - 1) < ROUNDING)
    ui.check(
        f"choice is the most likely option, {top!r}, and confidence is its probability, {probs[top]:.4g}",
        f"choice = {a['choice']!r}, confidence = {a['confidence']:.4g}",
        probs[a["choice"]] == probs[top] and abs(a["confidence"] - probs[top]) < ROUNDING,
    )

    ui.heading("score")
    a = answers["anger"]
    levels = QUESTIONS["anger"]["criteria"]
    probs = [a["probabilities"][str(i)] for i in range(len(levels))]
    ui.bars((f"{i} {name}", p) for (i, name), p in zip(enumerate(levels), probs))
    ui.say("Levels are numbered from 0. The score is the average level, weighted by probability:")
    by_hand = sum(i * p for i, p in enumerate(probs))
    terms = " + ".join(f"{i} x {p:.4g}" for i, p in enumerate(probs))
    ui.check(
        f"score = {terms} = {by_hand:.4g}",
        f"score = {a['score']:.4g}",
        abs(by_hand - a["score"]) < ROUNDING * len(probs),
    )

    ui.heading("What to notice")
    ui.say(f"""
        The score's confidence is {a['confidence']:.4g}. Its most likely level has probability
        {max(probs):.4g}. Google calls this confidence "spread-aware" but has not published the
        formula, so it is the one number here we cannot recompute.
    """)
    ui.say("""
        A score is an average, so it hides its shape. Half "Calm" and half "Furious" averages to
        1.0, exactly like a certain "Annoyed". Look at the probabilities, not only the score.
    """)
