from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e71_concentration import without_exception
from scripts.research.us_e71_detection import describe
from scripts.research.us_e71_rebonds import WINDOWS, market_features, rules


def test_suspension_only_changes_selected_flag_for_one_symbol():
    day = SimpleNamespace(votes={"STX": {"A": True, "D": True}, "TENB": {"D": True}})
    changed = without_exception([day], "STX", "D")[0]
    assert day.votes["STX"]["D"]
    assert changed.votes == {"STX": {"A": True, "D": False}, "TENB": {"D": True}}


def sample(**changes):
    values = {f"relative{n}": -0.02 for n in WINDOWS}
    values.update(
        ret5=-0.05,
        ret20=-0.08,
        prev3=-0.04,
        last3=-0.02,
        gain5=0,
        prob5=0.01,
        stable=False,
        pressure=0.01,
        prev_pressure=0.02,
    )
    return pd.DataFrame([{**values, **changes}])


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({}, "ABDF"),
        ({"relative5": 0}, ""),
        ({"relative20": np.nan}, ""),
        ({"ret5": -0.0499}, "A"),
        ({"ret5": 0.02, "ret20": -0.1}, "ABDF"),
        ({"prev3": 0, "last3": 0.02, "gain5": 1}, "ACD"),
        ({"prev3": -0.02, "stable": True, "prob5": np.nan, "gain5": 1}, "ACEF"),
        ({"stable": True, "prob5": np.nan}, "ABE"),
        ({"stable": True, "pressure": 0.02, "last3": -0.04}, "AD"),
    ],
)
def test_confirmation_f_needs_both_types_of_evidence(changes, expected):
    row = rules(sample(**changes)).iloc[0]
    assert "".join(key for key in "ABCDEF" if row[key]) == expected


def market():
    close = np.full((65, 2), 100.0)
    close[54:61, 0] = [100, 95, 90, 85, 84, 86, 87]
    prices = SimpleNamespace(
        close=close,
        open=close.copy(),
        split=np.ones_like(close),
        dates=pd.bdate_range("2025-01-01", periods=65),
        cols={"XYZ": 0, "SPY": 1},
    )
    x = sample(
        signal=prices.dates[60], symbol="XYZ", relative5=87 / 95 - 1, relative20=-0.13, last3=87 / 85 - 1, prev3=-0.15
    )
    return x, prices, np.ones_like(close)


def test_pressure_and_no_future_data():
    x, prices, v = market()
    v[58, 0] = 2
    before = market_features(x.copy(), prices, v, {})
    assert before.E.item()
    assert before.pressure.item() == pytest.approx(2 / 85 / 4)
    assert before.prev_pressure.item() == pytest.approx((5 / 100 + 5 / 95 + 5 / 90) / 3)
    prices.close[61:] = np.nan
    v[61:] = np.nan
    pd.testing.assert_frame_equal(before, market_features(x, prices, v, {}))


def test_missing_volume_blocks_pressure_only():
    x, prices, v = market()
    v[55, 0] = 0
    row = market_features(x, prices, v, {}).iloc[0]
    assert not row.E and np.isnan(row.pressure)
    assert row.B and row.F


def test_discontinuity_only_blocks_affected_windows():
    x, prices, v = market()
    prices.split[30, 0] = 2
    row = market_features(x, prices, v, {}).iloc[0]
    assert not row.H40 and not row.H60 and row.H20 and row.A


def test_peer_group_excludes_unrelated_declines():
    x = rules(pd.concat([sample(), sample(prob5=0), sample(ret5=0.01)], ignore_index=True))
    x = x.assign(
        selection="B5",
        bp=8,
        reduced=True,
        ret=[0.1, -0.1, 0.6],
        loss=[False, True, False],
        large=[False, False, True],
        stop=False,
    )
    row = describe(x, ["selection", "bp"]).query("rule=='F' and focus=='reduced'").iloc[0]
    assert row.n == row.other_n == 1
    assert row.other_mean == pytest.approx(-0.1)
    assert row.other_loss_rate == 1 and row.other_stop_rate == 0
