from copy import deepcopy
import pytest
from scripts.operations.resume_us_pipeline_20261211 import qualify_source,DAY,PARENT,EXPECTED


def receipts():
    plan=dict(trade_date=DAY,selected_step_numbers=[1,2,3,4,5,6,7,9,10,11,12])
    record=dict(run_id=PARENT,status='failed',workflow_completed_steps=4)
    children=[dict(step_key=key,parent_run_id=PARENT,account_id='default',status='completed' if i<4 else 'failed',
        returncode=0 if i<4 else 1) for i,key in enumerate(EXPECTED)]
    children[0]['run_summary']=dict(target_date=DAY,target_coverage=dict(status='PASSED'))
    return plan,record,children


def test_resume_preserves_completed_steps_and_does_not_change_receipts():
    data=receipts();original=deepcopy(data)
    assert qualify_source(*data)==[5,6,7,9,10,11,12]
    assert data==original


@pytest.mark.parametrize('bad',['risk','other_account','other_day','old_failed_step','bad_coverage'])
def test_ambiguous_source_never_replays(bad):
    plan,record,children=receipts()
    if bad=='risk':children[-1]['step_key']='risk_management'
    if bad=='other_account':children[0]['account_id']='test1'
    if bad=='other_day':plan['trade_date']='2026-12-09'
    if bad=='old_failed_step':children[1]['status']='failed'
    if bad=='bad_coverage':children[0]['run_summary']['target_coverage']['status']='FAILED'
    with pytest.raises(ValueError):qualify_source(plan,record,children)
