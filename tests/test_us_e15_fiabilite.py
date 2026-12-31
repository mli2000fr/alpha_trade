import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e15_fiabilite as f
from scripts.research.us_e15_portfolio import schedules


def sample():
    calendar = pd.bdate_range("2024-12-02", periods=90)
    v = pd.DataFrame(
        {
            "date": calendar[:76],
            "available": calendar[11:87],
            "identity": "A",
            "version": "v1",
            "net": 0.1,
            "long_probability": 0.75,
            "prior": 0.5,
        }
    )
    v.loc[15:, "version"] = "v2"
    return v, calendar


def test_close_included_future_ignored():
    v, cal = sample()
    a = f.memory(v, cal, "ticker")
    assert a.ticker_n20.iloc[[10, 11, 30, 31, 75]].tolist() == [0, 1, 20, 20, 20]
    assert a.ticker_n60.iloc[-1] == 60
    assert a.ticker_bias20.iloc[11] == pytest.approx(0.25 / 21)
    assert a.ticker_brier_diff20.iloc[11] == pytest.approx((0.25**2 - 0.5**2) / 21)
    v.loc[1:, "net"] = -0.1
    pd.testing.assert_frame_equal(a.iloc[:12], f.memory(v, cal, "ticker").iloc[:12])


def test_model_change_and_reused_ticker():
    v, cal = sample()
    v.loc[40:, "identity"] = "second"
    a = f.memory(v, cal, "version")
    assert a.version_n60.iloc[[14, 15, 25, 26, 40]].tolist() == [4, 0, 0, 1, 0]
    b = f.memory(v, cal, "ticker")
    assert b.ticker_n60.iloc[[15, 26, 40]].tolist() == [5, 16, 0]


def test_sparse_sessions_and_dates():
    v, cal = sample()
    z = v.iloc[[0, 1, 31, 72]]
    assert f.memory(z, cal, "ticker").ticker_n20.tolist() == [0, 0, 1, 0]
    v.loc[0, "available"] = cal[10]
    with pytest.raises(ValueError, match="Maturity"):
        f.memory(v, cal, "ticker")


def test_missing_features_and_bounds():
    x = np.full((2, 29), 0.5)
    x[:, f.MARKET] = 1.25
    x[1, :] = np.nan
    hi = np.ones_like(x)
    hi[0, 0] = 0
    z = f.proximity(x, np.zeros_like(x), hi)
    assert z.iloc[1].isna().all()
    assert z.at[0, "stock_outside"] == 0 and z.at[0, "market_outside"] == 1
    assert z.at[0, "market_overshoot"] == 0.25
    assert z.at[0, "market_distance"] == 0.75


def test_nested_features_and_shift_controls():
    last = f.prev.MODELS["e14"]
    for cols in f.MODELS.values():
        assert cols[: len(last)] == last and len(set(cols)) == len(cols)
        assert not set(f.TARGETS + ["available", "selected"]).intersection(cols)
        last = cols
    trades = pd.DataFrame({arm: np.resize([0.5, 0.7, 1.0], 125) for arm in f.ARMS})
    controls = [(values, offset) for _, values, offset in schedules(trades) if offset]
    assert len({o for _, o in controls}) == 100
    for values, _ in controls:
        np.testing.assert_array_equal(np.sort(values), np.sort(trades.e15))
