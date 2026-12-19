"""Read-only inspection uses SQLite and temporary artifacts only."""
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, text

from service.forward_pit.us_pipeline_recovery_inspect import RUN_ID, inspect


@pytest.fixture
def source(tmp_path):
    engine = create_engine('sqlite://')
    with engine.begin() as conn:
        conn.execute(text('''CREATE TABLE pit_collection_runs (
            id INT, run_id TEXT, batch_name TEXT, provider TEXT, status TEXT, started_at TEXT, finished_at TEXT,
            requested_count INT, received_count INT, persisted_count INT, empty_count INT, failed_count INT,
            warning_count INT, schema_hash TEXT, error_message TEXT, details_json TEXT, created_at TEXT)'''))
        conn.execute(text('''INSERT INTO pit_collection_runs VALUES
            (1, :run, 'us_pipeline', 'test', 'RUNNING', '2026-12-17 01:50:39', NULL,
             0, 0, 0, 0, 0, 0, NULL, NULL, '{}', '2026-12-17 01:50:39')'''), {'run': RUN_ID})
    folder = tmp_path/'artifacts'/'operations'/'us_pipeline'/RUN_ID
    folder.mkdir(parents=True)
    plan = folder/'plan.json'
    plan.write_text('{"trade_date":"2026-12-16"}', encoding='utf-8')
    db = SimpleNamespace(url=SimpleNamespace(database='alpha_trade'), connect=engine.connect)
    yield db, engine, plan
    engine.dispose()


def test_inspection_is_read_only_and_never_grants_authorization(source, tmp_path):
    db, engine, plan = source
    now = datetime(2026, 12, 19, 8, tzinfo=UTC)
    first = inspect(db, root=tmp_path, now=now)
    assert first['run_id'] == RUN_ID and first['sql_status'] == 'RUNNING'
    assert first['plan_trade_date'] == '2026-12-16' and not first['authorized']
    assert first['other_running_rows'] == 0 and first['observed_at_utc'] == now.isoformat()
    assert inspect(db, root=tmp_path, now=now) == first
    with engine.connect() as conn:
        assert conn.execute(text('SELECT status, finished_at FROM pit_collection_runs')).one() == ('RUNNING', None)
    assert plan.read_text(encoding='utf-8') == '{"trade_date":"2026-12-16"}'


def test_changed_row_or_plan_invalidates_fingerprint_and_concurrent_run_is_reported(source, tmp_path):
    db, engine, plan = source
    first = inspect(db, root=tmp_path)
    plan.write_text('{"trade_date":"2026-12-15"}', encoding='utf-8')
    with engine.begin() as conn:
        conn.execute(text("UPDATE pit_collection_runs SET status='FAILED' WHERE run_id=:run"), {'run': RUN_ID})
        conn.execute(text("""INSERT INTO pit_collection_runs (id,run_id,batch_name,status)
                             VALUES (2,'another','us_pipeline','RUNNING')"""))
    changed = inspect(db, root=tmp_path)
    assert changed['sql_row_sha256'] != first['sql_row_sha256']
    assert changed['plan_sha256'] != first['plan_sha256']
    assert changed['other_running_rows'] == 1 and not changed['authorized']


def test_inspection_refuses_missing_row_missing_plan_and_wrong_database(source, tmp_path):
    db, engine, plan = source
    db.url.database = 'other'
    with pytest.raises(ValueError, match='alpha_trade'):
        inspect(db, root=tmp_path)
    db.url.database = 'alpha_trade'
    plan.unlink()
    with pytest.raises(FileNotFoundError):
        inspect(db, root=tmp_path)
    with engine.begin() as conn:
        conn.execute(text('DELETE FROM pit_collection_runs'))
    with pytest.raises(ValueError, match='absent'):
        inspect(db, root=tmp_path)
