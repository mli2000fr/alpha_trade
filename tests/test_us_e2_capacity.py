"""Offline regression tests for E2. No research archives required."""
from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e2_capacity import (
    Book, CFG, advance, check_account, fork, opening, proposal, terminal,
)
from scripts.research.us_e2_report import bootstrap, nonoverlap


def setup_day(pilot=False):
    book = Book("pilot" if pilot else "account", CFG, 4000, .0008, .065)
    book.cash = 0.
    for s, i in zip("BACDE", [2, 2, 4, 5, 6]):
        book.held[s] = dict(qty=200 if pilot else 8, price=100., index=i, entry=f"2026-01-0{i}", stop=95., div=0.)
    d = SimpleNamespace(day=date(2026, 1, 12), j=10, div=[], px={"F": 50., "G": 2000.},
                        tape={s: np.full((2, 3), 100.) for s in "ABCDEFG"}, n=2, spy=600.)
    d.tape["F"][:] = 50.
    return book, d


def test_oldest_first_stable_and_exclusions():
    p, d = setup_day(pilot=True)
    for _ in range(3):
        p.loss.record("F", -1, d.day, "buy")
    assert proposal(p, d, ["A", "F", "G"]) == ("CANDIDATE", "B", "G")
    assert proposal(p, d, ["A", "F"])[0] == "NO_NEW_NAME"
    d.tape["C"][1, 1] = 50.
    assert proposal(p, d, ["G"])[0] == "CANDIDATE"
    d.tape["C"][0, 0] = 95.
    assert proposal(p, d, ["G"])[0] == "PILOT_EXIT"
    d.tape["C"][0, 0] = 100.
    p.held["D"]["index"] = 0
    assert proposal(p, d, ["G"])[0] == "PILOT_EXIT"


def test_reject_if_follower_has_space_or_different_lot():
    b, d = setup_day()
    assert check_account(b, d, "B", "F", 2) == "READY"
    assert check_account(b, d, "B", "F", 1) == "DIFFERENT_INCUMBENT"
    d.tape["C"][0, 0] = 90.
    assert check_account(b, d, "B", "F", 2) == "FOLLOWER_EXIT"
    del b.held["C"]
    assert check_account(b, d, "B", "F", 2) == "FOLLOWER_SPACE"


def test_forced_sale_uses_open_dividend_and_non_stop_without_touching_original():
    b, d = setup_day()
    d.div = [("B", 2., date(2026, 1, 20))]
    b.mixed.pending["B"] = -4
    a = fork(b)
    assert opening(a, d) == 4016
    assert list(advance(a, d, {"F": .2}, "B")) == ["F"]
    assert a.orders[0]["reason"] == "E2_SWITCH" and a.orders[0]["holding_days"] == 8
    assert a.orders[0]["dividend"] == 16 and a.orders[1]["qty"] == 16
    assert a.stops == 0 and a.mixed.stops == [False]
    assert a.nav == pytest.approx(4016-1600*.0008)
    assert b.mixed.pending == {"B": -4} and not b.orders and b.held["B"]["index"] == 2
    assert not b.claims and b.nav == 4000


def test_no_fill_has_no_effect_on_reference():
    b, d = setup_day()
    assert not advance(fork(b), d, {"G": .2}, "B")
    assert set(b.held) == set("ABCDE") and not b.fees


def test_terminal_only_charges_mandatory_sales():
    b, d = setup_day()
    b.held["A"]["index"] = 0
    d.tape["C"][0, 0] = 90.
    d.tape["D"][0, 1] = 80.
    d.tape["D"][1, 2] = 30.
    b.mixed.pending["E"] = -4
    assert terminal(b, d) == pytest.approx(3920-1520*.0008)
    assert set(b.held) == set("BDE") and b.held["E"]["qty"] == 8
    assert [o["reason"] for o in b.orders] == ["HORIZON_OPEN", "STOP_GAP"]


def test_nonoverlap_in_exchange_sessions_and_missing_dates_not_imputed():
    assert nonoverlap(pd.DataFrame({"j":[15, 2, 7, 12, 22]})).j.tolist() == [2, 12, 22]
    x = np.arange(60, dtype=float)
    x[::2] = np.nan
    result = bootstrap(np.column_stack([x, x*2]), 5, 300)
    assert result.mean_bp.tolist() == [30., 60.]
    assert result.low.iat[1] == pytest.approx(2*result.low.iat[0])
