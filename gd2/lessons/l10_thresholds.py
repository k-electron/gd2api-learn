from . import _ui as ui

TITLE = "From probability to decision"
COST = "5 requests, ~500 tokens"

QUESTIONS = {
    "hazard": {
        "type": "noul",
        "instructions": "Does the message describe a safety hazard?",
        "criteria": {
            "true_description": "The product could injure someone or start a fire.",
            "false_description": "The product is safe, even if it is slow, ugly or broken.",
        },
    }
}
MESSAGES = [
    "The kettle sparked and burned my hand.",
    "The kettle smells of hot plastic when I use it.",
    "The cord feels warm after an hour. Is that normal?",
    "The kettle is slower than my old one.",
    "It boils fast and looks lovely.",
]
# action: (cost of acting on a harmless message, cost of missing a real hazard)
POLICIES = {
    "ask a person to look": (5, 95),
    "halt all sales": (90, 10),
}


def threshold(cost_fp, cost_fn):
    return cost_fp / (cost_fp + cost_fn)


def run(client):
    ui.say("""
        The API gives you a probability. Your program needs a yes or no, so you must choose a
        threshold. 0.5 is right only when both kinds of mistake cost the same.
    """)
    probs = []
    for i, text in enumerate(MESSAGES):
        r = ui.ask(
            client, text, QUESTIONS, title=f"message {i + 1}",
            request="full" if i == 0 else {"input": text}, response=i == 0,
        )
        probs.append(r["answers"]["hazard"]["noul"])
    ui.bars((f"message {i + 1}", p, "P(hazard)") for i, p in enumerate(probs))
    ui.pause()

    ui.heading("Where the threshold comes from")
    ui.say("""
        Let C_fp be the cost of acting when there is no hazard, and C_fn the cost of not acting
        when there is one. Acting costs (1 - p) x C_fp on average. Not acting costs p x C_fn. Act
        when acting is cheaper, which works out as:
    """)
    print("\n  act when p > t, where t = C_fp / (C_fp + C_fn)")
    ui.say("The same probabilities, with two actions (the costs are our invention):")
    decisions = {}
    print()
    for action, (fp, fn) in POLICIES.items():
        t = threshold(fp, fn)
        decisions[action] = [p > t for p in probs]
        print(f"  {action:<21} C_fp {fp:>2}, C_fn {fn:>2}   t = {fp}/{fp + fn} = {t:.2f}")
    names = list(POLICIES)
    print(f"\n  {'':<10} {'P(hazard)':>9}  " + "  ".join(f"{n:<20}" for n in ["at 0.5", *names]).rstrip())
    for i, p in enumerate(probs):
        cells = [p > 0.5, *(decisions[n][i] for n in names)]
        row = "  ".join(f"{'ACT' if c else '-':<20}" for c in cells).rstrip()
        print(f"  message {i + 1:<2} {p:>9.3f}  {row}")
    ui.pause()

    ui.heading("What to notice")
    differ = [str(i + 1) for i, (a, b) in enumerate(zip(*decisions.values())) if a != b]
    if differ:
        ui.say(f"""
            The two actions disagree on message{'s' if len(differ) > 1 else ''} {', '.join(differ)}. The model said the same thing
            both times; only the cost of being wrong changed.
        """)
    else:
        ui.say("""
            The two actions agree on every message, because no probability fell between the two
            thresholds. Thresholds matter only for the messages the model is unsure about.
        """)
    i = min(range(len(probs)), key=lambda k: abs(probs[k] - 0.5))
    fp, fn = POLICIES[names[0]]
    ui.say(f"""
        Worked example, the message closest to 0.5 (message {i + 1}, p = {probs[i]:.3f}), action
        "{names[0]}": acting costs {1 - probs[i]:.3f} x {fp} = {(1 - probs[i]) * fp:.2f}, not acting costs
        {probs[i]:.3f} x {fn} = {probs[i] * fn:.2f}.
    """)

    ui.heading("The catch: calibration")
    ui.say("""
        The formula is only as good as the probabilities. It assumes that of all messages scored
        0.1, about 10% really are hazards. Google says the model is calibrated. Nothing in this
        lesson tests that: these are five messages, and the middle ones have no agreed answer.
    """)
    ui.bullets(
        """To see whether calibration held on this repo's synthetic data, run `gd2 eval` and read
        report.md in the run's folder under runs/.""",
        """Good calibration there does not promise it on your data. Label a sample of your own and
        check, especially near your threshold.""",
        """Google says thresholds must be tuned again when moving from Decision 1. Expect the same
        whenever the model or your wording changes.""",
    )
