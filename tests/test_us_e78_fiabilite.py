import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e78_panel import estimate, screen
from scripts.research.us_e78_review import contrast, monitor, ranks, reference_rate


def test_rate_excludes_all_versions_and_observes_delay():
    z = example()
    rate = reference_rate(z)
    assert rate[0] == 0.5
    assert rate[3 * 10 + 1] == 0.5
    assert rate[3 * 11 + 1] == pytest.approx(12 / 22)
    assert rate[3 * 79] == pytest.approx(0.5)
    z.loc[z.symbol == "x", "y"] = 0.0
    np.testing.assert_allclose(reference_rate(z)[::3], rate[::3])


def example():
    return pd.DataFrame(
        [
            {"t": i, "symbol": s, "version": v, "bin": 6, "tier": t, "raw": 0.6, "y": y}
            for i in range(80)
            for s, v, t, y in (("x", "old" if i < 40 else "new", 1, 1.0), ("b", "b", 1, 0.0), ("c", "c", 2, 1.0))
        ]
    )


def test_known_results_only_and_leave_out_all_versions():
    x = estimate(example())
    a = x[x.symbol == "x"].set_index("t")
    assert a.at[10, "self_n"] == 0 and a.at[11, "self_n"] == 1
    assert a.at[40, "self_n"] == 0 and a.at[51, "self_n"] == 1
    assert a.at[79, "peer_n"] == 60 and a.at[79, "band_n"] == 120
    assert a.at[79, "self_n"] == 29
    assert a.at[79, "peers"] == pytest.approx(0.6 - 0.6 * 60 / 80)
    assert a.at[79, "band"] == pytest.approx(0.6 - 0.2 * 60 / 140)
    assert a.at[40, "combined"] == pytest.approx(a.at[40, "peers"])


def test_no_effect_before_maturity():
    raw = example()
    y = estimate(raw.copy())
    raw.loc[raw.t == 35, "y"] = 0.0
    z = estimate(raw)
    for k in ("combined", "self", "band", "peers"):
        np.testing.assert_allclose(y.loc[y.t < 46, k], z.loc[z.t < 46, k])
    assert not np.allclose(y.loc[y.t == 46, "self"], z.loc[z.t == 46, "self"])


def test_no_volatility_uses_band():
    x = example()
    x.loc[x.t.eq(29), "tier"] = -1
    est = estimate(x)
    final = est[est.t.eq(29)]
    np.testing.assert_allclose(final.peers, final.band)


def test_split_does_not_replace_a_missing_top_name():
    dates = pd.bdate_range("2025-01-02", periods=12)
    x = pd.DataFrame(
        {
            "symbol": [f"S{i}" for i in range(30)],
            "date": dates[0],
            "version": "v",
            "long_probability": np.linspace(0.9, 0.2, 30),
            "cal_end": pd.Timestamp("2024-12-01"),
            "oracle_rank": np.arange(1, 31),
            "selected": [True] * 10 + [False] * 20,
            "net": 0.03,
            "vol": 0.03,
            "available": dates[-1],
        }
    )
    events = pd.DataFrame({"symbol": ["S0"], "event_ex_date": [dates[4]]})
    z = screen(x, dates, events)
    assert z.excluded.sum() == 1
    row = ranks(z).iloc[0]
    assert np.isnan(row.spread) and row.raw_spread == pytest.approx(0.0)
    x.loc[0, "available"] = dates[10]
    with pytest.raises(ValueError, match="Maturity"):
        screen(x, dates, events)


def test_three_closes_required_after_five_horizons_available():
    x = pd.DataFrame({"spread": -0.01, "basket": -0.02, "bias": 0.15}, index=pd.bdate_range("2025-01-02", periods=100))
    z = monitor(x)
    assert pd.isna(z.spread5.iloc[13])
    assert z.spread5.iloc[14] == pytest.approx(-0.01)
    assert z.ready.iloc[58] and not z.alarm.iloc[59]
    assert z.start.iloc[60] and z.start.sum() == 1
    x.iloc[50:] = 1.0
    assert monitor(x).alarm.iloc[60]


def test_constant_paired_block_difference():
    x = np.arange(137, dtype=float)
    np.testing.assert_allclose(contrast(x, x + 3), [-3, -3, -3])
