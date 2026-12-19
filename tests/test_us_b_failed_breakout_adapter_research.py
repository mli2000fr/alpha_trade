"""End-to-end timing proof for the isolated adapter, without provider or SQL."""
from datetime import date
from unittest.mock import patch
import pandas as pd
import pytest
from backtesting.simulator import BacktestEngine
import backtesting.winner_intraday as native
from tests.test_winner_daily_entry import daily_fixture
from scripts.research.us_b_failed_breakout_20261207 import candidates,Invalidation,adapted_replay,REASON

pytestmark=pytest.mark.usefixtures('isolated_winner_config')


def example(*,reenter=False,gap=False):
    cfg,args,raw=daily_fixture(confirmation_bars=0,stop_loss_pct=.05)
    for field,value in [('open_df',100.),('close',100.),('high',101.),('low',99.)]:
        args[field]=pd.DataFrame(value,index=args[field].index,columns=args[field].columns)
    signal=pd.Timestamp('2026-10-16');first=pd.Timestamp('2026-10-19');second=pd.Timestamp('2026-10-20')
    args['close'].at[signal,'AAA']=102.;args['high'].at[signal,'AAA']=102.1
    args['open_df'].at[first,'AAA']=102.;args['high'].at[first,'AAA']=102.1
    value=90. if gap else 99.
    args['open_df'].at[second,'AAA']=value;args['close'].at[second,'AAA']=value
    args['high'].at[second,'AAA']=value+.1;args['low'].at[second,'AAA']=value-.1
    for (day,symbol),frame in raw.items():
        if day==date(2026,10,19):
            frame[['open','close','high','low']]=[100.,100.,100.1,99.9]
            frame.loc[0,['open','high']]=[102.,102.1]
        elif day==date(2026,10,20):frame[['open','close','high','low']]=[value,value,value+.1,value-.1]
    if reenter:
        args['signals_df']=pd.concat([args['signals_df'],pd.DataFrame([dict(trade_date=first.date(),symbol='AAA',selected=True,rank=1)])],ignore_index=True)
    policy=Invalidation(candidates(args['signals_df'],args['high'],args['close']),args['close'],enabled=True)
    with patch.object(native,'run_winner_replay',adapted_replay(policy)):
        result=BacktestEngine(cfg).run(**args)
    return result,policy


def test_full_adapter_sells_at_next_open_and_allows_unchanged_native_reentry():
    result,policy=example(reenter=True)
    early=result.closed_trades_df.query('exit_reason == @REASON')
    assert len(early)==1 and early.iloc[0].exit_price==99.
    assert pd.Timestamp(early.iloc[0].exit_date)==pd.Timestamp('2026-10-20T13:30Z')
    events=result.trade_events_df
    same=events[(pd.to_datetime(events.time,utc=True)==pd.Timestamp('2026-10-20T13:30Z'))&events.event.isin(['SELL_FILL','BUY_FILL'])]
    assert same.event.tolist()==['SELL_FILL','BUY_FILL']
    assert len(policy.receipts)==2 and policy.receipts[0]['status']=='EXECUTED'


def test_full_adapter_honors_standing_stop_gap_before_invalidation():
    result,policy=example(gap=True)
    assert len(result.closed_trades_df)==1
    t=result.closed_trades_df.iloc[0]
    assert t.exit_reason=='STOP_GAP' and t.exit_price==90.
    assert policy.receipts[0]['status']=='STANDING_EXIT_FIRST'
