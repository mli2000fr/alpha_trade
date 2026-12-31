import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e12_portfolio import regimes, schedules
from scripts.research.us_e12_regimes import (
    LEVELS,
    MODELS,
    market_state,
    mean_correlation,
    oracle_state,
    predict,
    sector_state,
    targets,
    trajectories,
)


def test_mean_correlation_matches_pairs_and_drops_incomplete_windows():
    r = pd.DataFrame(np.random.default_rng(42).normal(size=(30, 7)))
    r[6] = 1
    r.loc[3, 1] = np.nan
    got = mean_correlation(r)
    assert got.iloc[:19].isna().all()
    for i in range(19, 30):
        block = r.iloc[i - 19 : i + 1].dropna(axis=1)
        cols = block.loc[:, block.std() > 0]
        np.testing.assert_allclose(got.iloc[i], cols.corr().to_numpy()[np.triu_indices(len(cols.columns), 1)].mean())


def test_no_future_or_forward_fill_in_breadth():
    r = pd.DataFrame(np.tile([0.01, -0.01, 0.02], (70, 1)))
    r.iloc[44, 2] = np.nan
    spy = pd.Series(np.arange(70) + 100.0)
    a = market_state(r, spy)
    assert np.isclose(a.above20.iloc[42], 2 / 3)
    assert a.above20.iloc[50] == 0.5 and a.above20.iloc[62] == 0.5
    assert np.isclose(a.above20.iloc[63], 2 / 3)
    r.iloc[55:] = -0.05
    spy.iloc[55:] = 70
    pd.testing.assert_frame_equal(a.iloc[:55], market_state(r, spy).iloc[:55])


def test_rotation_requires_all_etfs_and_lagged_leaders():
    close = pd.DataFrame(np.tile(np.arange(1.0, 7.0), (30, 1)))
    close.iloc[20:, :3] *= 1.1
    close.iloc[25:, 3:] *= 1.2
    state = sector_state(close)
    assert state.rotation.iloc[:25].isna().all() and state.rotation.iloc[25] == 1.0
    close.iloc[7, 2] = np.nan
    assert np.isnan(sector_state(close).rotation.iloc[25])


def test_oracle_leaders_are_yesterdays_not_todays():
    dates = pd.bdate_range("2022-01-03", periods=2)
    rank = pd.DataFrame(
        {
            "date": np.repeat(dates, 179),
            "symbol": np.tile(np.arange(179), 2),
            "model_available_date": pd.Timestamp("2021-12-31"),
            "oracle_rank": np.r_[1:180, 179:0:-1],
            "proba_extreme": 0.7,
        }
    )
    returns = pd.DataFrame(0.0, index=dates, columns=range(179))
    returns.iloc[1, :10] = 0.01
    returns.iloc[1, -10:] = -0.02
    spy = pd.Series(100.0, index=dates)
    assert np.isclose(oracle_state(rank, returns, spy).leaders.iloc[1], 0.01)
    rank.loc[0, "model_available_date"] = dates[0]
    with pytest.raises(ValueError):
        oracle_state(rank, returns, spy)


def test_targets_require_common_observations_and_last_maturity():
    dates = pd.bdate_range("2021-01-04", periods=20)
    v = pd.DataFrame({"basket": -0.02, "vs_oracle": -0.01, "spread": 0.1}, index=dates)
    v.iloc[:2, 0] = np.nan
    v.iloc[2, 1] = np.nan
    y = targets(v, dates)
    assert np.isnan(y.event.iloc[0]) and y.event.iloc[1] == 1 and y.known.iloc[1] == dates[16]
    assert y.inverted.iloc[1] == 0 and y.event.iloc[5:].isna().all()
    v.vs_oracle = 0.01
    assert targets(v, dates).event.iloc[1] == 0


def test_annual_fits_and_regimes_are_blind_to_future_changes():
    dates = pd.bdate_range("2021-01-04", periods=350)
    rng = np.random.default_rng(37)
    x = pd.DataFrame(rng.normal(size=(len(dates), 48)), index=dates, columns=trajectories(LEVELS))
    x.loc[:"2021-12-31", "rotation"] = np.nan
    y = targets(
        pd.DataFrame(rng.normal(size=(len(x), 3)), index=dates, columns=["basket", "vs_oracle", "spread"]), dates
    )
    predictions, fits = predict(x, y)
    states = regimes(x)
    assert all(f["known"] < "2022-01-01" and "rotation" not in f["columns"] for f in fits)
    y.loc[y.known.ge("2022-01-01"), ["event", "inverted"]] = 1.0
    x.iloc[-10:] = 5.0
    revised, new = predict(x, y)
    assert fits == new
    pd.testing.assert_frame_equal(predictions.iloc[:-10], revised.iloc[:-10])
    pd.testing.assert_frame_equal(states.iloc[:-10], regimes(x).iloc[:-10])


def test_shift_control_preserves_exposures():
    f = np.tile([1, 0.85, 0.7, 0.5], 40)
    v = pd.DataFrame(dict.fromkeys(["e10", "e11", *MODELS], f))
    controls = list(schedules(v))
    assert len(controls) == 109
    assert len({offset for _, _, offset in controls if offset}) == 100
    for name, w, offset in controls:
        if offset:
            np.testing.assert_array_equal(w, np.roll(f, offset))
        elif name == "uniform":
            np.testing.assert_allclose(w, f.mean())
