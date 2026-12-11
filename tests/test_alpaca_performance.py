from datetime import UTC, date, datetime
import json

import pandas as pd
import pytest

from ihm.services import alpaca_performance as performance
from ihm.components.alpaca_performance import build_figure


@pytest.fixture(autouse=True)
def clear_caches():
    originals=[performance._calendar,performance._equity_point,performance._qualified_flows,
        performance._spy_curve,performance._comparison]
    performance.clear_comparison_cache()
    yield
    for cached in originals:cached.clear()


def test_percentage_compares_different_capitals_and_allows_total_loss():
    times=pd.to_datetime(['2026-11-17T14:30Z','2026-11-17T21:00Z'])
    a=performance.percentage_series(list(zip(times,[5000.,4500.])))
    b=performance.percentage_series(list(zip(times,[50000.,45000.])))
    pd.testing.assert_series_equal(a,b)
    assert a.iloc[0]==0 and a.iloc[-1]==pytest.approx(-10)
    assert performance.percentage_series(list(zip(times,[5000.,0.]))).iloc[-1]==-100
    with pytest.raises(performance.PerformanceUnavailable):
        performance.percentage_series(list(zip(times,[0.,4500.])))


def test_exact_closing_snapshot_never_uses_last_minute_or_extended_mark():
    closing=datetime(2026,12,10,21,tzinfo=UTC)
    raw=dict(timestamp=[closing.timestamp()-60,closing.timestamp(),closing.timestamp()+60],equity=[100.,98.,110.])
    assert performance.exact_equity(raw,closing)==98
    with pytest.raises(performance.PerformanceUnavailable,match='exacte indisponible'):
        performance.exact_equity(dict(timestamp=[closing.timestamp()-60],equity=[100]),closing)
    with pytest.raises(performance.PerformanceUnavailable,match='dupliqués'):
        performance.exact_equity(dict(timestamp=[closing.timestamp()]*2,equity=[98.,99.]),closing)


def test_external_flow_is_not_counted_as_return_but_prior_journal_is_outside_period():
    start=datetime(2026,11,17,14,30,tzinfo=UTC);end=datetime(2026,12,10,21,tzinfo=UTC)
    performance.check_flows([dict(activity_type='JNLC',date='2026-11-16',net_amount='5000'),
        dict(activity_type='FEE',date='2026-11-20',net_amount='-1'),
        dict(activity_type='DIV',date='2026-12-01',net_amount='2')],start,end)
    with pytest.raises(performance.PerformanceUnavailable,match='Apport, retrait'):
        performance.check_flows([dict(activity_type='JNLC',date='2026-11-20',net_amount='5000')],start,end)
    with pytest.raises(performance.PerformanceUnavailable,match='non daté'):
        performance.check_flows([dict(activity_type='JNLC',net_amount='5000')],start,end)


def test_activities_complete_pagination_and_duplicate_rejection(monkeypatch):
    calls=[]
    def read(account,path,params):
        calls.append(params)
        return [dict(id=str(n),activity_type='FILL') for n in range(100)] if len(calls)==1 else [dict(id='100',activity_type='FILL')]
    monkeypatch.setattr(performance,'_broker_get',read)
    performance._qualified_flows('test','scope',datetime(2026,11,17,tzinfo=UTC),datetime(2026,12,10,tzinfo=UTC))
    assert len(calls)==2 and calls[1]['page_token']=='99'
    performance._qualified_flows.clear();calls.clear()
    monkeypatch.setattr(performance,'_broker_get',lambda *a:[dict(id='same',activity_type='FILL')]*100)
    with pytest.raises(performance.PerformanceUnavailable,match='dupliqué'):
        performance._qualified_flows('test','scope',datetime(2026,11,17,tzinfo=UTC),datetime(2026,12,10,tzinfo=UTC))


@pytest.mark.parametrize('now,expected_end,count',[
    (datetime(2026,11,27,17,59,tzinfo=UTC),'2026-11-25',1),
    (datetime(2026,11,27,18,0,tzinfo=UTC),'2026-11-27',2)])
def test_current_session_excluded_until_early_official_close(monkeypatch,now,expected_end,count):
    sessions=[dict(date='2026-11-25',open='09:30',close='16:00'),dict(date='2026-11-27',open='09:30',close='13:00')]
    monkeypatch.setattr(performance,'_scope',lambda a:'paper:key')
    monkeypatch.setattr(performance,'_calendar',lambda *a:sessions)
    monkeypatch.setattr(performance,'_qualified_flows',lambda *a:None)
    monkeypatch.setattr(performance,'_equity_point',lambda a,scope,t:100 if t.hour==9 else 98)
    def spy(account,scope,rows):
        values=[(performance.session_stamp(dict(zip(['date','open','close'],rows[0])),'open'),100.)]
        values.extend((performance.session_stamp(dict(zip(['date','open','close'],r)),'close'),99.) for r in rows)
        return performance.percentage_series(values)
    monkeypatch.setattr(performance,'_spy_curve',spy)
    result=performance.collect_comparison(('default',),date(2026,11,25),now=now)
    assert result['end']==expected_end and result['session_count']==count
    assert result['curves'].default.iloc[-1]==pytest.approx(-2)


def test_unqualified_account_does_not_remove_other_accounts_or_spy(monkeypatch):
    sessions=[dict(date='2026-11-27',open='09:30',close='13:00')]
    curve=performance.percentage_series([(performance.session_stamp(sessions[0],'open'),100),
        (performance.session_stamp(sessions[0],'close'),98)])
    monkeypatch.setattr(performance,'_scope',lambda a:'scope')
    monkeypatch.setattr(performance,'_calendar',lambda *a:sessions)
    def account(a,*args):
        if a=='missing':raise performance.PerformanceUnavailable('Historique absent')
        return curve
    monkeypatch.setattr(performance,'_account_curve',account)
    monkeypatch.setattr(performance,'_spy_curve',lambda *a:curve)
    result=performance.collect_comparison(('default','missing'),date(2026,11,26),now=datetime(2026,11,27,19,tzinfo=UTC))
    assert result['start']=='2026-11-27'  # Holiday becomes next actual session.
    assert list(result['curves'])==['default','SPY'] and result['errors']=={'missing':'Historique absent'}
    assert not result['curves'].isna().any().any()


def test_spy_missing_session_is_not_filled(monkeypatch):
    monkeypatch.setattr(performance,'fetch_daily_history',lambda *a,**kw:[dict(t='2026-11-17T05:00:00Z',o=100,c=99)])
    with pytest.raises(performance.PerformanceUnavailable,match='manquantes'):
        performance._spy_curve('default','scope',(('2026-11-17','09:30','16:00'),('2026-11-18','09:30','16:00')))


def test_read_transport_refuses_non_read_endpoint_before_resolving_credentials():
    with pytest.raises(ValueError,match='lecture seule'):
        performance._broker_get('not-a-real-account','/v2/orders',{})


def test_figure_has_percentage_values_and_independent_legend_traces():
    index=pd.to_datetime(['2026-11-17T14:30Z','2026-11-18T21:00Z'])
    figure=build_figure(pd.DataFrame({'default':[0,-9.44],'SPY':[0,-4.73]},index=index),{'default':'Défaut'})
    assert list(figure.data[0].y)==[0,-9.44] and list(figure.data[1].y)==[0,-4.73]
    assert figure.layout.yaxis.ticksuffix==' %'
    assert 'Défaut' in figure.data[0].name and 'SPY' in figure.data[1].name


def test_component_default_date_and_date_change(monkeypatch):
    from streamlit.testing.v1 import AppTest
    from ihm.components import alpaca_performance as component
    calls=[]
    def comparison(ids,start):
        calls.append(start)
        index=pd.to_datetime(['2026-11-17T14:30Z','2026-11-18T21:00Z'])
        return dict(curves=pd.DataFrame({'default':[0,-9.44],'SPY':[0,-4.73]},index=index),
            errors={},session_count=2,start=start.isoformat(),end='2026-11-18')
    monkeypatch.setattr(component,'load_comparison',comparison)
    app=AppTest.from_string("from ihm.components.alpaca_performance import render_account_performance\nrender_account_performance(('default',),{'default':'Défaut'})").run()
    assert not app.exception and app.date_input[0].value==date(2026,11,17)
    app.date_input[0].set_value(date(2026,11,18)).run()
    assert not app.exception and calls[-1]==date(2026,11,18)
    spec=json.loads(app.get('plotly_chart')[0].proto.spec)
    assert len(spec['data'])==2 and spec['layout']['yaxis']['ticksuffix']==' %'
