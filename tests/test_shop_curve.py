"""How much history a trained model needs: the training and scoring of curve.py, and its place in the report.

Only the tests that train need LightGBM. Apart from the last one, everything here is made up."""

import json
import random

import pytest

from gd2.shop import gbm, score
from gd2.shop.baselines import Logistic
from gd2.shop.score import LEARNING_CURVE, write_shop_report
from gd2.shop.view import STORE_DIR
from test_shop_score import fast, quiet, section, shop_run, world  # noqa: F401

np = pytest.importorskip("numpy")
from gd2.shop import curve  # noqa: E402

RUN = STORE_DIR.parents[2] / "runs" / "live-shop-20261225-230122"


# --- training ------------------------------------------------------------------------------------


def rows(n, seed=1):
    rng = random.Random(seed)
    xs = [[rng.gauss(0, 1), rng.random(), 1.0] for _ in range(n)]
    return xs, [rng.random() < (0.7 if x[0] > 0.5 else 0.1) for x in xs]


def test_regression_is_the_one_of_the_baselines():
    (xs, ys), (asked, _) = rows(200), rows(50, 2)
    slow = Logistic(xs, ys)
    assert curve.regression(np.array(xs), np.array(ys, dtype=float), np.array(asked)) == pytest.approx([slow.predict(x) for x in asked], abs=1e-9)


def test_samples_hold_both_outcomes_and_repeat():
    outcomes = [i % 20 == 0 for i in range(400)]
    drawn = [curve.sample(outcomes, 30, k) for k in range(30)]
    assert all(2 <= sum(outcomes[i] for i in s) <= 28 and len(set(s)) == 30 for s in drawn)
    assert drawn == [curve.sample(outcomes, 30, k) for k in range(30)] and len(set(map(tuple, drawn))) == 30


def test_settings_are_chosen_without_seeing_the_test_orders(monkeypatch):
    lightgbm = pytest.importorskip("lightgbm")
    seen, real = [], lightgbm.cv

    def spy(params, data, trees, folds, **more):
        seen.append((data.data.shape[0], folds))
        return real(params, data, trees, folds=folds, **more)

    monkeypatch.setattr(lightgbm, "cv", spy)
    xs, ys = rows(150)
    settings, trees = curve.choose(np.array(xs), np.array(ys, dtype=float), [i % 5 for i in range(150)])
    assert settings in curve.GRID and 1 <= trees <= curve.MOST_TREES
    assert [n for n, _ in seen] == [150] * len(curve.GRID)
    assert all(not set(learn) & set(held) and len(learn) + len(held) == 150 for _, folds in seen for learn, held in folds)


# --- scoring -------------------------------------------------------------------------------------


def test_measures_are_those_of_the_report():
    rng = random.Random(3)
    xs, odds = [round(rng.random(), 1) for _ in range(80)], [round(rng.random(), 2) for _ in range(80)]
    hits, counts = [rng.random() < p for p in odds], [[1] * 80, [rng.randrange(4) for _ in range(80)]]
    slow_rank, slow_auroc = score.spearman_of(xs, odds), score.auroc_of(xs, hits)
    at = np.array(counts, dtype=float)
    assert curve.rank_correlation(np.array(xs), np.array(odds), at) == pytest.approx([slow_rank(n) for n in counts])
    assert curve.auroc(np.array(xs), np.array(hits, dtype=float), at) == pytest.approx([slow_auroc(n) for n in counts])
    assert curve.rank_correlation(np.full(80, 0.2), np.array(odds), at).tolist() == [0, 0]


SIZES = [50, 100, 200, 500]


@pytest.mark.parametrize("intervals, up_to, cross, start, note", [
    ([(-9, -3), (-5, -1), (-1, 2), (1, 3)], 100, [100, 200], 500, None),
    ([(-9, -3), (-9, -3), (-9, -3), (-9, -3)], 500, None, None, None),
    ([(-1, 2), (-2, 4), (-1, 2), (-1, 4)], None, None, None, None),
    ([(-9, 1), (-5, -1), (-3, 1), (-1, 3)], None, [200, 500], None, "Google is also clearly ahead at 100, but not at all smaller sizes"),
    ([(-9, -3), (1, 3), (-3, 1), (1, 3)], 50, None, 500, "the model is also clearly ahead at 100, but not at all larger sizes; the averages cross 3 times"),
    ([(-9, -3), (-9, 0.001), (-3, 1), (-3, 1)], 50, None, None, "too close to call at 100: the interval ends within 0.002 of zero"),
])  # fmt: skip
def test_reading(intervals, up_to, cross, start, note):
    got = curve.read(SIZES, [{"minus_google": {"value": sum(ci) / 2, "ci": ci}} for ci in intervals])
    assert got == {"google_clearly_ahead_up_to": up_to, "averages_cross_between": cross, "model_clearly_ahead_from": start} | ({"note": note} if note else {})


# --- a whole made-up shop, and the report ----------------------------------------------------------


@pytest.fixture
def run(world, tmp_path):  # noqa: F811
    shop_run(world, tmp_path, lambda t, condition, rng: quiet(rng), conditions=("full",))
    return tmp_path / "live-1"


def test_from_run_to_report(run, world):  # noqa: F811
    pytest.importorskip("lightgbm")
    run_path = run / "meta.json"
    run_path.write_text(json.dumps(json.loads(run_path.read_text()) | {"requests_hash": "h", "finished": 2.0}))
    write_shop_report(run, world)
    plain = json.loads((run / "report.json").read_text())
    text = (run / "report.md").read_text()
    assert plain["learning_curve"] is None and score.HISTORY not in text

    made = curve.build(run, world, sizes=(40, None), draws=3)
    (run / LEARNING_CURVE).write_text(json.dumps(made))
    assert made["sizes"][0] == 40 and len(made["sizes"]) == 2
    for name in curve.MODELS:
        for measure in made["measures"]:
            small, whole = made["models"][name][measure]
            assert small["low"] <= small["mean"] <= small["high"] and whole["low"] == whole["mean"] == whole["high"]
            assert whole["minus_google"]["value"] == pytest.approx(whole["mean"] - made["google"][measure], abs=2e-4)

    write_shop_report(run, world)
    now = json.loads((run / "report.json").read_text())
    assert now["learning_curve"] == made
    assert made["google"]["rank"] == now["scores"]["full"]["rank"]["value"] and made["google"]["auroc"] == now["scores"]["full"]["auroc"]["value"]
    assert "without a verdict" in section((run / "report.md").read_text(), score.HISTORY)
    # Nothing else in the report changes.
    now["sections"] = [s for s in now["sections"] if not s["title"].startswith(score.HISTORY)]
    assert now | {"learning_curve": None} == plain

    for other in ({"run": "live-2"}, {"requests_hash": "x"}, {"store_hash": "x"}):
        (run / LEARNING_CURVE).write_text(json.dumps(made | other))
        assert score.curve_of(run, score._meta(run), world) is None
    (run / LEARNING_CURVE).write_text(json.dumps(made))
    assert score.curve_of(run, score._meta(run) | {"mock": True}, world) is None


def test_refuses_an_unfinished_or_mock_run(run, world):  # noqa: F811
    meta = json.loads((run / "meta.json").read_text())
    for change in ({"finished": None}, {"mock": True, "finished": 2.0}):
        (run / "meta.json").write_text(json.dumps(meta | change))
        with pytest.raises(SystemExit, match="not a finished live run"):
            curve.build(run, world)


@pytest.mark.skipif(not (RUN / LEARNING_CURVE).exists(), reason="not made yet")
def test_the_saved_curve_belongs_to_the_run():
    got, report = score.curve_of(RUN, score._meta(RUN), score.SHOP_DIR), json.loads((RUN / "report.json").read_text())
    assert got["sizes"] == [50, 100, 200, 500, 1000, 2000, 4000, 8000, len(gbm.Table(gbm.load_store()).settled)]
    assert {k: got["google"][k] for k in ("rank", "auroc")} == {k: report["scores"]["full"][k]["value"] for k in ("rank", "auroc")}
    assert got["models"]["logistic_full"]["rank"][-1]["mean"] == report["scores"]["logistic_full"]["rank"]["value"]
    assert abs(got["models"]["gbm"]["rank"][-1]["mean"] - report["scores"]["gbm"]["rank"]["value"]) < 0.01
    assert report["learning_curve"] == got
