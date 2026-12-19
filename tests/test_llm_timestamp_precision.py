from datetime import timedelta

import pytest
from sqlalchemy.dialects import mysql

from service.llm_directional import repository, runner
from tests.test_llm_directional_filter import isolated, analyze, response, NOW


def test_mysql_schema_preserves_microseconds_for_all_analysis_timestamps():
    for table in repository.metadata.tables.values():
        for column in table.columns:
            if column.name.endswith('_at'):
                assert column.type.compile(dialect=mysql.dialect()) == 'DATETIME(6)'


def test_immediate_qualification_keeps_microseconds_without_future_tolerance(isolated, monkeypatch):
    finished=NOW.replace(microsecond=800000)
    monkeypatch.setattr(repository,'utcnow',lambda:finished)
    monkeypatch.setattr(runner,'utcnow',lambda:finished)
    analyze(isolated,lambda request:response(__import__('json').loads(request['input'])['symbol']))
    run,_=runner.qualified_selection(isolated,'test-run',NOW.date(),'default',now=finished+timedelta(microseconds=1))
    assert run['completed_at']==finished
    with pytest.raises(ValueError,match='futur'):
        runner.qualified_selection(isolated,'test-run',NOW.date(),'default',now=finished-timedelta(microseconds=1))
    with pytest.raises(ValueError,match='expirée'):
        runner.qualified_selection(isolated,'test-run',NOW.date(),'default',now=finished+timedelta(hours=25))
