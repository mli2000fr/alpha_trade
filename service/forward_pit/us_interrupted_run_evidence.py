"""Build and check evidence; this module never authorizes or changes a run."""

import hashlib
import json
import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import text

from service.forward_pit.us_pipeline_recovery_inspect import RUN_ID

_FIELDS = frozenset({
    'id', 'run_id', 'batch_name', 'provider', 'status', 'started_at', 'finished_at',
    'requested_count', 'received_count', 'persisted_count', 'empty_count', 'failed_count',
    'warning_count', 'schema_hash', 'error_message', 'details_json', 'created_at',
})


def _value(value):
    if value is None:
        return ['null', None]
    if type(value) is int:
        return ['int', str(value)]
    if type(value) is str:
        return ['str', value]
    if isinstance(value, datetime):
        return ['datetime', value.isoformat(timespec='microseconds')]
    if isinstance(value, date):
        return ['date', value.isoformat()]
    if isinstance(value, Decimal):
        return ['decimal', str(value)]
    if isinstance(value, bytes):
        return ['bytes', value.hex()]
    raise TypeError(f'Type SQL non pris en charge : {type(value).__name__}')


def _snapshot(row):
    row = dict(row)
    if row.keys() != _FIELDS:
        raise ValueError('Champs SQL absents ou differents du schema connu.')
    return {key: _value(row[key]) for key in sorted(_FIELDS)}


def _hash(value):
    return hashlib.sha256(value).hexdigest()


def _json_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def prepare(row, plan_bytes, *, operator, observed_at):
    """Prepare a candidate record only; durable transactional storage is separate."""
    snapshot = _snapshot(row)
    if (row['run_id'] != RUN_ID or row['batch_name'] != 'us_pipeline'
            or row['status'] != 'RUNNING' or row['finished_at'] is not None):
        raise ValueError('Etat initial ou identite incompatibles.')
    if not isinstance(plan_bytes, bytes):
        raise TypeError('Plan archive en octets requis.')
    plan = json.loads(plan_bytes)
    if not isinstance(plan, dict):
        raise ValueError('Plan archive invalide.')
    if not isinstance(operator, str) or not operator.strip():
        raise ValueError('Attestation operateur requise.')
    if not isinstance(observed_at, datetime) or observed_at.tzinfo is None or observed_at.utcoffset() is None:
        raise ValueError('Horodatage de constat avec fuseau requis.')
    return {
        'version': 1,
        'run_id': RUN_ID,
        'observed_at_utc': observed_at.astimezone(UTC).isoformat(timespec='microseconds'),
        'operator_attestation': operator,
        'original_row': snapshot,
        'row_sha256': _hash(_json_bytes(snapshot)),
        'plan_sha256': _hash(plan_bytes),
        'authorizes_recovery': False,
    }


def matches_initial_state(evidence, row, plan_bytes):
    """Check consistency only, not provenance, liveness, concurrency or authority."""
    if not isinstance(evidence, dict) or evidence.get('version') != 1:
        return False
    try:
        snapshot = _snapshot(row)
        if (row['run_id'] != RUN_ID or row['batch_name'] != 'us_pipeline'
                or row['status'] != 'RUNNING' or row['finished_at'] is not None):
            return False
        return (
            evidence.get('run_id') == RUN_ID
            and evidence.get('authorizes_recovery') is False
            and isinstance(evidence.get('operator_attestation'), str)
            and bool(evidence['operator_attestation'].strip())
            and datetime.fromisoformat(evidence['observed_at_utc']).utcoffset() is not None
            and evidence.get('original_row') == snapshot
            and evidence.get('row_sha256') == _hash(_json_bytes(snapshot))
            and evidence.get('plan_sha256') == _hash(plan_bytes)
        )
    except (TypeError, KeyError, ValueError):
        return False


def store_observation(conn, plan_bytes, *, operator):
    """Insert a non-authorizing candidate in the caller's existing transaction.

    The locked row is never modified. The caller must commit or roll back.
    """
    if not conn.in_transaction():
        raise ValueError('Transaction SQL explicite requise.')
    row = conn.execute(text('''SELECT * FROM pit_collection_runs
        WHERE run_id=:run AND batch_name='us_pipeline' FOR UPDATE'''),
        {'run': RUN_ID}).mappings().one()
    observed_at = conn.execute(text('SELECT UTC_TIMESTAMP(6)')).scalar_one().replace(tzinfo=UTC)
    evidence = prepare(row, plan_bytes, operator=operator, observed_at=observed_at)
    observation_id = uuid.uuid4().hex
    conn.execute(text('''INSERT INTO us_interrupted_run_observations
        (observation_id,run_id,observed_at_utc,evidence_json) VALUES (:id,:run,:observed,:evidence)'''),
        {'id': observation_id, 'run': RUN_ID, 'observed': observed_at.replace(tzinfo=None),
         'evidence': _json_bytes(evidence).decode('utf-8')})
    return observation_id
