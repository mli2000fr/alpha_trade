"""Isolated session import: no network, production SQL, sleep or orders."""
from datetime import UTC, date, datetime, timedelta
from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine, text

from dataIntegrityEngine import import_alpaca_session as module
from dataIntegrityEngine.eodhd.readiness import target_coverage


CFG = {'market_data': {'bars_provider': 'alpaca'}}
DAY = date(2026, 10, 19)
NOW = datetime(2026, 10, 20, 1, tzinfo=UTC)


def bar(day='2026-10-19'):
    return dict(t=day+'T04:00:00Z', o=10, h=12, l=9, c=11, v=100, n=10, vw=10.5)


def environment(monkeypatch):
    db = Mock()
    db.execute.return_value.scalar.return_value = 'alpha_trade'
    monkeypatch.setattr(module, '_get_latest_bar_dates', lambda *a: {'A':date(2026,10,16)})
    fetch = Mock(side_effect=lambda symbol, **kw: [bar()])
    monkeypatch.setattr(module, 'fetch_daily_history', fetch)
    daily, raw = [], []
    monkeypatch.setattr(module, '_upsert_stock_bars_daily', lambda db, rows: daily.extend(rows) or len(rows))
    monkeypatch.setattr(module, '_upsert_stock_bars', lambda db, rows: raw.extend(rows) or len(rows))
    gate = Mock(return_value={'status':'PASSED'})
    monkeypatch.setattr(module, 'target_coverage', gate)
    return dict(session=db, engine='test-engine', config=CFG, now_fn=lambda: NOW), fetch, daily, raw, gate


def test_explicit_session_refreshes_both_tables_and_repeats_same_keys(monkeypatch):
    kw, fetch, daily, raw, gate = environment(monkeypatch)
    for _ in range(2):
        result = module.run(target_date=DAY, symbols=['A'], **kw)
        assert result['status']=='COMPLETED' and result['rows_upserted_stock_bars_daily']==2
    assert [call.args[0] for call in fetch.call_args_list]==['A','SPY','A','SPY']
    assert all(c.kwargs['end']=='2026-10-19' and c.kwargs['feed']=='sip' for c in fetch.call_args_list)
    assert fetch.call_args_list[0].kwargs['start']=='2026-10-12'
    assert daily[0]['date']==DAY and raw[0]['timestamp']=='2026-10-19 09:30:00'
    assert daily[0]==daily[2] and raw[0]==raw[2]
    assert daily[0]['data_source']==raw[0]['data_source']=='alpaca_sip'
    assert kw['session'].commit.call_count==4
    assert gate.call_args.kwargs['require_raw'] is True
    assert gate.call_args.kwargs['required_source']=='alpaca_sip'


def test_missing_target_cannot_reuse_old_rows(monkeypatch):
    kw, fetch, _, _, gate = environment(monkeypatch)
    fetch.side_effect=lambda symbol, **kw: [bar('2026-10-16')] if symbol=='A' else [bar()]
    gate.return_value={'status':'FAILED','covered':0,'requested':1,'coverage_ratio':0,'benchmark_available':True}
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['status']=='FAILED' and result['failed_symbols']==1
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}
    assert result['rows_upserted_stock_bars_daily']==2
    assert result['symbol_failures']==[dict(symbol='A',reason='NO_TARGET_BAR',
        target_date=str(DAY),received_rows=1,latest_qualified_provider_date='2026-10-16')]


def test_factor_proxies_are_collected_daily_outside_stock_universe(monkeypatch):
    kw,fetch,_,_,gate=environment(monkeypatch)
    kw['config']={**CFG,'risk_management':{'enable_factor_model':True}}
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert [call.args[0] for call in fetch.call_args_list]==['A','SPY','IWM','MTUM']
    assert result['universe_symbols']==1 and result['targeted_symbols']==4
    assert gate.call_args.args[1]==['SPY','IWM','MTUM']
    assert gate.call_args.kwargs['minimum']==1.
    assert result['status']=='COMPLETED'


def test_passing_stock_coverage_cannot_hide_missing_factor_proxy(monkeypatch):
    kw,fetch,_,_,gate=environment(monkeypatch)
    kw['config']={**CFG,'risk_management':{'enable_factor_model':True}}
    fetch.side_effect=lambda symbol,**kw: [] if symbol=='MTUM' else [bar()]
    gate.side_effect=[{'status':'PASSED'},{'status':'FAILED'}]
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['status']=='FAILED'
    assert result['stopped_reason']=='factor_proxy_coverage_insufficient'
    assert result['failed_symbol_list']==['MTUM']


def test_commit_failure_keeps_only_committed_counters(monkeypatch):
    kw, _, _, _, gate = environment(monkeypatch)
    kw['session'].commit.side_effect=[RuntimeError('write failed'),None]
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['rows_upserted_stock_bars_daily']==1
    assert kw['session'].rollback.call_count==1
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}


def test_isolated_error_can_pass_only_when_explicit_coverage_gate_passes(monkeypatch):
    kw, fetch, _, _, gate=environment(monkeypatch)
    def download(symbol, **kwargs):
        if symbol=='A':
            raise RuntimeError('isolated timeout')
        return [bar()]
    fetch.side_effect=download
    result=module.run(target_date=DAY,symbols=['A','B'],**kw)
    assert result['status']=='COMPLETED' and result['warning_count']==1
    assert result['failed_symbol_list']==['A']
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}


def test_old_last_date_is_caught_up_to_frozen_target(monkeypatch):
    kw, fetch, _, _, _=environment(monkeypatch)
    monkeypatch.setattr(module,'_get_latest_bar_dates',lambda *a:{'A':date(2026,8,3)})
    module.run(target_date=DAY,symbols=['A'],**kw)
    assert fetch.call_args_list[0].kwargs['start']=='2026-08-03'
    assert fetch.call_args_list[0].kwargs['end']=='2026-10-19'


def test_rights_quota_failure_stops_even_if_preexisting_coverage(monkeypatch):
    kw, fetch, _, _, _ = environment(monkeypatch)
    fetch.side_effect=module.DailyHistoryBlocked('403')
    result=module.run(target_date=DAY,symbols=['A','B'],**kw)
    assert fetch.call_count==1 and result['status']=='FAILED'
    assert result['stopped_reason']=='account_rights_or_quota'
    kw['session'].commit.assert_not_called()
    assert result['pending_symbols']==2
    assert result['pending_symbol_list']==['B','SPY']


def test_network_outage_waits_and_retries_same_symbol_before_next(monkeypatch):
    import requests
    kw,fetch,_,_,gate=environment(monkeypatch)
    waits=[];kw['sleep_fn']=waits.append
    fetch.side_effect=[requests.ConnectionError('DNS down'),module.CircuitOpenError('cooldown'),[bar()],[bar()],[bar()]]
    result=module.run(target_date=DAY,symbols=['A','B'],**kw)
    assert [c.args[0] for c in fetch.call_args_list]==['A','A','A','B','SPY']
    assert waits==[60.,60.]
    assert result['status']=='COMPLETED' and result['failed_symbols']==0
    assert result['rows_upserted_stock_bars_daily']==3 and kw['session'].commit.call_count==3
    assert [r['symbol'] for r in result['network_recoveries']]==['A','A']
    assert result['symbol_errors']==[] and gate.call_args.kwargs['excluded_symbols']==set()


def test_persistent_network_failure_stops_with_rest_pending_even_if_old_gate_passes(monkeypatch):
    import requests
    kw,fetch,_,_,gate=environment(monkeypatch)
    waits=[];kw['sleep_fn']=waits.append;fetch.side_effect=requests.Timeout('network down')
    result=module.run(target_date=DAY,symbols=['A','B'],**kw)
    assert [c.args[0] for c in fetch.call_args_list]==['A','A','A']
    assert result['status']=='FAILED' and result['stopped_reason']=='network_recovery_exhausted'
    assert result['failed_symbol_list']==['A'] and result['pending_symbol_list']==['B','SPY']
    assert result['attempted_symbols']==1 and result['pending_symbols']==2
    assert waits==[60.,60.] and result['rows_upserted_stock_bars_daily']==0
    kw['session'].commit.assert_not_called()
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}


@pytest.mark.parametrize('status',[401,403,429])
def test_network_recovery_never_retries_access_denial_or_quota(monkeypatch,status):
    import requests
    fetch=Mock(side_effect=requests.HTTPError(response=Mock(status_code=status)))
    monkeypatch.setattr(module,'fetch_daily_history',fetch)
    wait=Mock()
    with pytest.raises(requests.HTTPError):
        module.fetch_with_network_recovery('A',start='2026-10-12',end=str(DAY),account_id='default',sleep_fn=wait)
    assert fetch.call_count==1
    wait.assert_not_called()


def test_recovered_download_still_rejects_bad_target_and_never_uses_prior_rows(monkeypatch):
    import requests
    kw,fetch,daily,_,gate=environment(monkeypatch)
    kw['sleep_fn']=Mock()
    invalid={**bar(),'v':0,'n':0,'vw':0}
    fetch.side_effect=[requests.ConnectionError('DNS'),[invalid],[bar()]]
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['failed_symbol_list']==['A'] and gate.call_args.kwargs['excluded_symbols']=={'A'}
    assert all(r['symbol']=='SPY' for r in daily)


def test_older_invalid_bar_does_not_discard_valid_target(monkeypatch):
    kw,fetch,daily,raw,gate=environment(monkeypatch)
    invalid={**bar('2026-10-16'),'v':0,'n':0,'vw':0}
    fetch.side_effect=lambda symbol,**kw: [invalid,bar()] if symbol=='A' else [bar()]
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['status']=='COMPLETED'
    assert result['failed_symbols']==0 and result['warning_count']==1
    assert len(result['rejected_history_bars'])==1
    assert result['rejected_history_bars'][0]['date']=='2026-10-16'
    assert all(row['date']==DAY for row in daily)
    assert all(row['timestamp']=='2026-10-19 09:30:00' for row in raw)
    assert gate.call_args.kwargs['excluded_symbols']==set()


def test_invalid_target_blocks_symbol_and_cannot_reuse_existing_rows(monkeypatch):
    kw,fetch,daily,raw,gate=environment(monkeypatch)
    invalid={**bar(),'v':0,'n':0,'vw':0}
    fetch.side_effect=lambda symbol,**kw: [bar('2026-10-16'),invalid] if symbol=='A' else [bar()]
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['failed_symbol_list']==['A']
    assert result['symbol_failures'][0]['reason']=='IMPORT_ERROR'
    assert all(row['symbol']=='SPY' for row in daily)
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}


def test_duplicate_dates_not_salvaged():
    with pytest.raises(ValueError,match='Duplicate'):
        module.convert_session_window('A',[bar(),bar()],'2026-10-12',DAY)


def test_ambiguous_timestamp_not_salvaged():
    with pytest.raises(ValueError):
        module.convert_session_window('A',[{**bar(),'t':'2026-10-19T04:00:00'}],'2026-10-12',DAY)


def test_invalid_old_row_without_target_does_not_qualify_target(monkeypatch):
    kw,fetch,daily,raw,gate=environment(monkeypatch)
    invalid={**bar('2026-10-16'),'v':0,'n':0,'vw':0}
    fetch.side_effect=lambda symbol,**kw: [bar('2026-10-15'),invalid] if symbol=='A' else [bar()]
    gate.return_value={'status':'FAILED','covered':0,'requested':1,'coverage_ratio':0,'benchmark_available':True}
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['status']=='FAILED' and result['failed_symbol_list']==['A']
    assert len(result['rejected_history_bars'])==1
    assert result['symbol_failures'][0]['reason']=='NO_TARGET_BAR'
    assert gate.call_args.kwargs['excluded_symbols']=={'A'}


def test_readback_failure_preserves_committed_counters(monkeypatch):
    kw, _, _, _, gate = environment(monkeypatch)
    gate.side_effect=RuntimeError('SQL')
    result=module.run(target_date=DAY,symbols=['A'],**kw)
    assert result['status']=='FAILED' and result['rows_upserted_stock_bars_daily']==2
    assert result['stopped_reason']=='target_date_coverage_check_failed'


@pytest.mark.parametrize('symbols,minimum,config', [([], .95, CFG),(['A'],float('nan'),CFG),
    (['A'],0,CFG),(['A'],.95,{'market_data':{'bars_provider':'eodhd'}})])
def test_invalid_inputs_never_download(monkeypatch,symbols,minimum,config):
    kw, fetch, _, _, _=environment(monkeypatch)
    kw['config']=config
    with pytest.raises(ValueError):
        module.run(target_date=DAY,symbols=symbols,minimum=minimum,**kw)
    fetch.assert_not_called()


def test_wrong_database_never_downloads(monkeypatch):
    kw, fetch, _, _, _=environment(monkeypatch)
    kw['session'].execute.return_value.scalar.return_value='alpha_trade_fr'
    with pytest.raises(ValueError,match='alpha_trade'):
        module.run(target_date=DAY,symbols=['A'],**kw)
    fetch.assert_not_called()


@pytest.mark.parametrize('day,close', [('2026-10-19',20), ('2026-11-04',21),('2026-11-27',18)])
def test_sip_close_delay_dst_and_halfday(day,close):
    ready=module.ready_at(date.fromisoformat(day))
    assert ready.hour==close and ready.minute==20


def test_wait_pins_session_across_midnight_and_requires_explicit_wait():
    clock=[datetime(2026,10,19,20,10,tzinfo=UTC)]
    waits=[]
    def sleep(seconds):
        waits.append(seconds);clock[0]+=timedelta(seconds=seconds)
    with pytest.raises(ValueError,match='Attendre'):
        module.await_session(DAY,now_fn=lambda:clock[0])
    module.await_session(DAY,wait=True,now_fn=lambda:clock[0],sleep_fn=sleep)
    assert sum(waits)==600 and max(waits)<=60
    module.await_session(DAY,now_fn=lambda:NOW)
    with pytest.raises(ValueError,match='hors séance'):
        module.ready_at(date(2026,10,18))
    with pytest.raises(ValueError,match='future'):
        module.await_session(DAY,wait=True,now_fn=lambda:datetime(2026,10,15,tzinfo=UTC))


def test_cli_emits_summary_and_preserves_failure_exit(monkeypatch,capsys):
    monkeypatch.setattr(module,'load_universe_file_symbols',lambda source:['A'])
    run=Mock(return_value={'errors':1,'status':'FAILED','inserted_bars':2})
    monkeypatch.setattr(module,'run',run)
    args=['--write','--require-target-coverage','--target-date',str(DAY),
          '--symbol-source','universe-file:test.txt','--wait-for-publication']
    assert module.main(args)==1
    assert run.call_args.kwargs['symbols']==['A'] and run.call_args.kwargs['wait']
    assert '::alpha_trade_run_summary::' in capsys.readouterr().out
    with pytest.raises(ValueError,match='obligatoires'):
        module.main([x for x in args if x!='--write'])


def test_sip_coverage_requires_provenance_both_tables_and_exact_values():
    engine=create_engine('sqlite://')
    with engine.begin() as conn:
        conn.execute(text('''CREATE TABLE stock_bars_daily (symbol TEXT, date TEXT,
            open REAL, high REAL, low REAL, close REAL, volume REAL, is_filled INTEGER,
            data_source TEXT, data_adjustment TEXT, PRIMARY KEY(symbol,date))'''))
        conn.execute(text('''CREATE TABLE stock_bars (symbol TEXT, timestamp TEXT, timeframe TEXT,
            open_price REAL, high_price REAL, low_price REAL, close_price REAL, volume REAL,
            data_source TEXT, data_adjustment TEXT, PRIMARY KEY(symbol,timestamp,timeframe))'''))
        for symbol,source in [('A','alpaca_sip'),('B','alpaca_iex'),('C','alpaca_sip'),('SPY','alpaca_sip')]:
            conn.execute(text("INSERT INTO stock_bars_daily VALUES(:s,'2026-10-19',10,12,9,11,100,0,:source,'split')"),dict(s=symbol,source=source))
            if symbol!='C':
                conn.execute(text("INSERT INTO stock_bars VALUES(:s,'2026-10-19 09:30:00','1D',10,12,9,11,100,:source,'split')"),dict(s=symbol,source=source))
    kwargs=dict(required_source='alpaca_sip',require_raw=True)
    assert target_coverage(engine,['A'],str(DAY),**kwargs)['status']=='PASSED'
    gate=target_coverage(engine,['A','B','C'],str(DAY),**kwargs)
    assert gate['missing_symbols']==['B','C'] and gate['status']=='FAILED'
    assert target_coverage(engine,['A'],str(DAY),excluded_symbols={'A'},**kwargs)['status']=='FAILED'
    with engine.begin() as conn:
        for index in range(19):
            params=dict(s=f'N{index}')
            conn.execute(text("INSERT INTO stock_bars_daily VALUES(:s,'2026-10-19',10,12,9,11,100,0,'alpaca_sip','split')"),params)
            conn.execute(text("INSERT INTO stock_bars VALUES(:s,'2026-10-19 09:30:00','1D',10,12,9,11,100,'alpaca_sip','split')"),params)
    universe=[f'N{index}' for index in range(20)]
    gate=target_coverage(engine,universe,str(DAY),**kwargs)
    assert gate['coverage_ratio']==.95 and gate['status']=='PASSED'
    assert target_coverage(engine,universe,str(DAY),minimum=1,**kwargs)['status']=='FAILED'
    with engine.begin() as conn:
        conn.execute(text("UPDATE stock_bars SET data_source='alpaca_iex' WHERE symbol='SPY'"))
    assert target_coverage(engine,universe,str(DAY),**kwargs)['status']=='FAILED'
    with engine.begin() as conn:
        conn.execute(text("UPDATE stock_bars SET volume=99 WHERE symbol='A'"))
    assert target_coverage(engine,['A'],str(DAY),**kwargs)['status']=='FAILED'
    engine.dispose()
