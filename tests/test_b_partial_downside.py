from dataclasses import replace
from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from scripts.research.b_partial_downside_20261210 import (calibration,downside_limit,
    split_at_open,research_due,split_runtime,adapted_split_replay)
from tests.test_winner_daily_entry import port
from execution_engine.winner_runtime import WinnerCampaignRuntime

pytestmark=pytest.mark.usefixtures('isolated_winner_config')


def perform(book,store,kwargs,horizon,price=110.):
    state=next(iter(store.records.values()))['state']
    opening=research_due(state['first_fill_at'],horizon)
    book.now=opening;book.marks['AAA']=price
    split_at_open(store,kwargs['repo'],book,kwargs['execution'],opening,{'AAA':{'open':price}})
    return store.get(state['campaign_id'])['state']


def test_partial_exit_releases_cash_once_and_retains_original_stop_and_clock():
    book,store,_,_,_,_,kwargs=port()
    state=next(iter(store.records.values()))['state'];q=state['lots'][0]['quantity']
    stop=state['lots'][0]['stop_order_id'];due=state['due_open'];cash=book.cash
    updated=perform(book,store,kwargs,5)
    assert updated['due_open']==due
    assert updated['lots'][0]['remaining']==q-q//2
    assert book.orders[stop]['status']=='new'
    assert int(book.orders[stop]['qty'])==q-q//2
    assert book.orders[stop]['stop_price']==state['lots'][0]['stop']
    assert book.cash==pytest.approx(cash+q//2*110*(1-book.fee))
    perform(book,store,kwargs,5)
    assert len(book.trades)==1
    updated=perform(book,store,kwargs,15,120.)
    assert updated['status']=='CLOSED' and not book.positions()
    assert book.orders[stop]['status']=='canceled'
    assert sum(t['quantity'] for t in book.trades)==q
    assert all(t['entry_fees']>0 and t['exit_fees']>0 for t in book.trades)


def test_stop_after_partial_exit_sells_only_residual_quantity():
    book,store,_,_,_,_,kwargs=port()
    state=perform(book,store,kwargs,5);q=state['lots'][0]['remaining']
    book.now+=timedelta(days=1)
    book.resolve({'AAA':dict(open=80.,low=79.,high=81.,close=80.)},opening=True)
    assert book.trades[-1]['quantity']==q and not book.positions()
    runtime=split_runtime(WinnerCampaignRuntime)(store,kwargs['repo'],book,kwargs['execution'],
        market=lambda *_:{},risk=lambda *_:{},now=book.now)
    r=runtime.run(store.rows())
    assert not r['winner_failures'] and not store.rows()


def test_one_share_keeps_native_h10_and_never_partially_sells():
    book,store,_,_,_,_,kwargs=port(risk_changes={'max_position_weight':.025})
    state=next(iter(store.records.values()))['state']
    assert state['lots'][0]['quantity']==1
    perform(book,store,kwargs,5)
    assert not book.trades


def test_downside_policy_never_increases_size_and_ignores_future():
    dates=pd.bdate_range('2019-01-01',periods=90)
    data=pd.DataFrame(np.random.default_rng(42).normal(0,.02,(90,2)),index=dates,columns=['A','B'])
    kw=dict(prior_day=dates[65],positions=[dict(symbol='B',side='long',quantity=3,mark=100.)],
        pending=[],symbol='A',price=100.,equity=4000.,proposed=20,target=.10)
    before=downside_limit(data,**kw)
    data.loc[dates[66]:]=999.
    assert downside_limit(data,**kw)==before
    assert 0<=before['quantity']<=20
    assert not before['quantity'] or before['approved_vol']<=.10+1e-10
    data.loc[dates[60],'B']=np.nan
    with pytest.raises(ValueError):downside_limit(data,**kw)


def test_normalization_uses_pre2021_only():
    dates=pd.bdate_range('2019-01-01','2021-12-31')
    close=pd.DataFrame(np.exp(np.cumsum(np.random.default_rng(7).normal(0,.01,(len(dates),25)),axis=0)),index=dates)
    target,records=calibration(close)
    close.loc['2021-01-01':]*=100.
    other,updated=calibration(close)
    assert target==other and records.equals(updated)
    assert records.date.max()<='2020-12-31'


def test_checked_source_adapter_builds_without_mutating_production():
    import backtesting.winner_intraday as native
    old=native.run_winner_replay
    function=adapted_split_replay()
    assert function is not old and native.run_winner_replay is old
