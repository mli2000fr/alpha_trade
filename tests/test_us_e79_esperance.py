import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e78_panel import estimate
from scripts.research.us_e79_replay import metrics, most_profitable
from scripts.research.us_e79_selection import forecasts, select


def sample():
    frame = pd.DataFrame(
        [
            {
                "symbol": s,
                "version": "v",
                "date": pd.Timestamp("2026-01-02") + pd.Timedelta(days=i),
                "t": i,
                "raw": p,
                "bin": 6,
                "tier": 1,
                "net": r,
                "y": float(r > 0),
            }
            for i in range(80)
            for s, p, r in (("AA", 0.61, 0.3), ("BB", 0.61, -0.05), ("CC", 0.61, 0.1))
        ]
    )
    return estimate(frame)


def test_no_same_symbol_or_future_in_payoffs():
    x = sample()
    w = forecasts(x)
    a = w[w.symbol == "AA"].set_index("t")
    assert a.at[10, "n60"] == 0 and a.at[10, "win"] == 0.05 and a.at[10, "loss"] == -0.05
    assert a.at[11, "n60"] == 2
    assert a.at[11, "win"] == pytest.approx(0.1)
    assert a.at[11, "loss"] == pytest.approx(-0.05)
    assert a.at[11, "tail"] == pytest.approx(0.0)
    assert a.at[79, "n_tail"] == 120 and a.at[79, "n5"] == 10
    assert a.at[79, "n20"] == 40
    np.testing.assert_allclose(a.p_multi, a[["p5", "p10", "p20", "p60"]].mean(axis=1))
    np.testing.assert_allclose(a.expected, a.p_multi * a.win + (1 - a.p_multi) * a.loss)
    x.loc[(x.symbol == "BB") & (x.t == 35), ["net", "y"]] = [0.45, 1.0]
    updated = forecasts(estimate(x))
    pd.testing.assert_frame_equal(w[w.t < 46], updated[updated.t < 46])
    before = w[w.t == 46].set_index("symbol").expected
    after = updated[updated.t == 46].set_index("symbol").expected
    assert after["BB"] == pytest.approx(before["BB"])
    assert after["AA"] > before["AA"] and after["CC"] > before["CC"]


def test_selection_protects_only_two_original_candidates():
    x = pd.DataFrame(
        {
            "symbol": list("ABCDEF"),
            "long_rank": [1, 2, 4, 9, 11, 13],
            "oracle_rank": range(6),
            "p60": [0.2, 0.3, 0.2, 0.3, 0.5, 0.5],
            "p_multi": [0.3] * 6,
            "tail": [0.05, 0.2, 0.15, 0.1, 0.4, 0.4],
            "expected": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
        }
    )
    lists = select(x)
    assert lists["A"] == list("ABCD")
    assert lists["B"] == list("EFBD")
    assert lists["C"] == list("ABCD")
    assert lists["D"] == list("FEDC")
    assert lists["E"] == list("BCFE")
    assert all(len(set(names)) == 4 for names in lists.values())
    assert lists == select(x.iloc[::-1])


def test_exclusion_aggregates_realised_pnl_by_symbol():
    items = [{"symbol": s, "pnl": p} for s, p in zip("AABCD", [6, -8, 3, 7, 3], strict=True)]
    assert most_profitable(items) == ["C", "B", "D"]


def test_drawdown_from_inherited_nav_and_intraday_peak():
    row = {
        "date": "2026-07-01",
        "nav": 120.0,
        "low": 90.0,
        "high": 125.0,
        "intraday": -0.05,
        "exposed": 0.5,
        "bars": 1,
        "fees": 0.7,
        "buys": 2,
        "positions": 2,
    }
    assert metrics([row], 100.0)["dd"] == pytest.approx(-0.1)
    assert metrics([row, dict(row, low=100.0)], 100.0)["dd"] == pytest.approx(-0.2)
