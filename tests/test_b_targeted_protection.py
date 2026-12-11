from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research.b_targeted_protection_20261210 import net_fills,TwoStopPenalty,installed

pytestmark=pytest.mark.usefixtures('isolated_winner_config')


def test_fees_do_not_reset_the_streak_for_a_small_gross_winner():
    from execution_engine.winner_live_risk import concentration_allowed
    rows=[]
    for i,exit_price in enumerate([99.,99.,100.05]):
        stamp=pd.Timestamp('2026-01-05T15:00Z')+pd.Timedelta(days=2*i)
        rows.extend([dict(fill_timestamp=stamp.to_pydatetime(),filled_qty=10,avg_fill_price=100.,
            side='buy',intent_role='entry',request_id=str(i)),
            dict(fill_timestamp=(stamp+pd.Timedelta(days=1)).to_pydatetime(),filled_qty=10,
                avg_fill_price=exit_price,side='sell',intent_role='exit')])
    cfg=SimpleNamespace(concentration_max_trades_per_symbol=10,concentration_window_calendar_days=180,
        concentration_max_consecutive_losses=3,concentration_blacklist_duration_days=90)
    assert concentration_allowed(rows,cfg,'AAA',date(2026,1,12),'ENTRY')
    assert not concentration_allowed(net_fills(rows,.0008),cfg,'AAA',date(2026,1,12),'ENTRY')
    assert rows[-1]['avg_fill_price']==100.05


def ledger():
    sessions=[d.date() for d in pd.bdate_range('2020-01-01',periods=100)]
    return TwoStopPenalty(sessions),sessions


def at(sessions,i):return pd.Timestamp(sessions[i],tz='America/New_York')+pd.Timedelta(hours=10)


def test_two_stops_in_inclusive_30_session_window_activate_exact_10_session_penalty():
    policy,s=ledger()
    policy.observe('A','STOP',at(s,10),'first')
    assert not policy.active('A',at(s,11))
    policy.observe('A','STOP_GAP',at(s,39),'second')
    assert policy.active('A',at(s,39)) and policy.active('A',at(s,49))
    assert not policy.active('A',at(s,50)) and not policy.active('B',at(s,40))
    assert policy.triggers[-1]['known_at']==at(s,39).isoformat()


def test_no_penalty_if_stops_are_more_than_30_sessions_apart_or_not_stops():
    policy,s=ledger()
    policy.observe('A','STOP',at(s,9),'first')
    policy.observe('A','HORIZON_OPEN',at(s,20),'horizon')
    policy.observe('A','STOP',at(s,39),'second')
    assert not policy.active('A',at(s,39))


def test_new_actual_stop_can_extend_penalty_and_odd_quantity_is_floored():
    policy,s=ledger()
    for i in [10,11,15]:policy.observe('A','STOP',at(s,i),str(i))
    assert policy.active('A',at(s,25)) and not policy.active('A',at(s,26))
    def native(state,version,proposed,snapshot,now,*,context):return {'max_quantity':min(11,proposed)}
    approve=policy.wrap(native)
    assert approve({'symbol':'A'},0,11,{},at(s,16),context={})['max_quantity']==5
    assert approve({'symbol':'A'},0,11,{},at(s,26),context={})['max_quantity']==11


def test_research_fast_path_reproduces_native_full_replay_including_horizon_exit():
    from tests.test_winner_intraday import fixture
    from backtesting.simulator import BacktestEngine
    cfg,args,_=fixture(last=date(2026,11,9),confirmation_bars=0,initial_position_fraction=1.,horizon_sessions=10)
    cfg.winner_daily_entry_enabled=True
    native=BacktestEngine(cfg).run(**args)
    with installed():fast=BacktestEngine(cfg).run(**args)
    pd.testing.assert_series_equal(native.equity_curve,fast.equity_curve)
    pd.testing.assert_frame_equal(native.closed_trades_df,fast.closed_trades_df)
    pd.testing.assert_frame_equal(native.trade_events_df,fast.trade_events_df)
    assert len(fast.closed_trades_df)>0


def test_no_trade_or_production_configuration_side_effect():
    import backtesting.winner_intraday as replay
    old=replay.WinnerCampaignRuntime
    with installed():assert replay.WinnerCampaignRuntime is not old
    assert replay.WinnerCampaignRuntime is old
