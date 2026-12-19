from datetime import UTC, datetime, timedelta, timezone

import pytest

from service.forward_pit.us_interrupted_run_evidence import matches_initial_state, prepare
from service.forward_pit.us_pipeline_recovery_inspect import RUN_ID


@pytest.fixture
def row():
    return dict(id=1, run_id=RUN_ID, batch_name='us_pipeline', provider='paper',
                status='RUNNING', started_at=datetime(2026, 12, 17, 1, 50, 39),
                finished_at=None, requested_count=0, received_count=0, persisted_count=0,
                empty_count=0, failed_count=0, warning_count=0, schema_hash=None,
                error_message=None, details_json=None, created_at=datetime(2026, 12, 17, 1, 50, 40))


def test_evidence_preserves_types_and_never_grants_recovery(row):
    plan = b'{"trade_date":"2026-12-16"}'
    observed = datetime(2026, 12, 19, 9, 0, tzinfo=UTC)
    proof = prepare(row, plan, operator='operator confirms reconciliation', observed_at=observed)
    assert proof['authorizes_recovery'] is False
    assert proof['original_row']['finished_at'] == ['null', None]
    assert proof['original_row']['started_at'] == ['datetime', '2026-12-17T01:50:39.000000']
    assert matches_initial_state(proof, row, plan)


def test_changed_row_plan_or_evidence_is_not_a_match(row):
    plan = b'{"trade_date":"2026-12-16"}'
    proof = prepare(row, plan, operator='confirmed', observed_at=datetime.now(UTC))
    for changed in (dict(row, status='FAILED'), dict(row, finished_at=datetime.now(UTC)),
                    dict(row, requested_count=1), dict(row, provider='other')):
        assert not matches_initial_state(proof, changed, plan)
    assert not matches_initial_state(proof, row, b'{"trade_date":"2026-12-18"}')
    proof['original_row']['id'] = ['int', '2']
    assert not matches_initial_state(proof, row, plan)


def test_rejects_unconfirmed_wrong_or_incomplete_state(row):
    now = datetime.now(UTC)
    plan = b'{}'
    for changed in (dict(row, run_id='other'), dict(row, status='FAILED'),
                    dict(row, finished_at=now), {k: v for k, v in row.items() if k != 'provider'}):
        with pytest.raises(ValueError):
            prepare(changed, plan, operator='confirmed', observed_at=now)
    with pytest.raises(ValueError):
        prepare(row, plan, operator='', observed_at=now)
    with pytest.raises(ValueError):
        prepare(row, plan, operator='confirmed', observed_at=now.replace(tzinfo=None))
    with pytest.raises(ValueError):
        prepare(row, b'[]', operator='confirmed', observed_at=now)


def test_operator_time_is_converted_without_fabricating_finished_at(row):
    observed = datetime(2026, 12, 19, 12, tzinfo=timezone(timedelta(hours=1)))
    proof = prepare(row, b'{}', operator='confirmed', observed_at=observed)
    assert proof['observed_at_utc'] == '2026-12-19T11:00:00.000000+00:00'
    assert proof['original_row']['finished_at'] == ['null', None]
