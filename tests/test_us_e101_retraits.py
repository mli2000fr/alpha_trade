"""Regression tests for the pre-open stock withdrawal study."""


from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e101_review import classify, forward, observations, paired, transitions
from scripts.research.us_e101_snapshots import e, snapshot


def test_ownership_distinguishes_removal_from_liquidation():
    from scripts.research.us_e101_checks import block_check, isolate

    x = pd.DataFrame({"state": ["removed"] * 3 + ["held"], "lost": 2, "still_owned": [0, 1, 2, 2]})
    assert isolate(x).state.tolist() == ["removed_free", "removed_partial", "removed_owned", "held"]
    y = pd.DataFrame({"entry": [*range(10), 0], "gap": [0.1] * 10 + [0.3]})
    assert block_check(y, list(range(10)), draws=10)["mean"] == pytest.approx(0.11)


def test_removed_is_not_a_sale():
    assert classify(False, False, True) == "removed"
    assert classify(True, False, True) == "filtered"
    assert classify(True, True, True) == "held"
    assert classify(True, True, False) == "other"


def test_identify_pilots_despite_new_arrival_and_mixed_causes():
    before = {"X": {"a", "b", "c", "d"}}
    today = {"X": {"a", "e"}}
    held = {"b": {"X"}, "c": {"X"}, "d": set()}
    short = {"b": {"X"}, "c": set(), "d": {"X"}}
    (r,) = transitions(before, today, short, short, held)
    assert (r["before"], r["now"], r["new"], r["lost"]) == (4, 2, 1, 3)
    assert (r["state"], r["owners"], r["removed_owned"]) == ("mixed", "b c", 1)
    assert (r["removed_pilots"], r["held_pilots"], r["other_pilots"]) == ("c", "b", "d")
    assert not transitions(today, {"X": {"c", "d"}}, short, short, held)


def test_disappearance_to_zero():
    (r,) = transitions({"X": {"a"}}, {}, {"a": {"X"}}, {"a": {"X"}}, {"a": {"X"}})
    assert r["state"] == "held" and r["now"] == 0 and r["held"] == 1


def test_snapshot_precedes_open_and_copies_positions(monkeypatch):
    s = pd.Timestamp("2026-03-02")
    prices = SimpleNamespace(dates=[s])
    day = SimpleNamespace(signal=s, day=pd.Timestamp("2026-03-03").date())
    pilot = e.e62.replay.base.pilot
    book = SimpleNamespace(held={})

    def plans(days):
        pilot.forecast(book, 0, prices, day.day, SimpleNamespace(symbol=["X"]), [])
        book.held["X"] = 1
        return [{"X": 0.1}]

    monkeypatch.setattr(pilot, "forecast", lambda *a, **kw: None)
    monkeypatch.setattr(e.engine, "proposals", plans)
    assert list(snapshot([day], "R81"))[0][1] == (set(), {"X"})
    with pytest.raises(ValueError, match="Nonempty"):
        list(snapshot([day], "R81"))
    prices.dates = [s + pd.Timedelta(days=1)]
    with pytest.raises(ValueError, match="clock"):
        list(snapshot([day], "R81"))


def test_price_horizon_splits_and_discontinuity():
    p = SimpleNamespace(
        cols={"X": 0},
        open=np.array([[100.0], [50.0]]),
        close=np.array([[101.0], [55.0]]),
        split=np.array([[2.0], [2.0]]),
    )
    assert forward(p, 0, "X", 2)[0] == pytest.approx(0.10)
    assert forward(p, 0, "X", 1)[0] == pytest.approx(0.01)
    assert forward(p, 0, "X", 3)[1] == "missing"
    p.split[1] = 1
    assert forward(p, 0, "X", 2)[1] == "gap"


def test_deduplicate_only_eligible_launches_and_flag_conflicting_groups():
    data = pd.DataFrame(
        {
            "scope": "rolling",
            "entry": "2026-03-02",
            "symbol": ["X", "X", "X", "Y", "Z", "Z"],
            "completed": [34, 35, 36, 35, 31, 34],
            "length": 40,
            "state": ["held", "held", "removed", "removed", "held", "removed"],
            "r5": [0.1, 0.1, 0.1, 0.05, -0.2, -0.2],
            "excess5": 0,
            "flag5": "ok",
            "before": 1,
            "now": 0,
        }
    )
    rows = observations(data, 5)
    assert len(rows) == 4 and rows.ambiguous.sum() == 2
    pairs = paired(rows)
    assert len(pairs) == 3
    np.testing.assert_allclose(pairs.gap, 0.05)
    assert pairs.size_held.eq(1).all()
