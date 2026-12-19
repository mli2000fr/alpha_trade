"""Opt-in InnoDB tests on an explicitly identified disposable local datadir."""
import multiprocessing
import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from service.forward_pit.us_recovery_coordination import (
    CoordinationBusy, begin_maintenance, end_maintenance, finish, register,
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
        token = register(engine, 'child') if role == 'participant' else begin_maintenance(engine)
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
        conn.execute(text("UPDATE us_recovery_coordination SET maintenance_id=NULL WHERE scope='us_paper'"))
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
