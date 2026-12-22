from collections import defaultdict
from datetime import date
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e6_replay import fused,order_for,advance,CFG,Book
from scripts.research.us_e6_report import one_signal


def test_fusion_alternates_and_deduplicates_without_reordering_each_source():
    assert fused(["A","B","C"],["A","D","E"],True)==["A","B","D","C","E"]
    assert fused(["A","B"],["C","A","D"],False)==["C","A","B","D"]
    assert order_for("consensus",["A","B"],["B","C"],0)==["B"]
    assert order_for("IV_unique",["A","B"],["B","C"],0)==["C"]


def test_same_open_fill_and_horizon_stop_logic():
    dates=pd.bdate_range("2026-09-21",periods=11)
    market=SimpleNamespace(actions=defaultdict(list),dividends=defaultdict(list),sessions=list(dates),session={})
    for d in dates:
        market.session[d]=(2,{"A":np.array([[100.,99.,100.],[100.,99.,100.]])},{"A":"FULL"})
    market.session[dates[2]][1]["A"][0]=[90.,89.,90.]
    value,reason=one_signal(market,dates[0],"A",8)
    assert reason=="STOP_GAP" and value==pytest.approx((90*.9992-100*1.0008)/(100*1.0008))
    book=Book("account",CFG,4000,.0008,.065)
    last={}
    bought,_=advance(book,dates[0],0,market,["A","ABSENT"],last)
    assert list(bought)==["A"] and book.held["A"]["qty"]==8
    for j in (1,2):
        advance(book,dates[j],j,market,[],last)
    assert not book.held and book.orders[-1]["reason"]=="STOP_GAP"
    assert book.orders[-1]["price"]==90


def test_missing_session_defers_horizon_and_cash_merger_uses_value():
    dates=pd.bdate_range("2026-09-21",periods=12)
    market=SimpleNamespace(actions=defaultdict(list),dividends=defaultdict(list),sessions=list(dates),session={})
    for d in dates:
        market.session[d]=(1,{"A":np.array([[100.,100.,100.]])},{"A":"FULL"})
    market.session[dates[10]]=(1,{}, {})
    market.actions[dates[11]]=[dict(kind="cash_mergers",acquiree_symbol="A",rate=110)]
    book=Book("account",CFG,4000,.0008,.065)
    last={}
    advance(book,dates[0],0,market,["A"],last)
    for j in range(1,11):
        _,q=advance(book,dates[j],j,market,[],last)
    assert q["UNAVAILABLE_CARRY"]==1 and "A" in book.held
    advance(book,dates[11],11,market,[],last)
    assert book.orders[-1]["reason"]=="CASH_MERGER" and book.orders[-1]["price"]==110
