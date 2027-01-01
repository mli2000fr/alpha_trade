"""E136 — No use of future outcomes, no substitution of missing return labels."""
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e136_audit import monitor, metrics, nonoverlap, persistent, stages
from scripts.research.us_e136_calibration import auc_per_symbol


def signals(calendar):
    return pd.DataFrame(dict(date=calendar[:-11], available=calendar[11:],
                             p=.6, win=0., symbol="ONE"))


def test_signal_uses_actual_maturity_and_no_future_result():
    calendar = pd.bdate_range("2026-01-01",periods=122)
    x = signals(calendar)
    x.loc[0,"win"] = 1.
    observed = monitor(x,calendar)
    assert observed.n20.iloc[26] == 16 and observed.reel20.iloc[26] == pytest.approx(1/16)
    assert np.isnan(observed.biais20.iloc[25])
    cutoff = calendar[92]
    x.loc[x.available>cutoff,"win"] = 1.
    pd.testing.assert_frame_equal(observed.loc[:cutoff],monitor(x,calendar).loc[:cutoff])


def test_disjoint_windows_persistence_and_gap():
    calendar = pd.bdate_range("2026-01-01",periods=144)
    x = signals(calendar)
    x.loc[:59,"win"] = 1.
    result = monitor(x,calendar)
    assert result.precedent.iloc[90] == pytest.approx(-.4)
    assert result.variation.iloc[90] == pytest.approx(1.)
    assert result.debut.sum()==1
    x.loc[80:84,"win"] = np.nan
    limited = monitor(x,calendar)
    assert np.isnan(limited.biais20.iloc[95])
    assert not limited.aggravation.iloc[95]
    assert persistent(pd.Series([True]*4+[False]+[True]*5)).tolist()==[False]*9+[True]


def test_nonoverlap_cannot_backfill_an_unmeasured_signal():
    frame = pd.DataFrame(dict(slot=[11,2,10,0], symbol=["Z","T","Z","Z"],win=[1,1,1,np.nan]))
    assert nonoverlap(frame).slot.tolist()==[0,2,11]


def test_missing_outcomes_do_not_count_as_losses():
    x = pd.DataFrame(dict(symbol=list("abc"),date=[1,2,3],win=[1.,0.,np.nan],
                          p=[.75,.65,.95],raw=.5,slope=-1,prior=.6,net=[1,-1,np.nan]))
    m = metrics(x)
    assert m["mesures"]==2 and m["reel"]==.5
    assert m["biais"]==pytest.approx(.2)
    assert m["ecart_historique"]+m["surcroit_score"]==pytest.approx(m["biais"])


def test_auc_midrank_and_single_class():
    x = pd.DataFrame(dict(symbol=list("aaabb"),p=[.2,.2,.3,.2,.4],win=[0.,1.,1.,1.,1.]))
    y = auc_per_symbol(x,"p")
    assert y["a"] == .75 and np.isnan(y["b"])


def test_no_replacement_after_threshold():
    frame = pd.DataFrame(dict(p=[.58,.5,.75],long_rank=[9,10,11],rank_without=[1,2,3],
                              selected=[True,False,False]))
    m = stages(frame)
    assert m["top10"].sum()==2 and m["seuil"].tolist()==[True,False,False]
