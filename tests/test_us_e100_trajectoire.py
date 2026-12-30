from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e100_replay import four, history, size, ten
from scripts.research.us_e100_review import evaluate, forward, matched_counts


def test_history_does_not_cross_launch_or_read_tomorrow():
    cal = pd.DataFrame(
        {
            "offset": [20, 20, 20, 21, 21],
            "completed": [0, 1, 2, 0, 1],
            "entry": [2, 3, 4, 3, 4],
            "signal": [1, 2, 3, 2, 3],
        }
    )
    signals = pd.concat([cal.assign(bp=bp) for bp in [8, 18]])
    votes = cal.drop(columns="completed").assign(symbol="X", votes=[1, 1, 2, 1, 2])
    short = pd.DataFrame({"trade_date": [1, 2, 3, 3], "symbol": "X", "arm": ["R81", "R81", "R81", "R82"]})
    r = cal.loc[[1, 3]].assign(votes=1, symbol="X")
    result = history(r.copy(), signals, votes, short)
    for prefix in "pv":
        np.testing.assert_array_equal(result[prefix + "1"], [1, np.nan])
        np.testing.assert_array_equal(result[prefix + "0"], [1, 1])
    votes.loc[votes.signal == 3, "votes"] = 1
    pd.testing.assert_frame_equal(history(r.copy(), signals, votes, short.iloc[:-1]), result)
    with pytest.raises(ValueError):
        history(r.copy(), signals, votes, short[short.trade_date != 2])


def test_fifth_close_adjusts_splits_and_deduplicates():
    days = pd.bdate_range("2026-03-02", periods=5)
    prices = SimpleNamespace(
        dates=days,
        cols={"X": 0},
        open=np.array([[100, 100, 50, 51, 52]]).T,
        close=np.array([[100, 100, 51, 52, 55]]).T,
        split=np.array([[2, 1, 2, 1, 1]]).T,
    )
    assert forward(prices, days[0], "X") == pytest.approx(0.1)
    r = pd.DataFrame(
        {
            "offset": [20, 21, 22],
            "completed": [12, 13, 36],
            "bp": 8,
            "entry": days[0],
            "votes": 1,
            "symbol": "X",
            "widening": True,
            "dir_B": 0,
            "dir_C": 0,
            "dir_D": 0,
        }
    )
    for k in range(10):
        r[f"p{k}"] = int(k == 0)
        if k < 4:
            r[f"v{k}"] = int(k == 0)
    paths, stats = evaluate(prices, r)
    assert paths.ret5.isna().sum() == 3
    assert (stats.n == 1).all() and len(stats) == 6
    assert (stats.state == "new").all()
    prices.split[2] = 1
    assert np.isnan(forward(prices, days[0], "X"))


def test_matching_requires_both_current_counts_and_removes_duplicate_starts():
    rows = pd.DataFrame(
        {
            "scope": "rolling",
            "arm": "C",
            "entry": 1,
            "symbol": ["A", "A", "B", "C", "D"],
            "votes": [1, 1, 1, 2, 1],
            "p0": [2, 2, 2, 2, 3],
            "state": ["up", "up", "down", "up", "down"],
            "ret5": [0.1, 0.1, -0.1, 0.1, 0.2],
        }
    )
    matched = matched_counts(rows)
    assert len(matched) == 2 and matched.n.sum() == 2
    assert (matched.p0 == 2).all() and (matched.votes == 1).all()


def test_same_current_consensus():
    paths = np.array([[1, 2, 3, 4], [5, 4, 3, 4], [0, 0, 0, 4], [2, 1, 1, 4], [0, 1, 1, 4], [np.nan, 5, 4, 4]])
    np.testing.assert_array_equal(four(*paths.T), [1, -1, 0, 0, 1, 0])


def test_two_blocks_require_presence_and_confirmation():
    a = [1] * 5
    b = [3] * 5
    z = [0] * 5
    np.testing.assert_array_equal(
        ten(np.array([a + b, b + a, z + b, b + z, a + b[:4] + [1], b + a[:4] + [3], a + a])), [1, -1, 0, 0, 0, 0, 0]
    )


def test_limits_neutral_and_budget():
    r = pd.DataFrame(
        {
            "offset": [20] * 4,
            "bp": 8,
            "entry": ["a", "a", "a", "b"],
            "normal": [0.1, 0.2, 0.1, 0.1],
            "A": [0.1, 0.1, 0.05, 0.1],
            "widening": [True] * 3 + [False],
        }
    )
    for k in range(10):
        r[f"p{k}"] = [1, 4, 1, 4] if k else [4, 1, 2, 1]
        if k < 4:
            r[f"v{k}"] = r[f"p{k}"]
    out = size(r)
    for arm in "BCD":
        np.testing.assert_allclose(out[arm], [0.1, 0.05, 0.075, 0.1])
    assert out.U.sum() == pytest.approx(out.C.sum())
    assert out.U.iloc[0] * 2 == pytest.approx(out.U.iloc[1])
    assert out.U.iloc[-1] == 0.1
