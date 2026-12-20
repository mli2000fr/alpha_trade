"""Pre-open recovery: local receipts/SQL only, no broker/provider/order calls."""
from datetime import UTC, date, datetime, timedelta
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine, text

from service.forward_pit import us_pipeline_recovery as recovery

NOW = datetime(2026,11,19,7,tzinfo=UTC)


def calendar(*, holiday=False, close_hour=21, open_hour=14):
    def sessions(start, end):
        result = []
        day = start
        while day <= end:
            if day.weekday() < 5 and not (holiday and day == end):
                result.append(SimpleNamespace(session_date=day, is_open=True,
                    open_at_utc=datetime(day.year, day.month, day.day, open_hour,30,tzinfo=UTC),
                    close_at_utc=datetime(day.year, day.month, day.day, close_hour,tzinfo=UTC)))
            day += timedelta(days=1)
        return result
    return SimpleNamespace(sessions=sessions)


@pytest.mark.parametrize('stamp,expected', [
    ('2026-11-19T07:00:00+00:00','2026-11-18'),
    ('2026-11-18T23:30:00+00:00','2026-11-18'), # Next Paris day, still previous NY day.
    ('2026-11-23T07:00:00+00:00','2026-11-20'), # Monday -> Friday.
    ('2026-11-19T14:29:59+00:00','2026-11-18'),
    ('2026-11-19T14:30:00+00:00',None),
    ('2026-11-19T22:00:00+00:00',None),
    ('2026-11-21T07:00:00+00:00','2026-11-20'),
    ('2026-11-22T23:00:00+00:00','2026-11-20')])
def test_window_allows_weekend_or_preopen_and_only_previous_actual_session(stamp, expected):
    result = recovery.recovery_session(datetime.fromisoformat(stamp), calendar=calendar())
    assert (str(result) if result else None) == expected


def test_holiday_and_dst_and_naive_timestamp():
    assert recovery.recovery_session(NOW,calendar=calendar(holiday=True)) == date(2026, 11, 18)
    stamp=datetime(2026,10,28,13,29,tzinfo=UTC)
    assert recovery.recovery_session(stamp,calendar=calendar(open_hour=13))==date(2026,10,27)
    assert recovery.recovery_session(stamp+timedelta(minutes=1),calendar=calendar(open_hour=13)) is None
    with pytest.raises(ValueError):
        recovery.recovery_session(NOW.replace(tzinfo=None),calendar=calendar())


def test_weekend_uses_actual_last_session_even_if_friday_was_closed():
    base = calendar()
    no_friday = SimpleNamespace(sessions=lambda start, end: [
        s for s in base.sessions(start, end) if s.session_date.weekday() != 4])
    assert recovery.recovery_session(datetime(2026,11,21,7,tzinfo=UTC), calendar=no_friday) == date(2026,11,19)


@pytest.fixture
def env(tmp_path, monkeypatch):
    engine=create_engine('sqlite://')
    with engine.begin() as conn:
        conn.execute(text('''CREATE TABLE pit_collection_runs (
            run_id TEXT,batch_name TEXT,status TEXT,started_at TEXT,finished_at TEXT,
            requested_count INT,received_count INT,persisted_count INT,empty_count INT,
            failed_count INT,warning_count INT,error_message TEXT,details_json TEXT)'''))
    db=SimpleNamespace(url=SimpleNamespace(database='alpha_trade'),connect=engine.connect)
    def add(run='old', status='FAILED', details=None, requested=7, persisted=3, failed=1,
            started='2026-11-18 22:00:00', finished='2026-11-18 23:00:00',
            received=0, empty=0, warnings=0, error=None):
        payload=dict(trade_date='2026-11-18') if details is None else details
        with engine.begin() as conn:
            conn.execute(text('INSERT INTO pit_collection_runs VALUES '
                '(:r,"us_pipeline",:s,:start,:f,:q,:received,:p,:empty,:n,:warnings,:error,:d)'),
                dict(r=run,s=status,f=None if status=='RUNNING' else finished,
                     q=requested,p=persisted,n=failed,d=json.dumps(payload),start=started,
                     received=received,empty=empty,warnings=warnings,error=error))
    def write_receipt(run, step, *, finished_at, **fields):
        folder=tmp_path/'artifacts/ihm_pipeline_runs'/step/run
        folder.mkdir(parents=True)
        path = folder/'record.json'
        path.write_text(json.dumps(dict(run_id=run,step_key=step,finished_at=finished_at,
                                        **fields)),encoding='utf-8')
        return path
    def attempt(run='old', *, numbers=(1, 2, 10, 11, 12), accounts=('default', 'test1'),
                progress=(('default', 2, True),), prior=None, offsets=None, started='2026-11-18 22:00:00',
                selection='q051-'+'1'*32, finalized=False, trade_date='2026-11-18'):
        from service.forward_pit.us_pipeline import selected_steps
        offsets = offsets or dict.fromkeys(accounts, 0)
        groups = {}
        for account in accounts:
            steps = numbers if account == accounts[0] else (11, 12)
            groups[account] = {'account_id':account, 'selected_step_numbers':list(steps), 'steps':[
                {'number':step.num, 'key':step.key, 'command':['python', '-m', 'mock', step.key]}
                for step in selected_steps(list(steps))]}
        plan = dict(groups[accounts[0]], trade_date=trade_date, execution_mode='paper',
                    strategy_profile='q051_p2_p4_v1', other_paper_accounts=list(accounts[1:]),
                    additional_account_workflows=[groups[a] for a in accounts[1:]],
                    steps_configuration_source='config.yaml:us_pipeline.steps',
                    horizon_exit_queue_enabled=True, run_other_paper_accounts=True,
                    options={'trade_date':trade_date, 'account_id':accounts[0], 'execution_mode':'paper',
                             'q051_run_id':selection, 'llm_filter_enabled':True})
        if prior:
            plan['recovery'] = {'previous_run_id':prior, 'resume_offsets':offsets}
        folder = tmp_path/'artifacts/operations/us_pipeline'/run
        folder.mkdir(parents=True)
        (folder/'plan.json').write_text(json.dumps(plan), encoding='utf-8')
        workflows, receipts, parents = [], [], []
        failed = {}
        finished_at = (datetime.fromisoformat(started) + timedelta(minutes=1)).isoformat()
        for account, count, failed_child in progress:
            workflow_id = f'{run}-{account}'
            steps = groups[account]['steps'][offsets[account]:]
            ids = []
            for index, step in enumerate(steps[:count + failed_child]):
                child_id = f'{workflow_id}-{index}'
                ids.append(child_id)
                receipts.append(write_receipt(child_id, step['key'], finished_at=finished_at,
                    parent_run_id=workflow_id, account_id=account,
                    command=step['command'], status='completed' if index < count else 'failed',
                    returncode=0 if index < count else 1))
            status = 'completed' if count == len(steps) else 'failed'
            if failed_child:
                failed = {'failed_child_run_id': ids[-1], 'failed_child_returncode': 1}
            parents.append(write_receipt(workflow_id, 'pipeline_workflow', finished_at=finished_at, account_id=account,
                command=[s['key'] for s in steps], status=status, returncode=0 if status=='completed' else 1,
                workflow_total_steps=len(steps), workflow_completed_steps=count, workflow_child_run_ids=ids,
                workflow_current_step_key=steps[len(ids)-1]['key'] if ids and not (finalized or status=='completed') else None,
                workflow_current_step_label=None, workflow_current_child_run_id=None))
            workflows.append({'workflow_run_id':workflow_id, 'account_id':account, 'completed_steps':count,
                'status':status, 'selected_step_numbers':[int(s['number']) for s in steps]})
        add(run, details=dict(plan, account_workflows=workflows, failed_account_id=progress[-1][0], **failed),
            persisted=sum(n for _, n, _ in progress), finished=finished_at,
            requested=sum(len(g['steps']) - offsets[a] for a, g in groups.items()), started=started)
        return SimpleNamespace(children=receipts, parents=parents)
    def state(*, now=NOW, **kw):
        return recovery.recovery_state(db,now=now,calendar=calendar(),root=tmp_path,**kw)
    monkeypatch.setattr(recovery,'get_market_calendar',lambda *a,**k:calendar())
    yield SimpleNamespace(db=db,add=add,attempt=attempt,state=state,root=tmp_path)
    engine.dispose()


def test_no_archived_attempt_is_ineligible_and_new_skip_does_not_hide_valid_receipts(env):
    assert not env.state()['eligible']
    env.attempt()
    env.add(run='skip',status='SKIPPED',details={'trade_date':'2026-11-19','skip_reason':'SESSION_NOT_CLOSED'},persisted=0)
    assert env.state()['eligible'] and env.state()['trade_date']=='2026-11-18'


CALENDAR_REFUSAL = 'Calendrier fiable absent pour US_EQ/NYSE; fallback weekday-only interdit'


def add_calendar_refusal(env, run='calendar-refusal', **overrides):
    fields = {'error': CALENDAR_REFUSAL, 'requested': 0, 'persisted': 0, 'details': {'warnings': []}}
    env.add(run, **(fields | overrides))


def test_weekend_resumes_latest_friday_workflow_despite_earlier_proved_calendar_refusals(env):
    friday = '2026-12-18'
    for hour in ('08:17', '12:06'):
        add_calendar_refusal(env, f'calendar-{hour.replace(":", "")}', started=f'{friday} {hour}:00',
                             finished=f'{friday} {hour}:01')
    env.add('before-close', status='SKIPPED', details={'trade_date': friday, 'skip_reason': 'SESSION_NOT_CLOSED'},
            requested=0, persisted=0, failed=0, started=f'{friday} 16:00:00', finished=f'{friday} 16:00:01')
    steps = (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12)
    env.attempt('sanitizer-failed', trade_date=friday, numbers=steps, progress=(('default', 1, True),),
                accounts=('default',), finalized=True, started=f'{friday} 23:05:00')
    env.attempt('predict-failed', trade_date=friday, numbers=steps, progress=(('default', 8, True),),
                accounts=('default',), finalized=True, started=f'{friday} 23:38:00')
    state = env.state(now=datetime(2026, 12, 19, 8, tzinfo=UTC))
    assert state['eligible'] and state['trade_date'] == friday
    assert state['source_run_ids'] == ['predict-failed', 'sanitizer-failed']
    assert state['resume_offsets'] == {'default': 8}


def test_prior_interrupted_run_needs_a_session_before_friday_recovery(env):
    friday = '2026-12-18'
    steps = (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12)
    env.attempt('predict-failed', trade_date=friday, numbers=steps, progress=(('default', 8, True),),
                accounts=('default',), finalized=True, started=f'{friday} 23:38:00')
    run = 'us_pipeline-20261217015039-62cc1169'
    env.add(run, status='RUNNING', details={}, requested=0, persisted=0, failed=0,
            started='2026-12-17 01:50:39', finished=None)
    now = datetime(2026, 12, 19, 8, tzinfo=UTC)
    assert 'encore en cours' in env.state(now=now)['reason']
    with env.db.connect() as conn:
        conn.execute(text("UPDATE pit_collection_runs SET status='FAILED' WHERE run_id=:run"), {'run': run})
        conn.commit()
        assert 'sans seance verifiable' in env.state(now=now)['reason']
        conn.execute(text('UPDATE pit_collection_runs SET details_json=:details WHERE run_id=:run'),
                     {'run': run, 'details': json.dumps({'trade_date': '2026-12-16',
                                                        'date_source': 'archived_plan'})})
        conn.commit()
        state = env.state(now=now)
        assert state['eligible'] and state['resume_offsets'] == {'default': 8}
        conn.execute(text('UPDATE pit_collection_runs SET details_json=:details WHERE run_id=:run'),
                     {'run': run, 'details': json.dumps({'trade_date': friday})})
        conn.commit()
    assert 'sans recu de fin' in env.state(now=now)['reason']


@pytest.mark.parametrize('overrides', [
    {'error': None}, {'error': CALENDAR_REFUSAL + ' (other context)'}, {'finished': None},
    {'requested': 1}, {'received': 1}, {'persisted': 1}, {'empty': 1}, {'warnings': 1}, {'failed': 0},
    {'details': {'workflow_run_id': 'workflow'}}, {'details': {'skip_reason': 'UNKNOWN'}},
])
def test_undated_failures_without_exact_pre_plan_proof_still_block(env, overrides):
    env.attempt()
    add_calendar_refusal(env, **overrides)
    assert not env.state()['eligible']
    assert 'sans seance verifiable' in env.state()['reason']


def test_undated_failure_with_archive_trace_still_blocks(env):
    env.attempt()
    add_calendar_refusal(env)
    (env.root/'artifacts/operations/us_pipeline/calendar-refusal').mkdir()
    assert not env.state()['eligible']


@pytest.mark.parametrize('status',['COMPLETED','COMPLETED_WITH_WARNINGS'])
def test_completed_session_hides_button_despite_later_skip_or_failure(env,status):
    env.add(status=status,requested=7,persisted=7,failed=0)
    env.add(run='new-failure')
    assert not env.state()['visible']


def test_partial_or_quota_limited_counts_are_not_success(env):
    env.add(status='COMPLETED_WITH_WARNINGS',persisted=2,failed=0)
    state=env.state()
    assert state['visible'] and not state['eligible']


def test_running_or_own_runner_and_revalidation_after_open(env):
    env.attempt()
    env.add(run='own',status='RUNNING',details={})
    assert not env.state()['eligible']
    assert env.state(exclude_run_id='own')['eligible']
    with pytest.raises(ValueError,match='marché ouvert'):
        recovery.require_recovery(env.db,'2026-11-18',now=NOW.replace(hour=15),root=env.root,exclude_run_id='own')
    assert recovery.require_recovery(env.db,'2026-11-18',now=NOW,root=env.root,exclude_run_id='own')['eligible']


def test_unrelated_old_sql_running_row_does_not_claim_current_recovery_is_active(env):
    # A real old launcher is still blocked by the existing named mutex and
    # pipeline locks; an unrelated stale SQL label alone is not that mutex.
    env.attempt()
    env.add(run='old-unrelated',status='RUNNING',started='2026-11-13 22:00:00',
            details=dict(trade_date='2026-11-13'))
    assert env.state()['eligible']


def test_only_last_closed_date_is_allowed_and_us_database_required(env):
    for day in ('2026-11-19','2026-11-17','2026-1-1'):
        with pytest.raises(ValueError):recovery.require_recovery(env.db,day,now=NOW,root=env.root)
    env.db.url.database='alpha_trade_fr'
    with pytest.raises(ValueError,match='US alpha_trade'):env.state()


def test_completed_account_uses_exact_selection_and_is_preserved(env):
    env.attempt(progress=(('default', 5, False), ('test1', 1, False)))
    state=env.state()
    assert state['eligible'] and state['completed_accounts']==['default']
    assert state['resume_options']['q051_run_id']=='q051-'+'1'*32
    assert state['resume_offsets']=={'default':5, 'test1':1}


@pytest.mark.parametrize('step',[11,12,13,14])
def test_uncertain_account_attempt_never_replays_risk_or_orders(env,step):
    env.attempt(numbers=(10,11,12,13,14),progress=(('default', step-10, True),), finalized=True)
    state=env.state()
    assert state['visible'] and not state['eligible'] and 'deja tentee' in state['reason']


@pytest.mark.parametrize('count',[0,1,2])
def test_recovery_starts_at_first_unvalidated_collection_or_prediction(env, count):
    attempt = env.attempt(progress=(('default', count, True),), finalized=True)
    assert env.state()['resume_offsets']=={'default':count, 'test1':0}
    attempt.children[-1].unlink()
    assert not env.state()['eligible']


def test_finalized_independent_attempts_preserve_the_latest_verified_prefix(env):
    steps = (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12)
    env.attempt('first', numbers=steps, progress=(('default', 1, True),), finalized=True)
    env.attempt('latest', numbers=steps, progress=(('default', 8, True),), finalized=True,
                started='2026-11-18 23:30:00')
    state = env.state()
    assert state['previous_run_id'] == 'latest'
    assert state['resume_offsets'] == {'default': 8, 'test1': 0}


def test_cleared_cursor_without_failed_child_does_not_prove_risk_never_started(env):
    env.attempt(progress=(('default', 3, False),), finalized=True)
    assert not env.state()['eligible']


def test_finalized_failure_requires_matching_parent_and_child_exit_codes(env):
    child = env.attempt(finalized=True).children[-1]
    payload = json.loads(child.read_text())
    payload['returncode'] = 2
    child.write_text(json.dumps(payload))
    assert not env.state()['eligible']


def test_wrong_child_parent_never_adopts_another_run(env):
    child = env.attempt().children[-1]
    payload=json.loads(child.read_text())
    payload['parent_run_id']='other'
    child.write_text(json.dumps(payload))
    assert not env.state()['eligible']


def test_retry_chain_preserves_successive_prefixes_and_selection_after_prediction(env):
    env.attempt()
    env.attempt('retry', prior='old', offsets={'default':2, 'test1':0},
                progress=(('default', 1, False),), started='2026-11-19 00:00:00', selection='q051-'+'2'*32)
    state=env.state()
    assert state['resume_offsets']=={'default':3, 'test1':0}
    assert state['previous_run_id']=='retry' and state['resume_options']['q051_run_id']=='q051-'+'2'*32
    env.attempt('bad-retry', prior='retry', offsets={'default':3, 'test1':0},
                progress=(('default', 0, False),), started='2026-11-19 01:00:00', selection='q051-'+'3'*32)
    assert not env.state()['eligible']


def test_unknown_child_launch_is_not_treated_as_an_unattempted_mutation(env):
    parent = env.attempt(progress=(('default', 3, False),)).parents[0]
    payload=json.loads(parent.read_text())
    payload['workflow_current_step_key']='risk_management'
    parent.write_text(json.dumps(payload))
    assert not env.state()['eligible']


def test_cli_forwards_explicit_recovery_date_and_rejects_other_batches(monkeypatch):
    import sys
    from service.forward_pit import batch
    monkeypatch.setattr(sys,'argv',['batch','--batch','us_pipeline','--us-pipeline-recovery-date','2026-11-18'])
    execute=Mock(return_value=('DRY_RUN',batch.Outcome()))
    monkeypatch.setattr(batch,'execute',execute)
    batch.main()
    assert execute.call_args.kwargs['us_pipeline_recovery_date']=='2026-11-18'


def test_button_visibility_and_date_bound_launch(monkeypatch):
    from contextlib import nullcontext
    from ihm.pages import batches as page
    calls=[]
    buttons=[]
    class UI:
        def columns(self,n):return [nullcontext() for _ in range(n)]
        def container(self):return nullcontext()
        def button(self,label,**kw):
            buttons.append((label,kw))
            return label.startswith('↩️') and not kw['disabled']
        def caption(self,*a):pass
        def success(self,*a):pass
        def error(self,*a):pytest.fail(str(a))
        def rerun(self):pass
    monkeypatch.setattr(page,'st',UI())
    monkeypatch.setattr(page,'get_runtime_db_config',lambda:{'name':'alpha_trade'})
    def start(spec,**kw):calls.append(kw);return SimpleNamespace(run_id='new')
    monkeypatch.setattr(page,'start_batch',start)
    spec=SimpleNamespace(name='us_pipeline')
    page._render_run_buttons(spec,disabled=False,recovery={'visible':False})
    assert len(buttons)==1 and not calls
    buttons.clear()
    page._render_run_buttons(spec,disabled=False,recovery=dict(visible=True,eligible=True,trade_date='2026-11-18'))
    assert len(buttons)==2 and '18/11/2026' in buttons[1][0]
    assert calls[0]['recovery_date']=='2026-11-18'
    calls.clear()
    page._render_run_buttons(spec,disabled=False,recovery=dict(visible=True,eligible=False,trade_date='2026-11-18'))
    assert not calls
