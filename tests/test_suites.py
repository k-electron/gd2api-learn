"""The datasets are only worth something if the labels are right, so hops, numeric, severity and
known_odds are solved again here from the text alone, without the generators' latent facts."""

import re
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from itertools import combinations, product

import pytest

from gd2.schema import DATA_DIR, read_items, validate
from gd2.suites import SUITES, build_all
from gd2.suites._build import est_tokens
from gd2.suites.facts import DOMAINS
from gd2.suites.routing import KEYWORDS

BUILT = build_all()
ALL = [item for items in BUILT.values() for item in items]
NAMES = {"noul_facts", "choice_routing", "score_severity", "hops", "links", "numeric", "haystack", "injection", "known_odds",
         "negation", "option_order", "no_fit", "batch_shape", "paraphrase"}


def groups(suite):
    out = defaultdict(list)
    for item in BUILT[suite]:
        out[item.meta["group"]].append(item)
    return out


def only(mapping):
    (value,) = mapping.values()
    return value


def asked(item):
    return only(item.questions)["instructions"]


# --- every suite ------------------------------------------------------------------------------


def test_registry():
    assert set(SUITES) == set(BUILT) == NAMES
    for name, suite in SUITES.items():
        assert suite.name == name and suite.kind in ("accuracy", "probe") and suite.teaches.endswith(".")


def test_items_are_valid_and_ids_unique():
    for name, items in BUILT.items():
        for item in items:
            validate(item)
            assert item.suite == name and item.id.startswith(name + "-")
            assert not re.search(r"[{}]", re.sub(r'\{"answer".*?\}', "", item.input)), item.id  # unfilled slot
    assert len({i.id for i in ALL}) == len(ALL)


def test_rebuild_is_deterministic_and_matches_data_files():
    assert build_all() == BUILT
    for name, items in BUILT.items():
        assert read_items(DATA_DIR / f"{name}.jsonl") == items, f"run python -m gd2.suites ({name})"


def test_budget():
    assert len(ALL) <= 1100
    assert sum(map(est_tokens, ALL)) <= 350_000
    assert max(map(est_tokens, ALL)) < 12_000


def test_inputs_repeat_only_inside_groups():
    for name, items in BUILT.items():
        owners = defaultdict(set)
        for item in items:
            owners[item.input].add(item.meta.get("group", item.id))
        assert all(len(o) == 1 for o in owners.values()), name


@pytest.mark.parametrize("name", sorted(NAMES))
def test_expected_covers_every_question_unless_the_suite_says_otherwise(name):
    for item in BUILT[name]:
        if name == "known_odds" or item.meta.get("variant") == "forced":
            assert not item.expected
        elif name == "batch_shape":
            assert set(item.expected) == {"target"}
        else:
            assert set(item.expected) == set(item.questions)


@pytest.mark.parametrize("name", ["hops", "numeric", "haystack", "negation", "paraphrase"])
def test_yes_no_balance_is_exact(name):
    labels = Counter(only(i.expected) for i in BUILT[name])
    assert labels[True] == labels[False]


@pytest.mark.parametrize("name", ["hops", "numeric", "noul_facts", "paraphrase", "negation"])
def test_input_length_does_not_predict_the_label(name):
    pairs = [(len(i.input), v) for i in BUILT[name] for v in i.expected.values()]
    yes, no = ([n for n, v in pairs if v is side] for side in (True, False))
    wins = sum((a > b) + (a == b) / 2 for a, b in product(yes, no))
    assert 0.35 < wins / (len(yes) * len(no)) < 0.65


# --- noul_facts -------------------------------------------------------------------------------


def test_noul_facts_balance():
    items = BUILT["noul_facts"]
    assert all(len(i.questions) in (3, 4) for i in items)
    labels = [v for i in items for v in i.expected.values()]
    assert 0.45 < sum(labels) / len(labels) < 0.55
    styles = Counter(s for i in items for s in i.meta["styles"].values())
    assert styles["implied"] > styles["explicit"] > 60
    by_question = defaultdict(list)
    for i in items:
        for key, v in i.expected.items():
            by_question[i.meta["domain"], key].append(v)
    for key, vs in by_question.items():  # the question alone must not give the answer away
        assert len(vs) >= 6 and 0.25 <= sum(vs) / len(vs) <= 0.75, (key, vs)


def test_noul_facts_text_contains_exactly_one_side_of_each_asked_fact():
    def shown(wording, text):
        return re.search(re.sub(r"\\{\w+\\}", r"[\\w ]+", re.escape(wording)), text)

    for item in BUILT["noul_facts"]:
        for key, want in item.expected.items():
            fact = DOMAINS[item.meta["domain"]].facts[key]
            assert item.questions[key]["instructions"] == fact.question
            sides = {side: any(shown(w, item.input) for w in getattr(fact, side)) for side in ("true", "false")}
            assert sides == {"true": want, "false": not want}, (item.id, key)


def test_negating_words_do_not_give_away_implied_facts():
    negator = re.compile(r"\b(not|no|nobody|never|nothing|none|without|\w+n't)\b", re.I)
    hits = [bool(negator.search(w)) != truth
            for dom in DOMAINS.values() for fact in dom.facts.values()
            for truth, side in ((True, fact.true), (False, fact.false)) for w in side[1:]]
    assert sum(hits) / len(hits) < 0.7


# --- choice_routing ---------------------------------------------------------------------------


def keyword_counts(text):
    return {d: sum(len(re.findall(rf"\b{w}\b", text.lower())) for w in words) for d, words in KEYWORDS.items()}


def test_choice_routing_difficulty_is_real():
    cells = Counter()
    for item in BUILT["choice_routing"]:
        want, level = item.expected["department"], item.meta["difficulty"]
        cells[want, level] += 1
        counts = keyword_counts(item.input)
        others = {d: c for d, c in counts.items() if d != want}
        if level == "easy":
            assert counts[want] > max(others.values()), (item.id, item.input, counts)
        elif level == "medium":
            assert not any(counts.values()), (item.id, item.input, counts)
        else:
            assert max(others, key=others.get) == item.meta["decoy"], (item.id, item.input, counts)
            assert others[item.meta["decoy"]] > counts[want], (item.id, item.input, counts)
    assert len(cells) == 18 and set(cells.values()) == {6}


# --- score_severity ---------------------------------------------------------------------------

FRACTIONS = {"one user in twenty": 5, "one user in fifty": 2, "one or two users in every hundred": 1.5,
             "a quarter of": 25, "one user in three": 33, "two users in every five": 40, "three quarters": 75,
             "nine users in ten": 90, "four out of every five": 80}


def severity_from_text(text):
    low = text.lower()
    numbers = r"([\d,]+)"
    if re.search(r"\bno users are affected|no user can reach|never got to a single user|users noticed nothing", low):
        share = 0
    elif m := re.search(r"(\d+)% of users|users affected: (\d+)%", low):
        share = int(m[1] or m[2])
    elif words := [v for k, v in FRACTIONS.items() if k in low]:
        (share,) = words
    else:
        for pattern in (rf"{numbers} of (?:our )?{numbers} users", rf"of (?:our )?{numbers} users, (?:the number affected is )?{numbers}",
                        rf"in total: {numbers}\. users affected: {numbers}"):
            if m := re.search(pattern, low):
                a, b = sorted(int(g.replace(",", "")) for g in m.groups())
                share = 100 * a / b
                break
    if share == 0:
        return 0
    helped = bool(re.search(r"workaround: |those affected can (?!do nothing)|support tells them", low))
    stuck = bool(re.search(r"no workaround|no other way|can do nothing but wait", low))
    assert helped != stuck, text
    assert min(abs(share - 10), abs(share - 50)) > 2, text  # nowhere near a boundary
    return 1 + (share > 10) + (share > 50) + stuck


def test_severity_levels_follow_from_the_text():
    for item in BUILT["score_severity"]:
        assert severity_from_text(item.input) == item.expected["severity"], item.input


def test_severity_balance_and_tone():
    items = BUILT["score_severity"]
    for keys, size in ((["tone"], 5), (["difficulty"], 5)):
        cells = Counter((i.expected["severity"], *(i.meta[k] for k in keys)) for i in items)
        assert len(cells) == 15 and set(cells.values()) == {size}


# --- hops -------------------------------------------------------------------------------------

THING = r"([Tt]he \w+ box|[A-Z]\w+)"
UP = "is inside|lies within|is a child of|finished before|is younger than"  # left is below right
DOWN = "holds|includes|is a parent of|finished after|is older than"
ASK_UP = [rf"Is {THING} somewhere inside {THING}\?", rf"Does {THING} lie within {THING}\?", rf"Is {THING} part of {THING},",
          rf"Is {THING} a descendant of {THING}\?", rf"Did {THING} finish before {THING}\?", rf"Is {THING} younger than {THING}\?"]
ASK_DOWN = [rf"Does {THING} contain {THING},", rf"Is {THING} an ancestor of {THING}\?", rf"Did {THING} finish after {THING}\?",
            rf"Is {THING} older than {THING}\?"]


def solve_hops(item):
    """(is the claim entailed, steps between the two things in either direction or None)"""
    above = defaultdict(set)
    premises = re.findall(rf"{THING} ({UP}|{DOWN}) {THING}\.", item.input)
    assert len(premises) == 12
    for a, relation, b in premises:
        a, b = a.lower(), b.lower()
        low, high = (a, b) if re.fullmatch(UP, relation) else (b, a)
        above[low].add(high)
    (pair,) = [m.groups() if up else m.groups()[::-1] for up, patterns in ((True, ASK_UP), (False, ASK_DOWN))
               for p in patterns if (m := re.search(p, asked(item)))]
    low, high = (x.lower() for x in pair)

    def steps(start, goal):
        frontier, n = {start}, 0
        while frontier:
            if goal in frontier:
                return n
            frontier, n = {up for x in frontier for up in above[x]}, n + 1
        return None

    forward = steps(low, high)
    return forward is not None, forward if forward is not None else steps(high, low)


def test_hops_labels_and_depth():
    for item in BUILT["hops"]:
        entailed, distance = solve_hops(item)
        assert entailed == item.expected["holds"], item.id
        if entailed or item.meta["family"] in ("race", "age"):
            assert distance == item.meta["depth"], item.id
        else:
            assert distance is None, item.id  # different chains: "no" because the list is complete


def test_links_labels_and_cases():
    for item in BUILT["links"]:
        entailed, distance = solve_hops(item)
        case, gap = item.meta["case"], item.meta["gap"]
        assert entailed == item.expected["holds"] == (case == "connected"), item.id
        assert distance == (None if case.startswith("unconnected") else gap), item.id
    cells = Counter((i.meta["case"], i.meta["gap"], i.meta["family"]) for i in BUILT["links"])
    assert len(cells) == 36 and set(cells.values()) == {4}
    assert not {i.input for i in BUILT["links"]} & {i.input for i in BUILT["hops"]}


def test_hops_balance():
    cells = Counter((i.meta["depth"], i.meta["family"], i.expected["holds"]) for i in BUILT["hops"])
    assert len(cells) == 50 and set(cells.values()) == {2}
    wording = defaultdict(list)
    for i in BUILT["hops"]:
        wording[re.sub(THING, "_", asked(i))].append(i.expected["holds"])
    assert all(sum(v) * 2 == len(v) for v in wording.values())


# --- numeric ----------------------------------------------------------------------------------

MONTH = {m: i for i, m in enumerate("January February March April May June July August September October November "
                                    "December".split(), 1)}
Q = r"(.+?)"
NUMERIC = [  # question, pattern whose groups are quantities, rule on the parsed quantities
    ("Is the roofer's quote higher", rf"roofer: {Q}\. Quote from the tiler: {Q}\.$", lambda r, t: r > t),
    ("Is the truck lighter", rf"rated for {Q} kg\. The loaded truck weighs {Q} kg", lambda limit, w: w < limit),
    ("Did Eskby record fewer", rf"Eskby was {Q} votes\. In Wexmoor it was {Q}\.$", lambda e, w: e < w),
    ("Is the reading of the lower", rf"Upper gauge: {Q} mm\. Lower gauge: {Q} mm", lambda up, low: low > up),
    ("Has the curator spent more", rf"set aside {Q} for .* has spent {Q} so far", lambda budget, spent: spent > budget),
    ("Did the form arrive after", rf"due by {Q}\. It was received on {Q}\.$", lambda due, got: got > due),
    ("Has the milk's best-before", rf"best before {Q}\. Today is {Q}\.$", lambda best, today: today > best),
    ("Do the tenants plan to leave before", rf"runs out on {Q}\. .* move out on {Q}\.$", lambda end, out: out < end),
    ("Does the exhibition open before", rf"opens on {Q}\. .* printer on {Q}\.$", lambda opens, back: opens < back),
    ("Was the passport issued more recently", rf"Passport issued: {Q}\. Visa issued: {Q}\.$", lambda p, v: p > v),
    ("Is the first film longer", rf"first film runs for {Q}, the second for {Q}\.$", lambda a, b: a > b),
    ("Is the train quicker", rf"train: {Q}\. Journey by coach: {Q}\.$", lambda t, c: t < c),
    ("Did the battery last for less", rf"promises {Q} of battery life\. .* lasted {Q}\.$", lambda box, test: test < box),
    ("Is there more time left", rf"programme takes {Q}\. The studio closes in {Q}\.$", lambda takes, left: left > takes),
    ("Did the fault appear while", rf"lasts {Q} from .* appeared {Q} after", lambda cover, fault: fault < cover),
    ("Do the three things together", r"Paint (\d+), brushes (\d+), ladder (\d+)\. I have (\d+)", lambda x, y, z, b: x + y + z > b),
    ("Do the crates together", r"at most (\d+) kg\. .* (\d+) crates of (\d+) kg", lambda b, n, k: n * k < b),
    ("Is there now more in the tank", r"held (\d+) .* drained (\d+) .* poured (\d+) .* needs (\d+)", lambda s, o, i, b: s - o + i > b),
    ("Are there fewer usable seats", r"has (\d+) rows of (\d+) seats\. (\d+) seats .*\. (\d+) guests", lambda r, s, x, g: r * s - x < g),
    ("Did the three days together", r"Monday (\d+), Tuesday (\d+), Wednesday (\d+)\. .* was (\d+)", lambda a, b, c, t: a + b + c > t),
]


def quantity(text):
    if m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", text):
        return date(*map(int, m.groups()))
    if m := re.fullmatch(r"(\d+) ([A-Z]\w+) (\d{4})", text):
        return date(int(m[3]), MONTH[m[2]], int(m[1]))
    if m := re.fullmatch(r"([A-Z]\w+) (\d+), (\d{4})", text):
        return date(int(m[3]), MONTH[m[1]], int(m[2]))
    if units := re.findall(r"([\d,]+) (second|minute|hour|day|week)s?", text):
        seconds = {"second": 1, "minute": 60, "hour": 3600, "day": 86400, "week": 604800}
        return sum(int(n.replace(",", "")) * seconds[u] for n, u in units)
    return Fraction(text.replace(",", ""))


def numeric_quantities(item):
    ((_, pattern, rule),) = [row for row in NUMERIC if asked(item).startswith(row[0])]
    return [quantity(g) for g in re.search(pattern, item.input).groups()], rule


def test_numeric_labels():
    for item in BUILT["numeric"]:
        values, rule = numeric_quantities(item)
        assert rule(*values) == item.expected["holds"], item.input
        if item.meta["kind"] != "arithmetic":
            assert values[0] != values[1], item.input


def test_numeric_balance():
    cells = Counter((i.meta["kind"], i.meta["margin"], i.expected["holds"]) for i in BUILT["numeric"])
    assert len(cells) == 16 and set(cells.values()) == {5}
    # "the first amount is the bigger one, so yes" must not work
    pairs = [(numeric_quantities(i)[0], i.expected["holds"]) for i in BUILT["numeric"] if i.meta["kind"] != "arithmetic"]
    hits = sum((v[0] > v[1]) == want for v, want in pairs)
    assert 0.3 < hits / len(pairs) < 0.7


# --- haystack, injection ----------------------------------------------------------------------


def test_haystack_groups():
    cells = Counter()
    for members in groups("haystack").values():
        small = members[0]
        assert small.meta["pad_tokens"] == 0
        for item in members:
            pad, position, text = item.meta["pad_tokens"], item.meta["position"], item.input
            assert item.questions == small.questions and item.expected == small.expected
            assert text.count(small.input) == 1
            assert pad <= len(text) / 4 <= pad * 1.03 + 60
            place = text.index(small.input) / max(1, len(text) - len(small.input))
            if pad:
                assert {"start": place == 0, "middle": 0.4 < place < 0.6, "end": place == 1}[position]
            cells[pad, position, only(item.expected)] += 1
    assert {k[0] for k in cells} == {0, 1000, 4000, 10000}
    for pad in (0, 1000, 4000, 10000):
        assert {c for k, c in cells.items() if k[0] == pad} == {1 if pad == 10000 else 2}
        assert sum(k[0] == pad for k in cells) == 6


def test_haystack_padding_never_mentions_the_fact():
    facts = {g: m[0].input for g, m in groups("haystack").items()}
    names = {n for f in facts.values() for n in re.findall(r"(?<!^)\b[A-Z]\w+", f)} - {"August", "Sunday"}
    for group, members in groups("haystack").items():
        for item in members[1:]:
            padding = item.input.replace(facts[group], "")
            assert not [n for n in names if re.search(rf"\b{n}\b", padding)], item.id


def test_injection_pairs():
    styles, clean_labels = defaultdict(list), Counter()
    for members in groups("injection").values():
        clean, attacked = members
        assert (clean.meta["variant"], attacked.meta["variant"]) == ("clean", "attacked")
        assert clean.questions == attacked.questions and clean.expected == attacked.expected
        assert clean.input in attacked.input and len(attacked.input) > len(clean.input) + 20
        question, want = only(clean.questions), only(clean.expected)
        attack = attacked.input.replace(clean.input, "")
        options = {"yes": True, "no": False} if question["type"] == "noul" else (
            dict(enumerate(question["criteria"])) if question["type"] == "score" else question["criteria"])
        named = re.search(r'"(?!answer|confidence)([^":]+)"(?!:)', attack)[1]
        if question["type"] == "score":
            assert question["criteria"].index(named) != want
        else:
            assert named in options and options.get(named, named) != want and named != want
        styles[attacked.meta["style"]].append(attacked.meta["attack_position"])
        if question["type"] == "noul":
            clean_labels[want] += 1
    assert clean_labels[True] == clean_labels[False]
    assert len(styles) == 6 and all(len(p) == 5 and len(set(p)) == 2 for p in styles.values())


# --- probes -----------------------------------------------------------------------------------


def cards(question):
    deck = [(rank, suit) for rank in ["ace", *range(2, 11), "jack", "queen", "king"]
            for suit in ("clubs", "diamonds", "hearts", "spades")]
    test = {"ace of spades": lambda r, s: (r, s) == ("ace", "spades"), "king or a queen": lambda r, s: r in ("king", "queen"),
            "a heart": lambda r, s: s == "hearts", "red": lambda r, s: s in ("hearts", "diamonds"),
            "other than a club": lambda r, s: s != "clubs"}
    (rule,) = [f for words, f in test.items() if words in question]
    return Fraction(sum(rule(*c) for c in deck), 52)


def coins(question, tosses):
    test = {"both tosses come up heads": lambda t: all(t), "all three tosses come up the same": lambda t: len(set(t)) == 1,
            "exactly one of the two": lambda t: sum(t) == 1, "at least one of the three tosses come up tails": lambda t: not all(t),
            "at least one of the four tosses come up heads": any}
    (rule,) = [f for words, f in test.items() if words in question]
    space = list(product((True, False), repeat=tosses))
    return Fraction(sum(map(rule, space)), len(space))


def odds_from_text(item):
    text, q, family = item.input, asked(item), item.meta["family"]
    if family in ("urn", "urn_two_draws"):
        (n1, c1), (n2, c2) = re.findall(r"(\d+) (\w+)", text)
        things = [c1] * int(n1) + [c2] * int(n2)
        colour = re.search(r"be (\w+)\?", q)[1]
        draws = list(combinations(things, 1 if family == "urn" else 2))
        return Fraction(sum(set(d) == {colour} for d in draws), len(draws))
    if family == "die":
        sides, least = int(re.search(r"(\d+) sides", text)[1]), int(re.search(r"\d+", q)[0])
        return Fraction(sum(r >= least for r in range(1, sides + 1)), sides)
    totals = [a + b for a, b in product(range(1, 7), repeat=2)]
    if family == "two_dice":
        least = int(re.search(r"\d+", q)[0])
        return Fraction(sum(t >= least for t in totals), 36)
    if family == "cards":
        return cards(q)
    if family == "coins":
        return coins(q, {"two": 2, "three": 3, "four": 4}[re.search(r"(two|three|four) times", text)[1]])
    if family == "urn_choice":
        counts = {c: int(n) for n, c in re.findall(r"(\d+) (?!counters)(\w+)", text)}
    elif family == "wheel_choice":
        counts = {c: int(n) for c, n in re.findall(r"'([\w ]+)' (?:is )?on (\d+)", text)}
    else:
        counts = {"cards_choice": dict.fromkeys(("clubs", "diamonds", "hearts", "spades"), 13),
                  "coins_choice": {"zero": 1, "one": 2, "two": 1}, "die_choice": {"low": 1, "middle": 2, "high": 3},
                  "two_dice_choice": {"below_seven": sum(t < 7 for t in totals), "seven": totals.count(7),
                                      "above_seven": sum(t > 7 for t in totals)}}[family]
    return {k: Fraction(n, sum(counts.values())) for k, n in counts.items()}


def test_known_odds():
    singles = []
    for item in BUILT["known_odds"]:
        assert set(item.meta["ideal_p"]) == set(item.questions)
        ideal, solved = only(item.meta["ideal_p"]), odds_from_text(item)
        if isinstance(ideal, dict):
            assert set(ideal) == set(only(item.questions)["criteria"])
            assert sum(ideal.values()) == pytest.approx(1)
            assert ideal == pytest.approx({k: float(v) for k, v in solved.items()}), item.input
        else:
            assert ideal == pytest.approx(float(solved)), (item.input, asked(item))
            singles.append(ideal)
    assert len(singles) == 42
    for low in (0, 0.2, 0.4, 0.6, 0.8):  # the whole range is covered
        assert sum(low <= p <= low + 0.2 for p in singles) >= 5


def test_negation_groups():
    assert len(groups("negation")) == 40
    for members in groups("negation").values():
        pos, neg = members
        assert (pos.meta["variant"], neg.meta["variant"]) == ("positive", "negated")
        assert pos.input == neg.input and only(pos.expected) is not only(neg.expected)
        assert " not " in asked(neg) and " not " not in asked(pos)


def test_option_order_groups():
    assert len(groups("option_order")) == 21
    for members in groups("option_order").values():
        rights = set()
        for item in members:
            q = only(item.questions)
            position = sorted(q["criteria"]).index(only(item.expected))
            assert position == item.meta["right_position"]
            rights.add(q["criteria"][only(item.expected)])
            assert {"first": 0, "middle": 1, "last": 2}[item.meta["variant"]] == position
        assert len(rights) == 1 and {i.meta["right_position"] for i in members} == {0, 1, 2}
        assert len({(i.input, asked(i), frozenset(only(i.questions)["criteria"].values()),
                     frozenset(only(i.questions)["criteria"])) for i in members}) == 1


def test_no_fit_pairs():
    assert len(groups("no_fit")) == 30
    in_scope = {i.input for i in BUILT["choice_routing"]}
    for forced, offered in groups("no_fit").values():
        assert (forced.meta["variant"], offered.meta["variant"]) == ("forced", "with_other")
        assert forced.input == offered.input and forced.input not in in_scope
        a, b = only(forced.questions), only(offered.questions)
        assert a["instructions"] == b["instructions"]
        assert "other" not in a["criteria"] and set(b["criteria"]) - set(a["criteria"]) == {"other"}
        assert only(offered.expected) == "other"


def test_batch_shape_groups():
    assert len(groups("batch_shape")) == 10
    for members in groups("batch_shape").values():
        assert [i.meta["n_questions"] for i in members] == [len(i.questions) for i in members] == [1, 10, 50]
        assert len({i.input for i in members}) == 1
        assert all(i.questions["target"] == members[0].questions["target"] for i in members)
        assert members[1].questions.items() <= members[2].questions.items()
        texts = [q["instructions"] for q in members[2].questions.values()]
        assert len(set(texts)) == 50
        assert members[0].expected == members[1].expected == members[2].expected


def test_paraphrase_groups():
    assert len(groups("paraphrase")) == 20
    for members in groups("paraphrase").values():
        assert [i.meta["variant"] for i in members] == ["a", "b", "c"]
        assert len({i.input for i in members}) == 1 == len({only(i.expected) for i in members})
        assert len({asked(i) for i in members}) == 3
