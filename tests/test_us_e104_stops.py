"""Holding-period and stop regression checks for E104."""

from datetime import date, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import Book, PilotSettings
from scripts.research.us_e104_replay import FiveBook
from scripts.research.us_e104_review import diagnostic, marks


def settle(cls, n, stop=None, gap=False):
    book = cls("account", PilotSettings(), 100000, 0.0008, 0.065)
    for i in range(n):
        op = 90.0 if gap and i == stop else 100.0
        low = 89.0 if i == stop else op
        book.settle(
            date(2026, 1, 1) + timedelta(days=i),
            i,
            {"X": op},
            {"X": np.array([[op, low, op]])},
            1,
            [],
            {"X": 0.1} if i == 0 else {},
        )
    return book


@pytest.mark.parametrize(("cls", "age"), [(Book, 10), (FiveBook, 5)])
def test_exit_next_open_after_full_sessions(cls, age):
    assert "X" in settle(cls, age).held
    book = settle(cls, age + 1)
    assert not book.held
    assert book.orders[-1]["reason"] == "HORIZON_OPEN"
    assert book.orders[-1]["holding_days"] == age
    assert book.nav == pytest.approx(99984.0)


@pytest.mark.parametrize("when", [0, 1, 4])
def test_stop_before_expiry_unchanged(when):
    a = settle(Book, 6, when)
    b = settle(FiveBook, 6, when)
    assert a.orders == b.orders
    assert b.orders[-1]["price"] == 95.0
    assert b.orders[-1]["holding_days"] == when


def test_gap_and_expiry_priority():
    early = settle(FiveBook, 6, 3, True)
    assert early.orders[-1]["reason"] == "STOP_GAP" and early.orders[-1]["price"] == 90
    assert settle(FiveBook, 6, 5, True).orders[-1]["reason"] == "HORIZON_OPEN"
    assert settle(Book, 6, 5, True).orders[-1]["reason"] == "STOP_GAP"


def test_recovery_uses_observable_prices_and_exit_age():
    z = pd.DataFrame(
        {
            "stopped": [True] * 4 + [False],
            "holding_days": [4, 5, 2, 1, np.nan],
            "close5": [105, 110, 93, np.nan, 111],
            "buy": 100,
            "sale": [95, 95, 95, 95, np.nan],
            "open11": [101, 97, 90, np.nan, np.nan],
            "pnl": [-5, -5, -5, -5, np.nan],
            "reason": ["STOP", "STOP", "STOP_GAP", "STOP", None],
            "exit": [4, 5, 2, 1, np.nan],
            "available": [11, 11, 11, 2, 5],
        }
    )
    s = diagnostic(z)
    assert (s["early"], s["early_known"], s["recovered"], s["early_further_loss"]) == (3, 2, 1, 1)
    assert (s["positive_then_loss"], s["worse11"], s["recovered11"], s["open"]) == (1, 1, 1, 1)
    assert s["early_worse_both"] == 1


def test_split_after_entry_and_tape_open():
    dates = pd.bdate_range("2026-02-02", periods=11)
    p = SimpleNamespace(
        dates=dates, cols={"X": 0}, open=np.full((11, 1), 50.0), close=np.full((11, 1), 52.0), split=np.ones((11, 1))
    )
    p.split[0] = 4.0
    p.split[2] = 2.0
    t = {str(dates[5].date()): {"X": np.array([[51.0, 48.0, 49.0]])}}
    prices = marks(SimpleNamespace(prices=p, t=t), dates[0], "X")
    assert (prices["close5"], prices["open6"], prices["open11"]) == (104, 102, 100)
    assert prices["fallback_open11"] and not prices["fallback_open6"]
