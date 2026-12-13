"""P1: pre-entry downside risk sizing for the frozen T3 five-name pilot. Research only."""
from scripts.research import us_t3_pilot_dd30_20261213 as ref
from scripts.research import us_t3_pilot_lows_20261213 as stress
from scripts.research.us_t3_pilot_dd30_20261213 import st, pd, np, digest, atomic_json, Path, json, patch
from concurrent.futures import ProcessPoolExecutor
import hashlib

OUT=Path('artifacts/research/us_t3_p1_risk/20261213-v1')
GUIDE=Path(__file__).parent/'references/t3_mirror5_v1.csv'
SPLITS=Path('doc/ml/oracle_split_quarantine_20260930.csv')
COMP=('down20','gap60','low20')
FIXED=dict(reference=1.,fixed80=.8,fixed75=.75,fixed70=.7,fixed625=.625)
RULES=(*FIXED,'levels','blend75','blend80',*COMP)
MAIN=[k for c in st.CENTERS for k in st.grid(c)]
CAPS=sorted(MAIN+ref.EXTRA)
FEES=(8,9,18)

def read_inputs():
    manifest=json.loads(GUIDE.with_suffix('.json').read_text(encoding='utf8'))
    assert hashlib.sha256(GUIDE.read_text().encode()).hexdigest()==manifest['guide_sha256_lf']
    assert manifest['historical_engine']==st.PLAN
    for root,name in [(ref.OUT,'validated.json'),(ref.OUT/'diagnostics','validation.json')]:
        v=json.loads((root/name).read_text())
        if 'hashes' in v:
            assert all(digest(root/f)==h for f,h in v['hashes'].items())
        else:
            assert digest(root/'lows.csv')==v['lows']
    return pd.read_csv(GUIDE,parse_dates=['day'],float_precision='round_trip')

def risk(x):
    # 61 completed sessions ending at J. x columns = open, low, close, verified split factor.
    assert x.shape==(61,4) and np.isfinite(x).all() and (x>0).all()
    o,l,c,f=x.T
    assert (l<=o).all()
    gaps=o[1:]/c[:-1]*f[1:]-1
    ret=c[1:]/c[:-1]*f[1:]-1
    lows=l/o-1
    def rms(a):
        return float(np.mean(np.clip(a,-.2,0.)**2)**.5)
    return (rms(ret[-20:]),rms(gaps),rms(lows[-20:]))

def rank(x,h):
    return ((h<x).sum(axis=0)+.5*(h==x).sum(axis=0))/len(h)

def features(m,g):
    root=st.replay.DATA
    op,lo,cl=[pd.read_parquet(root/(f+'.parquet')) for f in ('open','low','close')]
    assert all(x.index.equals(cl.index) and x.columns.equals(cl.columns) for x in (op,lo))
    assert cl.index.is_unique and cl.index.is_monotonic_increasing
    arr=np.stack([op.values,lo.values,cl.values,np.ones_like(cl.values)],axis=-1).astype(float)
    for r in pd.read_csv(SPLITS).drop_duplicates(['symbol','event_ex_date']).itertuples():
        d=pd.Timestamp(r.event_ex_date)
        if d not in cl.index or r.symbol not in cl.columns:
            continue
        i,j=cl.index.get_loc(d),cl.columns.get_loc(r.symbol)
        if i and abs(arr[i,j,0]/arr[i-1,j,2]*r.split_ratio-1)<.15:
            arr[i,j,3]=r.split_ratio
    idx=cl.index.get_indexer(g.day)
    cols=cl.columns.get_indexer(g.symbol)
    assert min(idx)>=61 and min(cols)>=0 and np.all(np.diff(idx)>=0)
    assert all(m.days[i-idx[0]][0]==cl.index[i].date() for i in idx)
    ins=np.stack([arr[i-61:i,j] for i,j in zip(idx,cols)])
    raw=np.array([risk(x) for x in ins])
    # Day of entry and later values cannot affect even the most recent feature.
    for n in range(0,len(idx),35):
        i,j=idx[n],cols[n]
        z=arr[:,j].copy()
        z[i:]=np.nan
        np.testing.assert_array_equal(raw[n],risk(z[i-61:i]))
    g['last_price_day']=cl.index[idx-1]
    g['split_window']=(ins[:,1:,3]!=1).any(axis=1)
    g['session']=idx-idx[0]
    vals=np.column_stack([raw,raw.mean(axis=1)])
    ps=[]
    for i,x in zip(idx,vals):
        history=vals[(idx>=i-252)&(idx<i)]
        ps.append(rank(x,history) if len(history)>=60 else [np.nan]*4)
    ps=np.asarray(ps)
    g['warmup']=np.isnan(ps[:,3])
    for n,k in enumerate((*COMP,'blend')):
        g['raw_'+k]=vals[:,n]
        g['pct_'+k]=ps[:,n]
    for k in COMP:
        g[k]=1-.5*g['pct_'+k].fillna(.5)
    g['levels']=1-.25*np.minimum(np.floor(4*g.pct_blend),3)
    g['blend75']=1-.5*g.pct_blend
    g['blend80']=1-.4*g.pct_blend
    g.loc[g.warmup,['levels','blend75','blend80']]=.75
    for k,v in FIXED.items():
        g[k]=v
    assert (g.day>g.last_price_day).all() and g[list(RULES)].apply(lambda x:x.between(.25,1).all()).all()
    return g

def guides(g):
    out={}
    for rule in RULES:
        v=[{} for _ in range(1443)]
        for idx,s,w,a in zip(g.session,g.symbol,g.weight,g[rule]):
            assert s not in v[idx]
            v[idx][s]=w*a
        out[rule]=v
    return out

def prepare():
    g=read_inputs()
    assert len(set(CAPS))==49
    OUT.mkdir(exist_ok=True,parents=True)
    spec=dict(script=digest(__file__),engine=st.PLAN,guide=digest(GUIDE),splits=digest(SPLITS),
              stress=digest(stress.__file__),rules=RULES,main=MAIN,capitals=CAPS,fees_bp=FEES,
              primary='levels', comparison='fixed625, fixed70, fixed75, fixed80, reference',
              targets='median cumulative return >220%, intraday DD >-30% all 45, median win >36%, stress 49, three fees')
    if (OUT/'plan.json').exists():
        assert json.loads((OUT/'plan.json').read_text())==json.loads(json.dumps(spec))
    else:
        atomic_json(OUT/'plan.json',spec)
    m=st.market()
    g=features(m,g)
    g.to_parquet(OUT/'inputs.parquet',index=False)
    g.to_csv(OUT/'targets.csv',index=False)
    pilot=st.simulate(m,'T3',100000,'pilot5')
    saved=guides(g)['reference']
    for actual,expected in zip(pilot[-1],saved):
        assert list(actual)==list(expected)
        np.testing.assert_allclose(list(actual.values()),list(expected.values()),rtol=0,atol=1.e-14)
    tr=pilot[1].copy()
    tr['day']=tr.entry_date.dt.tz_localize(None).dt.normalize()
    tr['net_pct']=tr.pnl/tr.entry_price/tr.quantity*100
    tr['stop']=tr.exit_reason!='HORIZON_OPEN'
    tr['win']=tr.pnl>0
    labeled=g.merge(tr,on=['symbol','day'],how='left',validate='one_to_one')
    assert labeled.pnl.notna().sum()==1061
    q=labeled[~labeled.warmup & labeled.pnl.notna()].groupby('levels').agg(
        n=('pnl','size'),stops=('stop','mean'),wins=('win','mean'),net=('net_pct','mean'),
        median=('net_pct','median'))
    q.to_csv(OUT/'diagnostic.csv')
    print('Warmup',g.warmup.sum(),'split windows',g.split_window.sum(),flush=True)
    print(q.round(4).to_string(),flush=True)

def worker(jobs):
    m=st.market()
    targets=guides(pd.read_parquet(OUT/'inputs.parquet'))
    archive=pd.read_csv(ref.OUT/'diagnostics/lows.csv').set_index(['rule','initial','fee_bp'])
    rows=[]
    years=[]
    pairs=[]
    for rule in jobs:
        sets={}
        for bp in FEES:
            for k in CAPS:
                with patch.object(st,'FEE',bp/10000):
                    v,tr,bu,curve,daily,_=st.simulate(m,'T3',k,'mirror5',targets[rule])
                assert len(bu)+v['misses']==1066 and bu.quantity.mod(1).eq(0).all() and daily.held.max()<=5
                lows=stress.audit(m,bu,tr,daily,curve,k)
                assert abs(v['dd_pct']-lows['observed'])<1.e-7
                key=(rule,k,bp)
                if key in archive.index:
                    old=archive.loc[key]
                    for name in ('final','observed','bar_low','day_low'):
                        assert abs(old[name]-(v['final'] if name=='final' else lows[name]))<1.e-6, (key,name)
                eq=curve.equity
                bottom=(eq/np.maximum(k,eq.cummax())-1).idxmin()
                v.update(rule=rule,fee_bp=bp,**lows,pass30=v['dd_pct']>-30,
                    stress30=lows['day_low']>-30,main=k in MAIN,trough=curve.timestamp[bottom].date())
                rows.append(v)
                if bp==8:
                    sets[k]=set(zip(bu.time,bu.symbol))
                    start=k
                    for y,frame in curve.groupby(curve.timestamp.dt.year):
                        end=frame.equity.iloc[-1]
                        years.append(dict(rule=rule,initial=k,year=y,return_pct=100*(end/start-1),
                            dd_pct=100*(frame.equity/np.maximum(start,frame.equity.cummax())-1).min()))
                        start=end
                    assert abs(start-v['final'])<1.e-6
                    if k in st.CENTERS:
                        dest=OUT/rule/str(k)
                        dest.mkdir(exist_ok=True,parents=True)
                        for name,frame in [('trades',tr),('buys',bu),('daily',daily),('curve',curve)]:
                            frame.to_parquet(dest/(name+'.parquet'),index=False)
                if k==4000 and bp==8:
                    print(rule,k,round(v['return_pct'],2),round(v['dd_pct'],2),flush=True)
        for c in st.CENTERS:
            for k in st.grid(c)[1:]:
                pairs.append(dict(rule=rule,center=c,initial=k,overlap=100*len(sets[c]&sets[k])/len(sets[c]|sets[k])))
        pd.DataFrame([v for v in rows if v['rule']==rule]).to_csv(OUT/(rule+'.csv'),index=False)
        print('Completed',rule,flush=True)
    return rows,years,pairs

def run():
    prepare()
    with ProcessPoolExecutor(max_workers=4) as pool:
        parts=list(pool.map(worker,[RULES[j::4] for j in range(4)]))
    r,a,p=[pd.DataFrame([el for part in parts for el in part[j]]) for j in range(3)]
    assert len(r)==len(RULES)*147 and not r.duplicated(['rule','initial','fee_bp']).any()
    assert len(a)==len(RULES)*49*6 and len(p)==len(RULES)*40
    base=r[r.main&(r.fee_bp==8)]
    rates=base.set_index(['rule','initial']).return_pct
    p['gap']=[abs(rates[t.rule,t.center]-rates[t.rule,t.initial]) for t in p.itertuples()]
    s=ref.summary(base).join(p.groupby('rule').agg(gap=('gap','median'),overlap=('overlap','median')))
    check=r.groupby(['rule','fee_bp']).agg(ret=('return_pct','median'),dd=('dd_pct','min'),
          passed=('pass30','sum'),low=('day_low','min'),stress_pass=('stress30','sum'))
    for name,frame in [('results',r),('annual',a),('pairs',p),('comparison',s.reset_index()),
                       ('stress',check.reset_index())]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validated.json',dict(status='PASS',runs=len(r),controls=4*147,
        hashes={f.name:digest(f) for f in [OUT/'plan.json',OUT/'inputs.parquet',*OUT.glob('*.csv')]}))
    print(s.round(2).to_string())
    print(check.xs(18,level=1).round(2).to_string())
if __name__=='__main__':
    run()

