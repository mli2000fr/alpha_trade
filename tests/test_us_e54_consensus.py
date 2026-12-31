"""Vote chronology, observation windows and dated comparisons."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e54_consensus import DOC, consensus, strategies


def test_distinct_voices_no_revival_and_priority():
    now = [{"Y": (0.15, 2), "B": (0.2, 1)}, {"Y": (0.1, 1)}, {}, {"A": (0.1, 1)}]
    old = [{}, {"Y": (0.2, 2)}, {"B": (0.1, 2), "Z": (0.2, 1)}, {}]
    ranked = consensus(now, [old, old])
    assert list(ranked) == ["B", "Y", "A"]
    assert ranked["Y"] == (2, 1, 0.125)
    assert ranked["B"] == (2, 1, 0.2)
    assert consensus(now, [])["B"][0] == 1
    with pytest.raises(ValueError):
        consensus(now[:3], [])


def test_offsets_and_window_expiry():
    paths = [[{"A": (0.2, 1)}] * 21, [{}] * 16, [{}] * 11, [{"A": (0.1, 1)}] + [{}] * 5]
    plans = strategies(range(21), paths, {}, None)
    assert plans["vote1"][14]["A"] == 0.05
    assert plans["vote1"][15]["A"] == pytest.approx(0.075)
    assert plans["vote1"][16]["A"] == 0.05
    assert plans["vote3"][17]["A"] == 0.1
    assert plans["vote3"][18]["A"] == 0.05
    assert plans["vote5"][19]["A"] == 0.1
    assert plans["vote5"][20]["A"] == 0.05


def test_sealed_forecasts_and_alignment():
    x = pd.read_csv(DOC / "votes.csv", dtype={"pilots": str})
    assert x.signal.lt(x.date).all() and x.votes.between(1, 4).all()
    np.testing.assert_allclose(x.target, x.base * x.votes / 4)
    assert x.target.between(0, 0.20000001).all()
    votes = x.pivot(index=["period", "arm", "date", "symbol"], columns="window", values="votes")
    assert (votes[1] <= votes[3]).all() and (votes[3] <= votes[5]).all()
    day = x[x.window == 1]
    assert day.votes.eq(day.pilots.str.len()).all()
    curves = pd.read_csv(DOC / "equity.csv")
    keys = ["arm", "mode", "date"]
    a, b = [curves[curves.period == p].set_index(keys).nav for p in ("reference", "continuous")]
    np.testing.assert_allclose(a, b.loc[a.index], rtol=0, atol=1.0e-6)


def test_rolls_and_real_orders():
    r = pd.read_csv(DOC / "runs.csv")
    assert len(r) == 2322 and r.groupby(["arm", "bp", "period", "start"])["mode"].nunique().eq(9).all()
    assert r.groupby("period").start.nunique().to_dict() == {
        "continuous": 1,
        "fresh": 1,
        "reference": 1,
        "summer": 45,
        "winter_spring": 75,
    }
    assert r.exposure.between(0, 1.01).all() and (r.dd <= 0).all()
    orders = pd.read_csv(DOC / "orders.csv")
    assert orders.qty.gt(0).all() and orders.qty.mod(1).eq(0).all()
    t = pd.read_csv(DOC / "trades.csv")
    keys = ["arm", "period", "mode"]
    actual = t.groupby(keys).buys.sum()
    expected = r[(r.bp == 8) & r.period.isin(["reference", "continuous", "fresh"]) & r["mode"].str.startswith("vote")]
    pd.testing.assert_series_equal(actual, expected.set_index(keys).buys.sort_index())
