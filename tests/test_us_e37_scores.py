"""E37. Prior-only score histories, comparable slates and paired selection audits."""
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e37_scores import ARMS, history
from scripts.research.us_e37_replay import RULES, engine, rerank, select
from scripts.research.us_e37_review import daily_stats


def test_history_midrank_preceding_only_and_no_shortcuts():
    dates = pd.bdate_range("2024-01-02", periods=35)
    s = pd.Series([.1]*10+[.5]*6+[.9]*4+[.5]*15, index=dates)
    oracle = np.arange(len(s)) % 2 == 0
    z = history(s, oracle, dates)
    assert np.isnan(z.pct126.iloc[19])
    assert z.pct126.iloc[20] == pytest.approx((10+3)/20)
    assert z.noracle.iloc[20] == 10 and np.isnan(z.pctoracle.iloc[20])
    pd.testing.assert_frame_equal(history(s.iloc[:21], oracle[:21], dates[:21]), z.iloc[:21])


def test_window_counts_sessions_not_observations():
    d = pd.bdate_range("2022-01-03", periods=150)
    s = pd.Series(.5, index=d)
    s.iloc[-64:-60] = np.nan
    a = history(s, np.ones(len(d), bool), d)
    assert a.iloc[-1].n63 == 59 and a.iloc[-1].n126 == 122
    assert a.iloc[-1].pct126 == .5 and a.iloc[-1].n252 == 145


def test_fifteen_sessions_and_missing_values():
    d = pd.bdate_range("2023-02-01", periods=40)
    s = pd.Series([.4]*30+[.5]*5+[.8]*5, index=d)
    last = history(s, s.notna(), d).iloc[-1]
    assert last.trend == pytest.approx(.4)
    assert last.accel == pytest.approx(.2)
    s.iloc[-12] = np.nan
    last = history(s, s.notna(), d).iloc[-1]
    assert np.isnan(last.trend) and np.isnan(last.accel)
    assert last.pct126 == pytest.approx((34 + 4/2)/38)


def test_rerank_preserves_unknown_slots_and_ties_by_day():
    p = pd.DataFrame(dict(date=[1,1,1,1,2,2]), index=[2,4,6,8,11,13])
    s = pd.Series([.1,np.nan,.8,.8,.1,.7], index=p.index)
    assert rerank(p, s).tolist() == [3,1,0,2,1,0]


def panel():
    p = pd.DataFrame(dict(date=np.repeat(pd.bdate_range("2023-01-03", periods=2), 12),
                          long_probability=np.r_[np.linspace(.9,.6,12), np.linspace(.5,.2,12)],
                          long_auc=.6, selected=[True]*10+[False]*14, pct126=np.tile(np.arange(12)/12, 2),
                          trend=.1, accel=.2, pct63=.3, pct252=.4, pctoracle=.5, A=.1, B=.2, C=.3))
    return p


def test_preserve_k_zero_threshold_and_no_refill():
    p = panel()
    p.loc[3, ["long_auc","selected"]] = [.49,False]
    p.loc[2, "pct126"] = np.nan
    q = select(p)
    assert len(q) == 11 and 3 not in q.index and not q.pick_B29.iloc[-1]
    for arm in RULES:
        assert q["pick_"+arm].sum() == 9
    for arm in ARMS:
        assert q.at[2, "pick_"+arm]
    assert q.pick_rarity.iloc[-1]
    p.loc[0,"selected"] = False
    with pytest.raises(ValueError):
        select(p)


def test_outcome_holes_exclude_days_without_refilling():
    p = panel()
    dates = pd.DatetimeIndex(p.date.unique())
    q = select(p).assign(net=.2)
    q.loc[11, "net"] = np.nan
    d = daily_stats(q, dates)
    assert d.k.tolist() == [10,0]
    assert not d.common.any() and not d.complete.any()
    assert d.B29.iloc[0] == pytest.approx(.2) and np.isnan(d.rarity.iloc[0])


def test_priority_preserves_missing_slot():
    names = list("ABCD")
    assert engine.order(names, {"A":2, "C":1, "D":0})[1] == "B"
    assert engine.order(names, {}) == names
