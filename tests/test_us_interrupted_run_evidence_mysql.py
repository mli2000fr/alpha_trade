"""Optional isolated MariaDB/MySQL round-trip; no permanent tables are created."""

import os
from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from service.forward_pit.us_interrupted_run_evidence import matches_initial_state, prepare
from service.forward_pit.us_pipeline_recovery_inspect import RUN_ID


@pytest.mark.skipif(not os.environ.get('US_EVIDENCE_TEST_MYSQL_URL'), reason='isolated MySQL not configured')
def test_mysql_temporary_row_roundtrip_and_rollback():
    url = make_url(os.environ['US_EVIDENCE_TEST_MYSQL_URL'])
    if (url.get_backend_name() not in ('mysql', 'mariadb')
            or url.host not in ('127.0.0.1', 'localhost')
            or url.database != 'copilot_evidence_test'):
        raise ValueError('Dedicated local test database required')
    engine = create_engine(url)
    try:
        with engine.connect() as conn:
            conn.execute(text('''CREATE TEMPORARY TABLE evidence_only (
                id BIGINT PRIMARY KEY, run_id VARCHAR(64), batch_name VARCHAR(64), provider VARCHAR(255),
                status VARCHAR(24), started_at DATETIME(6), finished_at DATETIME(6), requested_count INT,
                received_count INT, persisted_count INT, empty_count INT, failed_count INT, warning_count INT,
                schema_hash VARCHAR(64), error_message TEXT, details_json LONGTEXT, created_at TIMESTAMP) ENGINE=InnoDB'''))
            conn.execute(text('''INSERT INTO evidence_only VALUES
                (1, :run, 'us_pipeline', 'paper', 'RUNNING', '2026-12-17 01:50:39', NULL,
                0, 0, 0, 0, 0, 0, NULL, NULL, NULL, '2026-12-17 01:50:40')'''), {'run': RUN_ID})
            conn.commit()
            row = conn.execute(text('SELECT * FROM evidence_only')).mappings().one()
            conn.commit()
            plan = b'{"trade_date":"2026-12-16"}'
            evidence = prepare(row, plan, operator='test only', observed_at=datetime.now(UTC))
            assert matches_initial_state(evidence, row, plan)
            tx = conn.begin()
            conn.execute(text("UPDATE evidence_only SET status='FAILED'"))
            changed = conn.execute(text('SELECT * FROM evidence_only')).mappings().one()
            assert not matches_initial_state(evidence, changed, plan)
            tx.rollback()
            original = conn.execute(text('SELECT * FROM evidence_only')).mappings().one()
            assert matches_initial_state(evidence, original, plan)
    finally:
        engine.dispose()
