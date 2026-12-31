from datetime import date

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e22_sorties as study
from scripts.research.us_e22_review import reconcile


def position():
    return {"entry": "2022-01-04", "index": 0, "price": 100.0, "stop": 95.0, "qty": 7, "div": 0.0}


def account():
    book = study.Book("account", study.CFG, 4000, 0.0008, 0)
    book.mixed = study.ExitPolicy(book.mixed)
    book.held["A"] = position()
    return book


def test_net_trigger_once_and_no_price_change_on_decision():
    lot = position()
    assert not study.decide(lot, "half15", 115, [], 0.0008)
    assert study.decide(lot, "half15", 116, [], 0.0008)
    assert lot["qty"] == 7
    assert not study.decide(lot, "half15", 120, [], 0.0008)


def test_reversal_requires_two_declines_and_minimum_pullback():
    lot = position()
    decisions = [study.decide(lot, "fade", c, [], 0.0008) for c in [112, 111, 110, 111, 109, 108, 105]]
    assert decisions == [False, False, False, False, False, True, False]


@pytest.mark.parametrize(("sigma", "price"), [(0, 115.2), (0.03, 112.8), (0.2, 108.0)])
def test_trail_width_and_monotonicity(sigma, price):
    lot = position()
    series = np.array([0.5] * 40 + [sigma, -sigma] * 10)
    study.decide(lot, "trail", 120, series, 0.0008)
    assert lot["stop"] == pytest.approx(price)
    study.decide(lot, "trail", 117, np.array([0.2, -0.2] * 10), 0.0008)
    assert lot["stop"] >= price


def test_floor_covers_costs_but_gap_fills_at_open():
    b = account()
    study.decide(b.held["A"], "floor", 112, [], b.fee)
    assert b.held["A"]["stop"] == 100.17
    b.mixed.half = ["A"]
    b.settle(date(2022, 1, 5), 1, {}, {"A": np.array([[94.0, 92.0, 101.0]])}, 1, [], {})
    assert b.orders[-1]["reason"] == "STOP_GAP" and b.orders[-1]["price"] == 94.0
    assert b.mixed.cancelled == 1 and len(b.orders) == 1


def test_mixed_restores_only_its_own_shares():
    b = account()
    s = b.mixed
    s.pending = {"A": -2}
    s.half = ["A"]
    s.execute(b, date(2022, 1, 5), {"A": 108.0}, 0)
    lot = b.held["A"]
    assert lot["qty"] == 3 and lot["sold22"] == 2
    s.pending = {"A": 4}
    s.execute(b, date(2022, 1, 6), {"A": 110.0}, 0)
    assert lot["qty"] == 5 and study.restorable(lot) == 0


@pytest.mark.parametrize(("qty", "price"), [(1, 110), (3, 49)])
def test_no_small_sale(qty, price):
    b = account()
    b.held["A"]["qty"] = qty
    b.mixed.half = ["A"]
    b.mixed.execute(b, date(2022, 1, 5), {"A": price}, 0)
    assert not b.orders and b.mixed.skipped == 1


def test_next_open_and_horizon_partial_fees_and_dividends():
    b = account()
    b.held.clear()
    d = date(2022, 1, 4)
    t = {"A": np.array([[100.0, 96.0, 118.0]])}
    b.settle(d, 0, {"A": 100.0}, t, 1, [], {"A": 0.2})
    assert study.decide(b.held["A"], "half15", 118, [], b.fee)
    b.mixed.half = ["A"]
    b.settle(date(2022, 1, 5), 1, {}, {"A": np.array([[112.0, 111.0, 113.0]])}, 1, [], {})
    assert b.orders[-1]["price"] == 112 and b.orders[-1]["qty"] == 4
    b.settle(date(2022, 1, 18), 10, {}, {"A": np.array([[130.0, 90.0, 101.0]])}, 1, [("A", 1.0, date(2022, 1, 18))], {})
    last = b.orders[-1]
    assert last["reason"] == "HORIZON_OPEN" and last["initial_qty"] == 8
    assert last["pnl"] == pytest.approx((4 * 112 + 4 * 130) * 0.9992 - 800 * 1.0008 + 4)
    assert last["pnl"] == pytest.approx(b.nav - 4000)
    frame = pd.DataFrame(b.orders).assign(mode="account", arm="half15", bp=8)
    assert reconcile(frame) == 1
    frame.loc[1, "price"] += 1
    with pytest.raises(AssertionError):
        reconcile(frame)


def test_changed_entry_rejected():
    trade = {"day": "2022-02-02", "symbol": "A", "price": 23, "qty": 10, "reason": "OPEN"}
    with pytest.raises(ValueError, match="Changed entry"):
        study.pair([trade], [{**trade, "qty": 11}], "trail", 8)
