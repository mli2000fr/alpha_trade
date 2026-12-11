"""Research hedge accounting and causal estimation, no broker/network."""
from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge

from scripts.research.b_spy_hedge_20261210 import HedgeBroker,beta_panels


def book(fraction=.5):
    days=pd.to_datetime(['2021-03-18','2021-03-19','2021-04-30'])
    HedgeBroker.settings=dict(fraction=fraction,betas=pd.DataFrame({'A':[2.,2.,2.]},index=days),
        spy=pd.DataFrame({'open':[100.,100.,100.],'close':[100.,100.,100.]},index=days),
        distributions=pd.DataFrame({'ex_date':[pd.Timestamp('2021-03-19')],
            'pay_date':[pd.Timestamp('2021-04-30')],'amount':[1.5]}))
    engine=SimpleNamespace(config=SimpleNamespace(initial_equity=4000.,margin_interest_rate_annual=.065,
        trading_constraints=SimpleNamespace(account_type='margin',use_settled_cash_only=False)),
        _resolve_margin_buying_power_multiplier=lambda e:2.)
    b=HedgeBroker(engine,fee=.0008);b.now=pd.Timestamp('2021-03-18T13:30:00Z').to_pydatetime()
    b.spy_mark=100.
    return b


def test_short_sale_creates_no_equity_or_free_financing():
    b=book();b.trade_hedge(10,100.)
    assert b.cash==pytest.approx(4999.2)
    assert b.equity()==pytest.approx(3999.2)
    assert b.financing_balance()==pytest.approx(3999.2)
    assert b.gross()==1000


def test_fifo_cover_and_independent_wealth_identity():
    b=book();b.trade_hedge(10,100.);b.spy_mark=110.;b.trade_hedge(15,110.)
    b.spy_mark=90.;b.trade_hedge(3,90.)
    assert [(t['quantity'],t['entry_price']) for t in b.hedge_trades]==[(10,100.),(2,110.)]
    assert b.collateral()==330.
    b.spy.loc[pd.Timestamp('2021-03-18'),'close']=90.
    b.finance(date(2021,3,18),b.now)
    assert b.reconciliations[-1]['expected']==pytest.approx(b.equity())
    assert b.borrow_cost==pytest.approx(270*.03/252)
    with pytest.raises(ValueError,match='Double financing'):b.finance(date(2021,3,18),b.now)


def test_dividend_entitlement_before_open_rebalance_liability_then_payment():
    b=book();b.trade_hedge(10,100.);b.settle(date(2021,3,19))
    assert b.hedge_dividends==15.;assert b.hedge_claims[0]['amount']==15.
    before=b.equity();b.trade_hedge(0,100.)
    assert b.equity()==pytest.approx(before-.8)
    cash=b.cash;b.settle(date(2021,4,30))
    assert b.cash==pytest.approx(cash-15.)
    assert not b.hedge_claims
    b.spy_mark=100.;b.finance(date(2021,4,30),b.now)
    assert b.reconciliations[-1]['expected']==pytest.approx(b.equity())


def test_new_short_on_exdate_has_no_same_day_dividend():
    b=book();b.settle(date(2021,3,19));b.trade_hedge(10,100.)
    assert b.hedge_dividends==0.


def test_ols_ridge_and_causal_prefix():
    rng=np.random.default_rng(42);market=rng.normal(0,.01,100);asset=2*market+rng.normal(0,.006,100)
    prices=pd.DataFrame({'SPY':100*np.exp(np.cumsum(market)),
        'A':100*np.exp(np.cumsum(asset))},index=pd.bdate_range('2020-01-01',periods=100))
    ols,ridge=beta_panels(prices)
    part=prices.pct_change(fill_method=None).iloc[-60:];x=part.SPY.to_numpy();y=(part.A-part.SPY).to_numpy()
    scale=x.std(ddof=1)
    expected=1+Ridge(alpha=20.).fit(((x-x.mean())/scale).reshape(-1,1),y).coef_[0]/scale
    assert ridge.A.iloc[-1]==pytest.approx(expected)
    assert ols.A.iloc[-1]==pytest.approx(np.cov(part.A,x,ddof=1)[0,1]/np.var(x,ddof=1))
    shorter=beta_panels(prices.iloc[:80])[0]
    pd.testing.assert_frame_equal(shorter,ols.iloc[:80])
    assert ols.iloc[:60].isna().all().all()


def test_rebalance_is_whole_causal_and_margin_capped():
    b=book();b.lots['long']=dict(symbol='A',remaining=70,entry=100.,quantity=70,entry_time=b.now)
    b.marks['A']=100.;b.cash-=7000
    b.betas.loc[:,'A']=5.
    b.rebalance_hedge(date(2021,3,19),b.now)
    assert b.hedge_quantity==9 # 7000+1000 would exceed2x after transaction fee
    assert b.hedge_receipts[-1]['capped']
    assert b.gross()/b.equity()<=2
    assert b.hedge_receipts[-1]['history_end']=='2021-03-18'


def test_missing_beta_is_never_replaced_by_one():
    b=book();b.lots['x']=dict(symbol='A',remaining=1);b.marks['A']=100.
    b.betas.loc[:,'A']=np.nan
    with pytest.raises(ValueError,match='Unqualified beta'):b.rebalance_hedge(date(2021,3,19),b.now)
