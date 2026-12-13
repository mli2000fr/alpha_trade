"""P3 sizing using only time-qualified archived forecasts. Research only."""
from scripts.research import us_t3_p1_risk_20261213 as p1
from scripts.research.us_t3_p1_risk_20261213 import (
    pd,np,st,Path,atomic_json,digest,json,ProcessPoolExecutor,CAPS,MAIN,FEES,patch)
P=st.p3
OUT=Path('artifacts/research/us_t3_p3_confidence/20261213-v1')
S=P.PRICES.parent/'signals-B.parquet'
INP=p1.OUT/'supplement/inputs.parquet'
KEYS=('long_probability','long_auc','ev')
SCORES=('long','auc','ev','combined')
BASE=('reference','fixed85','low20_85')
RULES=BASE+tuple(p+'_'+s for p in ('T3','P1A') for s in SCORES)
def percentiles(idx,values):
    out=[]
    for j,x in zip(idx,values):
        h=values[(idx<j)&(idx>=j-252)]
        n=np.isfinite(h).sum(axis=0)
        q=((h<x).sum(axis=0)+.5*(h==x).sum(axis=0))/np.maximum(n,1)
        out.append(np.where((n>=60)&np.isfinite(x),q,.5))
    return np.array(out)

def prepare():
    p1.read_inputs()
    for folder in (p1.OUT,p1.OUT/'supplement'):
        v=json.loads((folder/'validated.json').read_text())
        assert all(digest(folder/f)==h for f,h in v['hashes'].items())
    spec=dict(script=digest(__file__),engine=st.PLAN,worker=digest(p1.__file__),scores=digest(S),
         ev=digest(P.SIGNALS),targets=digest(INP),rules=RULES,capitals=CAPS,main=MAIN,fees=FEES,
         primary='equal mean of pre-entry percentiles, past 252 sessions, at least 60 prior pilot decisions, neutral otherwise',
         target='median cumulative return >220%, median win rate >36%, every intraday DD >-30%, examine stress costs',
         T3='0.85 +/- 0.15 vs fixed85',P1A='P1A +/- 0.10 capped at full pilot size')
    OUT.mkdir(exist_ok=True,parents=True)
    if (OUT/'plan.json').exists():
        assert json.loads((OUT/'plan.json').read_text())==json.loads(json.dumps(spec))
    else:
        atomic_json(OUT/'plan.json',spec)
    s=pd.read_parquet(S)
    x=P.load_expectations()
    join=['trade_date','symbol','entry_year']
    a=s.merge(x[join+['long_probability','ev']],on=join,validate='one_to_one',suffixes=('','_ev'))
    assert len(a)==10492 and a.long_probability.eq(a.long_probability_ev).all()
    assert a.long_auc_source.eq('calibration').all() and a.long_model_sha256.eq(a.long_auc_model_sha256).all()
    for c in ('model_available_date','long_auc_available_date'):
        assert (pd.to_datetime(a[c])<=a.trade_date).all()
    g=pd.read_parquet(INP).merge(a[['trade_date','symbol','entry_year','long_auc_available_date',*KEYS]],
            left_on=['last_price_day','symbol'],right_on=['trade_date','symbol'],validate='one_to_one',sort=False)
    assert len(g)==1066 and g.session.is_monotonic_increasing and (g.trade_date<g.day).all()
    assert (g.day.dt.year==g.entry_year).all() and g.ev.isna().sum()==11
    idx=g.session.to_numpy()
    values=g[list(KEYS)].to_numpy()
    q=percentiles(idx,values)
    for n in (0,61,250,475,803,1065):
        changed=values.copy()
        changed[idx>idx[n]]=1.e5
        np.testing.assert_array_equal(percentiles(idx,changed)[:n+1],q[:n+1])
    q=np.column_stack([q,q.mean(axis=1)])
    for key,u in zip(SCORES,q.T):
        g['pct_'+key]=u
        g['T3_'+key]=.70+.30*u
        g['P1A_'+key]=np.minimum(1.,g.low20_85+.20*(u-.5))
    assert g[list(RULES)].apply(lambda col:col.between(.59999999,1).all()).all()
    g.to_parquet(OUT/'inputs.parquet',index=False)
    g.to_csv(OUT/'allocations.csv',index=False)
    print(g[list(RULES)].mean().round(4).to_string(),flush=True)

def worker(jobs):
    with patch.object(p1,'OUT',OUT),patch.object(p1,'RULES',RULES):
        return p1.worker(jobs)

def run():
    prepare()
    with ProcessPoolExecutor(max_workers=4) as pool:
        parts=list(pool.map(worker,[RULES[j::4] for j in range(4)]))
    r,a,p=[pd.DataFrame([el for part in parts for el in part[j]]) for j in range(3)]
    assert len(r)==len(RULES)*147 and not r.duplicated(['rule','initial','fee_bp']).any()
    assert len(a)==len(RULES)*49*6 and len(p)==len(RULES)*40
    idx=['rule','initial','fee_bp']
    old=pd.concat([pd.read_csv(x/'results.csv') for x in (p1.OUT,p1.OUT/'supplement')])
    checkcols=['final','dd_pct','day_low','win_pct','exposure_pct','misses']
    for df in [r,old]:
        assert len(df[df.rule.isin(BASE)])==441
    def controls(df):
        return df[df.rule.isin(BASE)].set_index(idx)[checkcols].sort_index()
    pd.testing.assert_frame_equal(controls(r),controls(old),rtol=0,atol=1.e-6)
    annual=a.assign(f=1+a.return_pct/100).groupby(['rule','initial']).f.prod()
    baseline=r[r.fee_bp==8].set_index(['rule','initial']).sort_index()
    np.testing.assert_allclose(annual,baseline.final/baseline.index.get_level_values(1),rtol=0,atol=1.e-6)
    base=r[r.main&(r.fee_bp==8)]
    rates=base.set_index(['rule','initial']).return_pct
    p['gap']=[abs(rates[t.rule,t.center]-rates[t.rule,t.initial]) for t in p.itertuples()]
    s=p1.ref.summary(base).join(p.groupby('rule').agg(gap=('gap','median'),overlap=('overlap','median')))
    check=r.groupby(['rule','fee_bp']).agg(ret=('return_pct','median'),dd=('dd_pct','min'),
          passed=('pass30','sum'),low=('day_low','min'),stress_pass=('stress30','sum'))
    paired=[]
    for rule in RULES[3:]:
        control='fixed85' if rule.startswith('T3') else 'low20_85'
        b=base[base.rule==control].set_index('initial')
        z=base[base.rule==rule].set_index('initial')
        safer=z.dd_pct>b.dd_pct
        higher=z.return_pct>b.return_pct
        paired.append(dict(rule=rule,control=control,better_dd=safer.sum(),higher=higher.sum(),
            both=(safer&higher).sum(),return_gap=(z.return_pct-b.return_pct).median(),dd_gap=(z.dd_pct-b.dd_pct).median()))
    for name,frame in [('results',r),('annual',a),('pairs',p),('comparison',s.reset_index()),
                       ('stress',check.reset_index()),('paired',pd.DataFrame(paired))]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validated.json',dict(status='PASS',runs=len(r),controls=441,
        hashes={f.name:digest(f) for f in [OUT/'plan.json',OUT/'inputs.parquet',*OUT.glob('*.csv')]}))
    print(s.round(2).to_string())
    print(check.xs(18,level=1).round(2).to_string())

if __name__=='__main__':
    run()

