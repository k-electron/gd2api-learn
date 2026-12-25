"""score_severity: incident reports graded by share of users affected and whether a workaround exists.

Level = band (under 10%, 10-50%, over 50%) + 1, plus 1 more without a workaround; 0 if nobody is affected.
Tone is varied independently of the level, so an alarmed report is no more severe than a calm one.
"""

from __future__ import annotations

from ..schema import Item
from ._build import number, score, seeded

QUESTION = ("How severe is this incident? Go only by how many users are affected and whether they have a workaround, "
            "not by the tone of the report.")
LEVELS = [
    "No users are affected, whatever else is wrong.",
    "Fewer than 10% of users are affected, and they have a workaround.",
    "Either fewer than 10% of users are affected and they have no workaround, or 10% to 50% are affected and they "
    "have a workaround.",
    "Either 10% to 50% of users are affected and they have no workaround, or more than 50% are affected and they "
    "have a workaround.",
    "More than 50% of users are affected, and they have no workaround.",
]
# level -> the (band, has workaround) combinations that produce it
ROUTES = {1: [(0, True)], 2: [(0, False), (1, True)], 3: [(1, False), (2, True)], 4: [(2, False)]}

INCIDENTS = (  # symptom, what a workaround would be
    ("The checkout page stays blank after the address step", "place the order by phone"),
    ("PDF export produces empty files", "export to a spreadsheet and print that"),
    ("Push alerts arrive hours late", "switch on text message alerts, which arrive at once"),
    ("Searching by surname returns nothing", "search by customer number"),
    ("Photos fail to upload from the app", "upload them through the website"),
    ("Calendar sync drops every second entry", "import the calendar file by hand"),
    ("The map view does not load", "use the list view, which shows the same places"),
    ("Invoices show the wrong currency symbol", "download the corrected copy from the archive page"),
    ("Voice notes cut off after ten seconds", "record in another app and attach the file"),
    ("Saved drafts vanish on closing the editor", "keep drafts in the shared folder"),
    ("The booking form rejects valid postcodes", "leave the postcode empty and type it in the notes box"),
    ("Dark mode turns all text invisible", "switch to light mode"),
    ("Weekly summary emails are not going out", "open the same summary on the dashboard"),
    ("The barcode scanner no longer reads labels", "type in the number under the barcode"),
    ("Video calls lose sound after a minute", "dial in by telephone for the sound"),
)
WORDS = (
    ("About one user in twenty is affected.", "It hits roughly one user in fifty.",
     "Only one or two users in every hundred run into it."),
    ("About a quarter of users are affected.", "Roughly one user in three is hit.",
     "Around two users in every five run into it."),
    ("About three quarters of users are affected.", "Nine users in ten are hit.",
     "Four out of every five users run into it."),
)
NOBODY = {
    "easy": ("No users are affected.", "0% of users are affected."),
    "medium": ("It happens only on our internal test system, which no user can reach.",
               "We caught it before release, so it never got to a single user.",
               "The standby system took over at once and users noticed nothing."),
    "hard": ("0 of 18,400 users are affected.", "Of our 6,250 users, the number affected is 0."),
}
HAS_WORKAROUND = ("Workaround: {w}.", "Until it is fixed, those affected can {w}.",
                  "Support tells them to {w}, and that does the job.")
NO_WORKAROUND = ("There is no workaround.", "We have found no other way for them to get this done.",
                 "Those affected can do nothing but wait for the fix.")
TONES = {
    "alarmed": ("This is a disaster! Drop everything!", "Everyone is panicking here, please help NOW!!",
                "I have never seen anything this bad.", "The phones won't stop and the boss is furious!"),
    "calm": ("Just noting it for the log.", "No drama, we'll get to it.", "Sharing for information.",
             "Nothing to lose sleep over."),
    "neutral": ("First reported at 09:40 by the night team.", "Ticket opened by the duty engineer.",
                "Load on the main server is at 71%.", "Two engineers are looking at it."),
}


def _share(rng, band: int, difficulty: str) -> str:
    if difficulty == "medium":
        return rng.choice(WORDS[band])
    percent = rng.randint(*((2, 7), (14, 44), (58, 96))[band])
    if difficulty == "easy":
        return rng.choice(("{p}% of users are affected.", "Share of users affected: {p}%.",
                           "It affects {p}% of users.")).format(p=percent)
    total = rng.choice((2400, 3750, 5200, 8600, 12500, 18400, 31000))
    hit = total * percent // 100 + rng.randint(1, 9)
    return rng.choice(("{h:,} of our {t:,} users are affected.", "Out of {t:,} users, {h:,} are affected.",
                       "Users in total: {t:,}. Users affected: {h:,}.")).format(h=hit, t=total)


def score_severity() -> list[Item]:
    """75 reports: every symptom appears once at each of the 5 levels."""
    rng = seeded("score_severity")
    items = []
    for level in range(5):
        tones = list(TONES) * 5
        rng.shuffle(tones)
        for n, (symptom, workaround) in enumerate(INCIDENTS):
            difficulty = ("easy", "medium", "hard")[(n + level) % 3]
            if level == 0:
                band, has_workaround = None, bool(n % 2)
                share = NOBODY[difficulty][n // 3 % len(NOBODY[difficulty])]
            else:
                band, has_workaround = ROUTES[level][n % len(ROUTES[level])]
                share = _share(rng, band, difficulty)
            lines = [share, rng.choice(TONES[tones[n]])]
            # With nobody affected, "those affected" would make no sense, so only the plain wordings are used.
            wordings = HAS_WORKAROUND if has_workaround else NO_WORKAROUND
            lines.append(rng.choice(wordings if level else wordings[:1]).format(w=workaround))
            if rng.random() < 0.5:
                lines.reverse()
            if lines[0].startswith(("Those", "Support tells", "Until", "We have found", "It h")):
                lines[0], lines[1] = lines[1], lines[0]
            items.append(Item("", "score_severity", " ".join([symptom + ".", *lines]),
                              {"severity": score(QUESTION, LEVELS)}, {"severity": level},
                              {"difficulty": difficulty, "tone": tones[n], "band": band,
                               "workaround": has_workaround}))
    rng.shuffle(items)
    return number(items)
