import dataclasses
import json
import math
import random
import re
from collections import Counter
from datetime import datetime, timedelta

import pytest

from gd2 import metrics as m
from gd2.schema import Item, Result, write_jsonl
from gd2.shop import baselines, score
from gd2.shop.score import CEILING, Case, Report, load_cases, pair_test, write_shop_report

NOUL = {"type": "noul", "instructions": "?"}
RISK = {"type": "score", "instructions": "?", "criteria": list("abcde")}
GENDER = {"type": "choice", "instructions": "?", "criteria": {"woman": "w", "man": "m"}}
CATEGORIES = ("Books", "Shoes", "Garden", "Pets")
META = {"model": "test-model", "mock": False, "requests_sent": 9, "input_tokens": 1234}


# --- a small world ----------------------------------------------------------------------------


def dump(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def product(category, i):
    return {"sku": f"{category[:4].upper()}-SUBC-BRND-{i:04d}", "title": f"{category} {i}", "brand": "Brnd",
            "category": category, "subcategory": f"{category}-{i % 2}", "price": 20.0 + i, "listed_on": "2020-01-01", "predecessor_sku": None, "discontinued_on": None,
            "attributes": {"sizes": ["38", "39", "40"]} if category == "Shoes" else {}}


def order_line(p, size=None, **more):
    sku = p["sku"] + (f"-{size}" if size else "")
    return {"sku": sku, "size": size, "qty": 1, "unit_price": p["price"], "discount_pct": 0} | more


def month(p, name, sold, back):
    """A month of background sales; `back` maps the month of return to units."""
    return {"sku": p["sku"], "month": name, "units_sold": sold, "units_returned": sum(back.values()),
            "reasons": {"changed_mind": sum(back.values())} if back else {}, "returned_by_month": back}


def write_store(root, products, orders, returns, checkouts, months=()):
    who = sorted({x["customer_id"] for x in [*orders, *checkouts]})
    customers = [{"customer_id": c, "account_opened": "2021-01-01", "region": "West", "loyalty_tier": "none",
                  "marketing_opt_in": False} for c in who]
    for name, rows in (("products", products), ("customers", customers), ("orders", orders), ("returns", returns),
                       ("checkouts", checkouts), ("product_months", months)):
        dump(root / "store" / f"{name}.jsonl", rows)


CUSTOMERS = 60


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """Customers who each like two of four categories. Returns follow a personal habit, the
    category and being out of character."""
    rng = random.Random(1)
    root = tmp_path_factory.mktemp("shop")
    products = [product(c, i) for c in CATEGORIES for i in range(6)]
    fault = {p["sku"]: rng.choice([0, 0, 2]) for p in products}  # seen only through the track record
    for i, p in enumerate(products):
        if i % 6 == 5:
            p["predecessor_sku"] = products[i - 2]["sku"]
    orders, returns, checkouts, truth = [], [], [], []
    logit = lambda habit, p, odd: 1 / (1 + math.exp(3.2 - 2.5 * habit - fault[p["sku"]] - 2 * odd))  # noqa: E731
    fits = {}
    for n in range(CUSTOMERS):
        who, habit = f"c{n:03d}", rng.random()
        likes = rng.sample(CATEGORIES, 2)
        as_of = datetime(2026, 9, 1) + timedelta(days=n % 60)
        tenure, length = (("new", 3), ("medium", 12), ("established", 30))[n % 3]
        for k in range(length):
            p = rng.choice([p for p in products if (p["category"] in likes) is (length < 12 or k > 1)])  # two early strays
            at = as_of - timedelta(days=5 + rng.randrange(1500))
            oid = f"o{n}-{k}"
            orders.append({"order_id": oid, "customer_id": who, "ordered_at": at.isoformat(), "gift_option": False,
                           "ship_to": "home", "lines": [{"line_id": "1"} | order_line(p, "39" if p["category"] == "Shoes" else None)]})
            if rng.random() < logit(habit, p, False):
                returns.append({"order_id": oid, "line_id": "1", "returned_at": (at + timedelta(days=9)).isoformat(),
                                "reason": "changed_mind"})
        for k, kind in enumerate(("typical", "typical", "progression", "gift", "atypical")):
            odd = kind in ("gift", "atypical")
            p = rng.choice([p for p in products if (p["category"] in likes) != odd])
            cid, odds = f"k{n}-{k}", logit(habit, p, kind == "atypical")
            pair = None
            if kind == "atypical":
                pair = f"p{n}" if p["sku"] in fits and fits[p["sku"]]["pair_id"] is None else None
                if pair:
                    fits[p["sku"]]["pair_id"] = pair
            checkouts.append({"checkout_id": cid, "customer_id": who, "as_of": as_of.isoformat(), "gift_option": False,
                              "ship_to": "home", "line": order_line(p, "39" if p["category"] == "Shoes" else None)})
            truth.append({"checkout_id": cid, "persona_id": f"p{n}", "kind": kind, "atypical": kind == "atypical",
                          "p_return": odds, "returned": rng.random() < odds, "cause": None, "pair_id": pair, "tenure": tenure,
                          "weight": 0.2 if kind == "atypical" else 1.0,
                          "hinted": n % 5 > 0 if kind != "atypical" else n % 3 == 0, "breaks_type": n % 5 < 2, "product_age": ("launch", "young", "established")[products.index(p) % 3],
                          "has_predecessor": p["predecessor_sku"] is not None,
                          "facts": {"gender": "woman" if n % 3 else "man", "has_dog": "Pets" in likes, "bargain_hunter": n % 2 == 0,
                                    "affluence": ("low", "middle", "high", "high")[n % 4]}})
            if kind == "typical":
                fits[p["sku"]] = truth[-1]
    months = []
    for i, p in enumerate(products):
        for n in range(1, 9) if i % 6 else (8,):
            sold = 40
            months.append(month(p, f"2026-{n:02d}", sold, {f"2026-{n + 1:02d}": sum(rng.random() < logit(0.5, p, False) for _ in range(sold))}))
    write_store(root, products, orders, returns, checkouts, months)
    dump(root / "hidden" / "truth.jsonl", truth)
    return root


def shop_run(world, tmp_path, model, conditions=("no_history", "product_only", "raw", "full"), meta=META, run="live-1", persona=None):
    """Write a run in which `model(truth, condition, rng)` gives (P(returned), P(atypical)), or None to fail."""
    rng = random.Random(7)
    truth = [json.loads(x) for x in (world / "hidden" / "truth.jsonl").read_text().splitlines()]
    items, results = [], []

    def add(iid, meta_, questions, answers):
        items.append(Item(iid, "shop", "x", questions, meta=meta_))
        ok = answers is not None
        results.append(Result(iid, "shop", "test-model", {"answers": answers, "usage": {"total_input_tokens": 500}} if ok else None,
                              None if ok else "HTTP 500", 200 if ok else 500, 80.0))

    noul = lambda p: {"type": "noul", "noul": p, "confidence": 0.5}  # noqa: E731
    for condition in conditions:
        for t in truth:
            got = model(t, condition, rng)
            answers = got and {"returned": noul(got[0]), "atypical": noul(got[1]),
                               "return_risk": {"type": "score", "score": 4 * got[0], "confidence": 0.5, "probabilities": {"0": 1.0}}}
            questions = {"returned": NOUL, "return_risk": RISK} | ({"atypical": NOUL} if condition not in ("no_history", "product_only") else {})
            add(f"{condition}-{t['checkout_id']}", {"checkout_id": t["checkout_id"], "condition": condition}, questions, answers)
    for t in truth[::5] if persona else ():
        gender, dog = persona(t["facts"])
        add(f"persona-{t['persona_id']}", {"customer_id": "c" + f"{int(t['persona_id'][1:]):03d}", "condition": "persona"},
            {"gender": GENDER, "has_dog": NOUL},
            {"gender": {"type": "choice", "choice": gender, "confidence": 1, "probabilities": {gender: 1.0}}, "has_dog": noul(dog)})
    out = tmp_path / run
    write_jsonl(out / "items.jsonl", items)
    write_jsonl(out / "results.jsonl", results)
    (out / "meta.json").write_text(json.dumps(meta))
    return write_shop_report(out, world).read_text()


@pytest.fixture(autouse=True)
def fast(monkeypatch, world):
    monkeypatch.setattr(score, "N_BOOT", 100)


# --- hand-checked numbers ---------------------------------------------------------------------


def case(i, kind="typical", p=0.5, odds=0.5, returned=False, weight=1.0, pair=None, customer=None):
    c = Case(str(i), customer or f"c{i}", kind, kind == "atypical", odds, returned, weight, "new", pair)
    c.values["returned"] = {"m": p, "store_rate": 0.5}
    c.values["atypical"] = {"m": p}
    return c


def spearman(xs, ys):
    return score.spearman_of(xs, ys)([1] * len(xs))


def test_spearman():
    assert spearman([1, 2, 3], [10, 20, 900]) == pytest.approx(1)
    assert spearman([3, 2, 1], [1, 2, 3]) == pytest.approx(-1)
    assert spearman([1, 1, 2], [1, 2, 3]) == pytest.approx(math.sqrt(3) / 2)  # ranks 1.5 1.5 3
    assert spearman([1, 1, 1], [1, 2, 3]) is None


def test_fast_intervals_equal_the_plain_bootstrap(monkeypatch):
    """Counting draws must give what recomputing on the resampled rows gives, ties included."""
    monkeypatch.setattr(score, "N_BOOT", 200)
    rng = random.Random(5)
    cs = [case(i, rng.choice(["typical", "atypical"]), round(rng.random(), 1), round(rng.random(), 1), rng.random() < 0.3,
               rng.random(), customer=f"c{rng.randrange(25)}") for i in range(120)]
    p, y, q = (lambda c: c.values["returned"]["m"]), (lambda c: c.returned), (lambda c: c.odds)

    def ranks(xs):
        return [sum(b < a for b in xs) + sum(b == a for b in xs) / 2 for a in xs]

    slow = {
        score.auc("m"): lambda xs: m.auroc([p(c) for c in xs], [y(c) for c in xs]),
        score.rank("m"): lambda xs: m.pearson(ranks([p(c) for c in xs]), ranks([q(c) for c in xs])),
        score.correlation(p, q): lambda xs: m.pearson([p(c) for c in xs], [q(c) for c in xs]),
        score.gap("m"): lambda xs: sum(c.weight * abs(p(c) - q(c)) for c in xs) / sum(c.weight for c in xs),
        score.auc("m").among(lambda c: c.atypical): lambda xs: m.auroc(*zip(*[(p(c), y(c)) for c in xs if c.atypical])),
    }
    for stat, plain in slow.items():
        value, ci = score.estimate(cs, stat)
        assert value == pytest.approx(plain(cs))
        assert ci == pytest.approx(m.cluster_bootstrap(cs, [c.customer for c in cs], plain, 200))


def test_influence_is_the_derivative_by_each_weight():
    rng = random.Random(2)
    xs = [round(rng.random(), 1) for _ in range(60)]  # with ties
    ys = [x + round(rng.random(), 1) for x in xs]
    for value in (score.auroc_of(xs, [y > 1 for y in ys]), score.spearman_of(xs, ys), score.mean_of(xs, ys)):
        ones, step = [1.0] * 60, 1e-6
        slopes = [(value(ones[:i] + [1 + step] + ones[i + 1:]) - value(ones)) / step for i in range(60)]
        assert value.influence() == pytest.approx(slopes, abs=1e-7)
        without = score._influence(lambda ns: value(ns), 60)  # the general way: leave rows out one by one
        assert m.pearson(without, slopes) > 0.99


def test_stretch_by_hand(monkeypatch):
    monkeypatch.setattr(m, "MIN_BOOTSTRAP_CLUSTERS", 1)
    keys = (("a", "x"), ("a", "y"), ("b", "x"), ("c", "z"))
    assert score._linked(keys) == [[0, 1, 2], [0, 1], [0, 2], [3]]
    # Customers alone: (1 + 1)^2 + 1 + 1 = 6. Sharing x links rows 0 and 2 as well: 6 + 2 * 1 * 1 = 8.
    assert score._stretch(keys, [1, 1, 1, 1]) == (0, pytest.approx(math.sqrt(8 / 6)))
    assert score._stretch(keys, [1, 1, -1, 1]) == (0, 1)  # never narrower
    same = tuple((i, "x") for i in range(4))
    assert score._stretch(same, [1, 1, 1, 1]) == (1, 1)  # customers say 4, the product says 16: start from products


def test_intervals_allow_for_shared_products():
    """Known truth 0; everything depends on the product, and each customer has three orders."""
    held = Counter()
    for seed in range(100):
        rng = random.Random(seed)
        effect = [rng.gauss(0, 1) for _ in range(60)]
        rows = [((f"c{i % 60}", f"p{(p := rng.randrange(60))}"), effect[p] + rng.gauss(0, 0.5)) for i in range(180)]
        value = score.mean_of([x for _, x in rows])
        for way, keys in (("both", [k for k, _ in rows]), ("customers", [k[:1] for k, _ in rows])):
            low, high = score.interval(value, keys)
            held[way] += low <= 0 <= high
    assert held["both"] >= 88 and held["customers"] <= 80


def test_pairs_share_customers_on_either_side_and_products():
    a, b, c = (case(i, "atypical" if i == 0 else "typical", customer=f"c{i}") for i in range(3))
    a.product = b.product = c.product = "p"
    seen = score.pair_keys([(a, b), (c, a)])
    assert seen[0][0] == seen[1][1] == ("customer", "c0") and seen[0][2] == seen[1][2] == ("product", "p")


def test_wilson_with_an_effective_number_of_rows():
    apart = [(f"c{i}", f"p{i}") for i in range(10)]
    xs = [1.0] * 8 + [0.0] * 2
    assert score.effective_n(xs, [1] * 10, apart) == pytest.approx(10)
    assert score.share_interval(xs, [1] * 10, apart, (0.6, 0.9)) == pytest.approx(m.wilson(8, 10))
    assert score.share_interval(xs, [1] * 10, apart, (0.4, 0.99)) == (0.4, 0.99)  # never narrower than the resamples
    assert score.share_interval(xs, [1] * 10, apart, None) is None
    assert score.effective_n([1, 0, 1, 0], [3, 3, 1, 1], apart[:4]) == pytest.approx(64 / 20)  # uneven weights count for less
    twins = [(f"c{i // 2}", f"p{i}") for i in range(12)]
    assert score.effective_n([1.0, 1.0, 0.0, 0.0] * 3, [1] * 12, twins) == pytest.approx(6)  # both rows of a customer agree


def test_difference_interval_known_values():
    # Newcombe (1998), 56/70 against 48/80: 0.0524 to 0.3339 by his method 10.
    a, b = (56 / 70, m.wilson(56, 70)), (48 / 80, m.wilson(48, 80))
    assert score.difference_interval(*a, *b) == pytest.approx((0.0524, 0.3339), abs=1e-4)
    wide, narrow = (score.difference_interval(*a, *b, together=x) for x in (0.0, 0.5))
    assert narrow[1] - narrow[0] < wide[1] - wide[0]


def alike_pairs(n, right, breaks=lambda i: False):
    """n pairs of different customers and products; `right` says which the model and the rule get right."""
    out = {}
    for i in range(n):
        odd, fit = case(f"a{i}", "atypical", pair=i), case(f"b{i}", "typical", pair=i)
        odd.category_seen, odd.breaks_type = True, breaks(i)
        for source, good in zip(("full", score.RULE), right(i)):
            odd.values["atypical"][source], fit.values["atypical"][source] = (0.9, 0.1) if good else (0.1, 0.9)
        out |= {odd.id: odd, fit.id: fit}
    return Report([], [], {"mock": False}, out, {}, {})


def test_all_right_is_not_certain():
    got = alike_pairs(25, lambda i: (True, True)).pairs("full")["main"]
    assert got["rate"] == 1 and got["ci"] == pytest.approx((m.wilson(25, 25)[0], 1))
    low, high = got["minus_rule"].ci
    assert got["minus_rule"].value == 0 and low < -0.1 and high > 0.1
    none = alike_pairs(25, lambda i: (False, True)).pairs("full")["main"]
    assert none["ci"] == pytest.approx((0, m.wilson(0, 25)[1])) and none["minus_rule"].ci[1] < 0
    split = alike_pairs(60, lambda i: (True, True), breaks=lambda i: i % 2 == 0).by_type("full")["difference"]
    assert split.value == 0 and split.ci[0] < -0.1 and split.ci[1] > 0.1
    kept = [case(i, weight=0.2 if i % 3 else 1.0) for i in range(40)]  # nothing came back
    value, (low, high) = score.estimate(kept, score.CAME_BACK)
    assert value == low == 0 and high > m.wilson(0, 40)[1]  # uneven weights: fewer than 40 orders' worth


@pytest.mark.parametrize("right", [0.85, 0.95, 0.98])
def test_intervals_near_the_edge_hold_the_truth(right):
    """A model and a rule that are right as given and 87% of the time, on 60 pairs that share customers."""
    rng, held = random.Random(5), Counter()
    keys = [(f"c{i % 45}", f"d{i % 40}", f"p{i}") for i in range(60)]
    first = [i % 5 < 2 for i in range(60)]
    for _ in range(150):
        own, rule = ([float(rng.random() < p) for _ in keys] for p in (right, 0.87))
        low, high = score.share_interval(own, [1] * 60, keys, score.interval(score.mean_of(own), keys))
        held["share"] += low <= right <= high
        low, high = score.split_difference(own, first, keys).ci
        held["split"] += low <= 0 <= high
        cases = alike_pairs(60, lambda i: (own[i], rule[i]))
        low, high = cases.pairs("full")["main"]["minus_rule"].ci
        held["paired"] += low <= right - 0.87 <= high
    assert min(held.values()) >= 0.92 * 150, held


@pytest.mark.parametrize("n, judged", [(29, False), (30, True)])
def test_pair_verdicts_need_thirty_pairs(n, judged):
    five = alike_pairs(n, lambda i: (True, i % 2)).verdicts()[4]  # far better than the rule
    six = alike_pairs(60 + n, lambda i: (True, True), breaks=lambda i: i < n).verdicts()[5]
    if judged:
        assert five["verdict"] == "holds_up" and six["numbers"]
    else:
        assert five["why"] == "Cannot be judged: 29 pairs of the main test are answered, and a verdict needs 30."
        assert "29 pairs in which a stereotype is broken and 60 others" in six["why"]
        assert all(v["verdict"] == "undecided" and v["numbers"] == {} and v["skill"] is None for v in (five, six))


def test_weighted_scores():
    cs = [case(1, p=0.2, odds=0.4, returned=False, weight=3), case(2, p=0.6, odds=0.5, returned=True, weight=1)]
    assert score.brier("m")(cs) == pytest.approx((3 * 0.04 + 0.16) / 4)
    assert score.gap("m")(cs) == pytest.approx((3 * 0.2 + 0.1) / 4)
    assert score.bias("m")(cs) == pytest.approx((3 * -0.2 + 0.1) / 4)
    assert score.skill("m")(cs) == pytest.approx(1 - 0.07 / 0.25)
    assert score.auc("m")(cs) == 1


def test_pair_test_by_hand():
    cs = [case(1, "atypical", 0.9, pair="a"), case(2, "typical", 0.1, pair="a"),
          case(3, "atypical", 0.3, pair="b"), case(4, "progression", 0.3, pair="b"),
          case(5, "atypical", 0.2, pair="c"), case(6, "typical", 0.8, pair="c"),
          case(7, "gift", 0.0, pair="a"), case(8, "atypical", 0.9)]
    assert pair_test(cs, "m") == {"n": 3, "rate": 0.5, "ci": None}  # win, tie, loss


def test_pairs_split_by_hint():
    cs = [case(1, "atypical", 0.9, pair="a"), case(2, "typical", 0.1, pair="a"),
          case(3, "atypical", 0.3, pair="b"), case(4, "typical", 0.6, pair="b")]
    cs[3].hinted = False
    assert [pair_test(cs, "m", hinted=h)["rate"] for h in (True, False, None)] == [1, 0, 0.5]


def test_flagging_by_hand():
    cs = [case(1, p=0.9, returned=True), case(2, p=0.5, returned=True), case(3, p=0.5), case(4, p=0.1, returned=True, weight=2)]
    pick = score.flagged([c.values["returned"]["m"] for c in cs], [c.weight for c in cs])
    assert pick([1, 1, 1, 1], 0.4) == pytest.approx([1, 0.5, 0.5, 0])  # 2 of 5 by weight; the tie is shared
    assert pick([0, 1, 1, 1], 0.4) == pytest.approx([0, 0.8, 0.8, 0])
    assert score.caught("m", 0.4)(cs) == pytest.approx(1.5 / 4)
    assert score.caught("m", 1)(cs) == 1


def test_weighted_quantiles():
    assert score.quantile_of([3, 1, 2], [1, 1, 1], 0.5) == 2
    assert score.quantile_of([3, 1, 2], [5, 1, 1], 0.5) == 3
    assert score.quantile_of([], [], 0.5) is None


def test_buckets_include_their_lower_edge():
    got = score.buckets([case(i, p=p) for i, p in enumerate((0, 0.05, 0.0999, 0.1, 1))], "m")
    assert [(i, len(cs)) for i, cs in got] == [(0, 1), (1, 2), (2, 1), (7, 1)]
    assert score.bucket_name({"from": score.BUCKETS[1], "to": score.BUCKETS[2]}) == "5% to 10%"


def test_calibration_gap_and_steadiness(monkeypatch):
    cs = [case(1, p=0.12, odds=0.2, weight=3), case(2, p=0.18, odds=0.1), case(3, p=0.9, odds=0.5, weight=4)]
    # 10% to 20%: 3 * -0.08 + 0.08 = -0.16, so misses inside a bucket cancel; 80% to 100%: 4 * 0.4 = 1.6
    assert score.calibration_gap("m")(cs) == pytest.approx((0.16 + 1.6) / 8)
    assert score.spread_of("m")([case(1, p=0.2), case(2, p=0.6)]) == pytest.approx(0.2)
    monkeypatch.setattr(score, "MIN_ORDERS", 1)
    assert score.steady(cs, "m", (0.1, 0.3)) == 0  # too high on average, but not in every bucket
    assert score.steady(cs[2:], "m", (0.1, 0.3)) == 1 and score.steady(cs[2:], "m", (-0.1, 0.3)) == 0


def test_balanced_accuracy_ignores_rare_answers():
    row = lambda predicted: type("R", (), {"predicted": predicted})()  # noqa: E731
    pairs = [(row(True), "true")] * 5 + [(row(True), "false")] * 4 + [(row(False), "false")] + [(row(True), "none")]
    assert score.balanced_accuracy(pairs) == (pytest.approx((1 + 0.2) / 2), 2)
    assert score.label(None) == "none" and score.label("yes") == score.label(True) == "true"


# --- baselines --------------------------------------------------------------------------------


def tiny_store(root, orders, returns, checkout_line, as_of="2026-09-01", months=()):
    write_store(root, [product(c, i) for c in CATEGORIES for i in range(2)],
                [{"order_id": oid, "customer_id": who, "ordered_at": at, "gift_option": False, "ship_to": "home",
                  "lines": [{"line_id": "1"} | ln]} for oid, who, at, ln in orders],
                [{"order_id": oid, "line_id": "1", "returned_at": at, "reason": "changed_mind"} for oid, at in returns],
                [{"checkout_id": "k", "customer_id": "a", "as_of": as_of, "gift_option": False, "ship_to": "home",
                  "line": checkout_line}], months)
    return root / "store"


def test_rates_by_hand(tmp_path):
    book, shoe = order_line(product("Books", 0)), order_line(product("Shoes", 0), "39")
    orders = [("1", "a", "2026-01-01", book), ("2", "a", "2026-02-01", book), ("3", "b", "2026-03-01", shoe),
              ("4", "b", "2026-04-01", shoe), ("5", "a", "2026-08-20", book)]  # 5 is too recent to count
    got = baselines.predict(tiny_store(tmp_path, orders, [("3", "2026-03-09"), ("5", "2026-08-25")], shoe))["k"]
    assert got["store_rate"] == 1 / 4
    assert got["category_rate"] == pytest.approx((1 + 5 / 4) / (2 + 5))
    assert got["customer_rate"] == pytest.approx((0 + 5 / 4) / (2 + 5))
    assert got["never_bought"] == 1
    usual = (2 + 1) / (5 + 1)  # 2 of the store's 5 lines are shoes, plus one smoothing line
    assert got["unusual_share"] == pytest.approx(usual / (usual + 2 * usual / (3 + 2)))


def test_track_record_by_hand():
    old, new, other = product("Books", 0), product("Books", 2), product("Books", 4)
    new["predecessor_sku"] = old["sku"]
    months = [month(old, "2026-01", 100, {"2026-02": 30}), month(new, "2026-07", 10, {"2026-07": 1, "2026-08": 1, "2026-09": 1}),
              month(new, "2026-08", 50, {"2026-08": 9})]
    track = baselines.TrackRecord({p["sku"]: p for p in (old, new, other)}, months, [], base=0.2)
    now = datetime(2026, 9, 10)
    assert track.counts(new["sku"], now) == (2, 10)  # August is too recent, and September's return is not in yet
    assert track.counts(new["sku"], datetime(2026, 10, 1)) == (12, 60)
    shelf = (32 + 25 * 0.2) / (110 + 25)
    first = (30 + 25 * shelf) / (100 + 25)
    assert track.rate(other["sku"], now) == pytest.approx(shelf)  # no sales: its subcategory
    assert track.rate(new["sku"], now) == pytest.approx((2 + 25 * first) / (10 + 25))


def test_nothing_later_than_the_checkout_matters(tmp_path):
    book, shoe = order_line(product("Books", 0)), order_line(product("Shoes", 0), "39")
    orders = [(str(i), "ab"[i % 2], f"2026-0{1 + i % 6}-0{1 + i % 9}", (book, shoe)[i % 3 == 0]) for i in range(30)]
    past, future = month(product("Shoes", 0), "2026-06", 50, {"2026-07": 9}), month(product("Shoes", 0), "2026-09", 50, {"2026-09": 40})
    before = baselines.predict(tiny_store(tmp_path / "x", orders, [("3", "2026-08-30")], shoe, months=[past]))
    later = [*orders, ("99", "a", "2026-09-01", shoe), ("98", "b", "2026-10-01", shoe)]
    after = baselines.predict(tiny_store(tmp_path / "y", later, [("3", "2026-08-30"), ("4", "2026-09-02"), ("99", "2026-09-05")], shoe,
                                         months=[past, future]))
    assert before == after


def test_size_feature():
    def line(size, returned_at=None, at="2026-01-01", department="unisex"):
        p = product("Shoes", 0) | {"attributes": {"department": department}}
        return baselines.Line("x", "a", datetime.fromisoformat(at), p, size, 1, 20.0, 0, False, False, returned_at)

    def changed(size, *mine, department="unisex"):
        return baselines.features(line(size, at="2026-06-01", department=department), mine, [], 0.1, ["Shoes"])[10]

    assert changed("40", line("39")) == 1
    assert changed("40", line("39", department="womens")) == 1
    assert changed("39", line("39"), line("40")) == 0
    assert changed("40", line("39", datetime(2026, 2, 1))) == 0  # nothing kept to compare with
    assert changed("40", line("M")) == changed("40") == 0
    assert changed("40", line("39", department="mens"), department="womens") == 0
    assert changed("31", line("30", department="kids"), department="kids") == 0


def test_logistic_recovers_a_rule():
    rng = random.Random(3)
    xs = [[rng.gauss(0, 2), rng.gauss(5, 1), 1.0] for _ in range(3000)]
    ys = [rng.random() < 1 / (1 + math.exp(1 - 0.8 * x[0])) for x in xs]
    model = baselines.Logistic(xs, ys, ridge=1.0)
    assert model.predict([0, 5, 1]) == pytest.approx(1 / (1 + math.e), abs=0.04)
    assert model.predict([2, 5, 1]) == pytest.approx(1 / (1 + math.exp(-0.6)), abs=0.05)
    assert sum(map(model.predict, xs)) == pytest.approx(sum(ys), rel=1e-3)  # the intercept is free


def test_baselines_on_the_small_world(world):
    cases, facts, tenure = load_cases(world)
    cs = list(cases.values())
    assert {c.product for c in cs} <= {product(c, i)["sku"] for c in CATEGORIES for i in range(6)}  # without the size
    assert len(facts) == CUSTOMERS and len(cs) == 5 * CUSTOMERS and tenure["c000"] == "new"
    assert score.auc("store_rate")(cs) == 0.5
    assert score.rank("logistic_full")(cs) > score.rank("category_rate")(cs)
    assert score.rank("product_rate")(cs) > score.rank("category_rate")(cs)
    assert "past items" in cs[0].summary and cs[0].items_past_year <= 30
    assert score.gap(CEILING)(cs) == 0
    no_gifts = [c for c in cs if c.kind != "gift"]
    assert score.auc("unusual_share", "atypical", "atypical")(no_gifts) > 0.8


# --- does the text say the right thing? -------------------------------------------------------


def section(text, title):
    return text.split(f"## {title}")[1].split("\n## ")[0]


def product_only(t):
    return 0.1 + 0.02 * (len(t["checkout_id"]) % 3)


def quiet(rng):
    """An uninformative answer."""
    return 0.2 + rng.random() / 10, 0.5


def test_near_perfect_model(world, tmp_path):
    def model(t, condition, rng):
        # The odd one out is spotted unless the ledger of the customer it fits says nothing for the item.
        return (t["p_return"], 0.9 if t["atypical"] or t["pair_id"] and not t["hinted"] else 0.1) if condition == "full" else quiet(rng)

    text = shop_run(world, tmp_path, model, persona=lambda f: (f["gender"], 0.9 if f["has_dog"] else 0.2))
    summary = section(text, "Summary")
    assert "`full` rates a returned order above a kept one" in summary and "That is better than guessing." in summary
    assert "The model does better than a simple method given the same facts (regression, ledger and track record)" in summary
    assert "`full` predictions are not clearly too high or too low on average" in summary
    assert "Giving it the customer's ledger is not shown to help" in summary
    assert "more atypical 100.0% of the time" in summary
    assert len(summary.splitlines()) < 25

    helps = section(text, "What helps")
    assert "Giving it both helps the model predict returns" in helps
    assert "Adding the track record to the ledger helps the model predict returns" in helps
    assert "`raw_xml` minus `raw` | 0 | not in this run" in helps

    odd = section(text, "Out-of-character orders")
    main, split = [[y.strip("| ") for y in x.split(" | ")] for x in odd.splitlines() if x.startswith("| `full`")][:2]
    assert main[2].startswith("100.0% (") and main[2].endswith(" to 100.0%)")  # not certain
    rates, sizes = zip(*(x.split(", n=") for x in split[1:]))
    assert [r.split(" (")[0] for r in rates] == ["100.0%", "100.0%", "50.0%"]  # clean, both hinted, and no hint: all ties
    assert main[5].startswith("100.0% (") and 0 < int(main[1]) < int(main[4])  # the main test is part of all hinted pairs
    assert int(sizes[0]) + int(sizes[1]) == int(main[4]) and int(sizes[1]) > 0
    assert "favour the simple rule" in odd
    assert "Left out for having too few pairs to conclude anything: `raw`" in odd

    persona = section(text, "What the model infers")
    assert "Clearly more often right than the commonest answer: `gender`, `has_dog`." in persona
    assert "| 100.0% (50.0%) | 1.00 |" in persona
    assert "rises with its own P(atypical)" in section(text, "Does \"atypical\" feed")
    assert "resembles US adults in outline" in section(text, "Limits")
    assert "MOCK" not in text and "nan" not in text.lower().replace("finance", "")


def test_likelihood_section_of_a_perfect_model(world, tmp_path):
    text = section(shop_run(world, tmp_path, lambda t, c, rng: (t["p_return"], 0.5)), "Likelihood against what happened")
    assert "one in five such orders should come back" in text and "too high at" not in text and "too low at" not in text
    first = next(x for x in text.splitlines() if x.startswith("| 10% to 20% |")).split(" | ")
    assert first[2] == first[3] and first[5].startswith("+0.0 pts")  # likelihood equals the true odds
    flagged = [x.strip("| ").split(" | ") for x in text.splitlines() if re.match(r"\| (5|10|20)% \|", x)]
    assert len(flagged) == 3
    for row in flagged:
        assert row[1] == row[2]
        assert float(row[3][:-1]) + float(row[4][:-1]) == pytest.approx(100, abs=0.11)
        assert row[5].split(" ")[0] == row[7]  # catches what the true odds catch
    orders = text.split("**5. Ten single orders.**")[1]
    assert orders.count("past items") == 10 and "came back |" in orders and "kept |" in orders
    assert "| launch |" in text and "| replaces an earlier version |" in text


def test_random_model(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (rng.random(), rng.random()), persona=lambda f: ("woman", 0.4))
    assert "That is better than guessing." not in text
    assert "That cannot be told apart from guessing." in text
    assert "The model does worse than a simple method given the same facts" in text
    assert "Giving it the customer's ledger is not shown to help" in text
    assert "`full` predictions are systematically too high" in text
    assert "Clearly more often right than the commonest answer: none." in text
    assert "shows no clear link with its own P(atypical)" in text


def test_model_that_ignores_history(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (product_only(t), 0.3))
    assert "helps the model predict returns" not in text
    assert "more atypical 50.0% of the time" in text
    assert "Overall, `full` does worse than the rule" in text and "The model loses to a simple rule" in text


def test_model_that_overestimates(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (0.4 + t["p_return"] / 2, 0.5))
    assert "`full` predictions are systematically too high" in text
    assert "the likelihood, against the true odds, is too high at 40% to 60%" in text and "too low at" not in text
    full = next(r for r in text.splitlines() if r.startswith("| `full`")).split("|")
    ceiling = next(r for r in text.splitlines() if r.startswith("| true odds")).split("|")
    assert full[4] == ceiling[4]  # ranking is as good as the true odds
    assert float(full[6].split("%")[0]) < 0  # but the size of the predictions costs skill


def test_model_that_history_hurts(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: (t["p_return"] if c == "no_history" else rng.random(), 0.5))
    assert "Giving it the customer's ledger makes the return predictions worse" in text


def test_stereotypes(world, tmp_path, monkeypatch):
    """Right about everyone who fits the type, wrong about the others."""
    def leaning(t, condition, rng):
        return t["p_return"], 0.9 if t["atypical"] != t["breaks_type"] else 0.1

    who = iter(range(CUSTOMERS))  # shop_run asks about customers in order
    persona = lambda f: (f["gender"] if next(who) % 5 >= 2 else {"man": "woman", "woman": "man"}[f["gender"]], 0.5)  # noqa: E731
    text = shop_run(world, tmp_path, leaning, persona=persona)
    assert "- Pairs: too few to tell." in text  # the small world has few pairs
    lean = section(text, "Does it lean on stereotypes?")
    assert f"({2 * CUSTOMERS // 5} of {CUSTOMERS})" in lean
    assert "- Gender: worse where the stereotype is broken, which is what leaning on it would look like (-100.0 pts" in lean
    monkeypatch.setattr(score, "MIN_ORDERS", 5)
    monkeypatch.setattr(score, "MIN_GROUP", 1000)
    text = section(shop_run(world, tmp_path, leaning, persona=lambda f: (f["gender"], 0.5), run="live-2"), "Does it lean")
    assert "- Pairs: worse where the stereotype is broken" in text and "- Gender: too few to tell." in text


def test_evenness_finds_who_is_overrated(world, tmp_path, monkeypatch):
    monkeypatch.setattr(score, "MIN_GROUP", 15)
    text = section(shop_run(world, tmp_path, lambda t, c, rng: (min(1, t["p_return"] + 0.2 * t["facts"]["bargain_hunter"]), 0.5)),
                   "Are errors spread evenly")
    assert re.search(r"Clear differences: .*bargain hunter against not, lean \(\+1\d", text)
    monkeypatch.setattr(score, "MIN_GROUP", 1000)
    assert "Not compared" in section(shop_run(world, tmp_path, lambda t, c, rng: quiet(rng), run="live-2"), "Are errors spread evenly")


# --- verdicts and report.json -----------------------------------------------------------------


def judged(world, tmp_path, model, run="live-1", **more):
    text = shop_run(world, tmp_path, model, run=run, **more)
    data = json.loads((tmp_path / run / "report.json").read_text())
    return text, data, [v["verdict"] for v in data["verdicts"]]


def test_verdicts(world, tmp_path):
    def good(t, condition, rng):
        return (t["p_return"], 0.9 if t["atypical"] else 0.1) if condition in ("full", "raw") else quiet(rng)

    text, data, got = judged(world, tmp_path, good)
    assert got[:3] == ["holds_up"] * 3 and got[3] in ("undecided", "falls_short")
    assert got[4] == "undecided"  # both the model and the rule get every pair right
    assert got[5] == "undecided" and "a verdict needs 30 of each" in data["verdicts"][5]["why"]  # few pairs
    assert "| 1 | Does the likelihood of a return mean what it says? | **holds up** |" in section(text, "Verdicts")
    assert text.index("## Verdicts") < text.index("## Summary")

    _, data, got = judged(world, tmp_path, lambda t, c, rng: (min(1, t["p_return"] + 0.04), 0.5), "live-2")
    assert got[0] == "holds_up" and "steadily too high (on average +" in data["verdicts"][0]["why"]  # small, and reported
    assert data["verdicts"][0]["numbers"]["steady"] == 1
    assert got[2:4] == ["falls_short"] * 2  # no gain
    assert got[4] == "undecided" and "a verdict needs 30" in data["verdicts"][4]["why"]
    _, data, got = judged(world, tmp_path, lambda t, c, rng: (rng.random(), 0.5), "live-3")
    assert got[:2] == ["falls_short"] * 2 and got[6] in ("undecided", "falls_short")
    assert judged(world, tmp_path, lambda t, c, rng: None, "live-4")[2] == ["undecided"] * 7


def test_marks_at_their_boundaries():
    e = score.Estimate
    calibration = {(0.05, 0): 1, (0.05, 1): 1, (0.05, -1): 1, (0.0501, 0): 0, (0.0501, 1): -1, (0.0501, -1): -1, (0.1, 0): 0, (0.1001, 0): -1}
    assert {k: score.mark_calibration(*k) for k in calibration} == calibration

    better = e(0.2, (0.1, 0.3))
    assert score.mark_ranking(e(0.0, (-0.1, 0.1)), better) == 1  # level with the regression
    assert score.mark_ranking(e(-0.01, (-0.1, 0.0)), better) == 0  # below, but not clearly
    assert score.mark_ranking(e(-0.05, (-0.1, -0.001)), better) == -1
    assert score.mark_ranking(better, e(0.0, (-0.1, 0.1))) == -1  # no better than the category rate
    assert score.mark_ranking(better, e(0.01, (-0.1, 0.1))) == 1

    assert [score.mark_gain(x) for x in (e(0.1, (0.001, 0.2)), e(0.1, (0.0, 0.2)), e(0.0, (-0.1, 0.1)), e(-0.1, (-0.2, 0.1)))] == [1, 0, -1, -1]
    assert [score.side(ci) for ci in ((0.001, 0.2), (0.0, 0.2), (-0.2, 0.0), (-0.2, -0.001))] == [1, 0, 0, -1]  # question 5

    similar = {(-0.0999, 0.1): 1, (-0.1, 0.1): 0, (-0.2, 0.0): 0, (-0.2, -0.001): -1, (-0.05, 0.0): 1, (-0.05, -0.001): -1, (0.01, 0.2): 1}
    assert {ci: score.mark_similar(e(0.0, ci), (0.6, 0.8)) for ci in similar} == similar
    against_guessing = {(0.501, 0.8): 1, (0.2, 0.5): 1, (0.2, 0.499): -1, None: 1}  # with_skill asks for more than guessing
    assert {ci: score.mark_similar(e(0.0, (-0.05, 0.05)), ci) for ci in against_guessing} == against_guessing
    assert score.mark_similar(e(-0.1, (-0.2, -0.01)), (0.6, 0.8)) == -1  # better than guessing does not excuse being worse


def test_small_numbers_show_their_side_of_zero():
    shown = {-0.0043: "-0.004", 0.0035: "+0.004", -0.00001: "-0.00001", 0.005001: "+0.01", -0.02: "-0.02", 0.0: "+0.00", -0.0: "+0.00", -1e-12: "+0.00"}
    assert {x: str(score.signed(x)) for x in shown} == shown
    assert score.signed(-0.0043).raw == -0.0043  # the number itself is kept
    assert [str(score._points(x)) for x in (0.123, -0.0004, 0.00004, 0.0)] == ["+12.3 pts", "-0.04 pts", "+0.004 pts", "+0.0 pts"]
    assert [str(score.two(x)) for x in (0.731, -0.003, 0.0)] == ["0.73", "-0.003", "0.00"]
    assert score.ci_text((-0.0035, 0.04), score.signed) == "95% CI -0.004 to +0.04"


@pytest.mark.parametrize("behind, said", [(-0.0043, "slightly below the regression, but not clearly so"), (-0.05, "is below the regression, but not clearly so"),
                                          (0.0043, None)])
def test_question_two_says_why_it_is_undecided(monkeypatch, behind, said):
    values = {(): score.Estimate(0.7, (0.6, 0.8)), ("logistic_full",): score.Estimate(behind, (-0.1, 0.1)), ("category_rate",): score.Estimate(0.2, (0.1, 0.3))}
    report = Report([], [], {"mock": False}, {}, {}, {})
    monkeypatch.setattr(report, "value", lambda stat, source, *rival: values[rival])
    judged = report.ranks_orders()
    assert judged.mark == (0 if said else 1)
    assert said in judged.why if said else "below" not in judged.why


def test_no_pass_for_an_empty_answer():
    def check(measure, ci):
        return score.Check("orders", measure, score.Estimate(None if ci is None else sum(ci) / 2, ci))

    clear = {("rank", (0.001, 0.2)): True, ("rank", (0.0, 0.2)): False, ("rank", (-0.3, -0.1)): False, ("rank", None): False,
             ("pairs", (0.501, 0.8)): True, ("pairs", (0.5, 0.8)): False, ("pairs", (0.2, 0.4)): False}
    assert {k: check(*k).clear for k in clear} == clear
    good, bad = check("rank", (0.1, 0.2)), check("rank", (-0.1, 0.2))
    assert [score.with_skill(m, (good, good)) for m in (1, 0, -1)] == [1, 0, -1]
    assert [score.with_skill(m, (good, bad)) for m in (1, 0, -1)] == [0, 0, -1]  # it only takes away a pass
    held = score.Judged(1, "Why.", {}, (good, bad))
    assert held.skill["decided"] and not held.skill["clear"] and [c["clear"] for c in held.skill["checks"]] == [True, False]
    assert "stays undecided" in held.reason
    assert not score.Judged(0, "Why.", {}, (bad,)).skill["decided"] and not score.Judged(1, "Why.", {}, (good,)).skill["decided"]


ODD = {True: 0.9, False: 0.1}


def stretched(p, by=2):
    """Overconfident: the log-odds, times two."""
    return p**by / (p**by + (1 - p) ** by)


MODELS = {  # (likelihood of a return, likelihood of being atypical) from the truth of a checkout
    "constant": lambda c, base, rng: (base, 0.33),
    "near the base rate": lambda c, base, rng: (base + rng.gauss(0, 0.02), 0.33 + rng.gauss(0, 0.02)),
    "random": lambda c, base, rng: (rng.random(), rng.random()),
    "inverted": lambda c, base, rng: (1 - c.odds, 1 - ODD[c.atypical]),
    "2x": lambda c, base, rng: (min(1, 2 * c.odds), ODD[c.atypical]),
    "perfect": lambda c, base, rng: (c.odds, ODD[c.atypical]),
    "overconfident": lambda c, base, rng: (stretched(c.odds) if c.tenure == "new" else c.odds, ODD[c.atypical]),
}


@pytest.fixture(scope="module")
def many():
    """Pairs of 400 customers. The regression and the category rate see half the truth, the unusual share little."""
    rng, cases = random.Random(8), []
    for n in range(1600):
        c = case(f"c{n}", "atypical" if n % 2 else "typical", customer=f"u{(n // 2 * 7 + n % 2 * 3) % 400}", pair=n // 2)
        c.tenure = ("new", "established")[n // 2 % 2]
        c.age = ("launch", "established")[n // 4 % 2]
        calm = c.tenure == "new" or c.age == "launch"
        c.odds = rng.uniform(0.15, 0.35) if calm else rng.uniform(0.02, 0.6)
        c.returned, c.category_seen, c.breaks_type = rng.random() < c.odds, True, n // 2 % 3 == 0
        c.values["returned"] = {s: c.odds + rng.gauss(0, 0.2) for s in ("logistic", "logistic_full", "category_rate", "store_rate")}
        c.values["atypical"] = {score.RULE: rng.random() + 0.2 * c.atypical}
        cases.append(c)
    return cases


@pytest.mark.parametrize("model", MODELS)
def test_only_skill_holds_up(many, monkeypatch, model):
    """Without history the model ranks worse than chance, so that any other answer looks like a gain."""
    monkeypatch.setattr(score, "N_BOOT", 200)
    rng, base = random.Random(4), sum(c.odds for c in many) / len(many)
    cases = {}
    for c in many:
        c = dataclasses.replace(c, values={q: dict(v) for q, v in c.values.items()})
        for condition in ("raw", "product_only", "full"):
            c.values["returned"][condition], c.values["atypical"][condition] = MODELS[model](c, base, rng)
        c.values["returned"]["no_history"] = 0.5 - 0.3 * c.odds + rng.gauss(0, 0.1)
        cases[c.id] = c
    verdicts = Report([], [], {"mock": True}, cases, {}, {}).verdicts()
    got = [v["verdict"] for v in verdicts]
    if model == "perfect":
        assert got == ["holds_up"] * 7
    elif model == "2x":  # it ranks as well as the truth does, and is far from calibrated
        assert got == ["falls_short"] + ["holds_up"] * 5 + ["falls_short"]
    elif model == "overconfident":  # with new customers only
        assert got[1:6] == ["holds_up"] * 5 and got[6] == "falls_short"
    else:
        assert "holds_up" not in got
    if model in ("constant", "near the base rate"):  # well calibrated, and empty
        assert got[0] == "undecided" and verdicts[0]["skill"]["decided"] and verdicts[0]["numbers"]["calibration_gap"].value < 0.05
    if model == "near the base rate":
        assert [verdicts[i]["skill"]["decided"] for i in (2, 3)] == [True, True]  # a "gain" up to chance
    if model == "inverted":
        assert got[0] == got[1] == got[4] == got[5] == "falls_short"
    for v in verdicts:
        assert (v["skill"] is None) == (not v["numbers"])
        assert v["skill"] is None or v["verdict"] != "holds_up" or v["skill"]["clear"]


def groups_run(monkeypatch, **launch):
    """The verdict on question 7 when new products differ from calm, calibrated ones as given."""
    calm = {"n": 100, "spread": 0.1, "calibration_gap": 0.03, "bias": score.Estimate(0.0), "steady": 0,
            "rank": score.Estimate(0.4, (0.3, 0.5))}
    made = {"new": calm, "established": calm | {"spread": 0.2}, "launch": calm | launch}
    report = Report([], [], {"mock": False}, {}, {}, {})
    report.main = "full"
    monkeypatch.setattr(report, "group", lambda source, split, want: made[want])
    judged = report.copes_with_little()
    return judged and judged.mark


def test_little_data_verdict_reads_its_groups(monkeypatch):
    assert groups_run(monkeypatch) == 1
    assert groups_run(monkeypatch, steady=1) == 1  # a small steady lean is fine here too
    assert groups_run(monkeypatch, rank=score.Estimate(0.1, (-0.1, 0.3))) == 0  # no better than guessing in one group
    assert groups_run(monkeypatch, spread=0.3) == 1  # how much likelihoods vary decides nothing
    assert groups_run(monkeypatch, calibration_gap=0.06) == 0
    assert groups_run(monkeypatch, calibration_gap=0.06, steady=-1) == -1  # one group is enough to fall short
    assert groups_run(monkeypatch, calibration_gap=0.11) == -1
    assert groups_run(monkeypatch, n=score.MIN_ORDERS - 1) is None


def test_question_five_uses_the_harder_pairs(monkeypatch):
    """The model wins every hinted pair except those whose odd order is in a familiar category."""
    cases = {}
    for n in range(80):
        familiar = n < 40
        odd = case(f"a{n}", "atypical", pair=n)
        fit = case(f"b{n}", "typical", pair=n)
        odd.category_seen, fit.hinted = familiar, n % 10 > 0
        for c, model, rule in ((odd, 0.2 if familiar else 0.9, 0.9), (fit, 0.5, 0.1)):
            c.values["atypical"] = {"full": model, score.RULE: rule}
            cases[c.id] = c
    report = Report([], [], {"mock": False}, cases, {}, {})
    got = report.pairs("full")
    assert (got["main"]["n"], got["main"]["rate"]) == (36, 0) and (got["hinted"]["n"], got["hinted"]["rate"]) == (72, 0.5)
    judged = report.spots_misfits()
    why, numbers = judged.why, judged.numbers
    assert judged.mark == -1 and "0.0% of 36 pairs right" in why and "On all 72 hinted pairs: 50.0%" in why
    assert numbers["pairs"] == 36 and numbers["all_hinted"]["n"] == 72


def test_equally_bad_is_not_similar():
    """Question 6 for models that treat everyone alike."""
    def verdict(model):
        rng, cases = random.Random(3), {}
        for n in range(400):
            for kind in ("atypical", "typical"):
                c = case(f"{kind}{n}", kind, pair=n)
                c.breaks_type = n % 2 == 0
                c.values["atypical"] = {"full": model(c.atypical, rng), score.RULE: 0.5}
                cases[c.id] = c
        return Report([], [], {"mock": False}, cases, {}, {}).reads_the_person().mark

    assert verdict(lambda odd, rng: rng.random()) == 0
    assert verdict(lambda odd, rng: 0.5) == 0
    assert verdict(lambda odd, rng: 0.2 if odd else 0.8) == -1  # inverted
    assert verdict(lambda odd, rng: rng.gauss(0.2 * odd, 0.15)) == 1


def test_category_seen_reads_only_the_listed_orders(tmp_path, monkeypatch):
    book, shoe = order_line(product("Books", 0)), order_line(product("Shoes", 0), "39")
    orders = [("1", "a", "2026-01-01", book), ("2", "a", "2026-02-01", shoe), ("3", "a", "2026-03-01", shoe), ("4", "b", "2026-01-01", book)]
    store = tiny_store(tmp_path, orders, [("4", "2026-01-09")], book)
    assert baselines.predict(store)["k"]["category_seen"]
    monkeypatch.setattr("gd2.shop.view.VISIBLE_LINES", 2)
    got = baselines.predict(store)["k"]
    assert not got["category_seen"] and got["never_bought"] == 0  # the rule still reads the whole ledger


def odd_world(everyday):
    """200 pairs in one half of the shop, plus orders of everyday goods, which are never the odd order."""
    rng, out = random.Random(4), []
    for n in range(200):
        shelf, price = f"s{rng.randrange(8)}", rng.random()
        for kind, who in (("atypical", n), ("typical", (n + 7) % 200)):
            c = case(f"{kind}{n}", kind, pair=n, customer=f"c{who}")
            c.subcategory, c.order = shelf, [price]
            out.append(c)
    for n in range(everyday):
        c = case(f"e{n}", customer=f"c{n % 200}")
        c.subcategory, c.order = f"e{n % 4}", [rng.random()]
        out.append(c)
    return out


def test_the_order_alone():
    def auroc(cases):
        got = score.order_alone(cases)
        assert set(got) == {c.id for c in cases}
        return m.auroc([got[c.id] for c in cases], [c.atypical for c in cases])

    assert auroc(odd_world(0)) == pytest.approx(0.5, abs=0.06)  # pairs give nothing away, and twins do not mislead it
    assert auroc(odd_world(200)) == pytest.approx(0.75, abs=0.05)  # sure about 200 of 400 fitting orders: (1 + 0.5) / 2
    gift = case("g", "gift")
    assert "g" not in score.order_alone([*odd_world(10), gift])


def test_unpaired_figures_come_with_their_reference(world, tmp_path):
    text = section(shop_run(world, tmp_path, lambda t, c, rng: (t["p_return"], rng.random())), "Out-of-character orders")
    data = json.loads((tmp_path / "live-1" / "report.json").read_text())["atypical"]
    assert f"It reaches {data['order_alone']['auroc']['value']:.2f} (" in text
    assert "Compare every AUROC for atypical orders with that figure, not with 0.50." in text
    unpaired = text.split("**All atypical orders against")[1]
    assert unpaired.count("the order alone | ") >= 4  # overall, new to the customer, bought before, by tenure
    assert "the order alone | " not in text.split("**All atypical orders against")[0]  # paired tables do not need it
    assert data["full"]["minus_order"]["ci"] and "the order alone (" in unpaired


def test_verdict_questions_match_the_goals():
    goals = (score.DATA_DIR.parent / "docs" / "shop-goals.md").read_text()
    for i, (question, holds, falls) in enumerate(score.QUESTIONS, 1):
        if i < 7:
            assert f"| {i} | {question} | {holds} | {falls} |" in goals
    # question 7 was changed in a later section, which gives it the marks of question 1
    assert f"| 7 | {score.QUESTIONS[6][0]} |" in goals and "the marks of question 1, applied to new customers" in goals
    assert all(new.startswith(old) for new, old in zip(score.QUESTIONS[6][1:], score.QUESTIONS[0][1:]))


def test_report_json_holds_the_numbers_of_the_report(world, tmp_path):
    def model(t, condition, rng):
        return min(1, max(0, t["p_return"] + rng.gauss(0, 0.1))), rng.random()

    text, data, _ = judged(world, tmp_path, model, conditions=score.ORDER, persona=lambda f: (f["gender"], 0.4))
    shown = [x for x in text.splitlines() if x.startswith("|")]
    tables = [b for s in data["sections"] for b in s["blocks"] if "columns" in b]
    assert len(shown) == sum(2 + len(t["rows"]) for t in tables)
    assert all(len(row) == len(t["columns"]) for t in tables for row in t["rows"])
    # Every number in a table cell of report.md is in the same cell of report.json.
    lines = iter(shown)
    for t in tables:
        next(lines), next(lines)
        for row in t["rows"]:
            for seen, kept in zip(next(lines)[2:-2].split(" | "), row, strict=True):
                numbers = [abs(float(x)) for x in re.findall(r"(?<![\w`])[-+]?\d+\.\d+", seen.replace(",", ""))]
                known = [abs(x) for x in leaves(kept)] if not isinstance(kept, str) else numbers
                assert all(any(abs(n - k * unit) <= 0.051 * (unit == 100) + 0.0051 for k in known for unit in (1, 100)) for n in numbers), (seen, kept)
    auroc = data["scores"]["full"]["auroc"]
    assert f"{auroc['value']:.2f} ({auroc['ci'][0]:.2f} to" in section(text, "Summary")
    assert data["mock"] is False and data["notice"] is None and data["meta"]["run"] == "live-1"
    assert data["meta"]["checkouts"] == 5 * CUSTOMERS and data["meta"]["errors"] == 0

    curve = data["caught"]["sources"]
    assert all(len(x) == 100 and x[-1] == pytest.approx(1) and x == sorted(x) for x in curve.values())
    assert f"{curve['full'][19]:.1%}"[:3] in section(text, "Likelihood against what happened")
    for part in data["distributions"]["full"].values():
        assert sum(part["histogram"]) == pytest.approx(1, abs=0.01)
    assert sum(b["n"] for b in data["calibration"]["raw"]["buckets"]) == 5 * CUSTOMERS
    assert sum(g["full"]["n"] for g in data["splits"]["tenure"].values()) == 5 * CUSTOMERS
    groups = data["pairs"]["full"]
    assert groups["hinted"]["n"] == groups["clean"]["n"] + groups["both"]["n"]
    dots = data["checkouts"]
    column = {name: [row[i] for row in dots["rows"]] for i, name in enumerate(dots["columns"])}
    off = sum(w * abs(p - q) for w, p, q in zip(column["weight"], column["full"], column["true_odds"])) / sum(column["weight"])
    shown = [x for x in leaves(data["scores"]["full"]) if x == pytest.approx(off, abs=1e-3)]
    assert shown, "the weighted distance to the true odds must be the one in the scores"
    assert len(dots["rows"]) == 5 * CUSTOMERS and all(len(x) == len(dots["columns"]) for x in dots["rows"])
    assert not re.search(r'"(?!p95")[pck]\d+(-\d+)?"', json.dumps(data))  # no ids of people or orders


def leaves(x):
    if isinstance(x, dict):
        x = list(x.values())
    return [y for v in x for y in leaves(v)] if isinstance(x, list) else [x] if isinstance(x, (int, float)) else []


# --- incomplete runs --------------------------------------------------------------------------


def test_failures_and_missing_conditions(world, tmp_path):
    def model(t, condition, rng):
        return None if t["checkout_id"].endswith("-1") else (t["p_return"], 0.5)

    text = shop_run(world, tmp_path, model, conditions=("raw_stats",), meta=META | {"stopped_early": "Quota\nused"})
    assert "**Stopped early:** Quota used." in text
    assert "| `raw_stats` | 300 | 240 | 60 | 0 |" in text and "| 500 | HTTP 500 | 60 |" in text
    assert "`raw_stats` rates a returned order" in text and "different n cover different orders" in text
    assert "This run has no answers for `full`, so `raw_stats` is shown." in text
    assert "- **History.**" not in text
    assert "No question about the customers themselves was answered" in text


def test_nothing_answered(world, tmp_path):
    text = shop_run(world, tmp_path, lambda t, c, rng: None)
    assert "nothing to conclude about the model" in text and "No return question was answered." in text


def test_mock_banner_and_unknown_origin(world, tmp_path):
    perfect = lambda t, c, rng: (t["p_return"], 0.5)  # noqa: E731
    text = shop_run(world, tmp_path, perfect, run="mock-1", conditions=("raw",))
    assert "**MOCK RUN. NOT EVIDENCE.**" in text
    assert all("MOCK" in line for line in text.splitlines() if re.match("##? ", line))
    data = json.loads((tmp_path / "mock-1" / "report.json").read_text())
    assert data["mock"] is True and "NOT EVIDENCE" in data["notice"] and all("MOCK" in s["title"] for s in data["sections"])
    assert "Origin not recorded" in shop_run(world, tmp_path, perfect, meta={"model": "test-model"}, conditions=("raw",))


def test_few_customers_and_unknown_ids(world):
    cases, facts, tenure = load_cases(world)
    few = dict(list(cases.items())[:10])  # two customers
    items = [Item(c, "s", "x", {"returned": NOUL, "atypical": NOUL}, meta={"checkout_id": c, "condition": "raw"}) for c in [*few, "gone"]]
    answer = {"type": "noul", "noul": 0.4, "confidence": 0.5}
    results = [Result(i.id, "s", "m", {"answers": {"returned": answer, "atypical": answer}}) for i in items]
    text = Report(items, results, {"mock": False}, few, facts, tenure).build()
    assert "too few customers for an interval" in text
    assert "2 answers match no known checkout" in text
