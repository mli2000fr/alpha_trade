"""Stress valuation only. Align intrabar lows, then daily lows on held inventory."""
from scripts.research import us_t3_pilot_dd30_20261213 as run
from scripts.research.us_t3_pilot_dd30_20261213 import pd, np, OUT, patch, st, digest, json

def audit(m,bu,tr,daily,curve,initial):
    opens={s:j for j,(_,_,s,*_) in enumerate(m.days)}
    dates={d:j for j,(d,*_) in enumerate(m.days)}
    exits={(s,t):dates[u.date()] for s,t,u in zip(tr.symbol,tr.entry_date,tr.exit_date)}
    val=curve.equity.to_numpy()
    idx=np.cumsum([0]+[d[3] for d in m.days])
    lows=val.copy()
    gross=np.zeros(len(daily))
    daily_lows=daily.equity.to_numpy(copy=True)
    for t,s,q in zip(bu.time,bu.symbol,bu.quantity):
        first=opens[t]
        last=exits.get((s,t),len(daily))
        # Exit day is handled separately below for intraday stops.
        for j in range(first,last):
            x=m.days[j][4][s][1]
            gross[j]+=q*x[-1,2]
            lows[idx[j]:idx[j+1]]-=q*(x[:,2]-x[:,1])
            daily_lows[j]-=q*(x[-1,2]-x[:,1].min())
    for s,u,q,why in zip(tr.symbol,tr.exit_date,tr.quantity,tr.exit_reason):
        if why=='HORIZON_OPEN':
            continue
        j=dates[u.date()]
        end=int((u-m.days[j][2])/st.STEP)-int(why=='STOP')
        assert 0<=end<m.days[j][3]
        x=m.days[j][4][s][1][:end]
        lows[idx[j]:idx[j]+end]-=q*(x[:,2]-x[:,1])
    np.testing.assert_allclose(gross,daily.gross,rtol=0,atol=1.e-7)
    assert np.isfinite(lows).all() and (lows<=val+1e-8).all()
    peak=np.maximum.accumulate(np.r_[initial,val])[:-1]
    normal=(val/np.maximum(peak,val)-1).min()
    bars=min(normal,(lows/peak-1).min())
    days=min(bars,(daily_lows/peak[idx[:-1]]-1).min())
    return dict(observed=normal*100,bar_low=bars*100,day_low=days*100)

def work(rows):
    m,guides,_=run.inputs()
    out=[]
    for rule,k,bp,ref in rows:
        with patch.object(st,'FEE',bp/10000):
            v,tr,bu,curve,daily,_=st.simulate(m,'T3',k,'mirror5',guides[rule])
        stats=audit(m,bu,tr,daily,curve,k)
        assert (pd.isna(ref) or abs(v['final']-ref)<1e-6) and abs(v['dd_pct']-stats['observed'])<1e-8
        out.append(dict(rule=rule,initial=k,fee_bp=bp,**stats,return_pct=v['return_pct'],
                        final=v['final'],control=pd.notna(ref)))
    return out

def main():
    ver=json.loads((OUT/'validated.json').read_text())
    assert all(digest(OUT/f)==h for f,h in ver['hashes'].items())
    r=pd.read_csv(OUT/'results.csv')
    s=r[r.rule.isin(['reference','fixed80','fixed75','fixed70'])]
    keys=['rule','initial','fee_bp']
    grid=pd.MultiIndex.from_product([s.rule.unique(),sorted(s.initial.unique()),run.FEE_BP],names=keys)
    jobs=list(s.set_index(keys).reindex(grid).reset_index()[keys+['final']].itertuples(index=False,name=None))
    with run.ProcessPoolExecutor(max_workers=3) as pool:
        a=pd.DataFrame([x for chunk in pool.map(work,[jobs[i::3] for i in range(3)]) for x in chunk])
    assert len(a)==588 and a.control.sum()==268
    path=OUT/'diagnostics'
    path.mkdir(exist_ok=True)
    a.to_csv(path/'lows.csv',index=False)
    st.atomic_json(path/'validation.json',dict(script=digest(__file__),main=digest(OUT/'validated.json'),
        checks=int(a.control.sum()),additional=int((~a.control).sum()),lows=digest(path/'lows.csv')))
    print(a.groupby(['fee_bp','rule'])[['observed','bar_low','day_low']].min().round(2).to_string())
    print(a[a.initial==4000].round(2).to_string(index=False))
if __name__=='__main__':
    main()

