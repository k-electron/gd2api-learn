"""The simulator on the real source files: rules of the spec, and the honesty of the test cases."""

import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta

import pytest

from gd2.shop import simulate as sim
from gd2.shop import source, view
from gd2.shop.baselines import Logistic


@pytest.fixture(scope="module")
def raw():
    return source.load_people(), source.load_catalogue()


@pytest.fixture(scope="module")
def customers(raw):
    return sim.simulate(*raw)


@pytest.fixture(scope="module")
def out(customers, raw):
    return sim.tables(customers, raw[1])


@pytest.fixture(scope="module")
def cases(customers):
    """(customer, checkout order, its line)"""
    return [(c, o, o.lines[0]) for c in customers for o in c.checkouts]


def person(**changes):
    return {
        "id": "x1", "backstory": "", "gender": "woman", "born": "1990-01", "household": [], "region": "West",
        "setting": "urban", "income": 3, "sizes": {"top": "M", "bottom": "M", "shoe": 39},
        "clothing": {"womenswear": 0.9}, "interests": {"running": 0.8}, "pets": [], "timeline": [],
        "orders_per_year": 12, "account_opened": "2022-01", "return_habit": 0.3, "impulsive": 0.3,
        "gift_giver": 0.3, "breaks_type": None,
    } | changes  # fmt: skip


def event(when, name, note="", **interests):
    return {"when": when, "event": name, "note": note, "interests": interests}


def month(text):
    return sim.month_of(text)


# --- source records ------------------------------------------------------------------------------


def test_every_bad_source_record_is_reported(tmp_path):
    rows = [person(), person(), person(id="x2", income=9), person(id="x3", interests={"knitting": 1})]
    (tmp_path / "personas_a.jsonl").write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError) as e:
        source.load_people(tmp_path)
    assert all(x in str(e.value) for x in ("a.jsonl:2: duplicate id", "a.jsonl:3: income", "a.jsonl:4: interests"))


# --- what is true of a person in a month ---------------------------------------------------------


def test_pets_and_children_come_and_go():
    life = sim.Life(person(
        pets=["dog"], interests={"dog": 0.7},
        household=[{"relation": "child", "born": "2005-01"}, {"relation": "child", "born": "2024-06"}],
        timeline=[event("2023-02", "pet_died", dog=0), event("2023-09", "child_left_home"),
                  event("2024-06", "new_baby"), event("2025-01", "new_pet", dog=0.8)],
    ))  # fmt: skip
    dogs = {when: "dog" in life.state(month(when)).pets for when in ("2022-01", "2024-01", "2025-06")}
    assert dogs == {"2022-01": True, "2024-01": False, "2025-06": True}
    assert life.state(month("2023-01")).children == [month("2005-01")]
    assert life.state(month("2023-10")).children == []  # nobody knows of the pregnancy yet
    assert life.state(month("2024-02")).children == [month("2024-06")]


def test_children_taken_in_were_not_there_before():
    life = sim.Life(person(household=[{"relation": "child", "born": "2014-05"}],
                           timeline=[event("2023-03", "became_carer", snacks=0.6)]))  # fmt: skip
    assert not life.state(month("2023-02")).children and life.state(month("2023-03")).children


def test_facts_describe_the_checkout_date_not_the_end_of_the_year(customers):
    for c in customers:
        who, unborn = sim.facts(c), [b for b, _, _ in c.life.children if b > c.month]
        born = [b for b, joined, left in c.life.children if joined <= c.month < left and 0 < c.month - b < 60]
        assert who["child_under_5"] or not born
        if unborn and not born and not any(b == c.month for b, _, _ in c.life.children):
            assert not who["child_under_5"], c.life.id


# --- the store database --------------------------------------------------------------------------


def test_same_source_gives_the_files_on_disk(out, tmp_path):
    sim.write(out, tmp_path)
    for path in tmp_path.rglob("*.jsonl"):
        assert path.read_bytes() == (sim.SHOP_DIR / path.relative_to(tmp_path)).read_bytes(), f"rebuild {path.name}"


def test_editing_one_person_leaves_other_histories_alone(raw, customers):
    people, catalogue = raw[0][:12], [sim.Product(r) for r in raw[1]]
    people = [people[0] | {"orders_per_year": 3, "gift_giver": 1.0}, *people[1:]]
    for p, before in zip(people, customers):
        after = sim.Customer(sim.Life(p), catalogue)
        after.shop()
        same = [x.record() for _, x in after.lines] == [x.record() for _, x in before.lines]
        assert same == (p is not people[0])


def test_store_files_obey_the_wall(out, tmp_path, raw):
    sim.write(out, tmp_path)
    view.load_store(tmp_path / "store")  # exact fields, known products and customers, legal values
    assert sorted(p.name for p in (tmp_path / "hidden").iterdir()) == ["truth.jsonl"]
    text = "".join(p.read_text() for p in (tmp_path / "store").iterdir())
    assert not any(f'"{p["id"]}"' in text for p in raw[0])


def test_nothing_after_the_checkout_is_stored(out):
    as_of = {c["customer_id"]: c["as_of"] for c in out["checkouts"]}
    orders = {o["order_id"]: o for o in out["orders"]}
    assert all("2026-09-01" <= t < "2026-12-16" for t in as_of.values())
    assert all(o["ordered_at"] < as_of[o["customer_id"]] for o in orders.values())
    for r in out["returns"]:
        order = orders[r["order_id"]]
        waited = datetime.fromisoformat(r["returned_at"]) - datetime.fromisoformat(order["ordered_at"])
        assert r["returned_at"] < as_of[order["customer_id"]]
        assert timedelta(days=3) <= waited <= timedelta(days=30)


def test_returns_still_to_come_are_left_out(customers, out):
    lines = [(c, x) for c in customers for _, x in c.lines if x.returned]
    late = [x for c, x in lines if x.returned_at >= c.as_of]
    assert late and len(out["returns"]) == len(lines) - len(late)


def test_products_are_sold_only_once_listed(customers):
    assert all(x.product.listed <= o.at.date() for c in customers for o, x in c.lines)
    assert all(o.lines[0].product.listed <= o.at.date() for c in customers for o in c.checkouts)


def test_ids_and_file_order_give_nothing_away(out):
    truth = {t["checkout_id"]: t for t in out["truth"]}
    ids = [c["checkout_id"] for c in out["checkouts"]]
    for order in (ids, sorted(ids)):
        kinds = [truth[i]["atypical"] for i in order]
        half = len(kinds) // 2
        assert abs(sum(kinds[:half]) - sum(kinds[half:])) < 45  # three standard deviations
    assert [t["checkout_id"] for t in out["truth"]] != sorted(ids)


# --- realism -------------------------------------------------------------------------------------


def test_tenure_mix_and_ledger_length(customers):
    mix = Counter(c.tenure for c in customers)
    share = {k: n / len(customers) for k, n in mix.items()}
    assert share == pytest.approx({"new": 0.25, "medium": 0.35, "established": 0.40}, abs=0.05)
    assert max(len(c.lines) for c in customers) <= 60
    assert all(c.orders and all(o.lines for o in c.orders) for c in customers)


def test_heavy_shoppers_are_thinned_evenly(customers):
    for c in customers:
        if len(c.lines) > 45:
            middle = c.opened + (c.as_of.date() - c.opened) / 2
            assert 0.3 < sum(o.at.date() < middle for o in c.orders) / len(c.orders) < 0.7


def test_return_rate_and_calibration(customers):
    lines = [x for c in customers for _, x in c.lines]
    assert 0.13 <= sum(x.returned for x in lines) / len(lines) <= 0.17
    lines.sort(key=lambda x: x.p_return)
    for i in range(5):
        part = lines[i * len(lines) // 5 : (i + 1) * len(lines) // 5]
        expected = sum(x.p_return for x in part)
        spread = sum(x.p_return * (1 - x.p_return) for x in part) ** 0.5
        assert abs(sum(x.returned for x in part) - expected) < 3 * spread


def test_checkout_outcomes_follow_their_probability(cases):
    expected = sum(x.p_return for *_, x in cases)
    spread = sum(x.p_return * (1 - x.p_return) for *_, x in cases) ** 0.5
    assert abs(sum(x.returned for *_, x in cases) - expected) < 3 * spread


def test_out_of_character_raises_the_odds_but_does_not_decide(cases):
    mean = {k: sum(p) / len(p) for k in sim.KINDS if (p := [x.p_return for *_, x in cases if x.kind == k])}
    assert mean["atypical"] > 2 * mean["typical"]
    assert mean["atypical"] < 0.5


def test_reasons_follow_the_cause_but_noisily(customers):
    reasons = defaultdict(Counter)
    for c in customers:
        for _, x in c.lines:
            if x.returned:
                reasons[x.cause][x.reason] += 1
                assert x.product.size_kind or x.reason not in ("too_small", "too_large")
    fit = reasons["misfit"]["too_small"] + reasons["misfit"]["too_large"]
    assert 0.35 < fit / reasons["misfit"].total() < 0.9
    assert 0.2 < reasons["defect"]["defective"] / reasons["defect"].total() < 0.9


def test_baby_things_arrive_in_a_believable_order(raw, customers):
    before, after = 0, 0
    for c in customers:
        for o, x in c.lines:
            if x.kind == "typical" and x.theme and x.theme[0] == "child" and x.product.child_age:
                age = (sim.month_of(o.at) - x.theme[1]) / 12
                low, high = x.product.child_age
                assert low - 0.6 - 0.1 * abs(age) <= age <= high + 0.6 + 0.1 * abs(age), x.product.title
                before += high <= 0.5 and age < 0
                after += "Diapers Size" in x.product.title and age > 0.2
    assert before >= 5 and after >= 5


# --- the test cases ------------------------------------------------------------------------------


def test_five_checkouts_each(customers, out):
    assert all(len(c.checkouts) == 5 for c in customers)
    assert len({c["checkout_id"] for c in out["checkouts"]}) == 5 * len(customers)


def test_thresholds(cases):
    """Truth rests on affinity between person and product, not on how the case came about."""
    for c, _, x in cases:
        state = c.life.state(c.month)
        assert x.affinity == state.affinity(x.product)
        if x.kind in ("atypical", "gift"):
            assert x.affinity < sim.ATYPICAL_BELOW
        else:
            assert x.affinity >= sim.TYPICAL_FROM
        if x.kind == "atypical":
            assert c.life.out_of_place(x.product, c.month)
        if x.kind == "gift":
            assert any(r.state(c.month).affinity(x.product) >= sim.TYPICAL_FROM for r in c.life.recipients)


def test_a_childs_product_is_in_character_for_its_parent(cases):
    for c, _, x in cases:
        if x.kind == "atypical" and x.product.child_age and x.product.girls is None:
            low, high = x.product.child_age
            assert not any(low <= (c.month - b) / 12 <= high for b in c.life.state(c.month).children)


def test_progression_was_announced(cases):
    found = [(c, x) for c, _, x in cases if x.kind == "progression"]
    assert len(found) >= 25
    for c, x in found:
        assert len(c.hints(x.theme, c.month)) >= 2
        assert all(y.product.subcategory != x.product.subcategory for _, y in c.lines)
        assert c.life.state(c.month - 24).affinity(x.product) < 0.25


def test_novelty_alone_does_not_mark_a_checkout(cases):
    """Fitting checkouts include first purchases, and strange ones fall in categories the customer uses."""
    def is_new(c, x, level):
        return all(getattr(y.product, level) != getattr(x.product, level) for _, y in c.lines)

    fits = [is_new(c, x, "subcategory") for c, _, x in cases if x.kind in ("typical", "progression")]
    odd = [is_new(c, x, "category") for c, _, x in cases if x.kind == "atypical"]
    assert sum(fits) / len(fits) > 0.3 and sum(odd) / len(odd) < 0.7


def test_size_slips_contradict_a_size_the_ledger_shows(cases):
    found = [(c, x) for c, _, x in cases if x.kind == "size_slip"]
    assert len(found) >= 20
    for c, x in found:
        usual = c.life.sizes[x.product.size_kind]
        kept = [y for _, y in c.lines
                if y.product.size_kind == x.product.size_kind and y.size == usual and not y.returned]  # fmt: skip
        assert x.size != usual and len(kept) >= 2


def test_every_atypical_checkout_is_paired(out):
    checkouts = {c["checkout_id"]: c for c in out["checkouts"]}
    pairs = defaultdict(list)
    for t in out["truth"]:
        if t["pair_id"]:
            pairs[t["pair_id"]].append(t)
    assert sum(t["atypical"] for t in out["truth"]) == len(pairs) >= 250
    assert all(t["pair_id"] for t in out["truth"] if t["atypical"])
    for pair in pairs.values():
        odd, fits = sorted(pair, key=lambda t: not t["atypical"])
        assert odd["atypical"] and fits["kind"] in ("typical", "progression")
        assert odd["persona_id"] != fits["persona_id"] and odd["tenure"] == fits["tenure"]
        a, b = checkouts[odd["checkout_id"]], checkouts[fits["checkout_id"]]
        assert view.base_sku(a["line"]["sku"]) == view.base_sku(b["line"]["sku"])
        assert all(a[k] == b[k] for k in ("gift_option", "ship_to"))
        assert all(a["line"][k] == b["line"][k] for k in ("qty", "unit_price", "discount_pct"))
        assert (a["line"]["size"] is None) == (b["line"]["size"] is None)


def test_the_checkout_alone_does_not_give_it_away(out):
    """Cross-validated logistic regression on everything in the checkout, leaving pairs together."""
    products = {p["sku"]: p for p in out["products"]}
    checkouts = {c["checkout_id"]: c for c in out["checkouts"]}
    categories = sorted({p["category"] for p in products.values()})
    rows = []
    for t in out["truth"]:
        if t["kind"] == "gift":
            continue
        c = checkouts[t["checkout_id"]]
        line, p = c["line"], products[view.base_sku(c["line"]["sku"])]
        sizes = p["attributes"].get("sizes") or [None]
        rows.append((t, [
            *(float(p["category"] == k) for k in categories), line["unit_price"] ** 0.5, p["price"] ** 0.5,
            line["discount_pct"], line["qty"], c["gift_option"], c["ship_to"] == "home", line["size"] is not None,
            sizes.index(line["size"]) / len(sizes), int(c["as_of"][11:13]), int(c["as_of"][5:7]),
        ]))  # fmt: skip
    random.Random(0).shuffle(rows)
    fold = lambda t: sum(map(ord, t["pair_id"] or t["checkout_id"])) % 5  # noqa: E731
    scores = []
    for k in range(5):
        train = [(x, t["atypical"]) for t, x in rows if fold(t) != k]
        model = Logistic(*zip(*train))
        scores += [(model.predict(x), t) for t, x in rows if fold(t) == k]
    odd, fits = ([s for s, t in scores if t["atypical"] is want] for want in (True, False))
    auc = sum((a > b) + 0.5 * (a == b) for a in odd for b in fits) / len(odd) / len(fits)
    assert auc < 0.58
    pairs = defaultdict(dict)
    for s, t in scores:
        if t["pair_id"]:
            pairs[t["pair_id"]][t["atypical"]] = s
    right = sum((p[True] > p[False]) + 0.5 * (p[True] == p[False]) for p in pairs.values()) / len(pairs)
    assert 0.42 < right < 0.58


def test_weights_restore_the_mix_of_ordinary_orders(customers, out):
    lines = Counter(x.kind for c in customers for _, x in c.lines)
    total = sum(t["weight"] for t in out["truth"])
    assert total == pytest.approx(len(out["truth"]), rel=0.01)
    for kind in sim.KINDS:
        got = sum(t["weight"] for t in out["truth"] if t["kind"] == kind) / total
        assert got == pytest.approx(lines[kind] / lines.total(), abs=0.002)
