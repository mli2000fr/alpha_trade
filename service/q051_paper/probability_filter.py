"""Web-backed probability proposals. No automatic authorization to buy."""
from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json
import uuid

from common.q051_paper import reference
from service.llm_directional.prompts import PROBABILITY_FR_VERSION,PROBABILITY_BREAKDOWN_VERSION,probability_protocol
from service.llm_directional.repository import Repository
from service.llm_directional.runner import analyze, qualified_selection
from .llm_filter import manual_config, contexts


def config(horizon, count):
    cfg=manual_config(horizon,count)
    if cfg.analysis_mode!='web_search':
        raise ValueError('Probabilité sans SL : config.yaml → llm_directional_filter.analysis_mode: web_search requis')
    return replace(cfg,scoring_mode='long_without_stop_probability',separate_trend_evidence=False,
                   min_confidence=0.,max_selected=count)


def apply(engine, ranked, *, run_id, batch, day, horizon, archived_run_id=None):
    frame=ranked.copy();frame['selected_before_llm']=frame.selected.astype(bool)
    candidates=frame[frame.selected].sort_values('rank')
    cfg=config(horizon,len(candidates))
    contract=dict(event='POSITIVE_EXIT_AND_NO_STOP_TOUCH',horizon_sessions=horizon,
                  stop_loss_pct=reference()['winner']['stop_loss_pct'],exit_session=horizon+1,
                  entry='ACTUAL_REGULAR_HOURS_J1_FILL',entry_day_counts_as_one=True,
                  take_profit_pct=None,trailing_stop_pct=None,return_basis='GROSS_PRICE')
    if archived_run_id is not None:
        return reuse_completed(engine,frame,run_id=run_id,batch=batch,day=day,horizon=horizon,
                              llm_id=archived_run_id,cfg=cfg,contract=contract)
    if not candidates.empty:
        packets=contexts(engine,candidates,day=day,horizon=horizon,config=cfg,parent_run_id=run_id)
        if len(packets)!=len(candidates) or {p['symbol'] for p in packets}!=set(candidates.symbol):
            raise ValueError('Candidats de probabilité différents du classement LONG')
        for packet in packets:
            packet['analysis_protocol']=PROBABILITY_BREAKDOWN_VERSION
            packet['analysis_language']='fr'
            packet['long_without_stop_contract']=contract
            source=candidates[candidates.symbol==packet['symbol']].iloc[0]
            packet['per_symbol_long_context']={k:float(source[k]) for k in ['long_probability','long_auc']
                                               if k in source and source[k] is not None}
        llm_id='llm-'+uuid.uuid4().hex
        from service.llm_directional.repository import utcnow
        from service.pipeline_telegram import notify_llm
        attempted=utcnow()
        try:
            analyze(engine=engine,batch_id=batch,trade_date=day,symbol_source='q051-selection:'+run_id,
                    capital_preset_key='q051_frozen_profile',config=cfg,run_id=llm_id,inputs=packets)
        finally:
            notify_llm(engine,llm_id,attempted_at=attempted,trade_date=str(day),provider_label=cfg.provider_label)
        run,eligible=qualified_selection(engine,llm_id,day,'default')
        _,items=Repository(engine).get(llm_id)
        assessments={i['symbol']:json.loads(i['assessment_json']) for i in items}
        allowed={i['symbol'] for i in eligible}
        if not allowed.issubset(set(candidates.symbol)):
            raise ValueError('La probabilité ne peut ajouter de nouveaux candidats')
        completed=run['completed_at'].replace(tzinfo=UTC) if run['completed_at'].tzinfo is None else run['completed_at']
        expiry=(completed+timedelta(hours=cfg.max_run_age_hours)).isoformat()
        input_hash=run['input_sha256']
    else:
        llm_id=None;assessments={};allowed=set();input_hash=None
        expiry=(datetime.now(UTC)+timedelta(hours=cfg.max_run_age_hours)).isoformat()
    return format_result(frame,assessments,allowed,llm_id,cfg,contract,horizon,len(candidates),expiry,input_hash)


def reuse_completed(engine,frame,*,run_id,batch,day,horizon,llm_id,cfg,contract):
    """Publish an already paid, unused analysis against its EXACT parent ranks.

    qualified_selection retains expiry, raw hashes, parsed proofs and account
    guards. No context/clock refresh, model inference or provider request.
    """
    import math
    from service.llm_directional.config import FilterConfig
    from service.llm_directional.runner import _oracle_score_matches_snapshot,validate_analysis_window
    run,eligible=qualified_selection(engine,llm_id,day,'default')
    snapshot=json.loads(run['input_json'])
    packets=snapshot['candidates']
    candidates=frame.loc[frame.selected_before_llm]
    if (run['batch_id']!=batch or run['protocol_version']!=PROBABILITY_BREAKDOWN_VERSION
            or snapshot['symbol_source']!='q051-selection:'+run_id
            or run['risk_started_at'] or run['risk_run_id'] or run['execution_started_at']
            or FilterConfig(**json.loads(run['config_json']))!=cfg
            or len(packets)!=len(candidates) or {p['symbol'] for p in packets}!=set(candidates.symbol)):
        raise ValueError('Analyse archivée incompatible avec cette sélection Q051')
    for packet in packets:
        row=candidates.loc[candidates.symbol.eq(packet['symbol'])].iloc[0]
        if (packet.get('parent_q051_run_id')!=run_id or packet.get('long_without_stop_contract')!=contract
                or packet.get('analysis_language')!='fr' or packet.get('horizon_sessions')!=horizon
                or packet['oracle_rank']!=int(row['oracle_rank'])
                or not _oracle_score_matches_snapshot(packet['oracle_score'],float(row['proba_extreme']))
                or any(not math.isclose(float(packet.get('per_symbol_long_context',{}).get(k,float('nan'))),
                       float(row[k]),rel_tol=0,abs_tol=1e-12) for k in ('long_probability','long_auc'))):
            raise ValueError('Candidat/rang/score/contrat archivé différent : '+packet['symbol'])
    validate_analysis_window(day)
    _,items=Repository(engine).get(llm_id)
    assessments={i['symbol']:json.loads(i['assessment_json']) for i in items}
    allowed={i['symbol'] for i in eligible}
    if not allowed.issubset(set(candidates.symbol)):
        raise ValueError('La reprise archivée ne peut ajouter de candidat')
    completed=run['completed_at'].replace(tzinfo=UTC) if run['completed_at'].tzinfo is None else run['completed_at']
    expiry=(completed+timedelta(hours=cfg.max_run_age_hours)).isoformat()
    return format_result(frame,assessments,allowed,llm_id,cfg,contract,horizon,len(candidates),expiry,run['input_sha256'])


def format_result(frame,assessments,allowed,llm_id,cfg,contract,horizon,count,expiry,input_hash):
    frame['llm_probability_up_without_stop']=frame.symbol.map(lambda s:assessments.get(s,{}).get('probability_up_without_stop'))
    for field in ['probability_stop_touch','probability_positive_exit','stop_touch_explanation','positive_exit_explanation']:
        frame['llm_'+field]=frame.symbol.map(lambda s:assessments.get(s,{}).get(field))
    frame['llm_explanation']=frame.symbol.map(lambda s:assessments.get(s,{}).get('probability_explanation'))
    frame['llm_evidence_quality']=frame.symbol.map(lambda s:assessments.get(s,{}).get('evidence_quality'))
    frame['llm_blockers']=frame.symbol.map(lambda s:', '.join(assessments.get(s,{}).get('selection_blockers',[])))
    frame['selected']=frame.selected & frame.symbol.isin(allowed)
    receipt=dict(enabled=True,protocol=PROBABILITY_BREAKDOWN_VERSION,analysis_language='fr',approval_required=bool(count),
                 run_id=llm_id,requested=count,selected=sorted(allowed),input_sha256=input_hash,
                 horizon=horizon,contract=contract,approval_expires_at=expiry,
                 provider=cfg.provider_label,analysis_mode='web_search',probability_is_calibrated=False)
    return frame,receipt


def validate(engine,report,ranked,day):
    r=report['llm_filter'];prior=set(ranked.loc[ranked.selected_before_llm,'symbol'])
    current=set(ranked.loc[ranked.selected,'symbol'])
    if not prior:
        if r['run_id'] or current or r['requested']!=0:raise ValueError('Proposition vide incohérente')
        return
    run,eligible=qualified_selection(engine,r['run_id'],day,'default')
    snapshot=json.loads(run['input_json'])
    expected=dict(event='POSITIVE_EXIT_AND_NO_STOP_TOUCH',horizon_sessions=r['horizon'],
                  stop_loss_pct=report['profile']['winner']['stop_loss_pct'],exit_session=r['horizon']+1,
                  entry='ACTUAL_REGULAR_HOURS_J1_FILL',entry_day_counts_as_one=True,
                  take_profit_pct=None,trailing_stop_pct=None,return_basis='GROSS_PRICE')
    if (not probability_protocol(run['protocol_version']) or run['protocol_version']!=r['protocol'] or run['batch_id']!=report['batch_id']
            or run['input_sha256']!=r['input_sha256'] or r['contract']!=expected
            or r['horizon']!=report['profile']['winner']['horizon_sessions']
            or snapshot['symbol_source']!='q051-selection:'+report['run_id']
            or {p['symbol'] for p in snapshot['candidates']}!=prior
            or any(p.get('parent_q051_run_id')!=report['run_id'] or p.get('long_without_stop_contract')!=expected
                   for p in snapshot['candidates'])
            or current!={i['symbol'] for i in eligible} or current!=set(r['selected'])):
        raise ValueError('Proposition de probabilité altérée ou autre contrat')
    if run['protocol_version'] in (PROBABILITY_FR_VERSION,PROBABILITY_BREAKDOWN_VERSION) and (r.get('analysis_language')!='fr'
            or any(p.get('analysis_language')!='fr' for p in snapshot['candidates'])):
        raise ValueError('Langue française différente du contrat de la nouvelle analyse')
