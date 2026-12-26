"""Annual anchors, separate percentiles, eligibility and time alignment in E38."""
import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e38_transition as e
from scripts.research.us_e38_replay import select
from scripts.research.us_e38_review import paired, evaluate


def test_anchor_last_and_dominant_are_previous_year_only():
    x = pd.DataFrame(dict(date=pd.to_datetime(["2023-02-01","2023-03-01","2023-12-29","2024-01-03"]),
                          symbol="A",identity="A",version=["a","a","b","c"],cal_end=pd.Timestamp("2022-12-29")))
    a = e.anchors(x.sample(frac=1,random_state=8)).set_index("year")
    assert a.loc[2024,"last_version"] == "b" and a.loc[2024,"usual_version"] == "a"
    assert a.loc[2025,"last_version"] == "c" and 2026 not in a.index
    x.loc[2,"cal_end"] = x.date.iloc[2]
    with pytest.raises(ValueError):
        e.anchors(x)


def test_tie_on_count_uses_last_and_identity_is_not_transferred():
    x = pd.DataFrame(dict(date=pd.to_datetime(["2024-01-03","2024-03-03","2024-05-01"]),
                          symbol="A",identity=["A","A","A2"],version=["a","b","c"],cal_end=pd.Timestamp("2023-12-29")))
    a = e.anchors(x).set_index("identity")
    assert a.loc["A","usual_version"] == "b" and a.loc["A2","last_version"] == "c"


@pytest.mark.parametrize("h",e.PERIODS)
def test_transition_monotonic_and_current_at_boundary(h):
    j = pd.Series(np.arange(1,h+5))
    v = e.transition(j,j*0+.2,j*0+.8,h)
    assert v.is_monotonic_increasing and v.iloc[0] == pytest.approx(.2+.6/h)
    assert v.iloc[h-1:].eq(.8).all()


def test_bridge_missing_version_and_expiration():
    j = pd.Series([1,20,21,30,39,40,41])
    a = pd.Series([.9,.9,.9,.9,np.nan,.9,.9])
    b = pd.Series([np.nan,np.nan,.1,.1,.1,np.nan,.2])
    np.testing.assert_allclose(e.transition(j,a,b,20,20), [.9,.9,.86,.5,.1,np.nan,.2])
    assert e.transition(j,a*float("nan"),b,20,20).equals(b)


def panel():
    x = pd.DataFrame(dict(date=pd.Timestamp("2025-01-02"),symbol=list("ABCDEFGHIJKLMNOPQRST"),
                          current=np.linspace(.9,.2,20),old=np.linspace(.1,.8,20),session=1,
                          long_auc=.6,oracle_rank=range(1,21),pct126=np.nan,trend=np.nan,accel=np.nan,
                          old_pct=np.linspace(.1,.9,20),selected=[True]*10+[False]*10))
    return e.variants(x.assign(long_probability=x.current,usual=x.old))


def test_filter_after_top_ten_versus_fixed_k():
    x = panel()
    x.loc[1,"long_auc"] = .4
    x.loc[1,"selected"] = False
    q,s = select(x)
    assert len(q) == 10 and q.pick_current.sum()==9
    assert q.pick_previous.sum()==9 and q.pick_previous.iloc[-1]
    assert s.screen_current.sum()==9 and s.screen_previous.sum()==9
    assert q.pick_rarity.equals(q.selected)
    assert q.pick_bridge20.equals(q.pick_previous)


def test_paired_extremes_frozen_before_outcome_checks():
    x = panel()
    x["net"] = np.r_[np.full(10,.02),np.full(10,-.04)]
    z = paired(x).iloc[0]
    assert z.complete and z.current_spread == pytest.approx(.06)
    assert z.old_spread == pytest.approx(-.06) and z.old_overlap == 0
    x.loc[0,"net"] = np.nan
    assert not paired(x).iloc[0].complete


def test_missing_returns_keep_original_selection():
    x = panel()
    q, s = select(x)
    v = x.join(s.filter(regex="^screen_")).join(q.filter(regex="^pick_"))
    for name in v.filter(regex="^pick_"):
        v[name] = v[name].eq(True)
    v["net"] = .1
    v.loc[0,"net"] = np.nan
    d = pd.DataFrame(index=pd.DatetimeIndex(x.date.unique()))
    scores = evaluate(v,d)
    assert scores["raw","current"].iloc[0].n==10
    assert np.isnan(scores["raw","current"].iloc[0].net)
    assert scores["raw","previous"].iloc[0].replaced==1
