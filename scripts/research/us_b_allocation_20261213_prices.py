"""Only cached, verified research tapes. No network or broker."""
from scripts.research.us_b_marginal_capital_20261213 import folder,p3,digest,atomic_json
from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path('artifacts/research/us_b_allocation/20261213-v1')
DATA=p3.PRICES.parent

def prepare():
    OUT.mkdir(exist_ok=True,parents=True)
    tape=p3.driver.archive.Tape('B')
    slate=p3.load_expectations()
    frame=pd.read_parquet(folder(4000,'T0')/'curve.parquet')
    daily=[pd.read_parquet(DATA/(k+'.parquet')) for k in ('open','low','high','close')]
    dt=daily[0].index
    lookup={d:set(g.symbol) for d,g in slate.groupby('trade_date')}
    prices=np.stack([x.to_numpy(dtype=float) for x in daily],axis=2)
    cols={s:i for i,s in enumerate(daily[0].columns)}
    assert all(x.index.equals(dt) and x.columns.equals(daily[0].columns) for x in daily)
    entries=[]
    series=[]
    for j,(day,r) in enumerate(frame.groupby(frame.timestamp.dt.date)):
        idx=dt.get_loc(pd.Timestamp(day))
        required=set().union(*(lookup.get(t,set()) for t in dt[idx-11:idx]))
        times=pd.DatetimeIndex(r.timestamp)-pd.Timedelta(minutes=5)
        groups=tape.day(day)
        for s in sorted(required):
            g=groups.get(s)
            op,lo,hi,cl=prices[idx,cols[s]]
            fallback=True
            if g is not None and len(g)==len(times):
                if not g.timestamp.is_monotonic_increasing:g=g.sort_values('timestamp')
                x=g[['open','low','high','close','volume']].to_numpy(dtype=float)
                o,l,h,c,v=x.T
                fallback=not (np.isfinite(x).all() and (x>0).all() and
                    (l<=np.minimum(o,c)).all() and (h>=np.maximum(o,c)).all() and
                    abs(op/o[0]-1)<=.01+1e-12 and pd.DatetimeIndex(pd.to_datetime(g.timestamp,utc=True)).equals(times))
            if fallback:
                x=np.full((len(times),3),op)
                x[-1,1:]=[lo,cl] if 0<lo<=min(op,cl)<=max(op,cl)<=hi else [np.nan,np.nan]
            else:x=x[:,[0,1,3]]
            entries.append((j,s,fallback,len(x)))
            series.append(x)
        if j%200==0:print(j,day,len(series),flush=True)
    pd.DataFrame(entries,columns=['idx','symbol','fallback','size']).to_parquet(OUT/'index.parquet',index=False)
    np.save(OUT/'series.npy',np.concatenate(series))
    atomic_json(OUT/'cache.json',{str(f):digest(f) for f in [OUT/'index.parquet',OUT/'series.npy',Path(__file__),
        p3.SIGNALS,folder(4000,'T0')/'curve.parquet',DATA.parent/'tapes.json',*[DATA/(x+'.parquet') for x in ['actions','close','open','high','low']]]})
    print('cache OK',len(entries))

if __name__=='__main__':prepare()
