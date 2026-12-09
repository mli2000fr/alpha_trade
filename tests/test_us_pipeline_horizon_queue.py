import pytest

from execution_engine import winner_horizon_queue as queue
from service.forward_pit.batch import BatchRunError
from tests.test_us_pipeline_multi_account import env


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
