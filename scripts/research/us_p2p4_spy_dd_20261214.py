"""Offline P2 + P4 shadow follower. Replay actual fills with the corrected intraday tape."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from backtesting.winner_pilot_book import Book, PilotSettings
from backtesting.winner_pilot_data import archive

OUT=Path('artifacts/research/us_p2p4_spy_dd/20261214-v1')
BASE=Path('artifacts/research/us_p2p4_intraday_repair/20261214-v1/after')
RULES=['témoin','fixe85','retard20','écartDD','progressif','divergence']
def factor(case,nav,spy):
    if case=='témoin': return 1.
    if case=='fixe85': return .85
    if len(nav)<21: return 1.
    ret=nav[-1]/nav[-21]-1
    if case=='retard20':
        return .5 if ret<0 and ret<spy[-1]/spy[-21]-1-.05 else 1.
    # Post-hoc diagnostic: isolate the case where the market itself is up.
    if case=='divergence':
        market=spy[-1]/spy[-21]-1
        return .5 if ret<0<market and ret<market-.05 else 1.
    dd=1-nav[-1]/max(nav)
    if nav[-1]>=sum(nav[-20:])/20: return 1.
    if case=='écartDD':
        return .5 if dd>(1-spy[-1]/max(spy))+.05 else 1.
    if case=='progressif':
        return 1.-min(.5,max(0.,(dd-.05)*5))
    raise ValueError(case)

def drop(x): return 100*(x/np.maximum.accumulate(x)-1).min()

def main():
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
        if j%300==0:print(j,day,flush=True)
    c=pd.DataFrame({s:nav[4000,8,s] for s in RULES},index=idx)
    assert np.allclose(c['témoin'],ref['P2 brut + P4'],rtol=0,atol=.000001),abs(c['témoin']-ref['P2 brut + P4']).max()
    c['SPY']=spy
    rows=[]
    for k,b in books.items():
        z=pd.Series(nav[k],index=idx)
        rows.append(dict(initial=k[0],bp=k[1],case=k[2],ret=100*(z.iloc[-1]/k[0]-1),dd=drop(z),intra=100*b.dd,
            crisis=drop(z.loc['2024-10-01':'2025-06-30']),firsthalf=drop(z.loc['2024-12-31':'2025-06-30']),
            dd2022=drop(z.loc['2021-12-31':'2022-12-31']),recovery=100*(z.at['2025-06-30']/z.at['2025-04-08']-1),
            low_days=sum(t<1. for t in multipliers[k]),trades=b.closed,win=100*b.wins/b.closed,exposure=100*b.exposure/b.bars))
    results=pd.DataFrame(rows)
    print(results.loc[(results.initial==4000)&(results.bp==8)].round(3).to_string(index=False))
    results.to_csv(OUT/'results.csv',index=False)
    c.to_csv(OUT/'strategies.csv')
    pd.DataFrame({s:multipliers[4000,8,s] for s in RULES},index=idx[1:]).to_csv(OUT/'scales.csv')
if __name__=='__main__': main()

