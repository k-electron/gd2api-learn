from . import _ui as ui

TITLE = "First call: what goes in, what comes out"
COST = "1 request, ~150 tokens"

INPUT = "The mug arrived cracked. I would like a new one, please."
QUESTIONS = {
    "damaged": {"type": "noul", "instructions": "Did the item arrive damaged?"},
    "sunday": {"type": "noul", "instructions": "Did the item arrive on a Sunday?"},
}


def run(client):
    ui.say("""
        A normal language model writes text. This one only answers closed questions about an
        input, and each answer is a set of probabilities. There is nothing to parse.

        A request has three parts: the model name, one input, and named questions. A question
        of type `noul` is a yes/no question.
    """)
    r = ui.ask(client, INPUT, QUESTIONS)
    answers, usage = r["answers"], r["usage"]
    ui.pause()

    ui.heading("Reading the response")
    ui.bullets(
        "answers: one entry per question, under the key you chose.",
        "noul: P(yes), from 0 to 1. Near 1 means yes, near 0 means no, 0.5 means undecided.",
        "confidence: how sure the model is of the side it leans to, whichever side that is.",
        "usage: tokens counted. Input tokens are what the quota and the price are based on.",
    )
    ui.bars((k, a["noul"], "P(yes)") for k, a in answers.items())

    ui.heading("P(yes) and confidence")
    ui.say("""
        For yes/no questions Google documents confidence as max(p, 1 - p). So a very low P(yes)
        should come with a HIGH confidence, because the model is sure the answer is no.
    """)
    for key, a in answers.items():
        want = max(a["noul"], 1 - a["noul"])
        ui.check(
            f"{key}: confidence = max({a['noul']:.4g}, {1 - a['noul']:.4g}) = {want:.4g}",
            f"confidence = {a['confidence']:.4g}",
            abs(want - a["confidence"]) < 0.01,
        )

    ui.heading("What to notice")
    p = answers["damaged"]["noul"]
    ui.check("damaged: P(yes) is above 0.5, because the text says so", f"P(yes) = {p:.3f}", p > 0.5)
    p = answers["sunday"]["noul"]
    ui.say(f"""
        The text never mentions a day, so `sunday` has no answer in it. The model still had to
        give a number: P(yes) = {p:.3f}. There is no "not stated" value for a yes/no question.
        Lesson 7 returns to this.
    """)
    out = usage["total_output_tokens"]
    ui.check("no text is generated, so output tokens are 0", f"{out} output tokens", out == 0)
    tokens = usage["total_input_tokens"]
    ui.say(f"""
        This call used {tokens} input tokens. On the free tier that is free. At the paid price
        ($0.10 per million) it would cost ${tokens * 0.10 / 1e6:.7f}.
        This repo caches answers, so repeating this lesson sends nothing and shows the same numbers.
    """)
