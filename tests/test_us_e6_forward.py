import json
from datetime import UTC,date,datetime,timedelta
from types import SimpleNamespace
import os

import pandas as pd
import pytest

from scripts.research import us_e6_forward as e6


def session_pair():
    opening=datetime(2026,12,23,14,30,tzinfo=UTC)
    prev=SimpleNamespace(session_date=date(2026,12,22),close_at_utc=opening-timedelta(hours=17,minutes=30))
    session=SimpleNamespace(session_date=date(2026,12,23),open_at_utc=opening,close_at_utc=opening+timedelta(minutes=10))
    return prev,session


def test_freeze_sources_independently_and_never_reconstruct_late(tmp_path):
    p,s=session_pair()
    time=[s.open_at_utc-timedelta(hours=3)]
    def iv(session,now):
        return dict(status="FROZEN",names=["IV"],published=now.isoformat())
    def b(prev,session,now):
        return None
    def p2(prev,session,now,b29):
        return None
    rec=e6.capture_all(tmp_path,p,s,clock=lambda:time[0],b_loader=b,p_loader=p2,i_loader=iv)
    assert rec["iv"]["status"]=="FROZEN"
    assert rec["b29"] is None and rec["p2"] is None
    time[0]=s.open_at_utc+timedelta(seconds=1)
    def unexpected(*args):
        pytest.fail("No source queried after open")
    rec=e6.capture_all(tmp_path,p,s,clock=lambda:time[0],b_loader=unexpected,p_loader=unexpected,i_loader=unexpected)
    assert rec["b29"]["status"]=="NO_PREOPEN_SNAPSHOT" and rec["p2"]["status"]=="NO_PREOPEN_SNAPSHOT"
    assert rec["iv"]["names"]==["IV"]
    guide=e6.targets(rec,0)
    assert guide["FUSION-P2-P4-MIXED"]=={"IV":.2}


def test_async_loading_failure_does_not_block_other_source(tmp_path):
    p,s=session_pair()
    now=s.open_at_utc-timedelta(hours=2)
    def bad(*args):
        raise ValueError("unavailable")
    def iv(session,at):
        return dict(status="FROZEN",names=["IV"],published=at.isoformat())
    result=e6.capture_all(tmp_path,p,s,clock=lambda:now,b_loader=bad,p_loader=bad,i_loader=iv)
    assert result["b29"] is None and result["iv"]["names"]==["IV"]


def test_receipt_fingerprint_detects_changes(tmp_path):
    p,s=session_pair()
    now=s.open_at_utc-timedelta(hours=1)
    rec=e6.capture(tmp_path,p,s,"b29",lambda now:dict(status="FROZEN",names=["X"],published=now.isoformat()),clock=lambda:now)
    rec["names"]=["Y"]
    e6.source_path(tmp_path,s,"b29").write_text(json.dumps(rec))
    with pytest.raises(ValueError,match="Empreinte"):
        e6.read_receipt(tmp_path,s,"b29")


def test_crossing_open_during_source_load_marks_missing(tmp_path):
    p,s=session_pair()
    now=[s.open_at_utc-timedelta(seconds=1)]
    def loader(at):
        now[0]=s.open_at_utc
        return dict(status="FROZEN",names=["X"],published=at.isoformat())
    rec=e6.capture(tmp_path,p,s,"b29",loader,clock=lambda:now[0])
    assert rec["status"]=="NO_PREOPEN_SNAPSHOT"


def test_iv_rank_is_benchmark_and_abstention_score_retains_it(tmp_path):
    _,s=session_pair()
    day=str(s.session_date)
    path=tmp_path/"prospectif"/day
    path.mkdir(parents=True)
    cutoff=e6.long_data.morning_cutoff(pd.Timestamp(day)).tz_localize("UTC").to_pydatetime()
    created=cutoff+timedelta(minutes=5)
    report=dict(version="long-us-v1",mode="prospectif",session=day,
                cutoff_utc=cutoff.isoformat(),created_utc=created.isoformat(),status="ABSTENTION_SCORE",
                eligible=50,selected=0,coverage_iv={"x":50})
    (path/"manifest.json").write_text(json.dumps(report))
    pd.DataFrame(dict(symbol=[f"T{i}" for i in range(50)],dip_iv_rank=range(1,51))).to_csv(path/"scores.csv",index=False)
    modified=(created+timedelta(seconds=1)).timestamp()
    for f in path.iterdir():
        os.utime(f,(modified,modified))
    res=e6.load_iv(s,created+timedelta(minutes=5),tmp_path)
    assert res["status"]=="FROZEN" and res["names"]==[f"T{i}" for i in range(20)]


def test_fusion_uses_b29_weight_and_enforces_five_slots(tmp_path):
    p,s=session_pair()
    now=s.open_at_utc-timedelta(hours=1)
    payloads={
      "b29":dict(status="FROZEN",names=["A","B","C","D","E","F"],published=now.isoformat()),
      "p2":dict(status="FROZEN",weights=[["A",.12],["B",.16],["C",.14]],published=now.isoformat()),
      "iv":dict(status="FROZEN",names=["A","D","E","F","G"],published=now.isoformat())}
    records={k:e6.capture(tmp_path,p,s,k,lambda _now,v=v:v,clock=lambda:now) for k,v in payloads.items()}
    guide=e6.targets(records,1)["FUSION-P2-P4-MIXED"]
    assert guide["A"]==.12 and len(guide)==7
    def quote_fetch(session,symbols):
        times=pd.date_range(session.open_at_utc,session.close_at_utc,freq="5min",inclusive="left")
        bars={symbol:[dict(t=t.isoformat(),o=100.,h=101.,l=99.,c=100.,v=100) for t in times] for symbol in symbols}
        return dict(bars=bars,events=[])
    books=e6.books()
    last={}
    result=e6.settle(tmp_path,s,1,records,books,last,fetcher=quote_fetch)
    assert result["active_overlap"]==1
    assert len(books[e6.PRIMARY,8].held)<=5
    assert all(len(b.held)<=5 and b.nav>0 for b in books.values())
    assert len(books)==14
    assert books["B29-P2-P4-MIXED",8].held["A"]["qty"]==4


def test_block_on_missing_held_open_without_freezing_prices(tmp_path):
    p,s=session_pair()
    now=s.open_at_utc-timedelta(hours=1)
    recs={}
    for k in e6.SOURCES:
        recs[k]=e6.capture(tmp_path,p,s,k,lambda at:dict(status="EMPTY_SELECTION",names=[],weights=[],published=at.isoformat()),clock=lambda:now)
    accounts=e6.books()
    book=accounts["IV-E6",8]
    book.held["HELD"]=dict(index=0,entry=str(p.session_date),qty=2,price=100.,stop=95.,div=0.)
    def fetch(session,symbols):
        return dict(bars={s:[] for s in symbols},events=[])
    with pytest.raises(ValueError):
        e6.settle(tmp_path,s,1,recs,accounts,{"HELD":100.},fetcher=fetch)
    assert not (tmp_path/f"{s.session_date}.sip.json").exists()
