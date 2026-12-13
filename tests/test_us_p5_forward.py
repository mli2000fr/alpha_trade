from datetime import datetime, UTC, timedelta
from types import SimpleNamespace
import numpy as np
import pytest
from scripts.research import us_p5_forward as p5
from scripts.research.us_p5_book import Book, priority, sizes

OPEN = datetime(2026,12,10,14,30,tzinfo=UTC)
SESSION = SimpleNamespace(session_date=OPEN.date(),open_at_utc=OPEN,close_at_utc=OPEN+timedelta(minutes=10))


def test_after_open_never_rebuild(tmp_path,monkeypatch):
    def forbidden(*args):
        raise AssertionError('late signal reconstruction')
    monkeypatch.setattr(p5.inputs,'prepare',forbidden)
    monkeypatch.setattr(p5,'freeze',lambda path, payload:payload)
    prev=SimpleNamespace(close_at_utc=OPEN-timedelta(days=1))
    result=p5.prep(tmp_path,prev,SESSION,None,[],None,False)
    assert result['status']=='NO_PREOPEN_SNAPSHOT' and not result['ranking']


def test_horizon_and_whole_shares():
    b=Book('P1-A')
    for day in range(11):
        prices={'A':100.}
        tape={'A':np.array([[100.,99.,100.]])}
        b.settle(OPEN.date()+timedelta(days=day),day,prices,tape,1,[],{'A':.18})
    assert b.closed==1 and not b.held
    assert b.orders[0]['qty']==7 and b.orders[1]['reason']=='HORIZON_OPEN'
    assert b.nav==pytest.approx(4000-700*.0008*2)


def test_opening_gap_and_no_reentry():
    b=Book('T3')
    for i,p in enumerate((100.,89.)):
        b.settle(OPEN.date()+timedelta(days=i),i,{'A':p},{'A':np.array([[p,p,p]])},1,[],{'A':.2})
    assert len(b.orders)==2 and b.orders[-1]['price']==89 and b.stops==1


def test_sizing_and_t3():
    assert sizes([.2,.3],[(.1,.2)]*60)=={'T3':1.,'P1-A':.7,'P1-B':.5}
    assert sizes([.2,.3],[])['P1-A']==.75
    assert priority(['X','Y'],{'X':.03,'Y':.01},{'X':[-.1]*60,'Y':[-.01]*60},{})==['Y','X']


def test_missing_open_not_replaced():
    bar=dict(t=OPEN.isoformat(),o=100,l=99,h=105,c=104,v=15)
    data={'bars':{'SPY':[bar],'A':[dict(bar,t=(OPEN+timedelta(minutes=5)).isoformat())]}}
    n,tape,missing=p5.inputs.quote_grid(SESSION,data,set())
    assert n==2 and 'A' not in tape and missing['A']==1
    assert np.isnan(tape['SPY'][1,1]) and tape['SPY'][1,2]==104
    with pytest.raises(ValueError):
        p5.inputs.quote_grid(SESSION,data,{'A'})


def test_control_signal_cannot_be_used_in_forward(tmp_path):
    p5.save(tmp_path/'2026-12-10.signal.json',
            dict(day='2026-12-10',control=True,status='FROZEN',at=OPEN.isoformat()))
    with pytest.raises(ValueError):
        p5.prep(tmp_path,None,SESSION,None,[],None,False)

