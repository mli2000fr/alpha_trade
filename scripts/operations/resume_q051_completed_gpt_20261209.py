"""Recover Dec8 completed GPT answers after DATETIME rounding, zero paid calls.

Rebuild only publication from stored Oracle/LONG scores, verify all ten ranks
against immutable GPT packets, then use native approval/risk/execution workflow.
No Oracle inference, training, evidence refresh or provider call is permitted.
"""
from dataclasses import asdict, replace
from datetime import UTC, date, datetime
import json
import math
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
SOURCE='q051-41be8f7d0caf45f58b3ebb8435d2acb6'
LLM='llm-82f58a3d2b8446db8cb4db51eb7e4bfa'
DAY=date(2026,12,8)
MODULE='scripts.operations.resume_q051_completed_gpt_20261209'
AUDIT=ROOT/'artifacts/operations/llm_precision_recovery_20261209'


def prepare(engine,*,batch,day,artifacts_dir):
    from common.q051_paper import reference, validate_frozen
    from service.q051_paper import pipeline as p
    from service.llm_directional.repository import Repository
    from service.llm_directional.runner import validate_analysis_window
    from modelFactory.oracle.predictions_store import load_oracle_predictions
    from modelFactory.oracle_path.directional import read_predictions
    from modelFactory.oracle_path.predict import prediction_coverage_ratio
    if engine.url.database!='alpha_trade' or day!=DAY:
        raise ValueError('Exact Dec8 US recovery required')
    validate_analysis_window(day)
    folder=p.directory(SOURCE)
    if (folder/'accounts').exists() or (folder/'human_selection.json').exists():
        raise ValueError('Selection already approved or used; no replay')
    started=json.loads((folder/'started.json').read_text(encoding='utf-8'))
    if (started['batch_id']!=batch or str(started['trade_date'])!=str(day)
            or validate_frozen(started['profile'])!=reference()):
        raise ValueError('Original frozen profile/date/model changed')
    root,protocol=p.contract(batch,artifacts_dir,day)
    run,_=Repository(engine).get(LLM)
    packets=json.loads(run['input_json'])['candidates']
    cutoff=min(datetime.fromisoformat(packet['evidence_cutoff_utc']) for packet in packets)
    oracle=load_oracle_predictions(engine,batch_id=batch,start_date=str(day),end_date=str(day),artifacts_dir=artifacts_dir)
    verified=read_predictions(engine,root,oracle,batch,cutoff=cutoff)
    ranked,policy=p.rank_selection(verified,root,len(protocol['universe']))
    coverage=json.loads((folder/'coverage.json').read_text(encoding='utf-8'))
    covered=set(oracle.symbol)&set(coverage['eligible'])
    minimum=math.ceil(len(coverage['eligible'])*prediction_coverage_ratio())
    if len(covered)<minimum:
        raise ValueError('Original Oracle coverage no longer qualifies')
    from service.q051_paper.probability_filter import apply
    ranked,receipt=apply(engine,ranked,run_id=SOURCE,batch=batch,day=day,horizon=10,archived_run_id=LLM)
    return folder,root,protocol,ranked,policy,coverage,covered,minimum,cutoff,receipt


def recover_predict(engine,*,run_id,batch,day,artifacts_dir,account='default',llm_filter_enabled=False):
    from common.q051_paper import reference,settings
    from service.q051_paper import pipeline as p
    from modelFactory.oracle_path.predict import prediction_coverage_ratio
    if run_id!=SOURCE or account!='default' or not llm_filter_enabled:
        raise ValueError('Exact default PAPER archived GPT recovery required')
    folder,root,protocol,ranked,policy,coverage,covered,minimum,cutoff,receipt=prepare(
        engine,batch=batch,day=day,artifacts_dir=artifacts_dir)
    if (folder/'selection.json').exists() or (folder/'seal.json').exists():
        raise ValueError('Published selection exists; inspect before retry')
    ranked.to_parquet(folder/'selection.parquet',index=False)
    report=dict(status='COMPLETED',stage='predict',strategy_profile=reference()['profile_id'],
        run_id=SOURCE,batch_id=batch,trade_date=str(day),cutoff=cutoff.isoformat(),
        entry_time_in_force=settings().get('entry_time_in_force','opg'),
        exit_time_in_force=settings().get('exit_time_in_force','opg'),profile=reference(),
        policy=asdict(policy),universe_count=len(protocol['universe']),
        coverage=dict(scope=coverage['scope'],observed=len(covered),denominator=len(coverage['eligible']),
            ratio=len(covered)/len(coverage['eligible']),minimum=minimum,threshold=prediction_coverage_ratio(),
            excluded_count=len(coverage['excluded']),receipt_sha256=p.digest(folder/'coverage.json'),
            assets_sha256=p.digest(folder/'alpaca_assets.json')),
        selected=ranked.loc[ranked.selected].sort_values('rank').symbol.tolist(),
        protocol_sha256=p.digest(root/'protocol.json'),
        directional_manifest_sha256=p.digest(root/'directional/manifest.json'),
        selection_sha256=p.digest(folder/'selection.parquet'),llm_filter=receipt,
        archived_probability_recovery=dict(llm_run_id=LLM,provider_calls=0,model_inference=False,
            recovered_at=datetime.now(UTC).isoformat(),started_sha256=p.digest(folder/'started.json')))
    from modelFactory.oracle_path.anti_sl import enabled
    if enabled(protocol):
        report.update(anti_sl_manifest_sha256=p.digest(root/'anti_sl/manifest.json'),
            anti_sl_excluded=int(ranked.anti_sl_rejected.sum()),
            anti_sl_automatic=reference()['selection'].get('apply_anti_sl',True))
    p.write(folder/'selection.json',report)
    p.write(folder/'seal.json',dict(report_sha256=p.digest(folder/'selection.json')))
    p.qualified(SOURCE,batch=batch,day=day,artifacts_dir=artifacts_dir,engine=engine,require_human=False)
    print('GPT archive published: ten existing answers; zero provider/model calls; manual approval required.',flush=True)
    return report


def handler(engine,cfg,run_id,dry_run):
    from service.forward_pit import us_pipeline
    from service.q051_paper.coverage import latest_completed
    from ihm.services import process_registry as registry
    from ihm.services.pipeline_lock import list_active_locks
    if latest_completed(datetime.now(UTC))!=DAY or any(l['scope']=='pipeline' for l in list_active_locks()):
        raise ValueError('Session changed or native pipeline busy')
    original_policy=us_pipeline.load_pipeline_policy
    original_session=us_pipeline.session_plan
    original_options=us_pipeline.fresh_pipeline_options
    original_command=registry.build_pipeline_command
    policy=dict(original_policy(),steps=[10,11,12],steps_friday=[10,11,12])
    steps=us_pipeline.selected_steps([10,11,12])
    options=replace(original_options(cfg,policy,DAY,steps),q051_run_id=SOURCE)
    if (not options.llm_filter_enabled or not options.q051_paper_enabled or options.execution_mode!='paper'
            or options.q051_profile_id!='q051_b_witness_v1'):
        raise ValueError('PAPER Q051/GPT configuration required')
    prepared=prepare(engine,batch=options.ml_predict_batch_id,day=DAY,artifacts_dir=options.ml_artifacts_dir)
    summary=dict(status='PREVIEW' if dry_run else 'STARTING',source_selection=SOURCE,llm_run_id=LLM,
        trade_date=str(DAY),requested=prepared[3].selected_before_llm.sum().item(),provider_calls=0,
        model_inference=False,human_approval_required=True)
    print(json.dumps(summary),flush=True)
    if dry_run:
        from service.forward_pit.batch import Outcome
        return Outcome(details=summary)
    with (AUDIT/'launch.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(summary,batch_run_id=run_id),stream,indent=2)
    def command(step,opts):
        result=original_command(step,opts)
        if step=='ml_predict':
            if result[3]!='service.q051_paper.pipeline':
                raise ValueError('Expected native Q051 prediction command')
            result[3]=MODULE
        return result
    def session(now,**kwargs):
        from service.llm_directional.runner import validate_analysis_window
        if latest_completed(now)!=DAY:raise ValueError('Recovery session changed')
        validate_analysis_window(DAY,now=now)
        return DAY,None
    us_pipeline.load_pipeline_policy=lambda:dict(policy)
    us_pipeline.session_plan=session
    us_pipeline.fresh_pipeline_options=lambda *a,**k:options
    registry.build_pipeline_command=command
    try:
        return us_pipeline.execute_pipeline(engine,cfg,run_id,False)
    finally:
        us_pipeline.load_pipeline_policy=original_policy
        us_pipeline.session_plan=original_session
        us_pipeline.fresh_pipeline_options=original_options
        registry.build_pipeline_command=original_command


if __name__=='__main__':
    os.environ.pop('SSLKEYLOGFILE',None)
    if '--stage' in sys.argv:
        from service.q051_paper import pipeline
        pipeline.predict=recover_predict
        pipeline.main()
    else:
        from service.forward_pit import batch
        from common.q051_paper import profile_scope
        batch.HANDLERS['us_pipeline']=handler
        with profile_scope('q051_b_witness_v1'):
            batch.main()
