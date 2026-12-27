from . import _ui as ui

TITLE = "Errors: five requests that should fail"
COST = "5 requests (we count failures too), ~400 tokens if none are rejected"

INPUT = "The mug arrived cracked."
BAD = [
    (
        "a choice with one option",
        "choice needs 2 to 255 options.",
        {"queue": {"type": "choice", "instructions": "Which queue?", "criteria": {"billing": "Payments."}}},
    ),
    (
        "a score with an empty level",
        "option descriptions may be empty in a choice, but not in a score.",
        {"anger": {"type": "score", "instructions": "How upset is the customer?", "criteria": ["Calm", "", "Furious"]}},
    ),
    (
        "noul criteria named true/false",
        "the names are true_description and false_description. This is an easy slip.",
        {
            "damaged": {
                "type": "noul",
                "instructions": "Did it arrive damaged?",
                "criteria": {"true": "It is broken.", "false": "It is intact."},
            }
        },
    ),
    (
        "a question key with a space",
        "keys may use letters, digits, _ and -, up to 64 characters.",
        {"is damaged": {"type": "noul", "instructions": "Did it arrive damaged?"}},
    ),
    (
        "a type that does not exist",
        "yes/no questions are called noul, not boolean.",
        {"damaged": {"type": "boolean", "instructions": "Did it arrive damaged?"}},
    ),
]


def attempt(client, questions):
    """Return (status, message), or (200, None) if the server accepted the request."""
    try:
        response = client.decide(INPUT, questions)
    except Exception as e:  # any client's API error: recognised by its .status
        if not isinstance(getattr(e, "status", None), int):
            raise
        return e.status, str(e)
    ui.show_json("Accepted. Response", response)
    return 200, None


def run(client):
    ui.say("""
        Each request below breaks one documented rule. Google says such requests get HTTP status
        400. We print whatever the server really says, so you will recognise it later.
    """)
    results = []
    for title, rule, questions in BAD:
        ui.heading(title[0].upper() + title[1:])
        ui.say(f"The rule: {rule}")
        ui.show_json("Request", ui.request_body(client, INPUT, questions))
        status, message = attempt(client, questions)
        if message is not None:
            ui.say(f"Status {status}. The message: {message}")
        results.append((title, status))
        ui.pause()

    ui.heading("What to notice")
    print()
    for title, status in results:
        print(f"  {status}  {title}")
    rejected = sum(s == 400 for _, s in results)
    ui.check(
        f"all {len(results)} requests are rejected with status 400",
        f"{rejected} of {len(results)} were",
        rejected == len(results),
    )
    if any(s == 200 for _, s in results):
        ui.say("""
            It is worse when a bad request is accepted, because a mistake the server does not report
            can quietly change your results. Check those requests in your own code.
        """)
    other = sorted({s for _, s in results} - {200, 400})
    if other:
        ui.say(f"""
            Status {', '.join(map(str, other))} says nothing about the request itself. 429 means a
            rate limit, 5xx means trouble at the server, and 0 means no reply arrived. Run the lesson again later.
        """)
    ui.bullets(
        """A 400 will fail again unchanged, so never retry it. A 429 or 5xx may pass later: wait,
        then retry.""",
        """Assume failed calls count toward Google's quota. This repo's limiter counts every attempt,
        so a loop that retries a bad request would burn the daily allowance.""",
        """400 is also the status for a bad API key and for input blocked by a safety filter. In the
        safety case, error.code says so (for example `safety` or `blocklist`).""",
    )
