"""Only virtual files in tmp_path. Neither GPT nor an account client is needed."""
from datetime import date, datetime, UTC
import json
from unittest.mock import MagicMock

import pandas as pd
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import journal, settings
from common.q051_paper import PILOT_IDS, profile_scope, reference
from ihm.components import pilot_performance as ui
from ihm.services.pilot_performance import load_pilot_history
from service.q051_paper import pilot, virtual_b


def test_independent_b_selection_replay_and_comparison(tmp_path, monkeypatch):
    # Grouped histories are read directly from BASE, independently of load_virtual_history.
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", tmp_path)
    folder = tmp_path / 'q051-test'
    (tmp_path / 'protocol.json').write_text('{}')
    symbols = list('ABCDEFGHIJ')
    def bars(conn, names, start, end):
        return pd.DataFrame([dict(date=d, symbol=s, open=100., high=100., close=100.,
                                  low=94. if s=='J' and d.day==8 else 100.)
                             for d in pd.bdate_range(start,end) for s in names])
    monkeypatch.setattr(pilot, 'daily_bars', bars)
    monkeypatch.setattr(pilot, 'SqlIntradaySource', lambda *a,**kw: lambda *x:pd.DataFrame())
    monkeypatch.setattr(pilot, 'dividends', lambda *a:[])
    monkeypatch.setattr(pilot, 'weights_file', lambda *a:'ev')
    # Production rescore returns both the expected values and their updated ranks.
    monkeypatch.setattr(pilot, 'rescore', lambda e,r,b,c,*a:c.assign(ev=range(1,11), rank=11-c['rank']))
    flags = dict(b_enabled=True,t3_enabled=True,p1_a_enabled=True,p1_b_enabled=True)
    config = {'us_pipeline':{'virtual_portfolios':flags}}
    monkeypatch.setattr(virtual_b,'load_config',lambda:config)
    monkeypatch.setattr(ui,'settings',lambda:settings(config))
    engine = MagicMock()
    with profile_scope(PILOT_IDS['p1_a']):
        for day in [date(2026,12,7),date(2026,12,8)]:
            now = datetime(day.year,day.month,day.day,23,tzinfo=UTC)
            frame = pd.DataFrame(dict(symbol=symbols,rank=range(1,11),oracle_rank=range(1,11),
                                      long_probability=.8,date=day,selected=True))
            args = (engine, folder, frame, tmp_path, 'batch', day)
            main = pilot.prepare(*args, now=now)
            assert main['data']['ranking'][0]=='J'
            slate = frame.copy()
            path = tmp_path/'b-witness-v1'/f'{day}.json'
            real_prepare = pilot.prepare
            with monkeypatch.context() as m:
                m.setattr(pilot,'prepare',lambda *a,**kw: real_prepare(*a,now=now,**kw))
                virtual_b.observe(*args, symbols[1:], signals=main)
                raw = path.read_bytes()
                virtual_b.observe(*args, symbols[1:], signals=main)
                assert path.read_bytes()==raw
                assert pilot.read_record(tmp_path/'pilot-v1'/f'{day}.json') == main
                children = {mode: pilot.read_record(journal(tmp_path,mode,100000)/path.name)['data']
                            for mode in ('T3','P1-A','P1-B')}
                assert all(x['inputs']['source_sha256']==main['sha256'] for x in children.values())
                if day.day==7:
                    assert children['T3']['targets'][0]['weight']==.2
                    for mode in ('P1-A','P1-B'):
                        assert children[mode]['targets'][0]['weight']==.2*.75
                else:
                    assert children['T3']['transactions'][0]['qty']==200
                    assert children['P1-A']['transactions'][0]['qty']==150
                    assert children['P1-B']['state']==children['P1-A']['state']
                    assert children['T3']['state']['nav']!=children['P1-A']['state']['nav']
                    flags.update(initial_capital=4000,b_enabled=False,t3_enabled=False,p1_a_enabled=False)
                    virtual_b.observe(*args, symbols[1:],signals=main)
                    child = pilot.read_record(journal(tmp_path,'P1-B',4000)/path.name)['data']
                    assert child['state']['nav']==4000 and not child['state']['held']
                    assert all(not journal(tmp_path,m,4000).exists() for m in ['B','T3','P1-A'])
                    flags.update(initial_capital=100000,b_enabled=True,t3_enabled=True,p1_a_enabled=True)
            pd.testing.assert_frame_equal(slate,frame)
            assert reference()['profile_id']==PILOT_IDS['p1_a']
            result = json.loads(raw)['data']
            assert result['ranking']==symbols
            assert result['excluded']['A']=='NOT_TRADABLE'
            if day.day==7:
                assert result['targets'][0]['symbol']=='B'
                assert result['targets'][0]['shares']==200
                assert not result['state']['held']
            else:
                assert 'B' in result['state']['held'] and 'J' not in result['state']['held']
                assert 'J' in main['data']['settlements'][0]['bought']
                assert 'J' not in main['data']['state']['held']
                assert result['state']['nav']!=main['data']['state']['nav']
    monkeypatch.setattr(ui,'load_pilot_history',lambda:load_pilot_history(tmp_path/'t3-virtual-v1'))
    monkeypatch.setattr(ui,'load_virtual_history',lambda m,c:load_pilot_history(journal(tmp_path,m,c)))
    monkeypatch.setattr(ui,'load_b_history',lambda:load_pilot_history(tmp_path/'b-witness-v1'))
    app = AppTest.from_string('from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()').run(timeout=20)
    assert not app.exception and not app.warning
    assert len(app.get('download_button'))==4 and len(app.metric)==16
    traces = json.loads(app.get('plotly_chart')[0].proto.spec)['data']
    assert [t['name'] for t in traces]==[ui.T3, ui.T3, ui.B, ui.B,'P1-A','P1-A','P1-B','P1-B']
    assert traces[0]['y']!=traces[2]['y']
    app.radio[0].set_value('Capital ($)').run()
    assert not app.exception and not app.warning


def test_disabled_and_failure_never_change_active_profile_or_frame(monkeypatch, tmp_path):
    enabled = False
    monkeypatch.setattr(virtual_b,'load_config',lambda:{'us_pipeline':{'virtual_portfolios':{'b_enabled':enabled}}})
    def fail(engine,folder,frame,*args,**kwargs):
        assert reference()['profile_id']=='q051_b_witness_v1'
        frame['selected']=False
        raise ValueError('bad prices')
    stub = MagicMock(side_effect=fail)
    monkeypatch.setattr(pilot,'prepare',stub)
    frame = pd.DataFrame({'selected':[True]})
    with profile_scope(PILOT_IDS['p1_a']):
        for enabled in (False,True):
            virtual_b.observe(None,tmp_path,frame,tmp_path,'batch',date(2026,12,7),[])
            assert reference()['profile_id']==PILOT_IDS['p1_a']
            assert frame.selected.all()
        assert stub.call_count==1
