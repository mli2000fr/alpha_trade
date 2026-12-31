"""E105 timing, execution and separation from baseline tests."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import PilotSettings
from scripts.research.us_e105_replay import ProtectedBook, revised
from scripts.research.us_e105_review import quote, trace
from scripts.research.us_e105_sensitivity import OmitBook, without


@pytest.mark.parametrize(("close", "expected"), [(110, [95, 97.5, 100, 105]), (100, [95] * 4), (99, [95] * 4)])
def test_stop_ladder(close, expected):
    assert [revised(arm, 100, close, 95) for arm in "ABCD"] == expected
    assert revised("B", 100, 110, 99) == 99
    with pytest.raises(ValueError):
        revised("D", 100, np.nan, 95)


def market(close=110):
    dates = pd.bdate_range("2026-03-02", periods=11)
    prices = SimpleNamespace(dates=dates, cols={"X": 0}, close=np.full((11, 1), float(close)))
    tape = {str(d.date()): {"X": np.array([[100.0, 99.0, 100.0]])} for d in dates}
    for day in dates[5:]:
        tape[str(day.date())]["X"] = np.array([[111.0, 109.0, 111.0]])
    tape[str(dates[4].date())]["X"] = np.array([[100.0, 96.0, float(close)]])
    return SimpleNamespace(prices=prices, t=tape)


def run(m, arm, n, factory=ProtectedBook, **kw):
    log = []
    book = factory("account", PilotSettings(), 100000, 0.0008, 0.065, arm=arm, prices=m.prices, log=log, meta={}, **kw)
    for i, ts in enumerate(m.prices.dates[:n]):
        d = ts.date()
        book.settle(d, i, {"X": 100}, m.t[str(d)], 1, [], {"X": 0.1} if i == 0 else {})
    return book, log


def test_fifth_low_does_not_trigger_tomorrows_stop():
    m = market()
    m.prices.close[5:] = 200
    book, log = run(m, "D", 10)
    assert book.held["X"]["stop"] == 105 and len(log) == 1
    assert log[0]["decision"] == "2026-03-06"
    assert book.orders[0]["stop"] == 95
    out, _ = run(m, "D", 11)
    assert out.orders[-1]["reason"] == "HORIZON_OPEN" and out.orders[-1]["holding_days"] == 10


def test_gap_can_cross_even_a_protected_entry():
    m = market()
    m.t["2026-03-09"]["X"] = np.array([[96.0, 91.0, 92.0]])
    book, _ = run(m, "C", 6)
    assert book.orders[-1]["price"] == 96 and book.orders[-1]["reason"] == "STOP_GAP"
    assert book.orders[-1]["pnl"] < 0
    assert trace(m)("2026-03-02", "X", 100.0, 95.0, 6, "C")[1] == ("2026-03-09", "STOP_GAP", 96.0, 0)


def test_exit_on_fifth_session_is_never_revised():
    m = market()
    m.t["2026-03-06"]["X"][0, 1] = 94.0
    book, log = run(m, "B", 6)
    assert log == [] and book.orders[-1]["price"] == 95
    assert book.orders[-1]["holding_days"] == 4


def test_gain_protection_runs_only_after_fifth_profitable_close():
    m = market(99)
    m.prices.close[5:] = 150
    book, log = run(m, "D", 9)
    assert len(log) == 1 and book.held["X"]["stop"] == 95


def test_bar_crossing_and_horizon_priority():
    bars = np.array([[101.0, 100.5, 101.0], [101.0, 98.0, 100.0]])
    assert quote(bars, 100, 5) == ("STOP", 100, 10)
    assert quote(bars, 105, 10) == ("HORIZON_OPEN", 101.0, 0)
    assert quote(bars, 95, 9) is None


def test_sensitivity_skips_only_one_entry():
    m = market()
    m.t["2026-03-09"]["X"] = np.array([[100.0, 96.0, 99.0]])
    saved, _ = run(m, "B", 6, OmitBook, skip=("2026-03-02", "X"))
    assert saved.held["X"]["stop"] == 95
    for other in (("2026-03-03", "X"), ("2026-03-02", "Y")):
        sold, _ = run(m, "B", 6, OmitBook, skip=other)
        assert sold.orders[-1]["price"] == 97.5


def test_sensitivity_preserves_other_ranks_and_later_requests():
    days = [SimpleNamespace(day=d) for d in ("2026-03-02", "2026-03-03")]
    original = {"Y": 1, "X": 0.5, "Z": 0.5}
    out = without([original, original], days, [("2026-03-02", "X")])
    assert list(out[0].items()) == [("Y", 1), ("Z", 0.5)]
    assert list(out[1]) == list(original) == ["Y", "X", "Z"]
