import numpy as np
import pandas as pd

from scripts.research import us_e8_collectif as e8
from scripts.research.us_e8_portfolio import schedules


def test_average_requires_fifty_closes_and_uses_only_known_splits():
    close = pd.DataFrame({"S": [100.0] * 49 + [51.0, 51.0, np.nan]})
    split = pd.DataFrame({"S": [1.0] * 49 + [2.0, 1.0, 1.0]})
    a = e8.above_average(close, split)
    assert a.S.iloc[:49].isna().all()
    assert a.S.iloc[49:51].eq(1).all()
    assert pd.isna(a.S.iloc[-1])
    split.iloc[50, 0] = 0.25
    pd.testing.assert_frame_equal(e8.above_average(close, split).iloc[:50], a.iloc[:50])


def test_alert_is_independent_of_future_labels_and_missing_prices():
    train = pd.DataFrame({name: np.arange(12) for name in e8.RISK})
    train["win"] = np.linspace(0.1, 0.7, 12)
    test = train.iloc[:3].copy().assign(usable=[True, False, True])
    test.loc[1, "breadth"] = np.nan
    first, _ = e8.predict_group(train, test)
    second, _ = e8.predict_group(train, test.assign(win=1.0))
    assert first.alert.tolist() == [True, False, True]
    pd.testing.assert_frame_equal(first[["pred", "alert"]], second[["pred", "alert"]])


def test_rank_is_local_and_preserves_zero_k_and_ties():
    x = pd.DataFrame(
        {
            "date": [1, 1, 1, 2, 2],
            "symbol": list("ABCAB"),
            "selected": [True, False, False, False, False],
            "oracle_rank": [3, 2, 1, 1, 2],
            "score": [0.0, 1.0, 1.0, 4.0, 5.0],
        }
    )
    assert e8.pick(x, "score").tolist() == [False, False, True, False, False]
    for name in e8.FEATURES:
        x[name] = np.arange(len(x), dtype=float)
    x.loc[2, "vol20"] = np.nan
    z = e8.contrasts(x)
    assert np.isfinite(z).all()
    np.testing.assert_allclose(z[:3], e8.contrasts(x.iloc[:3]))
    np.testing.assert_allclose(z[:3].mean(axis=0), 0, atol=1e-14)


def test_pairs_exclude_ties_and_use_equal_day_weights():
    x = pd.DataFrame(
        {
            "date": [1, 1, 1, 2, 2, 3, 3],
            "net": [0.0, 0.0, 1.0, 5.0, 4.0, 7.0, 7.0],
            "available": pd.to_datetime(["2022-01-03"] * 3 + ["2022-01-04"] * 2 + ["2022-01-05"] * 2),
        }
    )
    px, py, pw, known = e8.sample_pairs(x, x.net.to_numpy()[:, None])
    assert (px[:, 0] != 0).all()
    np.testing.assert_array_equal(py, px[:, 0] > 0)
    assert len(np.unique(known)) == 2
    for date in np.unique(known):
        np.testing.assert_allclose(pw[known == date].sum(), 1.0)
    assert e8.pair_fit(px, py, pw)[0] > 0


def test_ridge_penalty_is_invariant_to_absolute_weight_scale():
    z = np.array([[1.0], [-1.0]])
    for w in [np.ones(2), np.full(2, 100.0)]:
        np.testing.assert_allclose(e8.ridge(z, z[:, 0], w, 0.1), [1 / 1.1])


def test_random_calendars_match_intervention_length_and_uniform_average():
    flags = np.arange(211) % 3 == 0
    baseline, risk, uniform, *others = list(schedules(flags))
    assert np.all(baseline[1] == 1.0)
    np.testing.assert_array_equal(risk[1] < 1, flags)
    np.testing.assert_allclose(uniform[1], risk[1].mean())
    assert len({offset for _, _, offset in others}) == 100
    for _, factors, offset in others:
        assert offset > 0
        np.testing.assert_array_equal(factors, np.roll(risk[1], offset))
