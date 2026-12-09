"""Explicit Dec8 recovery of Dec7: native steps10/11/12, with human approval.

No old lock/run is reset; previous failed GPT answers remain immutable. The
Web-search filter is rerun in a new selection because partial resume currently
only supports local_data_only. All orders still require explicit UI approval.
"""
from copy import deepcopy
from datetime import UTC, date, datetime
import json
import os
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]
DAY = date(2026, 12, 7)
PARENT = '20261207_230504_84c28c1b'
LLM = 'llm-978b043e0d694b9a9f86c28190aea9a9'
AUDIT = ROOT / 'artifacts/operations/resume_us_pipeline_gpt_20261208'


def handler(engine, cfg, run_id, dry_run):
    from service.forward_pit import us_pipeline
    from service.q051_paper.coverage import latest_completed
    from service.llm_directional.runner import validate_analysis_window
    from service.llm_directional.openai_client import ResponsesClient
    from service.q051_paper.probability_filter import config as probability_config
    from ihm.services.pipeline_lock import list_active_locks
    if engine.url.database != 'alpha_trade':
        raise ValueError('US database required')
    now = datetime.now(UTC)
    if latest_completed(now) != DAY:
        raise ValueError('Recovery session is no longer the latest closed US session')
    validate_analysis_window(DAY, now=now)
    source = json.loads((ROOT / 'artifacts/ihm_pipeline_runs/pipeline_workflow' / PARENT / 'record.json').read_text(encoding='utf-8'))
    if source['status'] != 'failed' or source['workflow_completed_steps'] != 8:
        raise ValueError('Source workflow is no longer the expected failed step10 run')
    with engine.connect() as conn:
        row = conn.execute(text('SELECT status,trade_date,batch_id,risk_started_at,execution_started_at '
                               'FROM llm_directional_runs WHERE run_id=:run'), {'run': LLM}).mappings().one()
    if row['status'] != 'FAILED' or row['trade_date'] != DAY or row['risk_started_at'] or row['execution_started_at']:
        raise ValueError('Source GPT run has been consumed or is not the expected failed run')
    if any(lock['scope'] == 'pipeline' for lock in list_active_locks()):
        raise ValueError('A native pipeline lock is active; no concurrent replay')
    original_policy = us_pipeline.load_pipeline_policy
    original_session_plan = us_pipeline.session_plan
    original_options = us_pipeline.fresh_pipeline_options
    policy = deepcopy(original_policy())
    if not us_pipeline.gpt_filter_enabled(policy):
        raise ValueError('GPT must remain enabled for this explicitly requested recovery')
    policy.update(steps=[10, 11, 12], steps_friday=[10, 11, 12])
    steps = us_pipeline.selected_steps([10, 11, 12])
    options = us_pipeline.fresh_pipeline_options(cfg, policy, DAY, steps)
    if (not options.q051_paper_enabled or not options.llm_filter_enabled
            or options.execution_mode != 'paper' or options.ml_predict_batch_id != row['batch_id']):
        raise ValueError('Recovery must retain the active PAPER Q051 model and GPT filter')
    ResponsesClient(probability_config(10, 10))  # Key/config check, no request.
    request = dict(status='PREVIEW' if dry_run else 'STARTING', started_at=now.isoformat(),
        parent_workflow=PARENT, failed_llm_run_id=LLM, trade_date=str(DAY),
        new_selection_run_id=options.q051_run_id, batch_id=row['batch_id'],
        selected_steps=[10, 11, 12], shared_source_tables_unchanged=True,
        accounts=[options.account_id, *us_pipeline.additional_paper_accounts(options, policy, steps)],
        human_approval_required=True, partial_web_answer_reuse=False)
    print(json.dumps(request), flush=True)
    if not dry_run:
        AUDIT.mkdir(parents=True, exist_ok=True)
        # Exclusive marker prevents accidentally launching this paid replay twice.
        with (AUDIT/'launch.json').open('x', encoding='utf-8') as stream:
            json.dump(dict(request, batch_run_id=run_id), stream, indent=2)
    def recovery_session(actual_now, **kwargs):
        if latest_completed(actual_now) != DAY:
            raise ValueError('Recovery session changed before workflow launch')
        validate_analysis_window(DAY, now=actual_now)
        return DAY, None
    # Scoped only to this one child process. Native workflow locks, watcher
    # startup, approval wait, risk and order idempotency remain fully active.
    us_pipeline.load_pipeline_policy = lambda: deepcopy(policy)
    us_pipeline.session_plan = recovery_session
    us_pipeline.fresh_pipeline_options = lambda *args, **kwargs: options
    try:
        outcome = us_pipeline.execute_pipeline(engine, cfg, run_id, dry_run)
        outcome.details['explicit_step10_recovery'] = request
        return outcome
    finally:
        us_pipeline.load_pipeline_policy = original_policy
        us_pipeline.session_plan = original_session_plan
        us_pipeline.fresh_pipeline_options = original_options


if __name__ == '__main__':
    os.environ.pop('SSLKEYLOGFILE', None)  # Child only; certificate verification stays on.
    from service.forward_pit import batch
    batch.HANDLERS['us_pipeline'] = handler
    batch.main()
