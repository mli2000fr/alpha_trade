"""Archived curves only: selections never launch or alter a backtest."""
import json
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest
from ihm.components.winner_profile_comparison import (comparison_data,default_curve_labels,
    curve_checkbox_key,closing_drawdowns,comparison_figure,display_curve_label,
    CREDIBILITY_ORDER,credibility_table,VOL20_ONLY_LABEL,C_LABEL,profile_assessment_table)


def traces(app,axis='y'):
    return [t.get('meta',t['name']) for t in json.loads(app.get('plotly_chart')[0].proto.spec)['data'] if t['yaxis']==axis]


def test_expected_value_archive_matches_paired_replay():
    from ihm.components.winner_profile_comparison import EV_LABEL
    table, curves, _ = comparison_data()
    row=table.set_index('Courbe').loc[EV_LABEL]
    assert row['Capital final ($)']==18583.97 and row['Rendement (%)']==364.60
    assert row['DD intraday (%)']==-38.60 and row['DD sur clôtures (%)']==-36.80
    assert row['Trades clôturés']==1416 and row['Trades gagnants (%)']==36.02
    assert EV_LABEL not in default_curve_labels(table)
    assert curves[EV_LABEL].iloc[0]==4000 and round(curves[EV_LABEL].iloc[-1],2)==18583.97
    assert len(comparison_figure(curves,[EV_LABEL]).data)==2


def test_popup_defaults_credible_five_and_checkbox_choices_persist():
    table,_,_=comparison_data();defaults=default_curve_labels(table)
    assert len(defaults)==5 and defaults[0]=='SPY'
    assert 'Q051 témoin TOP10 — plafond, attente deux séances' not in defaults
    app=AppTest.from_string('''
from ihm.components.winner_profile_comparison import show_reference_comparison
show_reference_comparison()
''').run(timeout=30)
    assert not app.exception
    assert {button.proto.id.split('-')[-1] for button in app.get('download_button')} >= {
        'bt_winner_compare_guide_md','bt_winner_compare_guide_zip'}
    assert any('Lire le guide complet' in expander.label for expander in app.expander)
    assert len(app.checkbox)==len(table)==len(CREDIBILITY_ORDER)
    assert {c.key for c in app.checkbox if c.value}=={curve_checkbox_key(s) for s in defaults}
    assert traces(app)==defaults
    assert traces(app,'y2')==defaults
    assert app.dataframe[0].value['Courbe'].tolist()==[display_curve_label(label) for label in defaults]
    assert app.dataframe[0].value['Priorité de validation'].tolist()==[1,2,3,4,5]
    assert [checkbox.key for checkbox in app.checkbox]==[curve_checkbox_key(label) for label in CREDIBILITY_ORDER]
    assert app.checkbox[2].label.startswith('3. Vol20 + régime — TOP10')
    assert any('Vol20 seul, sans régime — TOP10' in checkbox.label for checkbox in app.checkbox)
    assert not any('Régime SPY seul' in checkbox.label for checkbox in app.checkbox)
    assert VOL20_ONLY_LABEL in traces(app)
    assert C_LABEL in traces(app) and C_LABEL in traces(app,'y2')
    assert any('C — Vol25/20' in c.label and '+200,71 %' in c.label and '−23,77' in c.label.replace('-','−')
               for c in app.checkbox)
    # A user may display a low-credibility archive without changing defaults.
    # Their explicit choice is retained on subsequent reruns.
    from ihm.components.winner_profile_comparison import PILOT_LABELS
    for label in PILOT_LABELS.values():
        app.checkbox(key=curve_checkbox_key(label)).check()
    app.run(timeout=30)
    assert set(PILOT_LABELS.values())<=set(traces(app)) and traces(app)==traces(app,'y2')
    extra='Q051 témoin TOP10 — plafond, attente deux séances'
    app.checkbox(key=curve_checkbox_key(extra)).check()
    app.checkbox(key=curve_checkbox_key('SPY')).uncheck().run(timeout=30)
    assert not app.exception
    assert extra in traces(app) and 'SPY' not in traces(app)
    assert traces(app,'y2')==traces(app)
    app.run(timeout=30)
    assert extra in traces(app) and 'SPY' not in traces(app)
    # Empty is a deliberate choice, not a request to silently reselect five.
    for checkbox in app.checkbox:checkbox.uncheck()
    app.run(timeout=30)
    assert not app.exception and not app.get('plotly_chart')
    assert any('Cochez au moins une variante' in message.value for message in app.info)
    app.button(key='bt_winner_compare_top5').click().run(timeout=30)
    assert not app.exception and traces(app)==defaults
    assert traces(app,'y2')==defaults
    app.button(key='bt_winner_compare_p4').click().run(timeout=30)
    assert not app.exception
    assert traces(app)==traces(app,'y2')==['SPY',PILOT_LABELS['P1A'],PILOT_LABELS['P4']]
    row=app.dataframe[0].value.set_index('Courbe').loc[PILOT_LABELS['P4']]
    assert row['Rendement (%)']==232.44 and row['DD intraday (%)']==-24.26
    assert row['Capital final ($)']==13297.56


def test_credibility_defaults_do_not_follow_returns_or_known_bad_prices():
    from ihm.components.winner_profile_comparison import CURVE_LABELS
    table=pd.DataFrame({'Courbe':CURVE_LABELS,'Rendement (%)':range(9),
        'Qualification des prix':['Rejoué — prix contrôlés']*9})
    expected=['SPY','Volatilité 20 % + régime — TOP10','Volatilité 20 % + régime — TOP5',
        'Q051 témoin — TOP5','B seul — 29 variables, TOP10']
    assert default_curve_labels(table)==expected
    table['Rendement (%)']=list(reversed(range(9)))
    assert default_curve_labels(table)==expected
    table.loc[table.Courbe.eq(expected[2]),'Qualification des prix']='À corriger'
    actual=default_curve_labels(table)
    assert expected[2] not in actual and len(actual)==5


def test_corrected_publication_rejects_partial_set(tmp_path,monkeypatch):
    import pytest
    import ihm.components.winner_profile_comparison as comparison
    monkeypatch.setattr(comparison,'PRICE_REPAIR',tmp_path)
    assert comparison.corrected_comparison_specs() is None
    validation=tmp_path/'validation.json';validation.write_text('{"status":"PASS"}')
    import hashlib
    manifest=dict(status='PASS',validation=str(validation),validation_sha256=hashlib.sha256(validation.read_bytes()).hexdigest(),specifications={})
    (tmp_path/'published.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='incomplète'):comparison.corrected_comparison_specs()


def test_corrected_publication_loads_whole_set_and_rejects_pilot_or_changed_report(tmp_path,monkeypatch):
    import hashlib
    import pytest
    import ihm.components.winner_profile_comparison as comparison
    from scripts.research.audit_q051_comparison_realism_20261129 import CASES
    # Fixture-only publication: existing full-length curves, temporary proofs.
    # No real publication or qualification is written for the old archives.
    specifications={}
    folders=[comparison.PROJECT/'artifacts/research'/CASES[key][1]/'result'
        for key in ['Q051_TOP5','VOL20_TOP5','VOL20_TOP10','Q051_TOP10','B_CONTROL','B','B_ANTI','CEILING_WAIT2']]
    for i,(label,folder) in enumerate(zip(comparison.CURVE_LABELS[:-1],folders)):
        proof=tmp_path/f'case{i}.json'
        proof.write_text(json.dumps(dict(status='PASS',realized_price_scales=True,pilot=False)))
        specifications[label]=dict(folder=str(folder),validation=str(proof),reserve='Temporary test fixture',
            report_sha256=hashlib.sha256((folder/'report.json').read_bytes()).hexdigest(),
            equity_sha256=hashlib.sha256((folder/'equity-daily.csv').read_bytes()).hexdigest())
    proof=tmp_path/'validation.json';proof.write_text('{"status":"PASS"}')
    manifest=dict(status='PASS',validation=str(proof),validation_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),
        specifications=specifications)
    (tmp_path/'published.json').write_text(json.dumps(manifest))
    monkeypatch.setattr(comparison,'PRICE_REPAIR',tmp_path)
    monkeypatch.setattr(comparison,'standalone_vol20_spec',lambda:None)
    monkeypatch.setattr(comparison,'standalone_c_spec',lambda:None)
    monkeypatch.setattr(comparison,'expected_value_archive',lambda:None)
    monkeypatch.setattr(comparison,'pilot_archive',lambda:{})
    table,curves,_=comparison.comparison_data()
    assert len(curves.columns)==9 and len(table)==9
    assert table['Qualification des prix'].eq('Rejoué — prix contrôlés').sum()==8
    assert comparison.default_curve_labels(table)==[
        'SPY','Volatilité 20 % + régime — TOP10','Volatilité 20 % + régime — TOP5',
        'Q051 témoin — TOP5','B seul — 29 variables, TOP10']
    (tmp_path/'case0.json').write_text(json.dumps(dict(status='PASS',realized_price_scales=True,pilot=True)))
    with pytest.raises(ValueError,match='non qualifiés'):comparison.corrected_comparison_specs()
    (tmp_path/'case0.json').write_text(json.dumps(dict(status='PASS',realized_price_scales=True,pilot=False)))
    specifications[comparison.CURVE_LABELS[0]]['report_sha256']='0'*64
    (tmp_path/'published.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='modifiée'):comparison.corrected_comparison_specs()


def test_drawdowns_track_the_past_peak_and_match_archived_closing_minima():
    dates=pd.date_range('2021-01-01',periods=5)
    curves=pd.DataFrame({'A':[3600.,4000.,5000.,4500.,6000.]},index=dates)
    dd=closing_drawdowns(curves)
    np.testing.assert_allclose(dd.A,[-10.,0.,0.,-10.,0.],atol=1e-12)
    changed=curves.copy();changed.iloc[-1]=100000.
    pd.testing.assert_frame_equal(closing_drawdowns(changed).iloc[:-1],dd.iloc[:-1])
    table,archives,_=comparison_data()
    minima=closing_drawdowns(archives).min().round(2)
    for row in table.to_dict('records'):
        assert minima[row['Courbe']]==row['DD sur clôtures (%)']
    figure=comparison_figure(archives,['SPY','Q051 témoin — TOP5'])
    assert figure.layout.xaxis.matches=='x2'
    for capital,drawdown in zip(figure.data[:2],figure.data[2:]):
        assert capital.name==drawdown.name
        assert capital.line.color==drawdown.line.color
        assert capital.legendgroup==drawdown.legendgroup
        np.testing.assert_allclose(drawdown.y,closing_drawdowns(archives)[drawdown.meta])


def test_all_views_share_credibility_order_independent_of_input_order():
    table,curves,_=comparison_data()
    assert table.Courbe.tolist()==list(CREDIBILITY_ORDER)
    assert curves.columns.tolist()==list(CREDIBILITY_ORDER)
    assert credibility_table(table.iloc[::-1]).Courbe.tolist()==list(CREDIBILITY_ORDER)
    chart=comparison_figure(curves,list(reversed(CREDIBILITY_ORDER)))
    count=len(CREDIBILITY_ORDER)
    assert [trace.meta for trace in chart.data[:count]]==list(CREDIBILITY_ORDER)
    assert [trace.meta for trace in chart.data[count:]]==list(CREDIBILITY_ORDER)
    assert chart.data[2].name=='Vol20 + régime — TOP10'


def test_vol20_only_is_the_exact_qualified_completed_result():
    table,curves,_=comparison_data()
    row=table.set_index('Courbe').loc[VOL20_ONLY_LABEL]
    assert row['Capital final ($)']==10719.97
    assert row['Rendement (%)']==168.0
    assert row['DD intraday (%)']==-20.82
    assert round(curves[VOL20_ONLY_LABEL].iloc[-1],2)==10719.97


def test_vol20_only_publication_rejects_wrong_overlay_contract(tmp_path,monkeypatch):
    import pytest
    import ihm.components.winner_profile_comparison as comparison
    monkeypatch.setattr(comparison,'VOL20_ONLY',tmp_path)
    assert comparison.standalone_vol20_spec() is None
    (tmp_path/'comparison-publication.json').write_text(json.dumps(dict(status='PASS',vol20_enabled=False,regime_enabled=True)))
    with pytest.raises(ValueError,match='non qualifiée'):comparison.standalone_vol20_spec()


def test_three_criteria_are_explicit_and_future_reliability_is_not_claimed():
    table,_,_=comparison_data()
    assessment=profile_assessment_table(table.iloc[::-1])
    assert assessment['Profil'].tolist()==[display_curve_label(label) for label in CREDIBILITY_ORDER]
    assert assessment['Priorité de validation'].tolist()==list(range(1,len(CREDIBILITY_ORDER)+1))
    for field in ['Crédibilité du test','Faisabilité opérationnelle','Fiabilité','Pourquoi ce rang']:
        assert assessment[field].str.len().gt(10).all()
    assert assessment.iloc[1:]['Fiabilité'].str.startswith('À confirmer').all()
    assert default_curve_labels(table)==[
        'SPY',VOL20_ONLY_LABEL,'Volatilité 20 % + régime — TOP10',
        'Volatilité 20 % + régime — TOP5',C_LABEL]


def test_c_is_the_exact_completed_modulated_result():
    table,curves,_=comparison_data()
    row=table.set_index('Courbe').loc[C_LABEL]
    assert row['Capital final ($)']==12028.49
    assert row['Rendement (%)']==200.71
    assert row['DD intraday (%)']==-23.77
    assert row['DD sur clôtures (%)']==-22.43
    assert row['Trades clôturés']==1452
    assert round(curves[C_LABEL].iloc[-1],2)==12028.49
    figure=comparison_figure(curves,[C_LABEL,'Q051 témoin — TOP10','SPY'])
    assert len(figure.data)==6
    assert [t.meta for t in figure.data[:3]]==[t.meta for t in figure.data[3:]]


def test_c_publication_rejects_wrong_case_or_target(tmp_path,monkeypatch):
    import pytest
    import ihm.components.winner_profile_comparison as comparison
    monkeypatch.setattr(comparison,'C_BUDGET',tmp_path)
    assert comparison.standalone_c_spec() is None
    for case,normal in [('C_COST12',.25),('C_VOL25_20_RECOVERY',.30)]:
        (tmp_path/'comparison-publication.json').write_text(json.dumps(dict(
            status='PASS',case=case,normal_target=normal,protected_target=.20)))
        with pytest.raises(ValueError,match='non qualifiée'):
            comparison.standalone_c_spec()


def test_adding_c_preserves_previous_explicit_checkbox_choices():
    # Existing sessions retain their deliberate SPY/extra choices as C appears.
    extra='Q051 témoin TOP10 — plafond, attente deux séances'
    code=f'''
import streamlit as st
from ihm.components.winner_profile_comparison import comparison_data,render_curve_selection,curve_checkbox_key
if 'seeded' not in st.session_state:
    st.session_state['bt_winner_credibility_selection_version']='20261129-three-criteria-v5'
    st.session_state[curve_checkbox_key('SPY')]=False
    st.session_state[curve_checkbox_key({extra!r})]=True
    st.session_state['seeded']=True
render_curve_selection(comparison_data()[0])
'''
    app=AppTest.from_string(code).run(timeout=30)
    assert not app.exception
    assert not app.checkbox(key=curve_checkbox_key('SPY')).value
    assert app.checkbox(key=curve_checkbox_key(extra)).value
    assert app.checkbox(key=curve_checkbox_key(C_LABEL)).value
