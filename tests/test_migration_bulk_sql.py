from io import BytesIO
import gzip

import pytest

from service.migration.bulk_sql import BEGIN_BATCH, END_BATCH, MAX_LINE, grouped_lines, pump
from service.migration.mysql import MySQL
from service.migration.tracking import Progress

HEADER = b'LOCK TABLES \x60bars\x60 WRITE;\n/*!40000 ALTER TABLE \x60bars\x60 DISABLE KEYS */;\n'
ROW = b"INSERT INTO \x60bars\x60 VALUES (1,'a; COMMIT;'),(2,'xyz');\n"
END = b'/*!40000 ALTER TABLE \x60bars\x60 ENABLE KEYS */;\nUNLOCK TABLES;\n'


def rewrite(raw):
    chunks = list(grouped_lines(BytesIO(raw)))
    assert b''.join(data for data,n in chunks if n) == raw
    assert sum(n for _,n in chunks) == len(raw)
    return b''.join(data for data,n in chunks)


def test_native_lock_block_preserved_and_transaction_boundaries(monkeypatch):
    from service.migration import bulk_sql
    monkeypatch.setattr(bulk_sql, 'MAX_STATEMENTS', 2)
    raw = HEADER+ROW*3+END
    expected = HEADER+BEGIN_BATCH+ROW*2+b'COMMIT;\n'+ROW+END_BATCH+END
    assert rewrite(raw)==expected
    assert rewrite(raw*2)==expected*2
    assert rewrite(raw.replace(b'\n',b'\r\n')).count(BEGIN_BATCH)==1
    monkeypatch.setattr(bulk_sql, 'MAX_BYTES',len(ROW)+5)
    assert rewrite(raw).count(b'COMMIT;\n')==3


def test_unknown_sql_and_trigger_payload_never_batched():
    raw = b'DELIMITER ;;\n'+HEADER+ROW+END+b'DELIMITER ;\n'
    assert rewrite(raw)==raw
    for sql in (ROW*10,HEADER+END,HEADER+ROW.replace(b'bars',b'other'),HEADER+ROW[:-1],
                HEADER.replace(b'WRITE',b'READ')+ROW+END):
        assert rewrite(sql)==sql
    assert rewrite(raw+HEADER+ROW+END).count(BEGIN_BATCH)==1


def test_huge_statement_never_rewritten_mid_line():
    huge = ROW[:-3]+b'a'*MAX_LINE+ROW+END
    assert rewrite(HEADER+ROW+huge)==HEADER+BEGIN_BATCH+ROW+END_BATCH+huge


def test_prefetch_order_count_and_cancellation():
    raw=HEADER+ROW*42000+END
    counts=[]
    target=BytesIO()
    pump(gzip.GzipFile(fileobj=BytesIO(gzip.compress(raw))),target,lambda:None,counts.append)
    assert target.getvalue()==rewrite(raw) and sum(counts)==len(raw)
    target=BytesIO()
    def cancel():
        raise InterruptedError()
    with pytest.raises(InterruptedError):
        pump(BytesIO(raw),target,cancel,counts.append)
    assert not target.getvalue()
    with pytest.raises(EOFError):
        pump(gzip.GzipFile(fileobj=BytesIO(gzip.compress(raw)[:-4])),BytesIO(),lambda:None,counts.append)


@pytest.mark.parametrize('counted',[False,True])
def test_row_validation_only_when_expected(counted):
    db=object.__new__(MySQL)
    called=[]
    def inspect(name,*,count_rows):
        called.append(count_rows)
        return dict(tables=[dict(name='t',rows=8) if count_rows else dict(name='t')],
                    objects={},event_definitions=[])
    db.inspect=inspect
    meta=dict(tables=[dict(name='t',rows=8) if counted else dict(name='t')],objects={})
    db.validate('alpha_trade',meta)
    assert called==[counted]
    if counted:
        meta['tables'][0]['rows']=9
    else:
        meta['objects']['unexpected']=1
    with pytest.raises(ValueError):
        db.validate('alpha_trade',meta)


def test_sql_tracking_progress(tmp_path):
    p=Progress(tmp_path,'restore')
    p.update('DATABASE_REPLACEMENT',database='alpha_trade',completed=0,total=3,processed_bytes=0,total_bytes=100)
    start=p.state['percent']
    p.update(processed_bytes=50)
    middle=p.state['percent']
    p.update(completed=1,total_bytes=None)
    assert start<middle<p.state['percent']<78

