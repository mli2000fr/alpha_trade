from datetime import datetime,UTC,date
from unittest.mock import patch
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_b_failed_breakout_20261207 import candidates,Invalidation,REASON,close_campaign,adapted_replay


def test_source_reencoding_requires_exact_archived_text(tmp_path,monkeypatch):
    import hashlib
    from scripts.research import us_b_failed_breakout_20261207 as research
    path=tmp_path/'runner.py';path.write_bytes(b'print(1)\r\n')
    monkeypatch.setattr(research.reference,'__file__',str(path))
    expected=hashlib.sha256(b'print(1)\n').hexdigest()
    files,notes=research.reference_files({str(path):expected})
    assert notes[0]['classification']=='IDENTICAL_SOURCE_TEXT_CRLF_ONLY'
    path.write_bytes(b'print(2)\r\n')
    with pytest.raises(ValueError,match='beyond'):
        research.reference_files({str(path):expected})


def test_resistance_excludes_signal_day_and_is_prefix_causal():
    days=pd.bdate_range('2026-01-01',periods=35)
    h=pd.DataFrame({'AAA':np.arange(100.,135.)},index=days);c=h-.5
    signals=pd.DataFrame(dict(trade_date=days[20:30],symbol='AAA'))
    a=candidates(signals,h,c)
    assert a.iloc[0].resistance==119 and a.iloc[0].breakout
    pd.testing.assert_frame_equal(a,candidates(signals,h.iloc[:30],c.iloc[:30]))
    h.iloc[19,0]=np.nan
    assert not candidates(signals,h,c).iloc[0].qualified


@pytest.fixture
def position(isolated_winner_config):
    from tests.test_winner_daily_entry import port
    book,store,_,_,_,_,kw=port(daily_price=101.,raw_price=101.)
    close=pd.DataFrame({'AAA':[99.]},index=pd.to_datetime(['2026-10-19']))
    panel=pd.DataFrame([dict(trade_date=pd.Timestamp('2026-10-16'),symbol='AAA',qualified=True,
                            breakout=True,resistance=100.,signal_close=101.)])
    policy=Invalidation(panel,close,enabled=True)
    return book,store,kw,policy


def observe(position):
    book,store,kw,p=position
    p.observe(date(2026,10,19),datetime(2026,10,19,20,tzinfo=UTC),store,book,kw['calendar'])
    return book,store,kw,p


def test_schedule_only_after_first_close_never_cancel_stop_overnight(position):
    book,store,kw,p=observe(position)
    assert len(p.pending)==1 and p.receipts[0]['due']=='2026-10-20T13:30:00+00:00'
    lot=store.rows()[0]['state']['lots'][0]
    assert book.orders[lot['stop_order_id']]['status']=='new'
    assert not book.trades


def test_next_open_sale_uses_gap_and_native_fees_horizon_unchanged(position):
    book,store,kw,p=observe(position);due=store.rows()[0]['state']['due_open']
    book.now=datetime(2026,10,20,13,30,tzinfo=UTC);book.marks['AAA']=98.
    bars={'AAA':dict(open=98.,high=99.,low=97.,close=98.)}
    book.resolve(bars,opening=True);p.execute(book.now,store,kw['repo'],book,kw['execution'],bars)
    assert len(book.trades)==1 and book.trades[0]['exit_reason']==REASON
    assert book.trades[0]['exit_price']==98 and book.trades[0]['entry_fees']>0 and book.trades[0]['exit_fees']>0
    state=next(iter(store.records.values()))['state']
    assert state['due_open']==due and state['status']=='CLOSED' and not book.positions()


def test_standing_stop_gap_is_first_and_there_is_no_double_sell(position):
    book,store,kw,p=observe(position)
    book.now=datetime(2026,10,20,13,30,tzinfo=UTC);book.marks['AAA']=90.
    bars={'AAA':dict(open=90.,high=91.,low=89.,close=90.)}
    book.resolve(bars,opening=True);p.execute(book.now,store,kw['repo'],book,kw['execution'],bars)
    assert len(book.trades)==1 and book.trades[0]['exit_reason']=='STOP_GAP'
    assert p.receipts[0]['status']=='STANDING_EXIT_FIRST' and p.receipts[0]['quantity']==0


def test_level_equal_or_missing_close_keeps_native_position(position):
    book,store,kw,p=position;p.close.iloc[0,0]=100.
    observe(position);assert not p.pending and p.receipts[0]['status']=='LEVEL_HELD_KEEP_NATIVE'
    p.seen.clear();p.close.iloc[0,0]=np.nan;observe(position)
    assert not p.pending and p.receipts[-1]['status']=='UNKNOWN_FIRST_CLOSE_KEEP_NATIVE'


def test_no_early_or_later_opportunistic_execution(position):
    book,store,kw,p=observe(position)
    stamp=datetime(2026,10,20,13,25,tzinfo=UTC)
    p.execute(stamp,store,kw['repo'],book,kw['execution'],{})
    assert p.pending and not book.trades
    with pytest.raises(ValueError,match='Missed'):
        p.execute(datetime(2026,10,20,13,35,tzinfo=UTC),store,kw['repo'],book,kw['execution'],{})


def test_unconfirmed_cancel_cannot_issue_exit(position,monkeypatch):
    book,store,kw,p=observe(position);book.now=datetime(2026,10,20,13,30,tzinfo=UTC)
    monkeypatch.setattr(book,'cancel',lambda key:dict(book.get(key),status='pending_cancel'))
    with pytest.raises(ValueError,match='cancel unconfirmed'):
        close_campaign(store.rows()[0],store,kw['repo'],book,kw['execution'],book.now)
    assert not book.trades


def test_control_adapter_preserves_complete_native_replay(isolated_winner_config):
    from tests.test_winner_daily_entry import daily_fixture
    from backtesting.simulator import BacktestEngine
    import backtesting.winner_intraday as native
    cfg,args,_=daily_fixture(confirmation_bars=0,stop_loss_pct=.05)
    before=BacktestEngine(cfg).run(**args)
    panel=pd.DataFrame(columns=['trade_date','symbol','qualified','breakout','resistance','signal_close'])
    policy=Invalidation(panel,args['close'],enabled=False)
    with patch.object(native,'run_winner_replay',adapted_replay(policy)):
        after=BacktestEngine(cfg).run(**args)
    pd.testing.assert_series_equal(before.equity_curve,after.equity_curve)
    pd.testing.assert_frame_equal(before.closed_trades_df,after.closed_trades_df)
    pd.testing.assert_frame_equal(before.trade_events_df,after.trade_events_df)
