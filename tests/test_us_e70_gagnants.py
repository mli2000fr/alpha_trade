from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e70_detection import describe
from scripts.research.us_e70_gagnants import market_features, rank_features
from scripts.research.us_e70_replay import allow


def rankings():
    dates = pd.bdate_range("2026-01-02", periods=6)
    return dates, pd.DataFrame(
        {
            "date": dates,
            "symbol": "A",
            "oracle_rank": [100, 98, 93, 76, 45, 2],
            "long_probability": [0.51, 0.52, 0.53, 0.54, 0.56, 0.58],
            "version": "current",
        }
    )


def test_acceleration_and_probability_use_only_signal_history():
    dates, z = rankings()
    result = rank_features(z, dates)
    assert result.iloc[4].A and result.iloc[4].B
    assert not result.iloc[:4].A.any()
    z.loc[5, ["oracle_rank", "long_probability"]] = [175, 0.01]
    pd.testing.assert_frame_equal(result.iloc[:5], rank_features(z, dates).iloc[:5])


def test_no_mixing_versions_or_filling_missing_dates():
    dates, z = rankings()
    z.loc[:2, "version"] = "old"
    z.loc[1, "oracle_rank"] = 192
    result = rank_features(z, dates).set_index("signal")
    assert result.loc[dates[4], "A"]
    assert np.isnan(result.loc[dates[4], "prob5"]) and not result.loc[dates[4], "B"]
    assert result.loc[dates[5], "B"]
    z.loc[2:3, "oracle_rank"] = 200
    assert not rank_features(z, dates).set_index("signal").loc[dates[4], "A"]


def test_stable_slope_is_not_acceleration():
    dates, z = rankings()
    z.oracle_rank = [10, 9, 8, 7, 6, 5]
    assert not rank_features(z, dates).A.any()
    with pytest.raises(ValueError):
        rank_features(z, dates[::-1])


def prices():
    dates = pd.bdate_range("2025-01-02", periods=25)
    close = np.full((25, 2), 100.0)
    close[18:21, 0] = [101.0, 103.0, 105.0]
    m = SimpleNamespace(dates=dates, cols={"A": 0, "SPY": 1}, close=close, open=close.copy(), split=np.ones_like(close))
    volume = np.full_like(close, 100.0)
    volume[18:21, 0] = 125
    x = pd.DataFrame({"signal": [dates[20]], "symbol": ["A"], "A": [True], "B": [False]})
    return x, m, volume


def test_price_volume_cutoff_and_future_invariance():
    x, m, volume = prices()
    expected = market_features(x.copy(), m, volume, {})
    row = expected.iloc[0]
    assert row.C and row.D and row.E and row.votes == 3
    assert row.relative5 == pytest.approx(0.05)
    assert row.volume_ratio == 1.25
    m.close[21:, 0] = 12
    volume[21:] = 5000
    pd.testing.assert_frame_equal(market_features(x.copy(), m, volume, {}), expected)
    volume[20, 0] = 124
    row = market_features(x, m, volume, {}).iloc[0]
    assert not row.D and not row.E


@pytest.mark.parametrize("invalid", ["gap", "split", "missing", "volume"])
def test_discontinuities_and_missing_prices(invalid):
    x, m, v = prices()
    if invalid == "gap":
        m.open[19, 0] = 200
    elif invalid == "split":
        m.split[19, 0] = 2
    elif invalid == "volume":
        v[20, 0] = 0
    else:
        m.close[18, 0] = np.nan
    row = market_features(x, m, v, {}).iloc[0]
    assert not row.D and not row.E
    assert (invalid == "volume") == row.C


def test_no_exception_without_cut_or_three_votes():
    flags = {"A": True, "E": False}
    assert allow("E70A", 1, flags, False)
    assert not allow("F", 1, flags, False)
    flags["E"] = True
    assert allow("F", 3, flags, False)
    assert not allow("F", 0, flags, False)
    assert not allow("F", 2, flags, True)
    assert not allow("C", 1, flags, False)


def test_detection_separates_reduced_buys_and_missing_group():
    x = pd.DataFrame(
        {
            "selection": "B5",
            "bp": 8,
            "large": [True, False],
            "loss": [False, True],
            "ret": [0.2, -0.05],
            "reduced": [False, True],
            "votes": [3, 1],
            "A": True,
            "B": [True, False],
            "C": [True, False],
            "D": False,
            "E": [True, False],
        }
    )
    result = describe(x, ["selection", "bp"]).set_index(["focus", "rule"])
    assert result.at[("all", "E"), "rate"] == 1
    assert result.at[("reduced", "E"), "n"] == 0
    assert np.isnan(result.at[("reduced", "E"), "rate"])
    assert result.at[("reduced", "base"), "loss_rate"] == 1
