from types import SimpleNamespace

import numpy as np
import pytest

from scripts.research.us_e76_replay import Sleeve, funding, spread, summarize, target


def test_decision_lags_return():
    history = {"C5": [100, 110, 110, 110, 110, 120], "B5": [100] * 6}
    assert spread(history, 5) == pytest.approx(0.2)
    assert spread(history, 10) is None
    assert target("B", 0.5, {5: None}) == 0.5
    assert target("C", 0.5, {5: 0.2, 10: None, 20: None}) == 0.5
    assert target("B", 0.5, {5: 0}) == 0.5
    assert target("A", 0.7, {5: 0.1}) == 0.5


@pytest.mark.parametrize("arm,high,low", [("B", 0.75, 0.25), ("C", 0.7, 0.3)])
def test_progressive_and_bounded(arm, high, low):
    w = 0.5
    for direction, bound in [(1, high), (-1, low)]:
        for _ in range(12):
            update = target(arm, w, dict.fromkeys([5, 10, 20], direction * 0.05))
            assert abs(update - w) <= 0.050000001 and low <= update <= high
            w = update
        assert w == pytest.approx(bound)


def test_one_negative_vote_limits_concentration():
    assert target("C", 0.55, {5: -0.1, 10: 0.1, 20: 0.1}) == pytest.approx(0.5 + 0.2 / 3)


@pytest.mark.parametrize(
    "cash_c,cash_b,w,delta",
    [(2000, 3100, 0.7, 3100), (2000, 3100, 0.25, -2000), (-2, -3, 0.5, 0), (50000, 50000, 0.7, 20000)],
)
def test_transfer_limited_to_cash(cash_c, cash_b, w, delta):
    assert funding(100000, w, 50000, cash_c, cash_b) == pytest.approx(delta)


def test_transfer_cannot_trigger_alert_or_change_return():
    s = Sleeve([SimpleNamespace(spy_open=400)], 8, 50000.0)
    s.risk["nav"] = [52000.0, 50000.0]
    s.book.mixed.closes = [[52000.0, 390], [50000.0, 400]]
    s.flow(-15000.0)
    assert s.book.cash == s.book.nav == 35000
    np.testing.assert_allclose(s.risk["nav"], [36400.0, 35000.0])
    np.testing.assert_allclose(s.book.mixed.closes, [[36400.0, 390], [35000.0, 400]])
    with pytest.raises(ValueError):
        s.flow(-36000.0)


def test_synchronous_peak_does_not_precede_earlier_low():
    row = {
        "date": "2026-07-01",
        "prior": 100,
        "nav": 120,
        "low": 90,
        "high": 120,
        "within": -0.05,
        "goal": 0.5,
        "actual": 0.5,
        "fees": 0,
        "buys": 0,
        "moved": 0,
        "gross_sum": 1,
        "bars": 1,
        "largest": 0.2,
        "overlap": 1,
        "positions": 5,
    }
    assert summarize([row], {})["dd"] == pytest.approx(-0.10)
    other = dict(row, prior=120, nav=110, low=96, high=130)
    assert summarize([row, other], {})["dd"] == pytest.approx(-0.2)
