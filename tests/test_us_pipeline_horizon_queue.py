import pytest

from execution_engine import winner_horizon_queue as queue
from service.forward_pit.batch import BatchRunError
from tests.test_us_pipeline_multi_account import archived_recovery
from tests.test_us_pipeline_multi_account import env as env


def enable(env,monkeypatch):
    env.policy['horizon_exit_queue_enabled']=True
    called=[]
    def run(engine,account,**kwargs):
        called.append(account)
        return dict(account_id=account,status='COMPLETED',submitted=1,failed=0)
    monkeypatch.setattr(queue,'run',run)
    return called


def test_success_checks_all_accounts_after_workflow(env,monkeypatch):
    called=enable(env,monkeypatch)
    outcome=env.run()
    assert called==['default','test1','test2']
    assert len(outcome.details['horizon_exit_queue'])==3
    assert outcome.requested==outcome.persisted==7


def test_failure_still_checks_other_accounts_existing_positions(env,monkeypatch):
    called=enable(env,monkeypatch);env.fail_account='default'
    with pytest.raises(BatchRunError) as caught:env.run()
    assert called==['default','test1','test2']
    assert len(env.starts)==1  # No new entries on secondary accounts after failure.
    assert caught.value.outcome.details['horizon_exit_queue'][0]['submitted']==1


def test_disabled_and_dry_run_never_call_broker(env,monkeypatch):
    called=enable(env,monkeypatch)
    env.run(dry=True)
    assert called==[]
    env.policy['horizon_exit_queue_enabled']=False
    env.run()
    assert called==[]


def test_queue_failure_is_reported_without_replaying_workflows(env,monkeypatch):
    enable(env,monkeypatch)
    monkeypatch.setattr(queue,'run',lambda *a,**k:dict(status='BLOCKED',submitted=0,failed=1))
    outcome=env.run()
    assert outcome.failed==1 and len(outcome.warnings)==3
    assert len(env.starts)==3


def test_watcher_start_failure_does_not_skip_existing_position_exits(env,monkeypatch):
    called=enable(env,monkeypatch)
    env.start_failure='default'
    with pytest.raises(BatchRunError):env.run()
    assert called==['default','test1','test2'] and env.starts==[]


def test_failed_recovery_passes_campaign_safety_to_final_phase(env, monkeypatch):
    from types import SimpleNamespace

    from ihm.services import pipeline_lock, process_registry
    from service.forward_pit import us_pipeline, us_pipeline_recovery

    env.policy['horizon_exit_queue_enabled'] = True
    archive = env.run(dry=True).details
    state = archived_recovery(archive, {'default':0, 'test1':0, 'test2':0})
    monkeypatch.setattr(us_pipeline_recovery, 'require_recovery', lambda *a, **kw: state)
    checked = []

    def queue_exits(engine, account, **kwargs):
        checked.append((account, kwargs['recovery']))
        return {'status':'COMPLETED', 'submitted':0, 'failed':0}

    monkeypatch.setattr(queue, 'run', queue_exits)
    released = []
    monkeypatch.setattr(pipeline_lock, 'acquire_lock', lambda *a, **kw: 'test-lock')
    monkeypatch.setattr(pipeline_lock, 'release_lock', released.append)
    env.fail_account = 'default'
    original_poll = process_registry.poll_pipeline_run

    def poll(run_id):
        if run_id == 'predict-child':
            return {'status':'failed', 'returncode':1, 'parent_run_id':'workflow-default',
                    'step_key':'ml_predict', 'finished_at':'2026-10-28T23:00:00'}
        return dict(original_poll(run_id), workflow_completed_steps=0, workflow_current_step_key=None,
                    workflow_child_run_ids=['predict-child'], returncode=1)

    monkeypatch.setattr(process_registry, 'poll_pipeline_run', poll)
    with pytest.raises(BatchRunError):
        us_pipeline.execute_pipeline(SimpleNamespace(url=SimpleNamespace(database='alpha_trade')),
            {'market_code':'US_EQ','_manual_recovery_date':archive['trade_date']}, 'recover-fails', False)
    assert checked == [('default', True), ('test1', True), ('test2', True)]
    assert released == ['test-lock']


def test_unconfirmed_recovery_workflow_cannot_submit_final_exits(env, monkeypatch):
    from types import SimpleNamespace

    from service.forward_pit import us_pipeline, us_pipeline_recovery

    called = enable(env, monkeypatch)
    archive = env.run(dry=True).details
    state = archived_recovery(archive, {'default':0, 'test1':0, 'test2':0})
    monkeypatch.setattr(us_pipeline_recovery, 'require_recovery', lambda *a, **kw: state)
    env.lost_account = 'default'
    with pytest.raises(BatchRunError) as failure:
        us_pipeline.execute_pipeline(SimpleNamespace(url=SimpleNamespace(database='alpha_trade')),
            {'market_code':'US_EQ','_manual_recovery_date':archive['trade_date']}, 'recover-lost', False)
    assert not called
    assert failure.value.outcome.details['horizon_exit_queue_status'] == 'BLOCKED_WORKFLOW_UNCONFIRMED'


def test_cleared_cursor_without_failed_child_does_not_authorize_final_exits(env, monkeypatch):
    from types import SimpleNamespace

    from service.forward_pit import us_pipeline, us_pipeline_recovery

    called = enable(env, monkeypatch)
    archive = env.run(dry=True).details
    state = archived_recovery(archive, {'default':0, 'test1':0, 'test2':0})
    monkeypatch.setattr(us_pipeline_recovery, 'require_recovery', lambda *a, **kw: state)
    env.fail_account = 'default'
    with pytest.raises(BatchRunError) as failure:
        us_pipeline.execute_pipeline(SimpleNamespace(url=SimpleNamespace(database='alpha_trade')),
            {'market_code':'US_EQ','_manual_recovery_date':archive['trade_date']}, 'recover-unproved', False)
    assert not called
    assert failure.value.outcome.details['horizon_exit_queue_status'] == 'BLOCKED_WORKFLOW_UNCONFIRMED'
