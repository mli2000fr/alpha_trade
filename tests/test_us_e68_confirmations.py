from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e68_confirmations import Gate, breadth, qualifies
from scripts.research.us_e68_events import delay

NO = (False, False, False)
YES = (True, True, True)


@pytest.mark.parametrize(("arm", "streak"), [("V", 1), ("A", 2), ("B", 3)])
def test_streak_minimum(arm, streak):
    assert not qualifies(arm, streak - 1, YES)
    assert qualifies(arm, streak, NO)


@pytest.mark.parametrize("arm", "CDE")
def test_both_signals_must_be_present(arm):
    flags = tuple(arm == s for s in "CDE")
    assert not qualifies(arm, 0, flags)
    assert qualifies(arm, 1, flags)
    assert not qualifies(arm, 3, tuple(not f for f in flags))


def test_confirmation_cancel_and_next_episode():
    g = Gate()
    assert g.advance("C", 3, 1, YES) == "risk"
    assert g.advance("C", 2, 1, NO) == "wait" and g.cut == 3
    assert g.advance("C", 3, 1, YES) == "risk"
    assert g.advance("C", 3, 2, YES) == "hold" and g.cut == 3
    assert g.advance("C", 1, 3, YES) == "confirmed" and g.cut == 0
    assert g.advance("C", 1, 0, NO) == "hold" and g.cut == 0


def test_pending_expires_without_extending_on_new_easing():
    g = Gate(previous=3, cut=3)
    for remaining, level in enumerate([2, 2, 1, 0]):
        assert g.advance("D", level, 1, NO) == "wait" and g.remaining == 4 - remaining
    assert g.advance("D", 0, 2, NO) == "expired" and g.cut == 0


def test_event_calendar_counts_fifth_close_not_sixth():
    assert delay("E", [1] + [0] * 6, [1] * 7, [NO] * 5 + [YES, NO], 1) == 4
    assert delay("E", [1] + [0] * 6, [1] * 7, [NO] * 6 + [YES], 1) is None
    assert delay("E", [1, 0, 1, 0], [1] * 4, [NO, NO, YES, YES], 1) is None
    with pytest.raises(ValueError):
        delay("A", [1, 1], [1, 1], [YES, YES], 1)


def sample():
    dates = pd.bdate_range("2026-01-02", periods=3)
    prices = SimpleNamespace(
        dates=dates,
        cols={s: i for i, s in enumerate("ABCDEFG")},
        open=np.full((3, 7), 100.0),
        split=np.ones((3, 7)),
        close=np.full((3, 7), 100.0),
    )
    prices.close[1, :3] = 101
    pool = pd.DataFrame(
        {
            "date": dates[0],
            "symbol": list("ABCDEFG"),
            "oracle_rank": [1, 2, 3, 4, 5, 6, 180],
            "long_probability": 0.6,
            "long_auc": 0.55,
        }
    )
    return pool, prices, dates


def test_breadth_uses_previous_members_and_no_future_price():
    pool, prices, dates = sample()
    later = pool.assign(date=dates[1], long_probability=0.2)
    x = breadth(pd.concat([pool, later]), prices, dates, {})
    assert np.isnan(x.share.iloc[0]) and np.isnan(x.share.iloc[2])
    assert x.share.iloc[1] == 0.5
    prices.close[2, :] = 999
    prices.close[1, 6] = 102
    assert breadth(pool, prices, dates, {}).share.iloc[1] == 0.5


def test_breadth_guard_and_eligibility():
    pool, prices, dates = sample()
    prices.split[1, 4] = 2
    assert breadth(pool, prices, dates, {}).share.iloc[1] == pytest.approx(0.6)
    prices.close[1, 5] = 180
    assert np.isnan(breadth(pool, prices, dates, {}).share.iloc[1])
    pool["long_auc_available_date"] = dates[1]
    with pytest.raises(ValueError):
        breadth(pool, prices, dates, {})
