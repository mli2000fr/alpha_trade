from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e74_replay import GRID, calibration, inherit, pick
from scripts.research.us_e74_review import passed


def history():
    dates = pd.bdate_range("2026-01-05", periods=121)
    x = pd.DataFrame({"date": dates, "bars": [2] * 60 + [1] * 61})
    x["D"] = np.r_[np.full(60, 1.0), np.ones(61)]
    for pct in GRID:
        x[pct] = x.bars * pct / 100
    return x


def test_history_weighted_by_actual_bars_and_lagged():
    x = history()
    fixed = calibration(x, 120, False)
    rolling = calibration(x, 120, True)
    assert fixed["factor"] == 0.67 and fixed["target"] == pytest.approx(2 / 3)
    assert rolling["factor"] == 1 and rolling["sessions"] == 60
    assert fixed["until"] == rolling["until"] == x.date.iloc[119]
    x.loc[120, "D"] = 99
    assert calibration(x, 120, False) == fixed
    assert calibration(x, 120, True) == rolling


def test_history_size_and_invalid_targets():
    with pytest.raises(ValueError):
        calibration(history(), 59, True)
    with pytest.raises(ValueError):
        pick({80: np.nan}, 0.3)
    assert pick({90: 0.75, 70: 0.25}, 0.50) == 70


def test_inherit_preserves_risk_and_positions_but_resets_measurement():
    book = SimpleNamespace(
        nav=130,
        peak=142,
        dd=-0.3,
        exposure=50,
        bars=70,
        fees=3,
        orders=["buy"],
        cash=42,
        held={"ABC": {"qty": 3}},
        mixed={"factor": 0.75},
        claims=[(2, 5)],
    )
    clone = inherit(book)
    assert clone.nav == clone.peak == 130 and not clone.orders
    assert clone.dd == clone.exposure == clone.fees == clone.bars == 0
    assert clone.cash == 42 and clone.mixed == book.mixed and clone.claims == book.claims
    clone.held["ABC"]["qty"] = 10
    assert book.held["ABC"]["qty"] == 3 and book.orders == ["buy"]


@pytest.mark.parametrize(
    ("column", "value", "key"),
    [("delta_exposure", 1.01, "matched"), ("delta_end", 0, "balances"), ("delta_dd", -1.001, "risk")],
)
def test_one_failed_gate_disqualifies(column, value, key):
    main = pd.DataFrame(
        {"arm": ["H", "R", "posthoc"], "delta_dd": -1.0, "delta_exposure": [5.0, 5.0, 1.0], "delta_end": 1.0}
    )
    windows = pd.DataFrame({"arm": ["H"] * 15 + ["R"] * 15, "delta_end": ([1.0] * 8 + [0.0] * 7) * 2})
    assert all(passed(main, windows).values())
    main.loc[2, column] = value
    assert not passed(main, windows)[key]
    windows.loc[0, "delta_end"] = 0
    assert not passed(main, windows)["majority"]
