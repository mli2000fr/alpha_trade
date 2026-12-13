"""Audit opening print coverage on the frozen B tapes."""
from scripts.research import us_t3_p1_risk_20261213 as p1
from scripts.research.us_capital_stability_20261213 import pd,np,STEP,Path,digest,atomic_json
st=p1.st
OUT=Path('artifacts/research/us_t3_p4_execution/20261213-v1')
INP=p1.OUT/'supplement/inputs.parquet'
def load():
    p1.read_inputs()
    v=p1.json.loads((p1.OUT/'supplement/validated.json').read_text())
    assert digest(INP)==v['hashes']['inputs.parquet']
    return pd.read_parquet(INP)
def audit():
    OUT.mkdir(exist_ok=True,parents=True)
    tape=st.p3.driver.archive.Tape('B')
    m=st.market()
    low=pd.read_parquet(st.replay.DATA/'low.parquet')
    records=[]
    raw=[]
    for row in load().itertuples():
        day,i,stamp,n,data,_,_,_,prices,_=m.days[row.session]
        s=row.symbol
        assert day==row.day.date()
        fb,x=data[s]
        op=prices[s]
        daily_low=low.at[row.day,s]
        reason='full'
        if fb:
            b=tape.day(day).get(s)
            x=np.full((n,3),np.nan)
            reason='absent'
            if b is not None and len(b):
                reason='partial'
                ts=pd.DatetimeIndex(pd.to_datetime(b.timestamp,utc=True))
                clock=pd.date_range(stamp,periods=n,freq=STEP)
                idx=clock.get_indexer(ts)
                o,l,h,c,v=b[['open','low','high','close','volume']].to_numpy(float).T
                valid=(np.isfinite([o,l,h,c,v]).all(axis=0)&(np.minimum.reduce([o,l,h,c,v])>0)
                       &(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&~ts.duplicated(keep=False)&(idx>=0))
                x[idx[valid]]=np.column_stack([o,l,c])[valid]
                if not np.isfinite(x[0,0]):reason='no_open'
                elif abs(op/x[0,0]-1)>.01+1.e-12:reason='opening_mismatch'
        records.append(dict(day=day,session=row.session,symbol=s,n=n,reason=reason,offset=sum(map(len,raw)),
            op=op,daily_low=daily_low,o0=x[0,0],o5=x[1,0],o15=x[3,0],observed=int(np.isfinite(x[:,0]).sum()),
            low=np.nanmin(x[:,1]) if np.isfinite(x[:,1]).any() else np.nan,
            complete_tail=np.isfinite(x[1:,0]).all()))
        raw.append(x)
    a=pd.DataFrame(records)
    a.to_csv(OUT/'coverage.csv',index=False)
    np.save(OUT/'entry.npy',np.concatenate(raw),allow_pickle=False)
    atomic_json(OUT/'sources.json',dict(script=digest(__file__),targets=digest(INP),cache=digest(st.replay.OUT/'cache.json'),
               coverage=digest(OUT/'coverage.csv'),bars=digest(OUT/'entry.npy')))
    print(a.groupby('reason').agg(n=('op','size'),at5=('o5','count'),at15=('o15','count'),all_tail=('complete_tail','sum')).to_string())
    print(a.groupby('reason')['observed'].describe().to_string())
if __name__=='__main__':audit()

