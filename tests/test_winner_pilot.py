import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import ARCHIVE, Book, PilotSettings, priority, sizes


def test_pilot_settings_and_causality():
    for bad in [dict(t3=True,expected_value=False),dict(pilot=False,sizing='P1-B'),
                dict(weight=.01),dict(positions=0),dict(capital=float('inf')),dict(pilot=1),
                dict(mixed_protection=True),dict(sizing='P2-P4',mixed_protection=1)]:
        with pytest.raises(ValueError):
            PilotSettings(**bad)
    assert sizes([.2,.1],[])['P1-A']==.75
    assert sizes([.2,.1],[(.1,.2)]*60)=={'T3':1.,'P1-A':.7,'P1-B':1.}
    from backtesting.winner_pilot_data import Prices
    frame = pd.DataFrame({'A':np.full(62,100.)},index=pd.date_range('2020-01-01',periods=62))
    p = Prices(dict(open=frame.copy(),close=frame.copy(),low=frame.copy()))
    expected = p.risk(61,'A')
    p.low[61,0] = 50.
    assert p.risk(61,'A')==expected==(0.,0.)
    assert priority(['A','B'],dict(A=.03,B=.02),dict(A=np.full(60,-.1),B=np.full(60,-.01)),{})==['B','A']


def test_custom_pilot_and_whole_account():
    cfg = PilotSettings(capital=25000,positions=1,weight=.15)
    p = Book('pilot',cfg,4000,.0008,.065)
    b = Book('account',cfg,4000,.0008,.065)
    px = {'A':70.,'B':15.}
    args = (pd.Timestamp('2026-01-02').date(),0,px,{k:np.full((2,3),v) for k,v in px.items()},2,[])
    w = p.settle(*args,dict.fromkeys(px,.15))
    b.settle(*args,w)
    assert list(w)==['A'] and p.held['A']['qty']==pytest.approx(3750/70)
    assert b.held['A']['qty']==8


def test_profiles_and_command(tmp_path,monkeypatch):
    from streamlit.testing.v1 import AppTest
    from ihm.services.backtesting_runner import build_backtesting_command
    from backtesting.winner_campaign_replay import build_parser,run
    from ihm.components import winner_backtest as ui
    monkeypatch.setattr(ui,'MODEL_ROOT',tmp_path)
    from backtesting import winner_pilot_data as inputs
    if not (inputs.CACHE/'cache.json').is_file():
        (tmp_path/'cache.json').write_text('{}')
        monkeypatch.setattr(inputs, 'CACHE', tmp_path)
    if not inputs.P2_SIGNALS.is_file():
        (tmp_path/'signals.parquet').touch()
        monkeypatch.setattr(inputs, 'P2_SIGNALS', tmp_path/'signals.parquet')

    def app():
        import streamlit as st
        from ihm.components.winner_backtest import render_winner_backtest
        st.session_state['options']=render_winner_backtest()

    at = AppTest.from_function(app)
    at.run(timeout=30)
    assert not at.exception
    selector = at.selectbox(key='bt_winner_profile_choice')
    assert selector.value == 'p2_p4'
    assert selector.options[selector.index] == 'P2 brut + P4'
    initial = at.session_state['options']
    assert initial.winner_pilot_settings == {
        'expected_value': True, 't3': True, 'pilot': True, 'positions': 5,
        'capital': 100000., 'weight': .2, 'sizing': 'P2-P4', 'mixed_protection': True,
    }
    for name,sizing in [('t3','T3'),('p1_b','P1-B'),('p2','P2'),('p2_p4','P2-P4'),('p4','P4'),('p1_a','P1-A')]:
        at.selectbox(key='bt_winner_profile_choice').select(name).run(timeout=30)
        assert not at.exception
        o = at.session_state['options']
        assert o.oracle_batch_id==ARCHIVE and o.equity==4000.
        assert o.winner_pilot_settings==dict(expected_value=True,t3=True,pilot=True,
            positions=5,capital=100000.,weight=.2,sizing=sizing,mixed_protection=name=='p2_p4')
        argv = build_backtesting_command('run',o)
        parsed = build_parser().parse_args(argv[4:])
        assert json.loads(parsed.pilot_settings_json)==o.winner_pilot_settings
        assert parsed.daily_entry and not parsed.drawdown_controller and parsed.top_n==179
        if name=='p2_p4':
            assert replace(o, output_dir=initial.output_dir) == initial
            at.checkbox(key='bt_wp_pilot_mixed').uncheck().run()
            assert not at.session_state['options'].winner_pilot_settings['mixed_protection']
            assert at.checkbox(key='bt_wp_pilot_decay').value
            at.checkbox(key='bt_wp_pilot_decay').uncheck().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P2'
            at.button(key='bt_winner_profile_reload').click().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P2-P4'
            assert at.session_state['options'].winner_pilot_settings['mixed_protection']
        if name=='p4':
            assert at.checkbox(key='bt_wp_pilot_decay').value
            at.checkbox(key='bt_wp_pilot_decay').uncheck().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P1-A'
            at.button(key='bt_winner_profile_reload').click().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P4'
        if name=='p1_a':
            assert not at.checkbox(key='bt_wp_pilot_decay').value
            at.checkbox(key='bt_wp_pilot_decay').check().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P4'
            at.button(key='bt_winner_profile_reload').click().run()
            assert at.session_state['options'].winner_pilot_settings['sizing']=='P1-A'
    at.number_input(key='bt_wp_pilot_positions').set_value(3).run()
    at.run(timeout=30)
    assert not at.exception
    assert at.selectbox(key='bt_winner_profile_choice').value == 'p1_a'
    assert at.session_state['options'].winner_pilot_settings['positions'] == 3
    at.checkbox(key='bt_wp_pilot_ev').uncheck().run()
    assert not at.session_state['options'].winner_pilot_settings['t3']
    at.checkbox(key='bt_wp_pilot_enabled').uncheck().run()
    assert at.session_state['options'].winner_pilot_settings['sizing']=='T3'
    at.button(key='bt_winner_profile_reload').click().run()
    assert not at.exception and at.session_state['options'].winner_pilot_settings==o.winner_pilot_settings
    if Path('artifacts/research/us_b_allocation/20261213-v1/cache.json').is_file():
        parsed.output_dir = str(tmp_path/'result')
        parsed.end_date = pd.Timestamp('2021-01-15').date()
        report = run(parsed)
        assert report['params']['pilot']['sizing']=='P1-A'
        assert (tmp_path/'result'/'pilot-decisions.csv').exists()


def test_reference_comparison():
    from ihm.components.winner_profile_comparison import pilot_archive,PILOT_LABELS
    curves = pilot_archive()
    if not curves:
        pytest.skip('Archives historiques absentes')
    for key,ret,dd in [('T3',286.59,-34.69),('P1A',231.50,-27.33),('P1B',188.36,-23.39)]:
        curve,meta = curves[PILOT_LABELS[key]]
        assert len(curve)==1443 and round(meta['return_pct'],2)==ret
        assert round(meta['max_drawdown_pct'],2)==dd
