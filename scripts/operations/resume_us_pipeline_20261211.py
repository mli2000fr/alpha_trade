"""One-off verified resume at failed step5; native runner/locks/approval remain.

No YAML changes, date bypass, replay of completed1..4 or old broker attempts.
The original Q051 selection identity has never reached prediction and is kept.
"""
from copy import deepcopy
from datetime import UTC, datetime
import json
import os
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
PARENT='20261211_071547_6ac200b2'
SOURCE_BATCH='us_pipeline-20261211061546-ee2fc628'
DAY='2026-12-10'
AUDIT=ROOT/'artifacts/operations/resume_us_pipeline_20261211'
EXPECTED=['import_alpaca_bar','data_sanitizer_daily','stock_screener','sync_latest_quotes','sync_earnings_calendar']


def qualify_source(plan,record,children):
    if plan['trade_date']!=DAY or record['run_id']!=PARENT or record['status']!='failed':
        raise ValueError('Source/date/status changed; no automatic replay')
    if record.get('workflow_completed_steps')!=4 or len(children)!=5:
        raise ValueError('Source must prove four completed steps and failed fifth')
    if [c['step_key'] for c in children]!=EXPECTED:
        raise ValueError('Unexpected source attempts; risk/execution replay refused')
    if any(c['parent_run_id']!=PARENT or c['account_id']!='default' for c in children):
        raise ValueError('Source receipt account/lineage mismatch')
    if any(c['status']!='completed' or c['returncode']!=0 for c in children[:4]):
        raise ValueError('Earlier steps not proved completed')
    if children[-1]['status']!='failed' or children[-1]['returncode']==0:
        raise ValueError('Fifth step is not the expected failure')
    summary=children[0].get('run_summary') or {}
    if summary.get('target_date')!=DAY or (summary.get('target_coverage') or {}).get('status')!='PASSED':
        raise ValueError('Original exact-session bars coverage not qualified')
    remaining=[n for n in plan['selected_step_numbers'] if n>=5]
    if remaining!=[5,6,7,9,10,11,12]:
        raise ValueError('Unexpected remaining workflow')
    return remaining


def handler(engine,cfg,run_id,dry_run):
    from service.forward_pit import us_pipeline
    from ihm.services.pipeline_runner import PipelineLaunchOptions
    from ihm.services.pipeline_lock import list_active_locks
    from service.q051_paper.coverage import latest_completed
    from service.finnhub.clientFinnhub import fetch_earnings_calendar
    now=datetime.now(UTC)
    if engine.url.database!='alpha_trade' or cfg.get('_manual_recovery_date')!=DAY:
        raise ValueError('Native explicit US recovery required')
    if str(latest_completed(now))!=DAY:
        raise ValueError('Signal session no longer latest closed session')
    plan=json.loads((ROOT/'artifacts/operations/us_pipeline'/SOURCE_BATCH/'plan.json').read_text(encoding='utf-8'))
    record=json.loads((ROOT/'artifacts/ihm_pipeline_runs/pipeline_workflow'/PARENT/'record.json').read_text(encoding='utf-8'))
    children=[]
    for child in record['workflow_child_run_ids']:
        paths=list((ROOT/'artifacts/ihm_pipeline_runs').glob('*/'+child+'/record.json'))
        if len(paths)!=1:raise ValueError('Ambiguous source receipt')
        children.append(json.loads(paths[0].read_text(encoding='utf-8')))
    remaining=qualify_source(plan,record,children)
    options=PipelineLaunchOptions(**plan['options'])
    if options.execution_mode!='paper' or options.account_id!='default' or options.trade_date!=DAY:
        raise ValueError('Original PAPER/default/date contract required')
    if (ROOT/'artifacts/q051_paper'/options.q051_run_id).exists():
        raise ValueError('Prediction/selection already started; reconcile it instead of repeating')
    if any(r['scope']=='pipeline' for r in list_active_locks()):
        raise ValueError('Pipeline already active')
    # One verified read proves the repaired trust chain before the full cycle.
    try:
        sample=fetch_earnings_calendar('A',from_date='2026-12-03',to_date='2027-01-09')
    except Exception as exc:
        raise RuntimeError('Finnhub probe failed ('+type(exc).__name__+'); no workflow relaunched') from None
    request=dict(status='PREVIEW' if dry_run else 'STARTING',created_at_utc=now.isoformat(),
        parent_workflow=PARENT,parent_batch=SOURCE_BATCH,trade_date=DAY,remaining_steps=remaining,
        preserved_steps=[1,2,3,4],selection=options.q051_run_id,model=options.ml_live_predict_batch_id,
        finnhub_probe_ok=True,finnhub_probe_rows=len(sample),TLS_verification=True,
        human_GPT_approval_required=options.llm_filter_enabled,YAML_changes=False)
    print(json.dumps(request),flush=True)
    if not dry_run:
        AUDIT.mkdir(exist_ok=True,parents=True)
        with (AUDIT/'launch.json').open('x',encoding='utf-8') as stream:
            json.dump(dict(request,batch_run_id=run_id),stream,ensure_ascii=False,indent=2)
    policy=deepcopy(us_pipeline.load_pipeline_policy())
    policy.update(steps=remaining,steps_friday=remaining)
    with patch.object(us_pipeline,'load_pipeline_policy',lambda:deepcopy(policy)), \
            patch.object(us_pipeline,'fresh_pipeline_options',lambda *a,**kw:options):
        result=us_pipeline.execute_pipeline(engine,cfg,run_id,dry_run)
    result.details['explicit_partial_resume']=request
    return result


if __name__=='__main__':
    os.environ.pop('SSLKEYLOGFILE',None)
    from service.forward_pit import batch
    batch.HANDLERS['us_pipeline']=handler
    batch.main()
