from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e23_perdants as m
from scripts.research import us_e23_portfolio as p


def test_observed_trend_volume_and_rebound():
    op = np.full((2, 3), 100.0)
    close = np.array([[98.0, 99.0, 97.0], [98.0, 99.0, 99.5]])
    x = m.features(
        op, op - 4, op + 1, close, np.array([[100, 100, 121], [100, 100, 95]]), np.full((2, 3), 0.01), np.full(2, 100.0)
    )
    assert x.failed.tolist() == [1, 0] and x.selling.tolist() == [1, 0]
    assert x.relative.iloc[0] == pytest.approx(-0.04)
    assert x.fade.iloc[1] == pytest.approx(99.5 / 98 - 1)


def test_future_prices_cannot_change_inputs():
    dates = pd.bdate_range("2023-01-02", periods=45)
    frames = [pd.DataFrame(100.0, index=dates, columns=["A", "SPY"]) for name in m.DATA]
    v = pd.DataFrame(
        [
            {
                "symbol": "A",
                "date": dates[30],
                "available": dates[41],
                "stop": 0.0,
                "large": 0.0,
                "net": 0.03,
                "stop3": 0.0,
                "selected": True,
            }
        ]
    )
    before, x = m.panel(v, frames, 3)
    for f in frames:
        f.iloc[34:] = 180
    after, y = m.panel(v, frames, 3)
    assert before.edge.iloc[0] != after.edge.iloc[0]
    assert before.decision.iloc[0] == dates[33]
    pd.testing.assert_frame_equal(x, y)
    assert before.valid.all() and after.valid.all()


def test_maturity_and_stop_exclusions():
    data = pd.DataFrame(
        {
            "entry": pd.to_datetime(["2023-12-01"] * 3 + ["2024-01-02"]),
            "available": pd.to_datetime(["2023-12-20", "2024-01-01", "2023-12-20", None]),
            "net": [0.1, 0.2, -0.05, np.nan],
            "selected": True,
            "valid": True,
            "stop3": [0, 0, 1, np.nan],
        }
    )
    train, test = m.split(data, 2024, 3)
    assert train.tolist() == [True, False, False, False] and test.tolist() == [False, False, False, True]


def test_no_sale_if_gain_possible_or_advantage_missing():
    x = pd.DataFrame(
        {
            "move": [-0.01, -0.01, -0.01, 0, 0.01],
            "stop_hat": 0.60,
            "large_hat": [0.05, 0, 0.03, 0.04, 0.02],
            "edge_hat": [-0.02, -0.004, np.nan, -0.005, -0.05],
        }
    )
    assert m.flags(x, 2).guard2.tolist() == [False, False, False, True, False]


@pytest.mark.parametrize(("opening", "reason"), [(96.0, "E23_EXIT"), (95.0, "STOP_GAP"), (91.0, "STOP_GAP")])
def test_opening_gap_priority_and_correct_age(opening, reason):
    b = p.Book("account", p.CFG, 4000, 0.0008, 0.0)
    b.held["A"] = {"entry": "2023-01-03", "index": 1, "price": 100.0, "stop": 95.0, "qty": 4, "div": 0.0}
    b.mixed.pending["A"] = -2
    day = SimpleNamespace(
        day=date(2023, 1, 6), j=4, tape={"A": np.array([[opening, 89.0, 109.0]])}, px={}, n=1, div=[], spy=100.0
    )
    orders = p.morning(b, day, {}, ["A"])
    assert len(orders) == 1
    o = orders[0]
    assert o["reason"] == reason and o["holding_days"] == 3 and o["price"] == opening and o["minute"] == 0
    assert b.mixed.stops == [reason == "STOP_GAP"]
    assert o["pnl"] == pytest.approx(4 * (opening * 0.9992 - 100 * 1.0008))


def test_signal_after_second_close_executed_only_on_next_open():
    b = p.Book("account", p.CFG, 4000, 0.0008, 0.0)
    dates = [date(2023, 1, i) for i in [3, 4, 5]]
    days = [
        SimpleNamespace(
            day=day,
            j=i,
            tape={"A": np.array([[price, 96.0, 98.0]])},
            px={"A": price},
            n=1,
            div=[],
            spy=100.0,
            method={"A": "FULL"},
        )
        for i, (day, price) in enumerate(zip(dates, [100.0, 98.0, 97.0], strict=True))
    ]
    _, _, _, orders = p.run(days, [{"A": 0.2}, {}, {}], b, 8, "flat2", {("2023-01-03", "A"): "2023-01-04"})
    assert len(orders) == 2 and orders[1]["day"] == "2023-01-05" and orders[1]["price"] == 97.0
    assert orders[1]["reason"] == "E23_EXIT" and not b.held
