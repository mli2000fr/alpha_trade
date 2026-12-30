"""Early stops reserve capacity only until the counterfactual original exit."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import PilotSettings
from scripts.research.us_e106_replay import ReservedBook


def account(positions=1):
    prices = SimpleNamespace(
        dates=pd.bdate_range("2026-03-02", periods=12), cols={"X": 0, "Y": 1}, close=np.full((12, 2), 105.0)
    )
    book = ReservedBook(
        "account",
        PilotSettings(sizing="P2-P4", mixed_protection=True, positions=positions),
        100000,
        0.0008,
        0.065,
        prices=prices,
        log=[],
        meta={},
        locks=[],
        ledger=[],
    )
    for i in range(5):
        day(book, i, targets={"X": 0.2} if i == 0 else {})
    assert book.held["X"]["stop"] == 97.5
    return book


def day(book, i, px=100.0, low=99.0, targets=None):
    tape = {"X": np.array([[px, low, px]]), "Y": np.array([[100.0, 99.0, 100.0]])}
    return book.settle(
        book.prices.dates[i].date(), i, {"X": px, "Y": 100.0}, tape, 1, [], {"Y": 0.2} if targets is None else targets
    )


def test_opening_gap_reserves_slot_until_original_expiry():
    b = account()
    assert not day(b, 5, 96, 96)
    assert b.ledger[-1]["reserved"] == pytest.approx(200 * 96 * (1 - 0.0008))
    for i in range(6, 10):
        assert not day(b, i, targets={"X": 0.2, "Y": 0.2})
    assert list(day(b, 10, targets={"X": 0.2, "Y": 0.2})) == ["Y"]
    assert b.locks[0]["openings"] == 5 and not b.pending


def test_gap_below_both_stops_permits_immediate_use():
    b = account()
    assert list(day(b, 5, 93, 92)) == ["Y"]
    assert not b.locks


def test_intraday_shadow_crossing_does_not_release_at_open():
    b = account()
    day(b, 5, 100, 96)
    assert not day(b, 6, 99, 94)
    assert b.locks[0]["openings"] == 1 and b.locks[0]["timing"] == "session"
    assert list(day(b, 7)) == ["Y"]


def test_next_open_below_original_stop_allows_replacement():
    b = account()
    day(b, 5, 100, 96)
    assert list(day(b, 6, 94, 93)) == ["Y"]
    assert b.locks[0]["openings"] == 0


def test_reserved_cash_not_spent_even_with_a_free_slot():
    b = account(2)
    b.cash = 500.0
    assert list(day(b, 5, 96, 96)) == ["Y"]
    assert b.held["Y"]["qty"] == 4
    assert b.cash >= b.ledger[-1]["reserved"] > 19000
