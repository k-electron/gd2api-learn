"""The GBM on past purchases: what it may learn from, what is saved, and the regression that adds Google's answers.

Only the tests that train need LightGBM. None looks at how well a checkout was predicted.
"""

import json
import math
import random
import subprocess
import sys
from collections import defaultdict
from dataclasses import replace
from datetime import datetime, timedelta
from statistics import median

import pytest

from gd2.metrics import auroc
from gd2.shop import gbm
from gd2.shop.baselines import Logistic, TrackRecord
from gd2.shop.gbm import Settings, Table, estimate, folds, load, logit, out_of_fold, stack, store_hash, train
from gd2.shop.view import FIELDS, load_store, when

SMALL = Settings(num_leaves=8, min_data_in_leaf=20, learning_rate=0.1, trees=60)


@pytest.fixture(scope="module")
def store():
    return load_store()


@pytest.fixture(scope="module")
def table(store):
    return Table(store)


# --- learning ------------------------------------------------------------------------------------


def either_or(n, seed):
    """Returned mostly when exactly one of two things holds, which no weighted sum can say."""
    rng = random.Random(seed)
    xs = [[rng.random(), rng.random(), rng.random()] for _ in range(n)]
    return xs, [rng.random() < (0.8 if (a > 0.5) != (b > 0.5) else 0.2) for a, b, _ in xs]


def test_learns_what_a_linear_model_cannot():
    pytest.importorskip("lightgbm")
    (xs, ys), (later, outcomes) = either_or(3000, 1), either_or(2000, 2)
    linear = Logistic(xs, ys)
    assert auroc([linear.predict(x) for x in later], outcomes) < 0.55
    assert auroc(estimate(train(xs, ys, SMALL), later), outcomes) > 0.75


def test_training_twice_gives_the_same_estimates():
    pytest.importorskip("lightgbm")
    xs, ys = either_or(1500, 1)
    assert estimate(train(xs, ys, SMALL), xs) == estimate(train(xs, ys, SMALL), xs)


def test_stops_adding_trees_when_the_later_purchases_say_so():
    pytest.importorskip("lightgbm")
    model = train(*either_or(1000, 1), replace(SMALL, trees=1000), watch=either_or(1000, 2))
    assert 1 <= model.best_iteration < 500


# --- the columns ---------------------------------------------------------------------------------


def before(store, now):
    """The store without anything from `now` on. The current month's totals are not out yet either."""
    month = f"{now:%Y-%m}"
    return replace(
        store,
        orders=[o for o in store.orders if when(o["ordered_at"]) < now],
        returns={k: r for k, r in store.returns.items() if when(r["returned_at"]) < now},
        product_months=[m | {"returned_by_month": {k: n for k, n in m["returned_by_month"].items() if k < month}}
                        for m in store.product_months if m["month"] < month],
        checkouts=[],
    )  # fmt: skip


def test_columns_hold_nothing_later_than_the_line(store, table):
    """All columns, the richer set included."""
    lines = [table.settled[4000], table.settled[9000], table.settled[-1], table.checkouts[450]]
    for x in lines:
        then = Table(before(store, x.at), x.at)
        assert len(then.orders) < len(table.orders) and all(y.at < x.at for y in then.orders)
        # The two things fixed at the first checkout for every line, as for the regressions.
        then.base, then.categories = table.base, table.categories
        then.track = TrackRecord(store.products, before(store, x.at).product_months, then.orders, table.base)
        assert dict(zip(table.names["richer"], then.row(x), strict=True)) == dict(zip(table.names["richer"], table.row(x), strict=True))


def test_richer_columns_say_what_their_names_say(store, table):
    """Some of them, counted again from the raw records."""
    x = next(x for x in reversed(table.settled) if x.size and x.product["predecessor_sku"]
             and table.track.counts(x.product["sku"], x.at)[0] > 20 and sum(y.returned_by(x.at) for y in table.by_customer[x.customer]) > 3)
    row = dict(zip(table.names["richer"], table.row(x)))
    orders = [o for o in store.orders if o["customer_id"] == x.customer and when(o["ordered_at"]) < x.at]
    lines = [(o, line) for o in orders for line in o["lines"]]
    back = [r for o, line in lines if (r := store.returns.get((o["order_id"], line["line_id"]))) and when(r["returned_at"]) < x.at]
    year = x.at - timedelta(days=365)
    counts = {"log_items": len(lines), "log_returns": len(back), "log_orders_365d": sum(when(o["ordered_at"]) > year for o in orders),
              "log_returns_365d": sum(when(r["returned_at"]) > year for r in back),
              "log_category_items": sum(store.products["-".join(line["sku"].split("-")[:4])]["category"] == x.category for _, line in lines)}
    assert {k: round(math.expm1(row[k])) for k in counts} == counts
    assert row["log_usual_price"] == pytest.approx(math.log(median(line["unit_price"] for _, line in lines)))
    assert sum(row[n] for n in row if n.startswith("reason_share")) == pytest.approx(1)
    assert 0 <= row["shelf_percentile_subcategory"] <= 1 and row["month_of_year"] == x.at.month


def test_sets_of_columns(table):
    x, sets = table.settled[-1], table.names
    assert table.rows([x], "present")[0] == table.row(x)[: len(sets["present"])]
    assert len(sets["richer"]) - len(sets["richer_no_codes"]) == 3 == len(table.kinds("richer"))
    assert not table.kinds("present") and not table.kinds("richer_no_codes")
    assert all(len(set(names)) == len(names) for names in sets.values())


def test_learns_from_settled_purchases_before_the_first_checkout(table):
    first = min(c.at for c in table.checkouts)
    assert table.cutoff == first and max(x.at for x in table.settled) <= first - timedelta(days=30)
    assert not {x.key for x in table.settled} & {c.key for c in table.checkouts}


# --- folds ---------------------------------------------------------------------------------------


def test_no_customer_is_in_two_folds(table):
    homes, fold = defaultdict(set), folds(table.settled)
    for x, k in zip(table.settled, fold):
        homes[x.customer].add(k)
    assert all(len(ks) == 1 for ks in homes.values())
    sizes = [fold.count(k) for k in range(gbm.FOLDS)]
    assert min(sizes) > 0.9 * max(sizes)


def test_out_of_fold_estimates_come_from_other_customers(table, monkeypatch):
    """Each copy is replaced by the customers it learned from."""
    lines = table.settled[-3000:]
    whose = [x.customer for x in lines]
    asked = []
    monkeypatch.setattr(gbm, "train", lambda rows, ys, settings, kinds: set(rows))

    def check(copy, rows):
        assert not copy & set(rows) and copy | set(rows) == set(whose)
        asked.extend(rows)
        return [float(whose.index(r)) for r in rows]

    monkeypatch.setattr(gbm, "estimate", check)
    assert out_of_fold(whose, [False] * len(lines), lines, SMALL) == [float(whose.index(c)) for c in whose]
    assert sorted(asked) == sorted(whose)


# --- the saved file ------------------------------------------------------------------------------


def test_saved_file_belongs_to_this_store(table):
    saved = load()
    assert set(saved["checkouts"]) == {c.key for c in table.checkouts}
    kept = [x for x in table.settled if x.at >= table.cutoff - gbm.KEPT]
    assert list(saved["past"]) == [x.key for x in kept]
    assert saved["past_returned"] == [x.key for x in kept if x.returned_by(table.cutoff)]
    assert saved["learned_lines"] == len(table.settled) == 16_019
    assert all(0 < p < 1 for part in ("checkouts", "past") for p in saved[part].values())
    assert set(saved["importance"]) == set(table.names[saved["columns"]])


def test_settings_were_chosen_on_past_purchases(table):
    saved = load()
    validation = saved["validation"]
    assert datetime.fromisoformat(validation["scored_until"]) <= table.cutoff - timedelta(days=30)
    assert datetime.fromisoformat(validation["learned_until"]) <= datetime.fromisoformat(validation["scored_from"]) - timedelta(days=30)
    tried = validation["column_sets"]
    assert set(tried) == set(gbm.COLUMN_SETS)
    for result in tried.values():
        assert len(result["grid"]) == len(gbm.GRID)
        assert result["log_loss"] == min(s["log_loss"] for s in result["grid"]) == min(s["log_loss"] for s in result["by_leaves"])
    chosen = "richer" if tried["richer"]["log_loss"] < tried["present"]["log_loss"] else "present"
    assert saved["columns"] == chosen and saved["settings"] == tried[chosen]["settings"]
    assert validation["gbm"] == {k: tried[chosen][k] for k in ("log_loss", "auroc")}


def test_loader_refuses_another_store(tmp_path):
    for name in FIELDS:
        (tmp_path / f"{name}.jsonl").write_text("{}\n")
    path = tmp_path / "gbm.json"
    path.write_text(json.dumps({"store_hash": store_hash(tmp_path)}))
    assert load(path, tmp_path)
    (tmp_path / "returns.jsonl").write_text("{}\n{}\n")
    with pytest.raises(ValueError, match="another version of the store"):
        load(path, tmp_path)


def test_loading_and_stacking_need_no_lightgbm():
    code = """
import sys
sys.modules.update(lightgbm=None, numpy=None)  # makes importing either fail
from gd2.shop import gbm
saved = gbm.load()
answer = (0.2, 1.5, 0.1)
gbm.stack(saved, dict.fromkeys(saved["past"], answer), dict.fromkeys(saved["checkouts"], answer))
"""
    subprocess.run([sys.executable, "-c", code], check=True, timeout=60)


# --- with Google's answers -----------------------------------------------------------------------


def world(seed, signal, n=3000, new=3000):
    """Made-up purchases whose log-odds are the GBM's estimate plus something it misses, which the answers show
    if `signal`. Returns the saved file, the answers, and the outcomes of the new purchases."""
    rng = random.Random(seed)
    chance = lambda z: 1 / (1 + math.exp(-z))  # noqa: E731
    estimates, answers, outcomes = {}, {}, {}
    for i in range(n + new):
        known, missed = rng.gauss(-1.8, 0.8), rng.gauss(0, 0.8)
        hint = missed if signal else rng.gauss(0, 0.8)
        estimates[f"{i:05}"] = chance(known)
        answers[f"{i:05}"] = (chance(hint + rng.gauss(0, 0.3)), 2 + rng.gauss(0, 1), chance(rng.gauss(-2, 1)))
        outcomes[f"{i:05}"] = rng.random() < chance(known + missed)
    keys = sorted(estimates)
    part = lambda values, ks: {k: values[k] for k in ks}  # noqa: E731
    saved = {"past": part(estimates, keys[:n]), "checkouts": part(estimates, keys[n:]), "past_returned": [k for k in keys[:n] if outcomes[k]]}
    return saved, part(answers, keys[:n]), part(answers, keys[n:]), part(outcomes, keys[n:])


def gain(seed, signal):
    saved, past, new, outcomes = world(seed, signal)
    out = stack(saved, past, new)
    area = lambda name: auroc([out[name][k] for k in outcomes], list(outcomes.values()))  # noqa: E731
    return area("gbm_google") - area("gbm_control")


def test_stacking_finds_a_useful_signal():
    assert gain(1, signal=True) > 0.05


def test_stacking_gains_nothing_from_noise():
    assert abs(gain(1, signal=False)) < 0.01


def test_control_keeps_the_order_of_the_gbm():
    saved, past, new, _ = world(3, True, 1000, 200)
    control = stack(saved, past, new)["gbm_control"]
    assert sorted(control, key=control.get) == sorted(new, key=saved["checkouts"].get)


def test_stacking_takes_certain_answers_and_part_of_the_checkouts():
    saved, past, new, _ = world(4, True, 500, 50)
    past[min(past)], some = (0.0, 0.0, 1.0), dict(list(new.items())[:7])
    out = stack(saved, past, some)
    assert out["gbm_google"].keys() == out["gbm_control"].keys() == some.keys()
    assert out["learned_lines"] == 500 and [len(w) for w in out["weights"].values()] == [1, 4]
    assert -8 < logit(0.0) and logit(1.0) < 8


def test_stacking_refuses_purchases_without_an_estimate():
    saved, past, new, _ = world(5, True, 100, 10)
    with pytest.raises(ValueError, match="no GBM estimate for 1 .* such as other"):
        stack(saved, past | {"other": (0.1, 1.0, 0.1)}, new)
