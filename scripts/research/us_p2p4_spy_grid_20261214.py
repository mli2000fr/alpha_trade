"""Offline P2 + P4 shadow follower. Replay actual fills with the corrected intraday tape."""
from itertools import product
import time
from datetime import date
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from backtesting.winner_pilot_book import Book, PilotSettings
from backtesting.winner_pilot_data import archive

OUT=Path('artifacts/research/us_p2p4_spy_dd/20261214-v1')
BASE=Path('artifacts/research/us_p2p4_intraday_repair/20261214-v1/after')
GRID=OUT.parent/'20261214-grid'
PARAMS={'témoin':(0,0,100)}
PARAMS.update({f'J{n}-E{diff}-T{pct}': (n,diff,pct)
               for n,diff,pct in product((10,20,40),(3,5,7),(25,50,75))})
RULES=list(PARAMS)

def factor(case,nav,spy):
    n,diff,pct=PARAMS[case]
    if n==0 or len(nav)<=n: return 1.
    ret=nav[-1]/nav[-1-n]-1
    market=spy[-1]/spy[-1-n]-1
    return pct/100 if ret<0 and ret<market-diff/100 else 1.

def drop(x): return 100*(x/np.maximum.accumulate(x)-1).min()

def main():
    start=time.monotonic()
    GRID.mkdir(exist_ok=True,parents=True)
    cfg=PilotSettings(sizing='P2-P4')
    args=SimpleNamespace(start_date=date(2021,1,1),end_date=date(2026,10,1))
    prices,_,sessions=archive(args,cfg)
    ref=pd.read_csv(OUT/'curves.csv',index_col=0,parse_dates=True)
    spy=ref.SPY.to_numpy()
    idx=ref.index
    assert list(idx[1:].date)==[s[0] for s in sessions]
    signals=pd.read_csv(BASE/'pilot-decisions.csv',float_precision='round_trip',keep_default_na=False,na_values={'target':[''],'coefficient':['']})
    signals=signals[signals.target.notna()].sort_values(['entry_date','priority'])
    assert (signals.trade_date<signals.entry_date).all()
    targets={d:dict(zip(g.symbol,g.target*g.coefficient)) for d,g in signals.groupby('entry_date')}
    books={(init,cost,case):Book('account',cfg,init,cost/1e4,.065) for init in (2000,4000,6000,8000,10000) for cost in (8,18) for case in RULES}
    nav={k:[k[0]] for k in books}
    multipliers={k:[] for k in books}
    for j,(day,i,stamp,n,reader,div) in enumerate(sessions):
        base=targets.get(str(day),{})
        names=set(base).union(*(book.held for book in books.values()))
        bars=reader(sorted(names))
        tape={s:bars[s][1] for s in names}
        px={s:float(prices.open[i,prices.cols[s]]) for s in names}
        for k,book in books.items():
            f=factor(k[2],nav[k],spy[:j+1])
            multipliers[k].append(f)
            book.settle(day,j,px,tape,n,div,{s:w*f for s,w in base.items()})
            nav[k].append(book.nav)
        if (j+1)%100==0 or j+1==len(sessions):
            print(j+1,day,round(time.monotonic()-start,1),flush=True)
    c=pd.DataFrame({s:nav[4000,8,s] for s in RULES},index=idx)
    assert np.allclose(c['témoin'],ref['P2 brut + P4'],rtol=0,atol=.000001),abs(c['témoin']-ref['P2 brut + P4']).max()
    c['SPY']=spy
    rows=[]
    for k,b in books.items():
        z=pd.Series(nav[k],index=idx)
        win,pp,pct=PARAMS[k[2]]
        ongoing=100*(z/z.cummax()-1)
        crisis_path=ongoing.loc['2024-10-01':'2025-06-30']
        rows.append(dict(window=win,gap_pp=pp,size_pct=pct,final=b.nav,initial=k[0],bp=k[1],case=k[2],ret=100*(z.iloc[-1]/k[0]-1),dd=drop(z),intra=100*b.dd,
            crisis_carry=crisis_path.min(),trough=str(crisis_path.idxmin().date()),
            peak=str(z.loc[:crisis_path.idxmin()].idxmax().date()),
            crisis=drop(z.loc['2024-10-01':'2025-06-30']),firsthalf=drop(z.loc['2024-12-31':'2025-06-30']),
            dd2022=drop(z.loc['2021-12-31':'2022-12-31']),recovery=100*(z.at['2025-06-30']/z.at['2025-04-08']-1),
            low_days=sum(t<1. for t in multipliers[k]),trades=b.closed,win=100*b.wins/b.closed,exposure=100*b.exposure/b.bars))
    results=pd.DataFrame(rows)
    assert len(books)==280 and len(sessions)==1443
    prev=pd.read_csv(OUT/'results.csv')
    for case,old in [('témoin','témoin'),('J20-E5-T50','retard20')]:
        cols=['ret','dd','intra','crisis','low_days','trades','exposure','win']
        a=results.loc[results.case==case].set_index(['initial','bp'])[cols].sort_index()
        b=prev.loc[prev.case==old].set_index(['initial','bp'])[cols].sort_index()
        assert a.index.equals(b.index) and np.allclose(a,b,rtol=0,atol=.000001)
    assert np.isfinite(results.select_dtypes('number')).all().all()
    results['objectives']=(results.ret>250)&(results.dd>-20)
    results['vs_spy']=results.crisis>=drop(ref.SPY.loc['2024-10-01':'2025-06-30'])
    results['vs_spy_carry']=results.crisis_carry>=(100*(ref.SPY/ref.SPY.cummax()-1)).loc['2024-10-01':'2025-06-30'].min()
    if (GRID/'results.csv').is_file():
        old=pd.read_csv(GRID/'results.csv')
        pd.testing.assert_frame_equal(old, results[old.columns], check_exact=False,atol=1.e-8,rtol=0.)
    results.to_csv(GRID/'results.csv',index=False)
    c.to_csv(GRID/'strategies.csv',index_label='date')
    pd.DataFrame({s:multipliers[4000,8,s] for s in RULES},index=idx[1:]).to_csv(GRID/'scales.csv',index_label='date')
    print('VALIDATED',len(books),round(time.monotonic()-start,1))
if __name__=='__main__': main()

