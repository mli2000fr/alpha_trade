"""Read-only evidence for the 2026-12-17 interrupted US batch.

This diagnostic does not authorize or perform a status change or recovery.
"""
import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

from sqlalchemy import text

RUN_ID = 'us_pipeline-20261217015039-62cc1169'
ROOT = Path(__file__).resolve().parents[2]
_NOT_AUTHORIZED = 'Inspection uniquement : aucune regularisation ni reprise autorisee.'


def _encode(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, bytes):
        return value.hex()
    raise TypeError(f'Type SQL non pris en charge : {type(value).__name__}')


def inspect(engine, *, root=ROOT, now=None):
    """Return fingerprints, never raw row contents, without changing SQL or artifacts."""
    if engine.url.database != 'alpha_trade':
        raise ValueError('Inspection reservee a la base alpha_trade US.')
    timestamp = now or datetime.now(UTC)
    if timestamp.tzinfo is None:
        raise ValueError('Horodatage timezone-aware requis.')
    with engine.connect() as conn:
        rows = conn.execute(text('''SELECT id, run_id, batch_name, provider, status, started_at,
            finished_at, requested_count, received_count, persisted_count, empty_count, failed_count,
            warning_count, schema_hash, error_message, details_json, created_at
            FROM pit_collection_runs WHERE run_id=:run AND batch_name='us_pipeline' '''),
            {'run': RUN_ID}).mappings().all()
        if len(rows) != 1:
            raise ValueError('Run SQL absent ou ambigu.')
        others = conn.execute(text('''SELECT COUNT(*) FROM pit_collection_runs
            WHERE batch_name='us_pipeline' AND status='RUNNING' AND run_id<>:run'''),
            {'run': RUN_ID}).scalar_one()
    row = dict(rows[0])
    encoded = json.dumps(row, sort_keys=True, separators=(',', ':'), ensure_ascii=False, default=_encode).encode('utf-8')
    plan_path = Path(root)/'artifacts'/'operations'/'us_pipeline'/RUN_ID/'plan.json'
    plan_bytes = plan_path.read_bytes()
    plan = json.loads(plan_bytes)
    if not isinstance(plan, dict):
        raise ValueError('Plan archive invalide.')
    return {
        'run_id': RUN_ID,
        'observed_at_utc': timestamp.astimezone(UTC).isoformat(),
        'sql_status': row['status'],
        'sql_row_sha256': hashlib.sha256(encoded).hexdigest(),
        'plan_sha256': hashlib.sha256(plan_bytes).hexdigest(),
        'plan_trade_date': plan.get('trade_date'),
        'other_running_rows': others,
        'authorized': False,
        'reason': _NOT_AUTHORIZED,
    }


def main():
    from database.connection import get_sqlalchemy_engine

    print(json.dumps(inspect(get_sqlalchemy_engine(db_name='alpha_trade')), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
