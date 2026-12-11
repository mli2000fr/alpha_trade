from datetime import date

import numpy as np
import pandas as pd
import pytest

from scripts.research.b_joint_allocation_20261210 import solve,JointAllocation

pytestmark=pytest.mark.usefixtures('isolated_winner_config')


def data():
    index=pd.bdate_range('2025-01-01',periods=90)
    returns=pd.DataFrame(np.random.default_rng(42).normal(0,.04,(90,3)),index=index,columns=['A','B','C'])
    kw=dict(prior_day=index[65],positions=[],pending=[],
        candidates=[dict(symbol=s,quantity=20,price=100.) for s in ['A','B','C']],
        equity=4000.,available_buying_power=8000.,gross_cap=1.,target=.25,fee=.0008,minimum_notional=50.)
    return returns,kw


def test_common_scalar_is_independent_of_candidate_iteration_order_and_uses_no_future():
    returns,kw=data();a=solve(returns,**kw)
    reverse={**kw,'candidates':list(reversed(kw['candidates']))}
    b=solve(returns,**reverse)
    assert a['quantities']==b['quantities'] and a['scale']==b['scale']
    returns.loc[returns.index>kw['prior_day']]=999.
    assert solve(returns,**kw)==a
    assert 0<a['scale']<1 and a['approved_vol']<=kw['target']+1e-10
    assert len(set(a['quantities'].values()))==1


def test_existing_risk_and_cash_limits_cannot_be_bypassed():
    returns,kw=data()
    stopped=solve(returns,**{**kw,'target':.01,'positions':[dict(symbol='C',side='long',quantity=30,mark=100.)]})
    assert not any(stopped['quantities'].values())
    small=solve(returns,**{**kw,'available_buying_power':250.,'target':1.})
    assert sum(small['quantities'].values())*100*(1+2*kw['fee'])<=250.


def test_rounding_small_positions_does_not_refill_other_names():
    returns,kw=data()
    plan=solve(returns,**{**kw,'candidates':[dict(symbol='A',quantity=1,price=3000.),dict(symbol='B',quantity=10,price=100.)]})
    assert plan['quantities']['A']==0
    assert plan['quantities']['B']==int(np.floor(plan['scale']*10))


def test_unknown_history_fails_instead_of_substituting_zero_returns():
    returns,kw=data();returns.loc[returns.index[60],'A']=np.nan
    with pytest.raises(ValueError,match='complete prior-session'):solve(returns,**kw)


def test_integer_rounding_that_removes_a_diversifier_is_rechecked_against_covariance():
    index=pd.bdate_range('2025-01-01',periods=60);k=np.arange(60)
    x=np.sin(2*np.pi*k/60);y=np.cos(2*np.pi*k/60)
    x=x/np.std(x,ddof=1)/np.sqrt(252);y=y/np.std(y,ddof=1)/np.sqrt(252)
    returns=pd.DataFrame({'A':.2*x,'B':-.8*x,'C':.8*y},index=index)
    result=solve(returns,prior_day=index[-1],positions=[dict(symbol='A',side='long',quantity=20,mark=100.)],pending=[],
        candidates=[dict(symbol='B',quantity=1,price=1000.),dict(symbol='C',quantity=10,price=100.)],
        equity=4000.,available_buying_power=8000.,gross_cap=2.,target=.11,fee=0.,minimum_notional=50.)
    assert result['integer_adjustment_steps']>0 and result['approved_vol']<=.11+1e-10
    assert result['quantities']['B']==0 and result['quantities']['C']<=2


def test_joint_probe_preserves_native_portfolio_and_executes_one_small_basket():
    from tests.test_winner_intraday import fixture
    from backtesting.simulator import BacktestEngine
    from scripts.research.b_targeted_protection_20261210 import installed
    cfg,args,_=fixture(last=date(2026,11,9),symbols=('AAA','BBB'),confirmation_bars=0,
        initial_position_fraction=1.,horizon_sessions=10)
    cfg.winner_daily_entry_enabled=True
    states=pd.DataFrame(dict(qualified=True,target=.25,active=False),index=args['close'].index)
    policy=JointAllocation(args['close'],states)
    with installed(),policy.installed():
        result=BacktestEngine(cfg).run(**args,winner_entry_risk_policy=policy)
    buys=result.trade_events_df[result.trade_events_df.event.eq('BUY_FILL')]
    assert 0<len(buys)<=2 and policy.days and policy.plans
    assert not (buys.groupby(['symbol','time']).size()>1).any()
    assert all(r['final_quantity']<=r['planned_quantity'] for r in policy.receipts)
    assert result.tracker_snapshot['winner_replay']['costs']>0


def test_no_policy_keeps_actual_native_replay_identical():
    from tests.test_winner_daily_entry import daily_fixture
    from backtesting.simulator import BacktestEngine
    cfg,args,_=daily_fixture(confirmation_bars=0)
    before=BacktestEngine(cfg).run(**args)
    after=BacktestEngine(cfg).run(**args,winner_entry_risk_policy=None)
    pd.testing.assert_series_equal(before.equity_curve,after.equity_curve)
    pd.testing.assert_frame_equal(before.trade_events_df,after.trade_events_df)
