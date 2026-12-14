"""Cross-profile sensitivity to ties. No optimisation by seed."""
from concurrent.futures import ProcessPoolExecutor
from scripts.research.us_pilot_cross_20261214 import OUT,pd,p4,runner


def worker(ids):
    m=runner.load_market()
    sig=p4.read('signals')
    flags=pd.read_parquet(p4.OUT/'cohorts.parquet',columns=['session','symbol','stock'])
    rows=[]
    for seed in ids:
        g=runner.pilot(m,sig,True,tie_seed=seed).merge(flags,on=['session','symbol'],how='left',validate='1:1')
        assert g.stock.notna().all()
        multiplier=1-.5*g.stock
        for profile,value in [('T3+rank',1.),('P1A+rank+size',g.joint),
                              ('P1A+rank+size+P4',g.joint*multiplier),('P1B+rank+P4',g.blend75*multiplier)]:
            targets=runner.guide(m,g.assign(a=value),False)
            v,_,_,_,daily,_=runner.st.simulate(m,'T3',4000,'mirror5',targets)
            recent=daily.loc[pd.to_datetime(daily.date).dt.year==2025,'equity'].iloc[-1]
            rows.append(dict(name=profile,seed=seed,ret=v['return_pct'],dd=v['dd_pct'],y2026=100*(v['final']/recent-1)))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        x=pd.DataFrame(sum(pool.map(worker,[range(12),range(12,24)]),[]))
    ref=pd.read_csv(p4.BASE/'tie-sensitivity.csv').sort_values('seed')
    t=x.loc[x.name=='P1A+rank+size'].sort_values('seed')
    assert len(x)==96 and abs(t.ret.values-ref.return_pct.values).max()<1.e-6
    x.to_csv(OUT/'ties.csv',index=False)
    print(x.groupby('name').agg(median_ret=('ret','median'),min_ret=('ret','min'),max_ret=('ret','max'),
          dd=('dd','median'),worst=('dd','min'),recent=('y2026','median')).round(2).to_string())
