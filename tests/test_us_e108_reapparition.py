"""E108 sizing boundaries, limited histories and causal slot assignment."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import PilotSettings
from scripts.research.us_e108_replay import SizedBook, factors


@pytest.mark.parametrize(("gap", "back"), [(0, False), (1, False), (2, True), (5, True), (6, False), (8, False)])
def test_latest_presence_determines_gap(gap, back):
    scores = factors([2] + [0] * gap + [1] * (9 - gap))
    assert scores["gap"] == gap and scores["back"] == back
    assert scores["size_B"] == (1 if back else 0.75)
    assert scores["size_D"] == scores["size_B"]


@pytest.mark.parametrize(("previous", "expected"), [(1, 1.0), (2, 0.875), (5, 0.875)])
def test_strength_uses_last_nonzero_count(previous, expected):
    scores = factors([2, 0, 0, previous, 1, 1, 1, 0, 0, 0])
    assert scores["size_D"] == expected
    assert scores["size_B"] == 1.0 and scores["size_U"] == 0.75


@pytest.mark.parametrize(("days", "scale"), [(1, 0.75), (2, 0.75), (3, 0.875), (4, 0.875), (5, 1.0), (10, 1.0)])
def test_regularity(days, scale):
    assert factors([1] * days + [0] * (10 - days))["size_C"] == scale


def test_new_title_and_short_histories():
    fresh = factors([5] + [0] * 9)
    assert not fresh["back"] and fresh["size_D"] == 0.75
    early = factors([1, 0, 0, 1, 1, 1] + [np.nan] * 4)
    assert all(early["size_" + a] == 1.0 for a in "ABCDU")
    assert factors([1, 0, 0, 1, 0, 0, 0] + [np.nan] * 3)["size_C"] == 1.0
    for counts in [[0] * 10, [1, np.nan, 1] + [0] * 7, [1, 6] + [0] * 8, [1] * 9]:
        with pytest.raises(ValueError):
            factors(counts)


def book(mode, positions=1):
    prices = SimpleNamespace(
        dates=pd.bdate_range("2026-03-02", periods=12), cols={"X": 0, "Y": 1, "Z": 2}, close=np.full((12, 3), 105.0)
    )
    b = SizedBook(
        "account",
        PilotSettings(sizing="P2-P4", mixed_protection=True, positions=positions),
        100000,
        0.0008,
        0.065,
        prices=prices,
        log=[],
        meta={"arm": mode},
        strategy=mode,
        locks=[],
        ledger=[],
        attempts=[],
        support={},
        decisions={},
    )
    for i in range(7):
        day(b, i, targets={"X": 0.2} if i == 0 else {})
    assert b.held["X"]["stop"] == 97.5
    return b


def day(b, i, px=100.0, low=99.0, targets=None):
    d = b.prices.dates[i].date()
    tape = {s: np.array([[100.0, 99.0, 100.0]]) for s in ("Y", "Z")}
    tape["X"] = np.array([[px, low, px]])
    for s in ("Y", "Z"):
        b.support[str(d), s] = (1, False)
        b.decisions[str(d), s] = factors([1, 0, 0, 3, 0, 0, 0, 0, 0, 0])
    return b.settle(d, i, {"X": px, "Y": 100.0, "Z": 100.0}, tape, 1, [], {"Y": 0.2} if targets is None else targets)


@pytest.mark.parametrize(("mode", "ratio"), [("A", 1.0), ("B", 1.0), ("C", 0.75), ("D", 0.875), ("U", 0.75)])
def test_order_sized_once_before_share_rounding(mode, ratio):
    b = book(mode)
    day(b, 7, 96, 96)
    assert len(b.attempts) == 1 and b.attempts[0]["factor"] == ratio
    assert b.held["Y"]["qty"] == int((100000 - 20000 * 1.0008 + 200 * 96 * 0.9992) * 0.2 * ratio / 100)
    assert b.log[0]["arm"] == mode and not b.pending


def test_priority_and_regular_purchase_size():
    b = book("U", 2)
    assert list(day(b, 7, 96, 96, targets={"Y": 0.2, "Z": 0.2})) == ["Y", "Z"]
    assert b.held["Y"]["qty"] > b.held["Z"]["qty"]
    assert len(b.attempts) == 1 and b.attempts[0]["symbol"] == "Z"


def test_original_stop_and_intraday_exit():
    b = book("D")
    assert day(b, 7, 94, 93) and not b.attempts
    b = book("D")
    assert not day(b, 7, 100, 96)
    assert day(b, 8, 98, 94) and b.attempts[0]["factor"] == 0.875
