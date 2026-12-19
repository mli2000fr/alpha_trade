"""T3 five-position pilot, causal sizing overlays. Frozen local research data only."""
from scripts.research import us_capital_stability_20261213 as st
from scripts.research.us_capital_stability_20261213 import pd, np, digest, atomic_json, Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json

REF = st.OUT / 'T3'
OUT = Path('artifacts/research/us_t3_pilot_dd30/20261213-v2')
RULES = ('reference', 'fixed85', 'fixed80', 'fixed75', 'fixed70', 'dd',
         'vol20_20', 'vol25_20', 'vol30_20', 'vol20_60', 'vol25_60', 'vol30_60')
CENTERS = st.CENTERS
NEIGHBOURS = [k for c in CENTERS for k in st.grid(c) if k != c]
EXTRA = [3000,5000,7000,9300]
FEE_BP = (8,9,18)

def coefficients(nav):
    # Input indexed by entry day, pilot capital at the close of that day.
    prior = nav.shift(1, fill_value=100000.)
    ret = nav.div(prior).sub(1)
    draw = 1 - prior/prior.cummax()
    res = pd.DataFrame(index=nav.index)
    res['reference'] = 1.
    for q in (85,80,75,70):
        res[f'fixed{q}'] = q/100.
    res['dd'] = 1 - .5*((draw-.05)/.15).clip(0,1)
    for window in (20,60):
        vol = ret.shift(1).rolling(window, min_periods=20).std(ddof=1)*np.sqrt(252)
        for target in (20,25,30):
            res[f'vol{target}_{window}'] = (target/100/vol).clip(upper=1).fillna(.8)
    assert tuple(res.columns)==RULES and ((res>0)&(res<=1)).all().all()
    return res

def freeze():
    validated = json.loads((st.OUT/'validated.json').read_text())
    assert validated['status']=='PASS'
    assert all(digest(st.OUT/name)==h for name,h in validated['hashes'].items())
    assert st.PLAN == json.loads((st.OUT/'protocol.json').read_text())
    frozen = dict(name='T3-mirror5-v1', historical_engine=st.PLAN,
                  controls=validated, reference_profile='T3', reference_rule='mirror5',
                  source=str(st.OUT), targets=digest(REF/'pilot5.csv'),
                  ledger_hashes={str(c):digest(REF/'mirror5'/str(c)/'curve.parquet') for c in CENTERS})
    OUT.mkdir(parents=True,exist_ok=True)
    spec = dict(reference=frozen, rules=RULES, target='intraday dd > -30 percent on all 45',
                shortlist='median return descending on 5 centres, worst DD > -29; top fixed and top adaptive',
                additional=EXTRA, fee_bp=FEE_BP, fees_on='follower', script=digest(__file__))
    path = OUT/'plan.json'
    if path.exists():
        assert json.loads(path.read_text()) == json.loads(json.dumps(spec))
    else:
        atomic_json(path,spec)
    return frozen

def inputs():
    m = st.market()
    _,_,_,_,daily,guide = st.simulate(m,'T3',100000,'pilot5')
    targets = pd.DataFrame([(str(m.days[i][0]),s,w) for i,g in enumerate(guide) for s,w in g.items()],
                           columns=['day','symbol','weight'])
    pd.testing.assert_frame_equal(targets,pd.read_csv(REF/'pilot5.csv'),rtol=0,atol=1e-14)
    nav = daily.set_index('date').equity
    multipliers = coefficients(nav)
    for j in (0,20,60,503,1099,len(nav)-1):
        changed = nav.copy()
        changed.iloc[j:] *= .5
        pd.testing.assert_frame_equal(multipliers.iloc[:j+1],coefficients(changed).iloc[:j+1])
    guides = {rule:[{s:w*coef for s,w in g.items()} for g,coef in zip(guide,multipliers[rule])]
              for rule in RULES}
    return m, guides, multipliers

def replay(m, guide, rule, k, bp):
    with patch.object(st,'FEE',bp/10000):
        row,tr,bu,curve,daily,_ = st.simulate(m,'T3',k,'mirror5',guide)
    assert len(bu)+row['misses']==1066 and bu.quantity.mod(1).eq(0).all()
    assert daily.held.max()<=5
    if rule=='reference' and bp==8 and k not in EXTRA:
        root=REF/'mirror5'/str(k)
        for name,df in [('trades',tr),('buys',bu),('daily',daily),('curve',curve)]:
            if name=='curve' and k not in CENTERS:
                continue
            pd.testing.assert_frame_equal(df,pd.read_parquet(root/(name+'.parquet')),rtol=0,atol=1.e-7)
    equity=curve.equity
    dd=equity/np.maximum(k,equity.cummax())-1
    low=dd.idxmin()
    high=equity.iloc[:low+1].idxmax()
    row.update(rule=rule,fee_bp=bp,peak=str(curve.timestamp[high].date()) if equity[high]>=k else 'initial',
               trough=str(curve.timestamp[low].date()),pass30=row['dd_pct']>-30)
    yearly=[]
    start=k
    for year,g in curve.groupby(curve.timestamp.dt.year):
        end=g.equity.iloc[-1]
        yearly.append(dict(rule=rule,initial=k,fee_bp=bp,year=year,
            return_pct=100*(end/start-1),dd_pct=100*(g.equity/np.maximum(start,g.equity.cummax())-1).min()))
        start=end
    assert abs(np.prod([1+y['return_pct']/100 for y in yearly])-row['final']/k)<1e-6
    if bp==8:
        path=OUT/rule/str(k)
        path.mkdir(parents=True,exist_ok=True)
        for name,df in [('trades',tr),('buys',bu),('daily',daily),('curve',curve)]:
            if name!='curve' or k in CENTERS:
                df.to_parquet(path/(name+'.parquet'),index=False)
    return row,yearly

def worker(jobs):
    m,guides,_=inputs()
    return [replay(m,guides[rule],rule,k,bp) for rule,k,bp in jobs]

def summary(r):
    return r.groupby('rule').agg(ret=('return_pct','median'),low=('return_pct','min'),
        high=('return_pct','max'),dd=('dd_pct','median'),worst=('dd_pct','min'),
        passed=('pass30','sum'),win=('win_pct','median'),exposure=('exposure_pct','median'),
        stress=('stress_pct','median'),misses=('misses','max')).sort_values('ret',ascending=False)

def run():
    assert len(set([*CENTERS,*NEIGHBOURS,*EXTRA]))==49
    freeze()
    m,guides,mults=inputs()
    mults.to_csv(OUT/'multipliers.csv')
    results=[replay(m,guides[rule],rule,k,8) for rule in RULES for k in CENTERS]
    screen=summary(pd.DataFrame([x[0] for x in results]))
    screen.to_csv(OUT/'centers.csv')
    print(screen.round(2).to_string(),flush=True)
    shortlist=['reference']
    for fixed in (True,False):
        subset=screen[(screen.index.str.startswith('fixed')==fixed)&(screen.index!='reference')]
        eligible=subset[subset.worst>-29]
        if len(eligible):
            shortlist.append(eligible.index[0])
    shortlist += [r for r in ('fixed80','fixed70') if r not in shortlist]
    atomic_json(OUT/'selection.json',dict(shortlist=shortlist,extra_controls=['fixed80','fixed70']))
    print('Checks for',shortlist,flush=True)
    jobs=[(rule,k,8) for rule in RULES for k in NEIGHBOURS]
    jobs.extend((rule,k,bp) for rule in shortlist for k in sorted([*CENTERS,*EXTRA])
                for bp in FEE_BP if bp!=8 or k in EXTRA)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for batch in pool.map(worker,[jobs[i::3] for i in range(3)]):
            results.extend(batch)
            print('Done',len(results),flush=True)
    r=pd.DataFrame([x[0] for x in results])
    a=pd.DataFrame([y for x in results for y in x[1]])
    assert not r.duplicated(['rule','initial','fee_bp']).any()
    assert len(r)==len(RULES)*45+len(shortlist)*22 and len(a)==6*len(r)
    r.to_csv(OUT/'results.csv',index=False)
    a.to_csv(OUT/'annual.csv',index=False)
    main=r[(r.fee_bp==8)&~r.initial.isin(EXTRA)]
    s=summary(main)
    s.to_csv(OUT/'comparison.csv')
    print(s.round(2).to_string())
    scan=r[r.rule.isin(shortlist)&r.initial.isin([*CENTERS,*EXTRA])]
    extra=pd.concat({bp:summary(x) for bp,x in scan.groupby('fee_bp')},names=['fee_bp'])
    extra.to_csv(OUT/'stress.csv')
    print(extra.round(2).to_string())
    atomic_json(OUT/'validated.json',dict(status='PASS',reference_controls=45,runs=len(r),
        days=len(m.days),signals=sum(len(g) for g in guides['reference']),
        hashes={f.name:digest(f) for f in [OUT/'plan.json',OUT/'selection.json',*OUT.glob('*.csv')]}))

if __name__=='__main__':
    run()

