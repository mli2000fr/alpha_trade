"""Causality, missing generations, portfolio masks and common-date evaluation."""
import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e39_consensus as e
from scripts.research.us_e39_replay import masks, shuffle
from scripts.research.us_e39_review import basket_stats


def panel():
    return pd.DataFrame(dict(year=2025,year1=2024,year2=2023,current=.62,
                             old=[.5,.51,.51,.45,.45,np.nan],older=[.6,.5,.5,.5,np.nan,np.nan],
                             prior5=[3,2,3,2,np.nan,4],prior10=[5,6,6,6,6,6]))


def test_last_available_with_year_gap_and_identity_change():
    x = pd.DataFrame(dict(date=pd.to_datetime(["2021-08-03","2021-12-30","2023-02-01",
                                                "2024-01-03","2025-01-02"]),
                          symbol="A",identity=["A","A","A","A","A2"],version=list("abcde"),
                          cal_end=pd.Timestamp("2020-12-31")))
    z = e.anchors(x.sample(frac=1,random_state=0)).set_index("year")
    assert z.at[2024,"version1"] == "c" and z.at[2024,"version2"] == "b"
    assert np.isnan(z.at[2025,"year1"])
    x.loc[1,"cal_end"] = x.date.iloc[1]
    with pytest.raises(ValueError):
        e.anchors(x)


def test_same_version_cannot_cast_two_annual_votes():
    x = pd.DataFrame(dict(date=pd.to_datetime(["2023-01-04","2024-01-02"]),symbol="X",
                          identity="X",version="v1",cal_end=pd.Timestamp("2022-12-30")))
    with pytest.raises(ValueError):
        e.anchors(x)


def test_exclude_today_and_tomorrow_even_at_threshold():
    a = pd.Series([.6]*8)
    b = pd.Series([.7,.8,.6,.5,.4,.4,.8,.7])
    h = e.agreement(a,b,5)
    assert h.iloc[:5].isna().all() and h.iloc[5] == 3
    b.iloc[5:] = np.nan
    updated = e.agreement(a,b,5)
    assert updated.iloc[5]==3 and updated.iloc[6:].isna().all()


def test_stability_differs_from_new_disagreement():
    z = e.votes(panel())
    assert z.skip_pair.tolist()==[True,False,False,True,True,False]
    assert z.skip_majority.tolist()==[False,False,False,True,False,False]
    assert z.skip_stable.tolist()==[True,True,False,True,False,False]
    assert z.skip_divergence.tolist()==[True,False,False,False,False,False]
    assert z.skip_divergence10.tolist()==[False,False,False,True,True,False]
    assert z.common.sum()==4


def test_annual_and_common_restrictions():
    x = panel()
    x.loc[0,"year1"] = 2022
    x.loc[3,"year2"] = 2021
    z = e.votes(x)
    assert z.skip_pair.iloc[0] and not z.skip_pair_annual.iloc[0]
    assert z.skip_majority.iloc[3] and not z.skip_majority_annual.iloc[3]
    assert masks(z,"common_pair")[1].sum()==2
    assert masks(z,"pair")[1].sum()==3


def test_shuffle_keeps_blocked_count_and_coverage():
    veto = [{"A"},set(),{"C","D"}]
    changed = shuffle(veto,[(0,np.array(["A","B"]))],np.random.default_rng(42))
    assert changed[1:]==veto[1:] and veto[0]=={"A"}
    assert len(changed[0])==1 and changed[0] <= {"A","B"}


def test_skip_as_cash_and_keep_common_maturity():
    dates = pd.bdate_range("2025-01-02",periods=3)
    p = e.votes(panel()).assign(date=dates.repeat(2),first60=True,net=[-.1,.1,.4,.2,.3,np.nan])
    daily,stats = basket_stats(p,dates)
    assert daily.divergence.iloc[0]==pytest.approx(.05)
    assert daily.reference.iloc[0]==pytest.approx(0.)
    assert daily.iloc[-1][["reference","divergence","pair"]].isna().all()
    assert stats.query("scope=='all' and arm=='pair'").iloc[0].signals==4
