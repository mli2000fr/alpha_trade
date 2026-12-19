from datetime import date
from types import SimpleNamespace
import json

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from ihm.services.position_holding import LOT_COLUMNS, get_position_holding_lots, with_holding_period


class Calendar:
    days = pd.to_datetime(['2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-24',
                          '2026-11-25','2026-11-27','2026-11-30','2026-12-01','2026-12-02','2026-12-03'])

    def sessions(self, start, end):
        return [SimpleNamespace(session_date=d.date(), is_open=True,
            open_at_utc=d.tz_localize('America/New_York')+pd.Timedelta(hours=9,minutes=30))
            for d in self.days if start <= d.date() <= end]


def position(qty=10, side='long'):
    return pd.DataFrame([dict(symbol='FLEX', qty=str(qty), side=side)])


def lots(**changes):
    row=dict(account_id='default',broker_mode='paper',symbol='FLEX',quantity=10,
        opened_at='2026-11-18T15:00:00Z',due_open='2026-12-03T14:30:00Z',source='winner')
    row.update(changes)
    return pd.DataFrame([row],columns=LOT_COLUMNS)


@pytest.mark.parametrize('now,expected',[
    ('2026-11-18T16:00:00Z',1), ('2026-11-19T02:00:00Z',1),
    ('2026-11-19T14:29:00Z',1), ('2026-11-19T14:30:00Z',2),
    ('2026-11-26T20:00:00Z',6), ('2026-11-29T20:00:00Z',7),
    ('2026-12-02T21:00:00Z',10), ('2026-12-03T14:29:00Z',10),
    ('2026-12-03T14:30:00Z',11),
])
def test_official_sessions_include_entry_and_exclude_closed_or_unopened_days(now,expected):
    source=position()
    result=with_holding_period(source,lots(),account_id='default',broker_mode='paper',as_of=now,calendar=Calendar())
    assert result.loc[0,'holding_sessions']==expected
    assert result.loc[0,'exit_due_at']==pd.Timestamp('2026-12-03T14:30:00Z')
    assert source.columns.tolist()==['symbol','qty','side']


@pytest.mark.parametrize('changes',[
    {'account_id':'test1'}, {'broker_mode':'live'}, {'quantity':9},
    {'opened_at':None}, {'opened_at':'2030-01-01'}, {'opened_at':'invalid'},
])
def test_unqualified_account_quantity_or_dates_stay_unknown(changes):
    result=with_holding_period(position(),lots(**changes),account_id='default',broker_mode='paper',
        as_of='2026-12-02T21:00:00Z',calendar=Calendar())
    assert pd.isna(result.loc[0,'holding_sessions'])
    assert pd.isna(result.loc[0,'exit_due_at'])


def test_winner_clock_is_not_reset_after_addition_or_partial_exit():
    a=lots(quantity=4)
    b=lots(quantity=6)
    # Loader stores the frozen first_fill_at on both remaining fragments,
    # irrespective of their later individual fill times or sold first fragment.
    result=with_holding_period(position(),pd.concat([a,b]),account_id='default',broker_mode='paper',
        as_of='2026-12-02T21:00:00Z',calendar=Calendar())
    assert result.loc[0,'holding_sessions']==10
    assert result.loc[0,'exit_due_at']==pd.Timestamp('2026-12-03T14:30:00Z')


def test_canonical_fallback_counts_sessions_without_inventing_a_winner_exit():
    frame=pd.concat([lots(quantity=9),lots(source='canonical',due_open=None)])
    result=with_holding_period(position(),frame,account_id='default',broker_mode='paper',
        as_of='2026-12-02T21:00:00Z',calendar=Calendar())
    assert result.loc[0,'holding_sessions']==10
    assert pd.isna(result.loc[0,'exit_due_at'])


def test_long_history_is_not_used_for_a_current_short():
    result=with_holding_period(position(side='short'),lots(),account_id='default',broker_mode='paper',
        as_of='2026-12-02T21:00:00Z',calendar=Calendar())
    assert pd.isna(result.loc[0,'holding_sessions'])


def test_missing_calendar_keeps_frozen_due_date_without_guessing_weekdays():
    class Broken:
        def sessions(self,*args):raise ValueError('calendar unavailable')
    result=with_holding_period(position(),lots(),account_id='default',broker_mode='paper',
        as_of='2026-12-02T21:00:00Z',calendar=Broken())
    assert pd.isna(result.loc[0,'holding_sessions'])
    assert result.loc[0,'exit_due_at']==pd.Timestamp('2026-12-03T14:30:00Z')


def test_loader_scopes_mode_account_and_excludes_closed_campaigns(monkeypatch):
    import ihm.services.db as db
    engine=create_engine('sqlite://')
    with engine.begin() as conn:
        conn.execute(text('CREATE TABLE execution_winner_campaigns (account_id TEXT, broker_mode TEXT, symbol TEXT, active_key TEXT, state_json TEXT)'))
        for account,mode,active,opened in [
            ('default','paper','current','2026-11-18T15:00:00Z'),
            ('default','paper',None,'2020-01-02T15:00:00Z'),
            ('test1','paper','other','2026-11-23T15:00:00Z'),
            ('default','live','live','2026-11-24T15:00:00Z')]:
            state=dict(account_id=account,broker_mode=mode,symbol='FLEX',status='OPEN' if active else 'CLOSED',
                first_fill_at=opened,due_open='2026-12-03T14:30:00Z',
                lots=[dict(remaining=4,filled_at='2026-11-25T15:00:00Z'),dict(remaining=0),dict(remaining=6)])
            conn.execute(text('INSERT INTO execution_winner_campaigns VALUES (:account,:mode,:symbol,:active,:state)'),
                dict(account=account,mode=mode,symbol='FLEX',active=active,state=json.dumps(state)))
        conn.execute(text('CREATE TABLE execution_positions (account_id TEXT, symbol TEXT, broker_mode TEXT, net_qty REAL)'))
        conn.execute(text("INSERT INTO execution_positions VALUES ('default','FLEX','paper',10)"))
        conn.execute(text('CREATE TABLE execution_position_lots (account_id TEXT, symbol TEXT, remaining_qty REAL, opened_at TEXT, lot_status TEXT)'))
        conn.execute(text("INSERT INTO execution_position_lots VALUES ('default','FLEX',10,'2026-11-25T15:00:00Z','OPEN'),('default','FLEX',0,'2020-01-02','CLOSED')"))
    monkeypatch.setattr(db,'get_engine',lambda:engine)
    get_position_holding_lots.clear()
    try:
        frame=get_position_holding_lots('default','paper')
        assert len(frame)==3
        assert frame.account_id.eq('default').all() and frame.broker_mode.eq('paper').all()
        assert set(frame.loc[frame.source.eq('winner'),'opened_at'])=={'2026-11-18T15:00:00Z'}
        result=with_holding_period(position(),frame,account_id='default',broker_mode='paper',
            as_of='2026-12-02T21:00:00Z',calendar=Calendar())
        assert result.loc[0,'holding_sessions']==10  # frozen Winner date, not the later canonical lot
    finally:
        get_position_holding_lots.clear()
        engine.dispose()


def test_missing_database_does_not_remove_broker_position(monkeypatch):
    import ihm.services.db as db
    monkeypatch.setattr(db,'get_engine',lambda:None)
    get_position_holding_lots.clear()
    try:
        result=with_holding_period(position(),get_position_holding_lots('default','paper'),
            account_id='default',broker_mode='paper',as_of='2026-12-02T21:00:00Z',calendar=Calendar())
        assert len(result)==1 and result.loc[0,'symbol']=='FLEX'
        assert pd.isna(result.loc[0,'holding_sessions'])
    finally:
        get_position_holding_lots.clear()
