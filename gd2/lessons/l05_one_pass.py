import random

from . import _ui as ui

TITLE = "One pass, no thinking"
COST = "2 requests, ~1,800 tokens"

BOXES = ("black", "blue", "green", "orange", "pink", "red", "white", "yellow")
DEPTHS = (1, 3, 5)


def puzzle(seed):
    """Boxes linked in one ring by their notes. Returns input, questions, true answers."""
    rng = random.Random(seed)
    ring = rng.sample(BOXES, len(BOXES))
    nxt = {box: ring[(i + 1) % len(ring)] for i, box in enumerate(ring)}
    text = " ".join(f"The note in the {b} box says {nxt[b]}." for b in rng.sample(BOXES, len(BOXES)))
    questions, truth = {}, {}
    for depth in DEPTHS:
        for start in rng.sample(BOXES, 3):
            end = start
            for _ in range(depth):
                end = nxt[end]
            key = f"{start}_{depth}"
            steps = "1 step" if depth == 1 else f"{depth} steps"
            questions[key] = {
                "type": "choice",
                "instructions": f"One step is: read the note in a box, then go to the box it names. "
                f"Start at the {start} box and take {steps}. Which box are you at?",
                "criteria": {b: "" for b in BOXES},
            }
            truth[key] = end
    return text, questions, truth


def run(client):
    ui.say("""
        A chat model writes one token at a time, and each token it writes is read back in before
        the next. That gives it a scratchpad: it can work out step 1, write it down, and use it for
        step 2.

        Google says this model instead makes one forward ("prefill") pass: it reads the input and
        question once and scores the allowed answers. It generates no text, so it has no
        scratchpad. Whatever reasoning happens must fit inside that single pass.

        Google says little more about the inside. The architecture, size, training data and
        calibration method are not disclosed, so nobody outside can tell you how the pass works.
    """)
    ui.heading("Experiment: follow the notes")
    ui.say("""
        Eight boxes each hold a note naming another box. We ask where you end up after 1, 3 or 5
        steps. The task is the same each time; only the number of steps chained together changes.
        Code computes the right answers. Guessing would score 1 in 8.
    """)
    by_depth = {d: [] for d in DEPTHS}
    for seed in (1, 2):
        text, questions, truth = puzzle(seed)
        if seed == 1:
            keys = list(questions)
            shown = {"input": text, "questions": {keys[0]: questions[keys[0]]}}
            ui.say(f"Request 1 has {len(keys)} questions. Here are the input and the first question:")
            ui.show_json("Request (part)", shown)
        else:
            ui.show_json("Request 2: same kind of questions, new notes", {"input": text})
        answers = ui.ask(client, text, questions, request=None, response=False)["answers"]
        first = next(iter(questions))
        if seed == 1:
            ui.show_json(f"Response (part): {first}", answers[first])
        for key, right in truth.items():
            a = answers[key]
            by_depth[int(key.rsplit("_", 1)[1])].append((a["choice"] == right, a["probabilities"][right]))
    ui.pause()

    ui.heading("Results")
    n = len(by_depth[1])
    avg = {d: ui.mean(p for _, p in rows) for d, rows in by_depth.items()}
    ui.say("The bar is the average probability given to the right box:")
    ui.bars(
        (f"{d} step{'s' if d > 1 else ' '}", avg[d], f"{sum(ok for ok, _ in by_depth[d])} of {n} right") for d in DEPTHS
    )
    ui.check(
        "(ours, not Google's) with no scratchpad, 5 steps are harder than 1",
        f"probability on the right box: {avg[1]:.3f} at 1 step, {avg[5]:.3f} at 5 steps",
        ui.compare(avg[1], avg[5]),
    )

    ui.heading("What to notice")
    ui.bullets(
        f"""With only {n} questions per depth this is just a demonstration, and another set of notes could
        look different. The `hops` suite in `gd2 eval` asks more.""",
        """If a result does fall with depth, that fits the single-pass explanation but does not
        prove it. We see only inputs and outputs.""",
        """In practice, do multi-step work in code: ask for each fact as its own question, then
        combine the answers yourself.""",
    )
