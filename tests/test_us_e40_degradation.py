"""E40. Windows, alignment, strict declines, no lookahead and matching."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e40_degradation import signals, trajectory
from scripts.research.us_e40_replay import audit_guides, engine
from scripts.research.us_e40_review import matches


def panel(scores):
    s = pd.Series(scores, dtype=float)
    return signals(trajectory(s).assign(current=s))


def test_long_still_positive_while_score_falls():
    p = panel([0.75, 0.68, 0.59, 0.52])
    assert p.d3.tolist() == [False, False, False, True]
    assert p.loss3.iloc[-1] == pytest.approx(23)
    assert not p.d5.any() and not p.common3.any()


def test_single_shock_is_not_a_persistent_decline():
    p = panel([0.65, 0.65, 0.65, 0.65, 0.65, 0.60])
    assert p.day.iloc[-1] and p.simple5.iloc[-1]
    assert not p.d5.iloc[-1] and p.down5.iloc[-1] == 1


def test_exact_threshold_and_frequency():
    p = panel([0.65, 0.63, 0.63, 0.62, 0.62, 0.60])
    assert p.d5.iloc[-1] and not p.high5.iloc[-1]
    assert not panel([0.6, 0.57, 0.53, 0.50]).d3.iloc[-1]


def test_missing_intermediate_session_prevents_veto():
    p = panel([0.9, 0.8, np.nan, 0.7, 0.6, 0.55])
    assert not p.d5.iloc[-1] and not p.simple5.iloc[-1]
    assert pd.isna(p.loss5.iloc[-1])


def test_future_prices_cannot_change_past_decisions():
    s = np.linspace(0.92, 0.56, 25)
    p = panel(s)
    q = panel([*s, 0.99, 0.1])
    pd.testing.assert_frame_equal(p, q.iloc[: len(p)])
    assert p.common3.equals(p.d3 & p.loss20.notna())
    assert p.common20.equals(p.d20)


@pytest.mark.parametrize("index", [[2, 1], [1, 1]])
def test_invalid_calendar(index):
    with pytest.raises(ValueError, match="calendar"):
        trajectory(pd.Series([0.7, 0.6], index=index))


def test_match_same_day_same_coverage_nearest_score_tie_break():
    p = pd.DataFrame(
        {
            "date": [1, 1, 1, 1, 2, 1],
            "symbol": ["Z", "C", "A", "B", "D", "E"],
            "current": [0.63, 0.64, 0.64, 0.63, 0.63, 0.68],
            "loss3": [6, 2, 2, np.nan, 1, 8],
            "d3": [True, False, False, False, False, True],
        }
    )
    assert matches(p, "d3") == [(0, 2)]


def test_direct_comparison_uses_same_initial_state(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(engine, "fork", lambda state: state.copy())
    monkeypatch.setattr(engine, "ranking", lambda day, state: (["A", "B"], {}))

    def purchase(state, history, day, names):
        assert not state and not history
        state.append(day)
        history.append(day)
        return {names[0]: 1}

    monkeypatch.setattr(engine, "guide_day", purchase)
    guides, rows = audit_guides([SimpleNamespace(signal="t", day="t+1")], [], [], {"t": {"A"}}, "d5")
    assert rows[0]["changed"] and rows[0]["before"] == "A" and guides == [{"B": 1}]
