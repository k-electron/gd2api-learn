from . import _ui as ui

TITLE = "Many questions, one input: what it costs"
COST = "3 requests, ~2,000 tokens"

INPUT = (
    "Hello, I am writing about several parcels at once. Order 1007 came on Tuesday and is "
    "fine. The tracking page is confusing and I had to log in twice before it showed me "
    "anything. Your courier was friendly and left the box with my neighbour, as I asked. "
    "I may order again in spring. Could you tell me whether you plan to sell larger bowls? "
    "Many thanks for your help and have a good week."
)
MENTIONED = 1007
RPM, TPM, RPD = 200, 50_000, 10_000  # Google's free-tier limits
SIZES = (1, 10, 50)


def questions(n):
    """n questions of the same length, so tokens per question should be constant."""
    return {
        f"q{i}": {"type": "noul", "instructions": f"Does the message mention order number {i}?"}
        for i in range(1001, 1001 + n)
    }


def daily(tokens, n):
    """Most requests and decisions per day the free tier allows at this request size."""
    per_minute = min(RPM, TPM / tokens) if tokens else RPM
    requests = min(RPD, int(per_minute * 1440))
    return requests, requests * n


def run(client):
    ui.say("""
        One request can carry up to 1,000 questions about the same input. The input is sent
        once, so extra questions should cost only their own tokens. We measure that by sending
        the same input with 1, 10 and 50 questions.
    """)
    tokens = {}
    for n in SIZES:
        qs = questions(n)
        if n == 1:
            r = ui.ask(client, INPUT, qs, title="1 question")
        else:
            first, last = list(qs)[0], list(qs)[-1]
            shown = {"questions": {first: qs[first], f"... {n - 2} more like these ...": "", last: qs[last]}}
            r = ui.ask(client, INPUT, qs, title=f"{n} questions, shortened", request=shown, response=False)
            ui.show_json("usage", r["usage"])
        tokens[n] = r["usage"]["total_input_tokens"]
    ui.pause()

    ui.heading("Tokens per question")
    per_q = (tokens[50] - tokens[1]) / 49
    shared = tokens[1] - per_q
    ui.say(f"""
        From 1 to 50 questions the count went from {tokens[1]} to {tokens[50]}, so each extra
        question cost ({tokens[50]} - {tokens[1]}) / 49 = {per_q:.1f} tokens. The rest of the first
        request, {shared:.0f} tokens, is the shared part: the input plus any fixed overhead. We
        cannot separate those two from here.
    """)
    guess = shared + 10 * per_q
    ui.check(
        f"if cost is a straight line, 10 questions take {shared:.0f} + 10 x {per_q:.1f} = {guess:.0f} tokens",
        f"{tokens[10]} tokens",
        abs(tokens[10] - guess) <= max(2, 0.02 * guess),
    )
    separate = 50 * tokens[1]
    if tokens[50]:
        ui.say(f"""
            Sending those 50 questions one at a time would take about 50 x {tokens[1]} = {separate:,}
            tokens and 50 requests, against {tokens[50]:,} tokens and 1 request:
            {separate / tokens[50]:.1f} times the tokens.
        """)
    ui.pause()

    ui.heading("What the free tier allows")
    ui.say(f"""
        Limits: {RPM} requests per minute, {TPM:,} input tokens per minute, {RPD:,} requests per day.
        With the token counts just measured, sending non-stop all day:
    """)
    print(f"\n  {'questions':>9}  {'tokens':>7}  {'requests/day':>12}  {'decisions/day':>13}  {'limited by'}")
    for n in SIZES:
        requests, decisions = daily(tokens[n], n)
        limit = "requests per day" if requests == RPD else "tokens per minute"
        print(f"  {n:>9}  {tokens[n]:>7,}  {requests:>12,}  {decisions:>13,}  {limit}")
    ui.say("""
        We worked these out from the limits and have not tested sustained load. Google says capacity
        is not guaranteed, and this repo deliberately stops at 80% of each limit.
    """)

    ui.heading("What to notice")
    probs = {k: a["noul"] for k, a in r["answers"].items()}
    right = sum((p > 0.5) == (k == f"q{MENTIONED}") for k, p in probs.items())
    ui.check(
        f"of 50 questions, only order {MENTIONED} gets a yes",
        f"P(yes) for {MENTIONED} is {probs[f'q{MENTIONED}']:.3f}; {right} of 50 answers are right",
        right == 50,
    )
    ui.say("""
        We used order numbers because they make every question the same length. In real work, find
        exact strings and compare numbers in code, which is free and always right.
    """)
