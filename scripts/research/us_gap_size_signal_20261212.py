"""Separate predictive check on all P2 signals before any allocation or portfolio selection."""
from scripts.research.us_gap_size_20261212 import OUT, INPUTS, prepare, BASE, pd, np


def block_interval(t,cal):
    """Whole dates together, including dates with zero signals. Group 1 minus group 0."""
    data = t.assign(n=1).groupby(['entry','high_risk'])[['gap','n']].sum().unstack()
    matrix = data.reindex(index=cal,fill_value=0).fillna(0).to_numpy(float)
    assert data.columns.tolist()==[('gap',False),('gap',True),('n',False),('n',True)]
    rng=np.random.default_rng(20261212)
    chunks=[]
    n=len(cal)
    for _ in range(50):
        indexes=(rng.integers(n,size=(100,(n+21)//22,1))+np.arange(22))%n
        x=matrix[indexes.reshape(100,-1)[:,:n]].sum(axis=1)
        chunks.extend(100*(x[:,1]/x[:,3]-x[:,0]/x[:,2]))
    return np.quantile(chunks,[.025,.975])


def analyze(profile):
    f=prepare(profile)
    op,lo=[pd.read_parquet(INPUTS/(x+'.parquet')) for x in ('open','low')]
    f['high_risk']=f.individual.lt(1)
    # Require the full 10-session path for both groups. H11 is outside the stop window.
    recent=f.entry>op.index[-10]
    x=f[~recent].copy()
    i=op.index.get_indexer(x.entry)
    j=op.columns.get_indexer(x.symbol)
    assert min(i)>=0 and min(j)>=0
    prices,lows=[a.values[i[:,None]+np.arange(10),j[:,None]] for a in (op,lo)]
    ok=((prices>0)&(lows>0)).all(axis=1)
    stop=.95*prices[:,0]
    touches=lows<=stop[:,None]
    hit=touches.any(axis=1)
    first_open=prices[np.arange(len(x)),touches.argmax(axis=1)]
    x['hit']=hit
    x['gap']=hit&(first_open<stop)
    x['extra_bp']=np.where(x.gap,10000*(stop-first_open)/prices[:,0],0.)
    x['year']=x.entry.dt.year
    x=x[ok].copy()
    x.to_csv(OUT/f'{profile}-signals.csv',index=False)
    lower,upper=block_interval(x,op.index[(op.index>='2021-01-01')&(op.index<=op.index[-10])])
    print(profile,len(f),'unmatured',recent.sum(),'incomplete',sum(~ok),'gap difference interval (pp)',lower,upper)
    out=[]
    for y,sub in [('total',x),*x.groupby('year')]:
        for group,g in sub.groupby('high_risk'):
            out.append(dict(profile=profile,period=y,reduced=group,signals=len(g),symbols=g.symbol.nunique(),
                stopped=int(g.hit.sum()),gap=int(g.gap.sum()),gap_pct=100*g.gap.mean(),stop_pct=100*g.hit.mean(),
                excess_bp=g.extra_bp.mean(),interval_diff_low=lower if y=='total' else np.nan,
                interval_diff_high=upper if y=='total' else np.nan))
    return out


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    frame=pd.DataFrame([row for profile in BASE for row in analyze(profile)])
    frame.to_csv(OUT/'signal_rates.csv',index=False)
    print(frame[frame.period=='total'].round(3).to_string(index=False))
    print(frame.pivot(index='period',columns=['profile','reduced'],values='gap_pct').round(2))
