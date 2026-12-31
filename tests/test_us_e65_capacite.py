from datetime import date, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e65_capacity as cap
from scripts.research.us_e65_replay import opportunities
from scripts.research.us_e65_tickets import ticket


def day(k, price=100.0):
    symbols = "ABCDEF"
    prices = SimpleNamespace(
        close=np.full((15, 6), 100.0), ret=np.zeros((15, 6)), cols={s: i for i, s in enumerate(symbols)}
    )
    tape = {s: np.array([[price, price, price]]) for s in symbols}
    stamp = date(2026, 1, 5) + timedelta(days=k)
    return SimpleNamespace(
        j=k,
        i=k + 1,
        day=stamp,
        signal=pd.Timestamp(stamp) - pd.Timedelta(days=1),
        prices=prices,
        tape=tape,
        inputs=(stamp, k, dict.fromkeys(symbols, price), tape, 1, []),
    )


def full():
    book = cap.Book("account", cap.settings("G"), cap.TOTAL, 0.0008, 0.065)
    book.settle(*day(0).inputs, dict.fromkeys("ABCDE", 0.15))
    return book


@pytest.mark.parametrize(("arm", "n"), [("A", 5), ("C", 7), ("D", 10), ("E", 5), ("F", 5), ("G", 5)])
def test_budget(arm, n):
    for pilot in (False, True):
        cfg = cap.settings(arm, pilot)
        assert cfg.positions == n and cfg.weight * n == pytest.approx(1)
        assert cfg.capital == 100000 and cfg.mixed_protection != pilot


def test_reserve_and_open_guard():
    targets = {"A": 0.2, "B": 0.2}
    assert cap.reserve(targets, 3, set()) == {"A": 0.2}
    assert cap.reserve(targets, 3, {"B"}) == targets
    assert not cap.reserve(targets, 4, {"C"})
    assert not cap.qualified_open(day(0, 20.0), "A")
    assert cap.qualified_open(day(0, 75.0), "A")


def test_rotation_only_when_joint_decline_and_dominance():
    book = full()
    d = day(2)
    d.paths = {
        s: SimpleNamespace(oracle=-1, long=-0.02, oracle_rank=rank, long_probability=0.54)
        for rank, s in enumerate("ABCDE", start=10)
    }
    d.paths["F"] = SimpleNamespace(oracle=2, long=0.01, oracle_rank=4, long_probability=0.56)
    plan = cap.Proposal(["F"], {}, {"F"}, {"F": 0.15}, True, set())
    assert cap.challenger(book, d, plan, ()) == ("E", "F")
    d.paths["E"].long = np.nan
    assert cap.challenger(book, d, plan, ()) == ("D", "F")
    d.paths["F"].long_probability = 0.51
    assert cap.challenger(book, d, plan, ()) is None


def test_rotation_executes_both_legs_or_neither():
    book = full()
    d = day(3)
    assert cap.switch(book, d, ("A", "F"), 0) is None
    assert cap.switch(book, day(3, 90.0), ("A", "F"), 0.18) is None
    trial, bought = cap.switch(book, d, ("A", "F"), 0.18)
    assert set(bought) == {"F"} and set(trial.held) == set("BCDEF")
    assert trial.orders[-2]["reason"] == "E65_SWITCH" and trial.orders[-2]["holding_days"] == 3
    assert trial.orders[-2]["minute"] == 0 and set(book.held) == set("ABCDE")
    assert trial.fees > book.fees and trial.mixed.stops == [False]


def test_ticket_full_horizon_includes_costs_and_excludes_short_sample():
    span = [day(k) for k in range(11)]
    assert not ticket(span[:10], "A", 8)["complete"]
    result = ticket(span, "A", 8)
    assert result["age"] == 10 and result["amount"] == 20000 and result["pnl"] == pytest.approx(-32)
    assert ticket(span, "A", 18)["pnl"] == pytest.approx(-72)
    span[1] = day(1, 85.0)
    assert ticket(span, "A", 8)["reason_exit"] == "STOP_GAP"
    assert not ticket(span[:9], "A", 8)["complete"]


def test_missed_is_first_eligible_name_only():
    plan = cap.Proposal(list("ABCDEF"), {"B": 0.1, "C": 0.2}, set(), {}, True, {"D"})
    rows = list(opportunities(day(1), plan, ({"A"}, {"A"}, 1), {"B": 0.1}))
    assert [r["reason"] for r in rows] == [
        "held",
        "bought",
        "account_full",
        "blocked_or_pilot_held",
        "pilot_full",
        "pilot_full",
    ]
    assert [r["symbol"] for r in rows if r["first_missed"]] == ["C"]


def test_allocation_only_reduces_initial_weight():
    plan = cap.Proposal(["A"], {"A": 0.2}, set(), {"A": 0.16}, False, set())
    for arm, qty in (("A", 160), ("F", 120)):
        book = cap.Book("account", cap.settings(arm), 100000, 0.0008, 0.065)
        cap.settle(book, day(0), plan, arm, ())
        assert book.held["A"]["qty"] == qty
