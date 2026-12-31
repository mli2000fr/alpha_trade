"""E107. Test timing, conditional capacity, ranking and historical votes."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import PilotSettings
from scripts.research.us_e107_replay import SelectiveBook, allowed, features


def account(mode="B", positions=1):
    prices = SimpleNamespace(
        dates=pd.bdate_range("2026-03-02", periods=12), cols={"X": 0, "Y": 1, "Z": 2}, close=np.full((12, 3), 105.0)
    )
    b = SelectiveBook(
        "account",
        PilotSettings(sizing="P2-P4", mixed_protection=True, positions=positions),
        100000,
        0.0008,
        0.065,
        prices=prices,
        log=[],
        meta={},
        mode=mode,
        locks=[],
        ledger=[],
        attempts=[],
        support={},
    )
    for i in range(5):
        day(b, i, targets={"X": 0.2} if i == 0 else {})
    assert b.held["X"]["stop"] == 97.5
    return b


def day(b, i, px=100.0, low=99.0, targets=None, votes=1, growing=False):
    d = b.prices.dates[i].date()
    tape = {s: np.array([[100.0, 99.0, 100.0]]) for s in ("Y", "Z")}
    tape["X"] = np.array([[px, low, px]])
    b.support.update({(str(d), "Y"): (votes, growing), (str(d), "Z"): (4, False)})
    return b.settle(d, i, {"X": px, "Y": 100.0, "Z": 100.0}, tape, 1, [], {"Y": 0.2} if targets is None else targets)


@pytest.mark.parametrize(
    ("mode", "votes", "up", "ok"),
    [
        ("A", 1, False, True),
        ("B", 2, True, False),
        ("B", 3, False, True),
        ("C", 3, True, False),
        ("C", 4, False, True),
        ("D", 5, False, False),
        ("D", 2, True, True),
    ],
)
def test_rules_at_gap(mode, votes, up, ok):
    b = account(mode)
    assert bool(day(b, 5, 96, 96, votes=votes, growing=up)) == ok
    assert b.attempts[0]["filled"] == ok and bool(b.pending) != ok


def test_rejected_then_accepted_in_rank_order():
    b = account()
    assert list(day(b, 5, 96, 96, targets={"Y": 0.2, "Z": 0.2})) == ["Z"]
    assert [r["filled"] for r in b.attempts] == [False, True]
    assert b.locks[0]["replacement"] == "Z" and not b.pending


def test_free_slot_is_used_first():
    b = account("C", 2)
    assert list(day(b, 5, 96, 96, targets={"Y": 0.2, "Z": 0.2})) == ["Y", "Z"]
    assert len(b.attempts) == 1 and b.attempts[0]["symbol"] == "Z"


def test_failed_buy_leaves_reservation():
    b = account()
    assert not day(b, 5, 96, 96, targets={"Z": 0.00001})
    assert b.attempts[0]["allowed"] and not b.attempts[0]["filled"] and b.pending
    assert list(day(b, 6, votes=3)) == ["Y"]


def test_intraday_stop_not_used_for_morning_purchase():
    b = account()
    assert not day(b, 5, 100, 96, votes=4)
    assert not b.attempts
    assert not day(b, 6, 99, 94)
    assert b.locks[0]["timing"] == "session"
    assert list(day(b, 7)) == ["Y"]


def test_original_gap_and_expiry_release_without_vote_gate():
    b = account()
    assert list(day(b, 5, 94, 93)) == ["Y"] and not b.attempts
    b = account()
    for i in range(5, 10):
        assert not day(b, i, 96, 96)
    assert list(day(b, 10)) == ["Y"] and b.locks[0]["timing"] == "open"


@pytest.mark.parametrize(
    ("series", "growing"),
    [([0, 0, 1, 2], True), ([1, 1, 1, 3], True), ([2, 0, 1, 2], False), ([0, 0, 0, 4], False), ([1, 2, 2, 2], False)],
)
def test_count_history_is_causal(series, growing):
    cal = pd.DataFrame({"offset": 20, "entry": range(1, 6), "signal": range(5), "completed": range(5)})
    signals = pd.concat([cal.assign(bp=8), cal.assign(bp=18)])
    vals = np.array([*series, 5])
    votes = cal.drop(columns="completed").assign(
        symbol="Y", votes=vals, **{f"R{81 + j}": (vals > j) * 0.1 for j in range(5)}
    )
    r = cal.iloc[[3]].assign(symbol="Y", votes=series[3], v1=series[2], A=0.2)
    assert features(r, signals, votes[votes.votes > 0]).growing.item() == growing
    with pytest.raises(ValueError):
        allowed("B", 0, True)
