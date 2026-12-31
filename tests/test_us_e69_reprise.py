import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e68_confirmations import Gate
from scripts.research.us_e69_events import classify
from scripts.research.us_e69_reprise import HYBRIDS, Hybrid, indicators, votes


def test_window_includes_current_close_but_never_future_closes():
    spy = pd.Series(np.arange(100.0, 125.0))
    x = indicators(spy)
    for h in (3, 5, 10, 20):
        assert not x.loc[: h - 2, f"S{h}"].any()
        assert x.at[h - 1, f"slope{h}"] == pytest.approx(1)
    assert not x.M.iloc[:19].any() and x.M.iloc[19]
    spy.iloc[20:] = 12
    pd.testing.assert_frame_equal(x.iloc[:20], indicators(spy).iloc[:20])
    assert not indicators(spy).M.iloc[-1]


def test_flat_and_invalid_market():
    x = indicators(pd.Series([90.0] * 21))
    assert not x[list(HYBRIDS)].any().any()
    with pytest.raises(ValueError):
        indicators(pd.Series([100.0, np.nan]))
    with pytest.raises(ValueError):
        indicators(pd.Series([110.0, 101.0], index=[2, 1]))


@pytest.mark.parametrize(("streak", "up", "expected"), [(0, True, 0), (1, True, 1), (3, False, 1), (3, True, 2)])
def test_votes_are_simultaneous(streak, up, expected):
    assert votes("A", streak, {"A": up}) == expected


def test_partial_is_temporary_and_full_lasts_until_new_risk():
    state = Hybrid()
    assert state.advance("A", 3, 1, {"A": True}) == ("risk", 3)
    assert state.advance("A", 2, 3, {"A": False}) == ("partial", 1)
    assert state.advance("A", 1, 0, {"A": True}) == ("wait", 3)
    assert state.advance("A", 1, 1, {"A": True}) == ("partial", 1)
    assert state.advance("A", 1, 3, {"A": True}) == ("confirmed", 0)
    assert state.advance("A", 1, 0, {"A": False}) == ("hold", 0)
    assert state.advance("A", 2, 3, {"A": True}) == ("risk", 2)


@pytest.mark.parametrize(
    ("streak", "status", "cut"), [(0, "expired", 0), (1, "partial_expired", 1), (3, "confirmed", 0)]
)
def test_fifth_session_and_timeout(streak, status, cut):
    g = Hybrid(previous=2, defense=2)
    for level in (1, 1, 0, 0):
        assert g.advance("A", level, 0, {"A": True}) == ("wait", 2)
    assert g.advance("A", 0, streak, {"A": True}) == (status, cut)
    assert g.advance("A", 0, 0, {"A": False}) == ("hold", 0)


def test_monthly_substitution_reproduces_e68_c():
    g, control = Hybrid(), Gate()
    for level, streak, up in ((2, 0, True), (1, 1, False), (1, 2, True), (3, 0, False), (2, 0, False), (0, 1, True)):
        status = control.advance("C", level, streak, (up, False, False))
        assert g.advance("C", level, streak, {"A": up}) == (status, control.cut)


def test_common_event_ends_on_worsening():
    signals = [{"A": True}] * 6
    assert classify("A", [2, 1, 1, 2, 1, 0], [0, 1, 2, 3, 4, 5], signals, 1) == ("partial", 0)
    assert classify("A", [2, 1, 1, 1, 1, 0], [0, 1, 2, 3, 4, 5], signals, 1) == ("full", 2)
    assert classify("A", [2, 1, 1, 1, 1, 0], [0] * 6, signals, 1) == ("none", None)
