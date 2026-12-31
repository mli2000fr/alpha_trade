from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e60_regimes as e
from scripts.research.us_e60_intraday import reorder
from scripts.research.us_e60_replay import split


def test_persistence_neutral_and_insufficient():
    p = pd.DataFrame(
        [
            [None, None, -1],
            [0.01, 0.01, 0],
            [-0.006, -0.006, 0.01],
            [-0.006, -0.006, 0.01],
            [-0.006, -0.006, 0.01],
            [-0.005, -0.005, 0],
            [-1, -1, None],
        ]
    )
    assert e.classify(p).tolist() == ["normal", "normal", "degraded", "degraded", "inverted", "degraded", "degraded"]


def test_maturity_and_no_lookahead():
    d = pd.bdate_range("2020-01-01", periods=60)
    x = pd.DataFrame({"spread": 0.1}, index=d)
    a = pd.Series(0.01, index=d)
    expected = e.monitor(x, a, a)
    assert expected.slow.iloc[:16].isna().all()
    x.iloc[20:] = -1
    a.iloc[31:] = -1
    updated = e.monitor(x, a, a)
    pd.testing.assert_frame_equal(expected.iloc[:31], updated.iloc[:31])
    assert expected.slow.iloc[31] != updated.slow.iloc[31]
    with pytest.raises(ValueError):
        e.monitor(x.iloc[::-1], a, a)


def test_fast_prices_only_after_close_and_complete_groups():
    names = [str(i) for i in range(20)]
    d = pd.bdate_range("2024-01-02", periods=7)
    a = np.full((7, 20), 100.0)
    p = SimpleNamespace(
        cols={s: i for i, s in enumerate(names)}, open=a, close=a.copy(), dates=d, split=np.ones_like(a)
    )
    p.close[3, :10] = 110.0
    x = pd.DataFrame({"date": d[0], "symbol": names, "side": ["top"] * 10 + ["bottom"] * 10})
    out = e.fast_spread(x, p, 3)
    assert out.index.tolist() == [d[3]] and out.iloc[0] == pytest.approx(0.1)
    p.close[5, :] = 1
    pd.testing.assert_series_equal(out, e.fast_spread(x, p, 3))
    p.close[2, 0] = np.nan
    assert e.fast_spread(x, p, 3).isna().all()


def test_rankings_are_not_limited_to_prior_top_ten():
    g = pd.DataFrame(
        {
            "symbol": ["A", "B", "C", "D", "E", "SATS"],
            "oracle_rank": [1, 2, 3, 4, 5, 6],
            "long_probability": [None, 0.4, 0.49, 0.6, 0.7, 0.9],
            "long_auc": [None, 0.6, 0.6, 0.6, 0.6, 0.7],
            "selected": [False, False, False, True, True, True],
        }
    )
    plans = e.strategies(g)
    assert plans["normal"]["usual"] == ["E", "D"]
    assert plans["degraded"]["reverse"] == ["E", "D"]
    assert plans["inverted"]["oracle"] == ["A", "B"]
    assert plans["inverted"]["reverse"] == ["B", "C"]
    assert plans["inverted"]["gradual"] == ["B", "C"]
    assert all(len(set(v)) == 2 and "SATS" not in v for p in plans.values() for v in p.values())
    assert all(not v for p in e.strategies(g.assign(selected=False)).values() for v in p.values())


def test_split_preserves_value_and_pending_trim():
    b = SimpleNamespace(
        held={"X": {"qty": 3, "trimmed": 2, "price": 500.0, "stop": 475.0}}, mixed=SimpleNamespace(pending={"X": -1})
    )
    split(b, "X", 10.0)
    assert b.held["X"] == {"qty": 30, "trimmed": 20, "price": 50.0, "stop": 47.5}
    assert b.mixed.pending["X"] == -10


def test_restricted_preserves_membership():
    src = ["C", "A", "B"]
    ranks = {"C": (3, 0.8), "A": (1, 0.7), "B": (2, 0.6), "D": (4, 0.4)}
    for regime in e.REGIMES:
        for mode in e.MODES:
            assert set(reorder(src, ranks, regime, mode)) == set(src)
    assert reorder(src, ranks, "inverted", "reverse") == ["B", "A", "C"]
    assert reorder(src, ranks, "degraded", "oracle") == ["A", "B", "C"]
