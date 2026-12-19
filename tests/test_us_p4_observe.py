from datetime import datetime, timedelta, UTC
import hashlib
import json
import os
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research import us_p4_observe as watch

OPEN = datetime(2026,12,14,14,30,tzinfo=UTC)
SESSION = SimpleNamespace(session_date=OPEN.date(),open_at_utc=OPEN)
PREV = SimpleNamespace(session_date=datetime(2026,12,11).date(),
                       close_at_utc=datetime(2026,12,11,21,tzinfo=UTC))


def selection(folder, when):
    path = folder / 'q051-test'
    path.mkdir()
    frame = path/'selection.parquet'
    pd.DataFrame(dict(symbol=['AB','CD'],selected_before_llm=[True,False],
                      selected=[False,False],long_rank=[1,2])).to_parquet(frame)
    doc = dict(status='COMPLETED', trade_date=str(PREV.session_date), cutoff=when.isoformat(),
               strategy_profile='q051_b_witness_v1',batch_id='model',run_id=path.name,
               selection_sha256=hashlib.sha256(frame.read_bytes()).hexdigest())
    report = path/'selection.json'
    watch.save(report,doc)
    watch.save(path/'seal.json',dict(report_sha256=hashlib.sha256(report.read_bytes()).hexdigest()))
    for item in path.iterdir():
        os.utime(item, (when.timestamp(),when.timestamp()))
    return path


def test_window_first_ask():
    def q(delay,ask):
        return dict(t=(OPEN+timedelta(seconds=delay)).isoformat(),ap=ask,bp=20,bs=10,**{'as':5})
    a = watch.first_quote([q(-1,21),q(0,19),q(.5,22),q(1,21)],OPEN)
    assert a['ask']==22 and a['lag_ms']==500
    assert watch.first_quote([q(5,22)],OPEN) is None


def test_seal_cutoff(tmp_path):
    p=selection(tmp_path,OPEN-timedelta(minutes=2))
    assert watch.candidates(tmp_path,PREV,OPEN)['symbols']==['AB']
    seal=p/'seal.json'
    os.utime(seal,(OPEN.timestamp(),OPEN.timestamp()))
    assert watch.candidates(tmp_path,PREV,OPEN) is None
    seal.write_text('{}')
    os.utime(seal,(OPEN.timestamp()-30,OPEN.timestamp()-30))
    with pytest.raises(ValueError):
        watch.candidates(tmp_path,PREV,OPEN)


def test_partial_recovery_and_no_replay(tmp_path):
    selection(tmp_path,OPEN-timedelta(hours=2))
    calls=[]
    def fetch(symbol,t):
        calls.append(t)
        if len(calls)==2:
            raise TimeoutError
        return dict(ask=100 if t==OPEN else 99)
    with pytest.raises(TimeoutError):
        watch.observe(tmp_path,PREV,SESSION,fetch,tmp_path)
    assert watch.report(tmp_path)['paired']==0
    for _ in range(2):
        watch.observe(tmp_path,PREV,SESSION,fetch,tmp_path)
    assert calls==[OPEN,OPEN+timedelta(minutes=15),OPEN+timedelta(minutes=15)]
    result=watch.report(tmp_path)
    assert result['paired']==result['cheaper']==1
    assert result['mean_bps']==pytest.approx(-100)


def test_missing_is_not_zero(tmp_path):
    selection(tmp_path,OPEN-timedelta(hours=2))
    watch.observe(tmp_path,PREV,SESSION,lambda s,t:None,tmp_path)
    summary=watch.report(tmp_path)
    assert summary['paired']==0 and 'mean_bps' not in summary
    assert summary['sessions'][str(SESSION.session_date)]=='MISSING_QUOTES'

