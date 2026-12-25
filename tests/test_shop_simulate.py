"""The simulator on the real source files: rules of the spec, and the honesty of the test cases."""

import json
import random
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from math import log
from statistics import correlation, fmean, median, pstdev

import pytest

from gd2.shop import simulate as sim
from gd2.shop import seasons, source, view
from gd2.shop.baselines import Logistic


@pytest.fixture(scope="module")
def raw():
    return source.load_people(), source.load_catalogue()


@pytest.fixture(scope="module")
def world(raw):
    return sim.simulate(*raw)


@pytest.fixture(scope="module")
def customers(world):
    return world.customers


@pytest.fixture(scope="module")
def out(world):
    return sim.tables(world)


@pytest.fixture(scope="module")
def catalogue(raw):
    return sim.shelf(raw[1])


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


def shopper(**changes):
    """A persona with traits, as `load_people` returns it."""
    return person() | {
        "wealth": 3, "standing": "middle", "thrift": 0.5, "status": 0.3, "brand_loyal": 0.3, "novelty": 0.5,
        "indecisive": 0.3, "bulk": 0.3, "burst": 0.3,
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


def test_traits_replace_the_personas_own_and_none_may_be_missing(tmp_path):
    traits = {k: shopper()[k] for k in source.TRAITS - {"why"}} | {"why": "", "income": 5}
    (tmp_path / "personas_a.jsonl").write_text(json.dumps(person()))
    (tmp_path / "traits_2.jsonl").write_text(json.dumps(traits))
    assert source.load_people(tmp_path)[0]["income"] == 5
    (tmp_path / "personas_b.jsonl").write_text(json.dumps(person(id="x2")))
    with pytest.raises(ValueError, match="x2: a persona without traits"):
        source.load_people(tmp_path)


def test_updates_apply_after_all_products_and_versions_must_make_sense(raw, tmp_path):
    old, new = (json.loads(json.dumps(r)) for r in raw[1][:2])
    a, b = "CLTH-TOPS-AAAA-0001", "CLTH-TOPS-AAAA-0002"
    old["store"] |= {"sku": a, "listed_on": "2020-01-01", "discontinued_on": None}
    new["store"] |= {"sku": b, "listed_on": "2024-01-01", "subcategory": old["store"]["subcategory"], "predecessor_sku": a}
    (tmp_path / "catalogue.jsonl").write_text(json.dumps({"update": a, "discontinued_on": "2025-01-01"}))
    (tmp_path / "catalogue_more.jsonl").write_text(json.dumps(new) + "\n" + json.dumps(old))
    loaded = {r["store"]["sku"]: r["store"] for r in source.load_catalogue(tmp_path)}
    assert loaded[a]["discontinued_on"] == "2025-01-01" and loaded[b]["predecessor_sku"] == a
    old["store"]["listed_on"] = "2024-06-01"
    (tmp_path / "catalogue_more.jsonl").write_text(json.dumps(new) + "\n" + json.dumps(old))
    with pytest.raises(ValueError, match="cannot be its predecessor"):
        source.load_catalogue(tmp_path)


# --- what is true of a person in a month ---------------------------------------------------------


def test_pets_and_children_come_and_go():
    life = sim.Life(shopper(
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
    life = sim.Life(shopper(household=[{"relation": "child", "born": "2014-05"}],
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
    people, catalogue = raw[0][:12], sim.shelf(raw[1])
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
    assert not {p["id"] for p in raw[0]} & set(re.findall(r'"(p\d+)"', text))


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


def test_products_are_sold_only_while_on_sale(world, out):
    for c in world.customers:
        assert all(x.product.on_sale(o.at.date()) for o in c.orders + c.checkouts for x in o.lines)
    for p, months in world.market.items():
        assert not months or min(months) >= sim.month_of(p.listed)
        assert not (months and p.discontinued) or max(months) <= sim.month_of(p.discontinued)


def test_ids_and_file_order_give_nothing_away(out):
    truth = {t["checkout_id"]: t for t in out["truth"]}
    ids = [c["checkout_id"] for c in out["checkouts"]]
    for order in (ids, sorted(ids)):
        kinds = [truth[i]["atypical"] for i in order]
        half = len(kinds) // 2
        assert abs(sum(kinds[:half]) - sum(kinds[half:])) < 1.5 * len(kinds) ** 0.5  # over three standard deviations
    assert [t["checkout_id"] for t in out["truth"]] != sorted(ids)


# --- realism -------------------------------------------------------------------------------------


def test_tenure_mix(customers):
    mix = Counter(c.tenure for c in customers)
    share = {k: n / len(customers) for k, n in mix.items()}
    assert share == pytest.approx({"new": 0.25, "medium": 0.35, "established": 0.40}, abs=0.06)
    assert all(c.orders and all(o.lines for o in c.orders) for c in customers)


# --- pace ----------------------------------------------------------------------------------------


def yearly(c):
    """Orders in each full year up to the checkout, oldest first."""
    ago = [(c.as_of.date() - o.at.date()).days // 365 for o in c.orders]
    return [ago.count(i) for i in range((c.as_of.date() - c.opened).days // 365)][::-1]


def rate(c):
    return len(c.orders) / (c.as_of.date() - c.opened).days * 365.25


def usual(c):
    return c.life.p["orders_per_year"]


@pytest.fixture(scope="module")
def years(customers):
    """Of people with three full years and enough orders to tell a quiet year from chance."""
    return {c: y for c in customers if len(y := yearly(c)) >= 3 and fmean(y) >= 6}


def test_heavy_buyers_look_heavy(customers):
    people = [c for c in customers if len(c.orders) >= 4]
    r = correlation([usual(c) for c in people], [rate(c) for c in people], method="ranked")
    slow = sum(rate(c) < usual(c) / 2 for c in people)
    print(f"rank correlation {r:.2f}; {slow} of {len(people)} under half; largest {max(len(c.lines) for c in customers)} lines")
    assert r > 0.8 and slow < 0.15 * len(people)
    assert max(len(c.lines) for c in customers) > 2 * view.VISIBLE_LINES


def test_a_busy_year_tends_to_follow_a_busy_year(years):
    level = {c: [log((n + 0.5) / usual(c)) for n in y] for c, y in years.items()}
    r = correlation(*zip(*[(a, b) for y in level.values() for a, b in zip(y, y[1:])]))
    print(f"yearly pace against the year before: r = {r:.2f}")
    assert 0.3 < r < 0.9


def test_some_people_are_steady_and_others_swing(years):
    swing = sorted(max(y) / max(1, min(y)) for y in years.values())
    p10, p50, p90 = (swing[int(q * (len(swing) - 1))] for q in (0.1, 0.5, 0.9))
    print(f"busiest over quietest year: {p10:.1f}, {p50:.1f}, {p90:.1f}")
    assert p10 < 1.5 and 1.5 < p50 < 3 and p90 > 3


def test_some_accounts_lapse(customers):
    """Half a year of silence after four orders or more, long enough to miss another four."""
    old = [c for c in customers if (c.as_of.date() - c.opened).days > 730]
    gaps = {c: [(b - a).days for a, b in zip(times[3:], times[4:])]
            for c in old if (times := [*(o.at for o in c.orders), c.as_of])}  # fmt: skip
    share = fmean(max(gaps[c], default=0) >= 180 and max(gaps[c]) / 365 * rate(c) >= 4 for c in old)
    print(f"{share:.0%} of {len(old)} old accounts have a long gap")
    assert 0.06 < share < 0.2


def pace_with(*events, **changes):
    """The pace over that of the same person without the events."""
    quiet, lived = (sim.Customer(sim.Life(shopper(timeline=t, **changes)), []).pace() for t in ([], list(events)))
    return {m: lived[m] / quiet[m] for m in quiet if quiet[m]}


def test_lasting_events_change_the_pace_for_long():
    lost = pace_with(event("2023-01", "job_loss"), event("2024-02", "new_job"))
    assert lost[month("2022-12")] == lost[month("2024-02")] == 1
    assert lost[month("2023-01")] == lost[month("2024-01")] < 0.7
    baby = pace_with(event("2023-01", "new_baby"))
    assert baby[month("2024-06")] > 1.2 and baby[month("2025-06")] == 1


def test_tastes_drift_only_among_what_suits_the_person(raw):
    c = sim.Customer(sim.Life(shopper(interests={"running": 0.8, "tea": 0.8})), sim.shelf(raw[1]))
    ratio = [c.emphasis("running", m) / c.emphasis("tea", m) for m in range(month("2022-01"), month("2026-12"))]
    assert max(ratio) > 1.3 * min(ratio)
    day = c.as_of.date()
    assert set(c.demand(day, [])) <= {p for p in c.catalogue if c.life.state(c.month).affinity(p) >= sim.ATYPICAL_BELOW}


def household(c):
    """All lines that `own` would give if a request showed the whole ledger."""
    return [x for _, x in c.lines if x.kind not in ("gift", "atypical")]


def brand_habit(c):
    """Share of purchases from a brand kept among the ten before; needs no correction for a longer ledger."""
    lines = [x for x in household(c) if not x.spare]
    known = [{y.product.brand for y in lines[max(0, i - 10) : i] if not y.returned} for i in range(1, len(lines))]
    return fmean([x.product.brand in seen for x, seen in zip(lines[1:], known)] or [0])


def gap_spread(c):
    gaps = [(b.at - a.at).total_seconds() for a, b in zip(c.orders, c.orders[1:])]
    return pstdev(gaps) / fmean(gaps) if len(gaps) > 2 else 0


def two_sizes(c):
    return fmean(any(a.product is b.product for i, a in enumerate(o.lines) for b in o.lines[:i]) for o in c.orders)


def price_level(c):
    return fmean(log(x.product.price / x.product.usual) for x in household(c))


FOOTPRINTS = {  # trait and what it leaves in the ledger -> least correlation, over people with 10 lines or more
    "thrift, share of lines at a discount": (lambda c: fmean(x.discount > 0 for _, x in c.lines), 0.6),
    "thrift, price over the median of the subcategory": (price_level, -0.35),
    "wealth, price over the median of the subcategory": (price_level, 0.35),
    "status, price over the median of the subcategory": (price_level, 0.3),
    "brand_loyal, a brand kept before": (brand_habit, 0.35),
    "novelty, new subcategories per order over the first ten lines": (
        lambda c: len({x.product.subcategory for x in household(c)[:10]}) / 10, 0.35),
    "indecisive, orders with two sizes": (two_sizes, 0.35),
    "bulk, lines per order": (lambda c: len(c.lines) / len(c.orders), 0.6),
    "burst, spread of the gaps": (gap_spread, 0.4),
    "return_habit, share returned": (lambda c: fmean(x.returned for _, x in c.lines), 0.4),
    "impulsive, share out of character": (lambda c: fmean(x.kind == "atypical" for _, x in c.lines), 0.3),
    "gift_giver, share of gifts": (lambda c: fmean(x.kind == "gift" for _, x in c.lines), 0.4),
}  # fmt: skip


@pytest.mark.parametrize("name", FOOTPRINTS)
def test_traits_show_in_the_ledger(customers, name):
    (measure, least), trait = FOOTPRINTS[name], name.split(",")[0]
    people = [c for c in customers if len(c.lines) >= 10]
    r = correlation([c.life.p[trait] for c in people], [measure(c) for c in people])
    print(f"{name}: r = {r:.2f}")
    assert r * (1 if least > 0 else -1) > abs(least)


def test_people_differ_within_a_demographic(customers):
    groups = defaultdict(list)
    for c in customers:
        who, home = sim.facts(c), {h["relation"] for h in c.life.p["household"]}
        kids = who["child_under_5"] or who["child_5_to_12"] or who["teen"]
        groups[who["age_band"], "children" if kids else "partner" if "partner" in home else "neither"].append(c)
    for name, group in groups.items():
        if len(group) >= 8:
            rate = [len(c.orders) / (c.as_of.date() - c.opened).days for c in group]
            price = [median(x.product.price for _, x in c.lines) for c in group]
            assert max(rate) > 4 * min(rate) and max(price) > 1.5 * min(price), name


def test_seasonal_clothes_sell_in_season(customers):
    sold = [(o.at.month, x.product) for c in customers for o, x in c.lines]
    winter = [month in (9, 10, 11, 12, 1, 2) for month, p in sold if p.calendar.shape == "winter"]
    summer = [month in (4, 5, 6, 7, 8) for month, p in sold if p.calendar.shape == "summer"]
    assert fmean(winter) > 0.8 and fmean(summer) > 0.7


# --- seasons and sale events ---------------------------------------------------------------------


def test_sale_events_fall_on_the_real_dates():
    thursdays = {2021: 25, 2022: 24, 2023: 23, 2024: 28, 2025: 27, 2026: 26}
    for year, thanksgiving in thursdays.items():
        assert seasons.thanksgiving(year) == date(year, 11, thanksgiving)
        (july, week), (monday, course) = seasons.sales(year)
        assert july.weekday() == monday.weekday() == 0 and july.month == 7 and 12 <= july.day <= 18 and len(week) == 7
        assert monday + timedelta(days=len(course) - 1) == date(year, 11, thanksgiving) + timedelta(days=4)
        assert seasons.day_of(date(year, 11, thanksgiving) + timedelta(days=1)).sale == 1


def test_every_calendar_averages_one_over_the_year(world):
    for calendar in {p.calendar for p in world.market}:
        for year in (2022, 2024):
            days = [date(year, 1, 1) + timedelta(days=i) for i in range(365)]
            assert fmean(calendar.on(seasons.day_of(d)) for d in days) == pytest.approx(1, abs=0.02)


def in_black_week(day):
    return day.month > 10 and seasons.day_of(day).sale > 0


def full_years(customers):
    """(customer, order, line) in calendar years over which the account was open."""
    return [(c, o, x) for c in customers for o, x in c.lines
            if c.opened < date(o.at.year, 1, 1) and o.at.year < c.as_of.year]  # fmt: skip


def lift(days):
    """Black Friday week over an ordinary day."""
    return sum(map(in_black_week, days)) / 8 / (sum(not seasons.day_of(d).sale for d in days) / 350)


def test_electronics_peak_in_black_friday_week_and_groceries_do_not(customers):
    days = defaultdict(list)
    for _, o, x in full_years(customers):
        days[x.product.category].append(o.at.date())
    found = {k: round(lift(v), 1) for k, v in days.items()}
    print(found)
    assert found["Electronics"] > 4 and found["Grocery & Household"] < 2.2
    assert found["Electronics"] > max(v for k, v in found.items() if k != "Electronics")


def test_everybody_elses_sales_follow_the_same_calendar(world):
    sold = defaultdict(Counter)
    for p, months in world.market.items():
        for m, row in months.items():
            if m < month("2026-01"):
                sold[p.category][m % 12] += row.sold
    november = {k: 12 * v[10] / v.total() for k, v in sold.items()}
    assert november["Electronics"] > 1.5 and 0.9 < november["Grocery & Household"] < 1.1
    january = Counter(k % 12 for months in world.market.values() for row in months.values() for k in row.back.elements())
    january_sold = sum(v[0] for v in sold.values()) / sum(v.total() for v in sold.values())
    assert january[0] / january.total() > january_sold


def test_offers_are_deeper_and_more_frequent_in_sales(customers):
    off = {True: [], False: []}
    for c in customers:
        for o, x in c.lines:
            off[seasons.day_of(o.at.date()).sale > 0].append(x.discount)
    (often, depth), (usually, plain) = ((fmean(d > 0 for d in v), fmean(d for d in v if d)) for v in (off[True], off[False]))
    print(f"on offer {often:.0%} at {depth:.0f}% in sales, {usually:.0%} at {plain:.0f}% otherwise")
    assert often > 1.4 * usually and depth > plain + 4


def test_sales_move_orders_but_add_none(raw):
    catalogue = sim.shelf(raw[1])
    for thrift in (0.1, 0.9):
        c = sim.Customer(sim.Life(shopper(id=f"t{thrift}", thrift=thrift, impulsive=0.8)), catalogue)
        days = [date(2025, 1, 1) + timedelta(days=i) for i in range(365)]
        assert fmean(c.rush(d)[0] for d in days) == pytest.approx(1, abs=0.01)


def test_people_answer_sales_in_their_own_way(customers):
    def part(people):
        return fmean(seasons.day_of(o.at.date()).sale > 0 for c in people for o in c.orders)

    ignoring, keen = [c for c in customers if not c.keen], [c for c in customers if c.keen > 1]
    print(f"orders in sales: {part(ignoring):.1%} of those who ignore them, {part(keen):.1%} of the keen")
    assert 0.1 < len(ignoring) / len(customers) < 0.3 and part(keen) > 1.25 * part(ignoring)
    black_friday = date(2025, 11, 28)
    assert max(c.rush(black_friday)[0] for c in ignoring) < fmean(c.rush(black_friday)[0] for c in keen)


def test_presents_come_back_after_christmas(customers):
    for c in customers:
        for o, x in c.lines:
            if x.returned and x.kind == "gift" and date(o.at.year, 11, 27) < o.at.date() < date(o.at.year, 12, 23):
                assert x.returned_at.date() >= date(o.at.year, 12, 26)


def test_things_sell_in_their_season(world):
    best = {"Snow Shovel": {11, 12, 1, 2}, "Sunscreen": {5, 6, 7, 8}, "Christmas Tree": {11, 12}, "Menorah": {11, 12},
            "Nativity Set": {11, 12}, "Diya": {9, 10, 11}, "Prayer Rug": {2, 3, 4}, "Leaf Blower": {10, 11}}  # fmt: skip
    for words, months in best.items():
        p = next(p for p in world.market if words in p.title)
        sold = Counter()
        for m, row in world.market[p].items():
            if 2022 * 12 <= m < 2026 * 12:
                sold[m % 12 + 1] += row.sold
        top = {m for m, _ in sold.most_common(2)}
        assert top <= months, (words, sold)
        if words in ("Snow Shovel", "Christmas Tree", "Menorah", "Nativity Set"):
            assert sum(sold[m] for m in (4, 5, 6)) < 0.03 * sold.total()


def test_twins_share_season_offer_and_price(customers):
    seen = defaultdict(list)
    for c in customers:
        for o in c.checkouts:
            if pair := c.pairs.get(o.lines[0].product.sku):
                seen[pair].append((sim.season_of(c), o.lines[0].product, o.lines[0].discount, o.lines[0].qty))
    assert all(len(v) == 2 and v[0] == v[1] for v in seen.values())


def test_twins_differ_only_in_customer_time_and_size(customers, out):
    checkouts, twins = {c["checkout_id"]: c for c in out["checkouts"]}, defaultdict(dict)
    for t in out["truth"]:
        if t["pair_id"]:
            twins[t["pair_id"]][t["atypical"]] = checkouts[t["checkout_id"]]
    leans = Counter()
    for pair in twins.values():
        odd, fit = pair[True], pair[False]
        assert odd.keys() == fit.keys()
        assert (odd["gift_option"], odd["ship_to"]) == (fit["gift_option"], fit["ship_to"])
        a, b = odd["line"], fit["line"]
        assert a.keys() == b.keys() and (a["size"] is None) == (b["size"] is None)
        same = a.keys() - {"size", "sku"}
        assert {k: a[k] for k in same} == {k: b[k] for k in same}
        leans["later"] += odd["as_of"][:10] > fit["as_of"][:10]
        leans["hour"] += odd["as_of"][11:13] > fit["as_of"][11:13]
        leans["n"] += 1
    in_sale = lambda c: seasons.day_of(c.as_of.date()).sale > 0  # noqa: E731
    sides = defaultdict(set)
    for c in customers:
        for o in c.checkouts:
            if pair := c.pairs.get(o.lines[0].product.sku):
                sides[pair].add((in_sale(c), o.lines[0].discount))
    assert all(len(v) == 1 for v in sides.values())
    assert 0.4 < leans["later"] / leans["n"] < 0.6 and 0.35 < leans["hour"] / leans["n"] < 0.6


def test_product_age_is_no_clue(world, customers, out):
    """Days on sale and units sold: the same within pairs, and hardly telling over all checkouts."""
    truth = {t["checkout_id"]: t for t in out["truth"]}
    rows, pairs = [], defaultdict(dict)
    for c in customers:
        for o in c.checkouts:
            p = o.lines[0].product
            t = truth[sim.opaque("K", c.life.id, p.sku)]
            rows.append((t, ((c.as_of.date() - p.listed).days, world.sold[p][c.month], t["product_age"] == "established")))
            if t["pair_id"]:
                pairs[t["pair_id"]][t["atypical"]] = rows[-1]
    assert all(p[True][0]["product_age"] == p[False][0]["product_age"] for p in pairs.values())
    beats = lambda a, b: (a > b) + 0.5 * (a == b)  # noqa: E731
    for i, name in enumerate(("days on sale", "units sold", "established")):
        odd, rest = ([x[i] for t, x in rows if t["atypical"] is want] for want in (True, False))
        auc = fmean(beats(a, b) for a in odd for b in rest)
        within = fmean(beats(p[True][1][i], p[False][1][i]) for p in pairs.values())
        print(f"{name}: AUC {auc:.3f} over all, {within:.3f} within pairs")
        assert 0.44 < auc < 0.56 and 0.42 < within < 0.58


def test_weights_take_product_age_out_of_the_mix(out):
    """Weighted, recent products are as rare as in ordinary orders, and equally so for every kind."""
    share = {}
    for kind in sim.KINDS:
        rows = [t for t in out["truth"] if t["kind"] == kind]
        share[kind] = sum(t["weight"] for t in rows if t["product_age"] != "established") / sum(t["weight"] for t in rows)
    print({k: round(v, 3) for k, v in share.items()})
    assert max(share.values()) - min(share.values()) < 0.03 and max(share.values()) < 0.1


def test_no_product_is_overused(customers):
    used = Counter(o.lines[0].product for c in customers for o in c.checkouts)
    assert max(used.values()) <= 2 * sim.SAME_PRODUCT and len(used) >= 250


def test_ordinary_goods_are_never_out_of_character(catalogue):
    ordinary = "Headphones|Printer|Insulated Bottle|Mugs|Standing Desk|File Cabinet|Real Budget|Bed Pillows"
    assert all(p.broad for p in catalogue if re.search(ordinary, p.title) and "Open-Back" not in p.title
               and "Printer Paper" not in p.title)  # fmt: skip
    special = "Litter|Dog Food|Breast Pump|Rollator|Menorah|Soccer Cleats|Oboe|Club Set|Eyeshadow"
    assert not any(p.broad for p in catalogue if re.search(special, p.title))
    assert 0.3 < fmean(p.broad for p in catalogue) < 0.6


def test_children_have_their_own_lasting_interests(customers):
    seen = []
    for c in customers:
        now, before = c.life.state(c.month), c.life.state(c.month - 24)
        assert all(now.likes[b] == before.likes[b] and len(now.likes[b]) == sim.LIKES
                   for b in now.children if b in before.likes)  # fmt: skip
        for _, x in c.lines:
            if x.kind == "typical" and x.product.topic and isinstance(x.theme, tuple) and x.theme[0] == "child":
                seen.append(x.product.topic in now.likes.get(x.theme[1], ()))
    assert len(seen) > 100 and fmean(seen) > 0.85


def test_a_hidden_size_or_a_neck_pillow_decides_nothing(catalogue, customers):
    dogs = [c for c in customers if "dog" in c.life.state(c.month).pets]
    kennel, pack = (next(p for p in catalogue if words in p.title) for words in ("Travel Kennel", "Internal Frame Backpack"))
    assert dogs and not any(c.life.out_of_place(kennel, c.month) for c in dogs)
    assert sim.State(24000, {"travel": 1.0}, {}, [], set()).affinity(pack) < sim.TYPICAL_FROM
    pillow = next(p for p in catalogue if "Neck Pillow" in p.title)
    assert not sim.speaks_for(sim.Line(pillow, "typical", None, 0.9), 3, pack)


def test_a_tennis_player_has_no_use_for_cleats(catalogue):
    cleats = next(p for p in catalogue if p.title == "Firm Ground Soccer Cleats")
    paddle = next(p for p in catalogue if "Carbon Fiber Pickleball" in p.title)
    state = sim.State(24000, {"team_sports": 0.9}, {}, [], set(), sports={"rackets"})
    assert state.interest(paddle)[0] >= sim.TYPICAL_FROM > sim.ATYPICAL_BELOW * 2 > state.interest(cleats)[0]
    assert not sim.speaks_for(sim.Line(paddle, "typical", None, 0.9), 3, cleats)


def test_pet_goods_suit_the_pet(customers):
    suited = [all(c.life.state(sim.month_of(o.at)).home[k] in v for k, v in x.product.suits.items())
              for c in customers for o, x in c.lines if x.product.suits and x.product.for_pet and x.kind == "typical"]  # fmt: skip
    assert len(suited) > 40 and fmean(suited) > 0.9
    shepherd = next(c for c in customers if c.life.id == "p270")
    assert shepherd.life.state(shepherd.month).home["dog size"] == "large"


def test_size_slips_are_small(customers):
    steps = Counter()
    for c in customers:
        for x in [x for _, x in c.lines] + [o.lines[0] for o in c.checkouts]:
            if x.kind == "size_slip" and (own := c.life.sizes.get(x.product.size_kind)) in x.product.sizes:
                steps[abs(x.product.sizes.index(x.size) - x.product.sizes.index(own))] += 1
    assert set(steps) <= {1, 2} and steps[2] < 0.25 * steps[1]


def test_durable_things_last(customers):
    bought = early = 0
    for c in customers:
        last = {}
        for o, x in c.lines:
            if x.kind == "gift" or x.returned or not x.product.thing:
                continue
            which, days = x.product.thing
            bought += 1
            early += which in last and (o.at.date() - last[which]).days < days
            last[which] = o.at.date()
    print(f"{early} of {bought} durable things replaced early")
    assert bought > 500 and early < 0.05 * bought


def test_the_strongest_interest_shows_early(customers):
    seen = []
    for c in customers:
        taste = {t: w for t, w in c.life.state(c.month).taste.items() if t not in ("womenswear", "menswear")}
        top = max(taste, key=taste.get)
        if 5 <= len(c.lines) < 15 and taste[top] >= 0.6:
            seen.append(any(x.product.tags.get(top, 0) >= 0.5 for _, x in c.lines))
    print(f"strongest interest visible in {fmean(seen):.0%} of {len(seen)} small ledgers")
    assert fmean(seen) > 0.65


def test_hardly_any_atypical_twin_is_hinted(out):
    pairs = defaultdict(dict)
    for t in out["truth"]:
        if t["pair_id"]:
            pairs[t["pair_id"]][t["atypical"]] = t["hinted"]
    headline = [p[True] for p in pairs.values() if p[False]]
    assert len(headline) >= 150 and fmean(headline) < 0.1


def test_kinds_are_spread_evenly_over_the_seasons(customers):
    kinds = defaultdict(Counter)
    for c in customers:
        kinds[sim.season_of(c)].update(o.lines[0].kind for o in c.checkouts)
    assert set(kinds) == {"autumn", "sale", "december"} and min(v.total() for v in kinds.values()) >= 90
    for v in kinds.values():
        assert v["atypical"] / v.total() == pytest.approx(1 / 3, abs=0.08)
        assert v["typical"] / v.total() == pytest.approx(0.43, abs=0.12)


def test_only_gifts_are_wrapped(customers):
    for c in customers:
        assert all(any(x.kind == "gift" for x in o.lines) for o in c.orders + c.checkouts if o.gift_option)


def test_maternity_wear_is_for_an_expecting_household_and_fits_the_mother(raw):
    jeans = next(p for p in sim.shelf(raw[1]) if p.maternity and p.size_kind == "bottom")
    grandmother = sim.Life(shopper(household=[{"relation": "grandchild_visiting", "born": "2024-06"}]))
    mother = sim.Life(shopper(household=[{"relation": "child", "born": "2024-06"}]))
    father = sim.Life(shopper(gender="man", clothing={"menswear": 1}, sizes={"top": "XXL", "bottom": "XXL", "shoe": 46},
                              household=[{"relation": "partner", "born": "1991-01"}, {"relation": "child", "born": "2024-06"}]))  # fmt: skip
    at = [life.state(month("2024-03")) for life in (grandmother, mother, father)]
    assert [s.affinity(jeans) > 0 for s in at] == [False, True, True]
    assert mother.size(jeans, at[1]) == "M" and father.size(jeans, at[2]) == father.partner_sizes["womenswear"]["bottom"]
    assert mother.state(month("2023-01")).affinity(jeans) == 0


def test_clothes_for_a_partner_come_in_the_partners_size(raw):
    shirt = next(p for p in sim.shelf(raw[1]) if p.wear == "menswear" and p.size_kind == "top" and len(p.sizes) == 6)
    wife = sim.Life(shopper(household=[{"relation": "partner", "born": "1990-01"}]))
    state = wife.state(month("2024-03"))
    assert state.for_partner(shirt) and wife.size(shirt, state) == wife.partner_sizes["menswear"]["top"]


def test_families_with_babies_buy_nappies_again(customers):
    def again(c):
        return max(Counter(x.product for _, x in c.lines if x.product.nursery_rebuy).values(), default=0)

    with_baby = [c for c in customers if len(c.orders) >= 25
                 and any(c.opened <= datetime(b // 12, b % 12 + 1, 1).date() <= c.as_of.date() - timedelta(days=500)
                         for b, joined, _ in c.life.children if not joined)]  # fmt: skip
    assert with_baby and fmean(again(c) >= 3 for c in with_baby) > 0.7


# --- the product's track record ------------------------------------------------------------------


def test_product_months_are_booked_only_once_they_happened(world, out):
    end = sim.month_name(sim.month_of(sim.CLOCK_END))
    for r in out["product_months"]:
        assert r["units_returned"] == sum(r["reasons"].values()) == sum(r["returned_by_month"].values()) <= r["units_sold"]
        assert all(r["month"] <= m <= end for m in r["returned_by_month"])
    last = [r for r in out["product_months"] if r["month"] == end]
    before = [r for r in out["product_months"] if r["month"] == "2025-12"]
    rate = lambda rows: sum(r["units_returned"] for r in rows) / sum(r["units_sold"] for r in rows)  # noqa: E731
    assert rate(last) < 0.75 * rate(before)


def test_returns_follow_the_products_true_odds(world):
    seen = expected = 0
    for p, months in world.market.items():
        closed = [row for m, row in months.items() if m < sim.month_of(sim.CLOCK_END)]
        n, odds = sum(row.sold for row in closed), sim.average_return(p)[0]
        back = sum(row.reasons.total() for row in closed)
        assert abs(back - n * odds) < 6 * (n * odds) ** 0.5 + 6, p.title
        seen, expected = seen + back, expected + n * odds
    assert seen == pytest.approx(expected, rel=0.02)


def test_sales_are_uneven_ramp_up_and_make_way_for_the_next_version(world):
    lifetime = sorted((sum(r.sold for r in months.values()) for p, months in world.market.items()
                       if p.listed.year < 2021 and not p.newer), reverse=True)  # fmt: skip
    assert sum(lifetime[: len(lifetime) // 10]) > 0.3 * sum(lifetime)
    ages = Counter()
    for p, months in world.market.items():
        if p.listed.year in (2022, 2023, 2024) and p.calendar.shape in ("flat", "even") and not p.newer:
            for m, row in months.items():
                ages["first" if m - sim.month_of(p.listed) < 3 else "later"] += row.sold / p.popularity
            ages["n_first"] += 3
            ages["n_later"] += len(months) - 3
    assert ages["first"] / ages["n_first"] < 0.6 * ages["later"] / ages["n_later"]


def test_products_within_a_subcategory_differ(world):
    shelves = defaultdict(list)
    for p in world.market:
        shelves[p.subcategory].append(sim.average_return(p)[0])
    spread = [v[int(0.9 * (len(v) - 1))] / v[int(0.1 * (len(v) - 1))] for v in map(sorted, shelves.values()) if len(v) >= 8]
    assert 1.5 < median(spread) < 4


def test_customers_buy_launches_and_upgrade(customers):
    lines = [(o.at.date() - x.product.listed).days for c in customers for o, x in c.lines]
    assert sum(days < sim.LAUNCH_DAYS for days in lines) >= 20
    upgrades = [x for c in customers for i, (_, x) in enumerate(c.lines)
                if x.product.older and any(y.product is x.product.older for _, y in c.lines[:i])]  # fmt: skip
    assert len(upgrades) >= 10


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


def test_as_many_checkouts_for_each(customers, out):
    assert all(len(c.checkouts) == sim.CHECKOUTS for c in customers)
    assert len({c["checkout_id"] for c in out["checkouts"]}) == sim.CHECKOUTS * len(customers)
    assert all(sum(o.lines[0].kind == "atypical" for o in c.checkouts) <= 1 for c in customers)


def test_mix_of_product_ages(out):
    truth, sold = out["truth"], len(out["truth"])
    ages = Counter(t["product_age"] for t in truth)
    # Few recent products can be odd for anyone, and each may be used only a few times.
    assert ages["launch"] >= 0.12 * sold and ages["young"] >= 0.1 * sold and ages["established"] >= 0.3 * sold
    assert sum(t["has_predecessor"] for t in truth) >= 60
    for kind in ("typical", "gift", "atypical"):
        assert {t["product_age"] for t in truth if t["kind"] == kind} == set(sim.AGES)


def test_typical_checkouts_of_new_customers_have_support(out):
    new = [t["hinted"] for t in out["truth"] if t["tenure"] == "new" and t["kind"] == "typical"]
    assert 0.65 <= fmean(new) < 1


def test_an_atypical_checkout_does_not_contradict_itself(customers):
    for c in customers:
        kids = [*c.life.state(c.month).children, *(r.child for r in c.life.recipients if r.child)]
        for o in c.checkouts:
            p = o.lines[0].product
            if o.lines[0].kind == "atypical":
                assert not o.gift_option and not p.broad
                assert all(x.product.family != p.family for _, x in c.lines)
                if p.child_age:
                    low, high = p.child_age
                    assert not any(low - 3 <= (c.month - b) / 12 <= high + 3 for b in kids)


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


def shown(c):
    """The lines of the orders that a request lists."""
    orders = c.orders[view.first_visible([len(o.lines) for o in c.orders]) :]
    assert sum(len(o.lines) for o in orders) <= view.VISIBLE_LINES
    return [x for o in orders for x in o.lines]


def test_evidence_is_judged_on_what_a_request_shows(cases):
    long = [(c, x) for c, _, x in cases if len(c.lines) > view.VISIBLE_LINES]
    assert long
    for c, x in long:
        assert {id(y) for y in c.hints(x.product, c.month)} <= {id(y) for y in shown(c)}


def test_progression_was_announced(cases):
    found = [(c, x) for c, _, x in cases if x.kind == "progression"]
    assert len(found) >= 50
    for c, x in found:
        hints = c.hints(x.product, c.month, 30)
        assert len(hints) >= 2
        for y in hints:  # a shared interest or a child, not merely the same event in life
            shared = any(w >= 0.5 and y.product.tags.get(t, 0) >= 0.5 for t, w in x.product.tags.items())
            assert shared or (y.theme[0] == "child" and x.product.child_age)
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
        kept = [y for y in shown(c)
                if y.product.size_kind == x.product.size_kind and y.size == usual and not y.returned]  # fmt: skip
        assert x.size != usual and len(kept) >= 2


def test_every_atypical_checkout_is_paired(out):
    checkouts = {c["checkout_id"]: c for c in out["checkouts"]}
    pairs = defaultdict(list)
    for t in out["truth"]:
        if t["pair_id"]:
            pairs[t["pair_id"]].append(t)
    assert sum(t["atypical"] for t in out["truth"]) == len(pairs) >= 0.9 * len(out["customers"])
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
    # Goods that anyone may buy are never atypical, so over all checkouts the product tells a little.
    print(f"from the checkout alone: AUC {auc:.3f}")
    assert auc < 0.65
    pairs = defaultdict(dict)
    for s, t in scores:
        if t["pair_id"]:
            pairs[t["pair_id"]][t["atypical"]] = s
    right = sum((p[True] > p[False]) + 0.5 * (p[True] == p[False]) for p in pairs.values()) / len(pairs)
    assert 0.42 < right < 0.58


def test_weights_restore_the_mix_of_ordinary_orders(customers, out):
    lines = Counter(x.kind for c in customers for _, x in c.lines if not x.spare)
    total = sum(t["weight"] for t in out["truth"])
    assert total == pytest.approx(len(out["truth"]), rel=0.01)
    for kind in sim.KINDS:
        got = sum(t["weight"] for t in out["truth"] if t["kind"] == kind) / total
        assert got == pytest.approx(lines[kind] / lines.total(), abs=0.002)
