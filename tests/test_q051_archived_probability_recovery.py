from copy import deepcopy
from datetime import datetime
import json

import pandas as pd
import pytest

from service.q051_paper import probability_filter as p
from service.llm_directional.prompts import PROBABILITY_BREAKDOWN_VERSION


@pytest.fixture
def archived(monkeypatch):
    frame=pd.DataFrame([dict(symbol='ABC',selected=True,rank=1,oracle_rank=4,
        proba_extreme=.8,long_probability=.7,long_auc=.65)])
    cfg=p.config(10,1)
    contract=dict(event='POSITIVE_EXIT_AND_NO_STOP_TOUCH',horizon_sessions=10,
        stop_loss_pct=.05,exit_session=11,entry='ACTUAL_REGULAR_HOURS_J1_FILL',
        entry_day_counts_as_one=True,take_profit_pct=None,trailing_stop_pct=None,return_basis='GROSS_PRICE')
    packet=dict(symbol='ABC',parent_q051_run_id='q051-test',oracle_rank=4,oracle_score=.8,
        long_without_stop_contract=contract,analysis_language='fr',horizon_sessions=10,
        per_symbol_long_context=dict(long_probability=.7,long_auc=.65))
    run=dict(batch_id='model',protocol_version=PROBABILITY_BREAKDOWN_VERSION,
        config_json=json.dumps(cfg.snapshot()),input_json=json.dumps(dict(
            symbol_source='q051-selection:q051-test',candidates=[packet])),
        completed_at=datetime(2026,12,9,0,32,22),input_sha256='sealed',
        risk_started_at=None,risk_run_id=None,execution_started_at=None)
    assessment=dict(probability_up_without_stop=.6,probability_stop_touch=.2,
        probability_positive_exit=.8,probability_explanation='Analyse existante',
        evidence_quality='PARTIAL',selection_blockers=['evidence_partial'])
    rows=[dict(symbol='ABC',assessment_json=json.dumps(assessment))]
    monkeypatch.setattr(p,'qualified_selection',lambda *a,**k:(run,[]))
    monkeypatch.setattr(p,'Repository',lambda *a:type('Repo',(),{'get':lambda *a:(run,rows)})())
    monkeypatch.setattr(p,'analyze',lambda *a,**k:pytest.fail('No paid analysis permitted'))
    monkeypatch.setattr(p,'contexts',lambda *a,**k:pytest.fail('No evidence refresh permitted'))
    monkeypatch.setattr('service.llm_directional.runner.validate_analysis_window',lambda *a,**k:None)
    monkeypatch.setattr(p,'config',lambda *a:cfg)
    monkeypatch.setattr(p,'reference',lambda:dict(winner=dict(stop_loss_pct=.05)))
    return frame,run,contract


def recover(frame):
    return p.apply(None,frame,run_id='q051-test',batch='model',day=datetime(2026,12,8).date(),
                   horizon=10,archived_run_id='llm-existing')


def test_archived_probability_keeps_original_expiry_and_manual_approval_without_api(archived):
    frame,run,_=archived
    result,receipt=recover(frame)
    assert receipt['run_id']=='llm-existing' and receipt['approval_required']
    assert receipt['approval_expires_at']=='2026-12-10T00:32:22+00:00'
    assert not result.selected.any() and result.llm_probability_up_without_stop.iloc[0]==.6
    assert result.llm_probability_stop_touch.iloc[0]==.2
    assert result.llm_probability_positive_exit.iloc[0]==.8


@pytest.mark.parametrize('fault',['parent','model','rank','probability','auc','contract','consumed','config','symbol'])
def test_recovery_refuses_changed_lineage_without_paid_calls(archived,fault):
    frame,run,_=archived
    snap=json.loads(run['input_json']);packet=snap['candidates'][0]
    if fault=='parent':packet['parent_q051_run_id']='other'
    elif fault=='model':run['batch_id']='other'
    elif fault=='rank':frame.loc[0,'oracle_rank']=5
    elif fault=='probability':frame.loc[0,'long_probability']=.71
    elif fault=='auc':frame.loc[0,'long_auc']=.7
    elif fault=='contract':packet['long_without_stop_contract']['stop_loss_pct']=.07
    elif fault=='consumed':run['risk_started_at']=datetime(2026,12,9)
    elif fault=='config':
        cfg=json.loads(run['config_json']);cfg['max_run_age_hours']=48;run['config_json']=json.dumps(cfg)
    elif fault=='symbol':frame.loc[0,'symbol']='DEF'
    run['input_json']=json.dumps(snap)
    with pytest.raises(ValueError):recover(frame)
