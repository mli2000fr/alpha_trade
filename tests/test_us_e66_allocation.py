from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e66_allocation as sizing
from scripts.research.us_e66_review import compare


def test_oracle_uses_session_gaps_and_current_rank():
    dates = pd.bdate_range("2026-01-02", periods=6)
    pool = pd.DataFrame({"date": dates, "symbol": "A", "oracle_rank": [1, 180, 11, 190, 21, 1]})
    ranks = sizing.oracle_levels(pool, dates)
    assert ranks[dates[4]]["A"] == pytest.approx((2, 5))
    assert dates[3] not in ranks
    assert ranks[dates[2]]["A"][0] == 0
    assert ranks[dates[5]]["A"][0] == 0
    pool.loc[2, "oracle_rank"] = 230
    score, loss = sizing.oracle_levels(pool, dates)[dates[4]]["A"]
    assert score == 0 and np.isnan(loss)


def test_persistent_inversion_resets():
    x = pd.DataFrame({"regime": ["inverted"] * 5 + ["degraded", "inverted", "normal"]})
    assert list(sizing.regime_levels(x).values()) == [2, 2, 2, 2, 3, 1, 2, 0]
    with pytest.raises(ValueError):
        sizing.regime_levels(x.iloc[::-1])


@pytest.mark.parametrize(("close", "expected"), [(99, 0), (98, 1), (95, 2), (92, 3), (90, 3)])
def test_account_uses_ten_completed_sessions(close, expected):
    assert sizing.portfolio_level([100] * 9 + [close]) == 0
    assert sizing.portfolio_level([50] + [100] * 10 + [close]) == expected


def test_market_cannot_use_execution_day():
    dates = pd.bdate_range("2025-01-02", periods=61)
    d = SimpleNamespace(signal=dates[-2], day=dates[-1])
    pool = pd.DataFrame({"date": [d.signal], "symbol": ["Z"], "oracle_rank": [12]})
    states = pd.DataFrame({"regime": ["normal"]}, index=[d.signal])
    prices = pd.Series([100] * 59 + [95, 120], index=dates)
    sizing.prepare([d], pool, states, prices)
    assert d.market == 3
    assert sizing.market_level(prices.to_numpy()) == 0
    assert sizing.market_level(prices.to_numpy()[1:-1]) == 0
    d.day = d.signal
    with pytest.raises(ValueError):
        sizing.prepare([d], pool, states, prices)


def test_combination_and_bounds():
    assert [sizing.multiplier(a, 0, 1, 2, 3) for a in sizing.ARMS] == [1, 0.75, 1, 0.75, 0.5, 0.25, 0.5]
    assert sizing.multiplier("G", 3, 3, 3, 3) == 0.25
    with pytest.raises(ValueError):
        sizing.multiplier("G", 4, 0, 0, 0)


def test_control_uses_weights_and_does_not_change_guide():
    stamp = date(2026, 1, 5)
    tape = {s: np.array([[100.0, 100.0, 100.0]]) for s in "XY"}
    day = SimpleNamespace(
        day=stamp,
        signal="2026-01-02",
        market=1,
        regime=2,
        oracle={"X": (0, 0.0), "Y": (2, 7.0)},
        spy=100.0,
        tape=tape,
        inputs=(stamp, 0, dict.fromkeys(tape, 100.0), tape, 1, []),
    )
    guide = {"X": 0.15, "Y": 0.05}
    row, _, decisions, orders = sizing.comparison([day], [guide], "C", 8, historical=True, trace=True)
    assert row["factor"] == pytest.approx(0.875)
    assert [r["target"] for r in decisions] == pytest.approx([0.15, 0.025])
    assert [r["symbol"] for r in orders] == list(guide)
    assert guide == {"X": 0.15, "Y": 0.05}
    assert row["reduced"] == 1


def test_one_failed_restart_blocks_follow_up_at_both_costs():
    rows, history = [], []
    for arm in sizing.ARMS:
        for bp in (8, 18):
            history.append({"arm": arm, "period": "continuous", "bp": bp, "stress": -0.2 if arm == "A" else -0.1})
            periods = {"continuous": 1, "fresh": 1, "reference": 1}
            if bp == 8:
                periods.update(offset=24, winter_spring=75, summer=45)
            for period, count in periods.items():
                for i in range(count):
                    end = {"A": 120000, "B": 110000}.get(arm, 121000)
                    if period == "fresh" and arm == "E" and bp == 8:
                        end = 119999
                    rows.append(
                        {
                            "selection": "B5",
                            "arm": arm,
                            "period": period,
                            "offset": i,
                            "start": i,
                            "last": 200,
                            "bp": bp,
                            "dd": -0.2 if arm == "A" else -0.16,
                            "end": end,
                            "constant": 115000,
                        }
                    )
    result = compare(pd.DataFrame(rows), pd.DataFrame(history))
    e = result[result.arm == "E"]
    assert e.passed.tolist() == [False, True]
    assert not e.eligible.any()
    assert result[result.arm == "D"].eligible.all()
    assert not result[result.arm.isin(["A", "B"])].eligible.any()
