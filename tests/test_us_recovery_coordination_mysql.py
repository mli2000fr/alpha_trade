"""Opt-in InnoDB tests on an explicitly identified disposable local datadir."""
import json
import multiprocessing
import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from service.forward_pit.us_interrupted_run_evidence import matches_initial_state, store_observation
from service.forward_pit.us_pipeline_recovery_inspect import RUN_ID
from service.forward_pit.us_recovery_coordination import (
    CoordinationBusy, begin_maintenance, end_maintenance, finish, register, register_emergency,
)


def _crash_after_register(url):
    engine = create_engine(url)
    register(engine, 'watcher')
    os._exit(0)


def _crash_after_maintenance(url):
    engine = create_engine(url)
    begin_maintenance(engine)
    os._exit(0)


def _race(url, ready, start, output, role):
    engine = create_engine(url)
    ready.put(role)
    start.wait(15)
    try:
        if role == 'participant':
            token = register(engine, 'child')
        elif role == 'emergency':
            token = register_emergency(engine)
        else:
            token = begin_maintenance(engine)
        output.put((role, 'ok', token))
    except CoordinationBusy:
        output.put((role, 'busy', None))
    finally:
        engine.dispose()


@pytest.fixture
def db():
    raw_url = os.environ.get('US_EVIDENCE_TEST_MYSQL_URL')
    expected_data = os.environ.get('US_EVIDENCE_TEST_MYSQL_DATADIR')
    if not raw_url or not expected_data:
        pytest.skip('disposable local MySQL not configured')
    url = make_url(raw_url)
    expected = Path(expected_data).resolve()
    if (url.get_backend_name() not in ('mysql', 'mariadb')
            or url.host not in ('127.0.0.1', 'localhost')
            or url.database != 'copilot_evidence_test'
            or expected.name != 'isolated-mariadb-data'):
        raise ValueError('Dedicated local test database and datadir required')
    engine = create_engine(url)
    with engine.connect() as conn:
        actual = conn.execute(text('SELECT @@datadir')).scalar_one()
        if Path(actual).resolve() != expected:
            raise ValueError('MySQL datadir is not the disposable test datadir')
        migration = (Path(__file__).resolve().parents[1] /
                     'database'/'sql'/'forward_pit'/'us_recovery_coordination.sql').read_text(encoding='utf-8')
        for statement in migration.split(';'):
            if statement.strip():
                conn.exec_driver_sql(statement)
        conn.execute(text('DELETE FROM us_recovery_participants'))
        conn.execute(text('DELETE FROM us_interrupted_run_observations'))
        conn.execute(text("""UPDATE us_recovery_coordination SET maintenance_id=NULL,
            maintenance_invalidated=FALSE, emergency_generation=0 WHERE scope='us_paper'"""))
        conn.commit()
    yield engine, raw_url
    engine.dispose()


def test_parent_child_and_watcher_are_independent_and_no_maintenance_can_overlap(db):
    engine, _ = db
    parent = register(engine, 'batch')
    child = register(engine, 'child')
    watcher = register(engine, 'watcher')
    finish(engine, parent)
    finish(engine, child)
    with pytest.raises(CoordinationBusy):
        begin_maintenance(engine)
    finish(engine, watcher)
    owner = begin_maintenance(engine)
    with pytest.raises(CoordinationBusy):
        register(engine, 'child')
    with pytest.raises(CoordinationBusy):
        begin_maintenance(engine)
    with pytest.raises(ValueError):
        end_maintenance(engine, 'a'*32)
    end_maintenance(engine, owner)
    last = register(engine, 'child')
    finish(engine, last)


def test_crashed_process_stays_registered(db):
    engine, url = db
    ctx = multiprocessing.get_context('spawn')
    child = ctx.Process(target=_crash_after_register, args=(url,))
    child.start()
    child.join(20)
    assert child.exitcode == 0
    with pytest.raises(CoordinationBusy):
        begin_maintenance(engine)
    with engine.connect() as conn:
        rows = conn.execute(text('SELECT role FROM us_recovery_participants')).scalars().all()
    assert rows == ['watcher']


def test_crashed_maintenance_stays_blocking(db):
    engine, url = db
    ctx = multiprocessing.get_context('spawn')
    child = ctx.Process(target=_crash_after_maintenance, args=(url,))
    child.start()
    child.join(20)
    assert child.exitcode == 0
    with pytest.raises(CoordinationBusy):
        register(engine, 'child')
    with pytest.raises(CoordinationBusy):
        begin_maintenance(engine)


def test_emergency_is_recorded_and_invalidates_active_maintenance(db):
    engine, _ = db
    owner = begin_maintenance(engine)
    emergency = register_emergency(engine)
    with engine.connect() as conn:
        state = conn.execute(text('''SELECT maintenance_id,maintenance_invalidated,emergency_generation
            FROM us_recovery_coordination WHERE scope='us_paper' ''')).mappings().one()
    assert state['maintenance_id'] == owner
    assert state['maintenance_invalidated'] == 1
    assert state['emergency_generation'] == 1
    finish(engine, emergency)
    with pytest.raises(CoordinationBusy):
        end_maintenance(engine, owner)
    with pytest.raises(CoordinationBusy):
        register(engine, 'child')


def test_observation_is_atomic_and_never_changes_original_row(db):
    engine, _ = db
    with engine.connect() as conn:
        conn.execute(text('''CREATE TEMPORARY TABLE pit_collection_runs (
            id BIGINT PRIMARY KEY, run_id VARCHAR(64), batch_name VARCHAR(64), provider VARCHAR(255),
            status VARCHAR(24), started_at DATETIME(6), finished_at DATETIME(6), requested_count INT,
            received_count INT, persisted_count INT, empty_count INT, failed_count INT, warning_count INT,
            schema_hash VARCHAR(64), error_message TEXT, details_json LONGTEXT, created_at TIMESTAMP) ENGINE=InnoDB'''))
        conn.execute(text('''INSERT INTO pit_collection_runs VALUES
            (1, :run, 'us_pipeline', 'paper', 'RUNNING', '2026-12-17 01:50:39', NULL,
            0, 0, 0, 0, 0, 0, NULL, NULL, NULL, '2026-12-17 01:50:40')'''), {'run': RUN_ID})
        conn.commit()
        plan = b'{"trade_date":"2026-12-16"}'
        with conn.begin():
            observation_id = store_observation(conn, plan, operator='test only')
        with conn.begin():
            row = conn.execute(text('SELECT * FROM pit_collection_runs')).mappings().one()
            stored = conn.execute(text('''SELECT evidence_json FROM us_interrupted_run_observations
                WHERE observation_id=:id'''), {'id': observation_id}).scalar_one()
            assert matches_initial_state(json.loads(stored), row, plan)
            assert (row['status'], row['finished_at']) == ('RUNNING', None)
        tx = conn.begin()
        store_observation(conn, plan, operator='test rollback')
        tx.rollback()
        with conn.begin():
            assert conn.execute(text('SELECT COUNT(*) FROM us_interrupted_run_observations')).scalar_one() == 1
        conn.execute(text('ALTER TABLE pit_collection_runs ADD COLUMN unexpected TEXT'))
        conn.commit()
        with pytest.raises(ValueError, match='schema'):
            with conn.begin():
                store_observation(conn, plan, operator='schema drift')


def test_emergency_racing_maintenance_never_goes_unrecorded(db):
    engine, url = db
    ctx = multiprocessing.get_context('spawn')
    ready, output, start = ctx.Queue(), ctx.Queue(), ctx.Event()
    processes = [ctx.Process(target=_race, args=(url, ready, start, output, role))
                 for role in ('emergency', 'maintenance')]
    for process in processes:
        process.start()
    assert {ready.get(timeout=20), ready.get(timeout=20)} == {'emergency', 'maintenance'}
    start.set()
    results = [output.get(timeout=20), output.get(timeout=20)]
    for process in processes:
        process.join(20)
        assert process.exitcode == 0
    assert next(item[1] for item in results if item[0] == 'emergency') == 'ok'
    with engine.connect() as conn:
        state = conn.execute(text('''SELECT maintenance_id,maintenance_invalidated,emergency_generation
            FROM us_recovery_coordination WHERE scope='us_paper' ''')).mappings().one()
    assert state['emergency_generation'] == 1
    maintenance_status = next(item[1] for item in results if item[0] == 'maintenance')
    if maintenance_status == 'ok':
        assert state['maintenance_invalidated'] == 1
    else:
        assert maintenance_status == 'busy' and state['maintenance_id'] is None


def test_disconnected_emergency_exposes_remaining_coverage_gap(db):
    engine, raw_url = db
    owner = begin_maintenance(engine)
    unavailable = create_engine(make_url(raw_url).set(port=1, query={'connect_timeout': '1'}))
    broker_calls = []
    try:
        with pytest.raises(SQLAlchemyError):
            register_emergency(unavailable)
        # A simulated protection still acts when its SQL connection is down.
        broker_calls.append('protect')
    finally:
        unavailable.dispose()
    with engine.connect() as conn:
        state = conn.execute(text('''SELECT maintenance_id,maintenance_invalidated,emergency_generation
            FROM us_recovery_coordination WHERE scope='us_paper' ''')).mappings().one()
    assert broker_calls == ['protect']
    assert state['maintenance_id'] == owner
    assert state['maintenance_invalidated'] == 0 and state['emergency_generation'] == 0


def test_registration_and_maintenance_are_atomic_across_processes(db):
    engine, url = db
    ctx = multiprocessing.get_context('spawn')
    ready, output, start = ctx.Queue(), ctx.Queue(), ctx.Event()
    processes = [ctx.Process(target=_race, args=(url, ready, start, output, role))
                 for role in ('participant', 'maintenance')]
    for process in processes:
        process.start()
    assert {ready.get(timeout=20), ready.get(timeout=20)} == {'participant', 'maintenance'}
    start.set()
    results = [output.get(timeout=20), output.get(timeout=20)]
    for process in processes:
        process.join(20)
        assert process.exitcode == 0
    assert sorted(result[1] for result in results) == ['busy', 'ok']
    role, _, token = next(result for result in results if result[1] == 'ok')
    if role == 'participant':
        finish(engine, token)
    else:
        end_maintenance(engine, token)
