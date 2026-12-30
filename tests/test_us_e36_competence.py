"""E36. Verify maturity, distinct model weights and suspension semantics."""
import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e36_competence as e
from scripts.research.us_e36_review import bootstrap, decision, metrics


def sample(n=110):
    d = pd.bdate_range("2020-01-01", periods=n)
    return (pd.DataFrame(.01, columns=e.SKILL, index=d),
            pd.DataFrame(-.01, columns=e.FAST, index=d))


def test_duplicate_version_is_one_vote_and_threshold_is_strict():
    p = pd.DataFrame(dict(date=[1]*5, version=["a", "a", "b", "c", "d"],
                          net=[-.1, -.1, .2, .3, -.2], long_probability=[.6, .6, .6, .7, .5]))
    row = e.breadth(p).loc[1]
    assert row.versions == row.observed == 3 and row.breadth == pytest.approx(.5-1/3)
    p.loc[3, "net"] = np.nan
    assert np.isnan(e.breadth(p).loc[1, "breadth"])
    p.loc[3, "long_probability"] = .4
    assert np.isnan(e.breadth(p).loc[1, "breadth"])


def test_no_early_stop_or_future_leakage():
    raw, fast = sample()
    raw.iloc[50:] = -.5
    a = e.signals(raw, fast)
    assert a.votes.iloc[:61].eq(0).all() and a.votes.iloc[61] == 4
    assert a.last_cohort.iloc[61] == raw.index[50]
    assert a.E36.iloc[62] and not a.E36.iloc[61]
    assert a.delay.iloc[63] and not a.delay.iloc[62]
    raw.iloc[70:] = 1.
    pd.testing.assert_frame_equal(e.signals(raw, fast).iloc[:81], a.iloc[:81])
    pd.testing.assert_frame_equal(e.signals(raw.iloc[:65], fast.iloc[:65]), a.iloc[:65])
    with pytest.raises(ValueError):
        e.signals(raw, fast.iloc[1:])


def test_persistent_or_deteriorating_but_not_missing():
    raw, _ = sample()
    raw.iloc[-10:, :2] = -.01
    raw.iloc[:, 2] = -.1
    raw.iloc[-5:, 1] = np.nan
    assert e.votes(raw).iloc[-1].tolist() == [True, False, True, False]


def test_two_fast_indicators_can_restore_and_release():
    raw, fast = sample()
    raw[:] = -.1
    fast.iloc[60:65, :2] = .01
    a = e.signals(raw, fast)
    assert a.background.iloc[60:69].all()
    assert a.E36.iloc[60] and a.suspended.iloc[61] and a.E36.iloc[66]
    assert (a.E36 ^ a.suspended).equals(a.background)
    fast.iloc[60:65, 1] = np.nan
    assert not e.signals(raw, fast).suspended.any()


def test_held_out_targets_and_joint_outcome():
    raw, _ = sample(50)
    raw.iloc[:10, 1] = -.1
    portfolio = pd.Series(100., index=pd.bdate_range("2020-01-01", periods=51))
    daily = pd.DataFrame(dict(basket=.02), index=raw.index)
    out = e.outcomes(daily, raw, portfolio)
    y = metrics(out)
    assert y.edge.iloc[0] == 1 and y.both.iloc[0] == 0
    assert y.iloc[30].notna().all() and y.iloc[31:].isna().all().all()
    assert out.known.iloc[30] == portfolio.index[-1]


def test_paired_blocks_preserve_loss_contrast():
    x = pd.DataFrame(dict(E36=[True, False]*20, edge10=[-.2, .1]*20, net10=.1, spread10=.1))
    nav = pd.DataFrame({f"E26_{arm}_{bp}": np.arange(41)+20.
                        for arm in ("reference", "E36") for bp in (8, 18)})
    values = {r["metric"]:r for r in bootstrap(x, nav, 4, 60)}
    assert values["edge"]["low"] == values["edge"]["high"] == 1.
    assert values["daily_bp_18"]["low"] == values["daily_bp_8"]["high"] == 0.


def test_rebound_tolerance_and_early_gate():
    days = pd.bdate_range(end=e.HIGH, periods=15)
    x = pd.DataFrame(dict(E36=False), index=days)
    x.loc[e.HIGH, "E36"] = True
    intervals = pd.DataFrame([dict(metric="edge", block=40, low=.01)])
    runs = pd.DataFrame([dict(parent="E26", arm=arm, bp=bp, end=100+i, intraday_dd=-.2+i*.01,
                              stress=-.1+i*.01, rebound=.1-i*.012)
                         for bp in (8,18) for i, arm in enumerate(("reference","E36"))])
    shifts = pd.DataFrame(dict(bp=[8,18], end=[90,90], proposals=[50,50]))
    checks, _ = decision(x, intervals, runs, shifts)
    assert not checks["early"] and not checks["rebound_8"] and checks["predictive"]
    x.iloc[-2, 0] = True
    runs.loc[runs.arm.eq("E36"), "rebound"] = .095
    assert all(decision(x, intervals, runs, shifts)[0].values())
