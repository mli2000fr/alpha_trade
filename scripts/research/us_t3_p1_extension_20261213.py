"""Additional sizing checks, exploratory after the original P1 comparison."""
from scripts.research import us_t3_p1_risk_20261213 as p1
from scripts.research.us_t3_p1_risk_20261213 import pd, patch, json, digest, atomic_json, ProcessPoolExecutor
OUT=p1.OUT/'supplement'
RULES=('fixed85','down20_80','down20_85','low20_80','low20_85')

def worker(rules):
    with patch.object(p1,'OUT',OUT),patch.object(p1,'RULES',RULES):
        return p1.worker(rules)

def run():
    v=json.loads((p1.OUT/'validated.json').read_text())
    assert all(digest(p1.OUT/f)==h for f,h in v['hashes'].items())
    g=pd.read_parquet(p1.OUT/'inputs.parquet')
    OUT.mkdir(exist_ok=True)
    g['fixed85']=.85
    for name in ('down20','low20'):
        for target in (80,85):
            g[f'{name}_{target}']=(1-2*(1-target/100)*g['pct_'+name]).fillna(.75)
    g.to_parquet(OUT/'inputs.parquet',index=False)
    atomic_json(OUT/'plan.json',dict(rules=RULES,main=digest(p1.OUT/'validated.json'),
               script=digest(__file__),status='post hoc',inputs=digest(OUT/'inputs.parquet')))
    with ProcessPoolExecutor(max_workers=5) as pool:
        parts=list(pool.map(worker,[(rule,) for rule in RULES]))
    r,a,p=[pd.DataFrame([el for part in parts for el in part[j]]) for j in range(3)]
    assert len(r)==735 and not r.duplicated(['rule','initial','fee_bp']).any()
    assert len(a)==1470 and len(p)==200
    base=r[r.main&(r.fee_bp==8)]
    rates=base.set_index(['rule','initial']).return_pct
    p['gap']=[abs(rates[t.rule,t.center]-rates[t.rule,t.initial]) for t in p.itertuples()]
    s=p1.ref.summary(base).join(p.groupby('rule').agg(gap=('gap','median'),overlap=('overlap','median')))
    check=r.groupby(['rule','fee_bp']).agg(ret=('return_pct','median'),dd=('dd_pct','min'),
          passed=('pass30','sum'),low=('day_low','min'),stress_pass=('stress30','sum'))
    for name,frame in [('results',r),('annual',a),('pairs',p),('comparison',s.reset_index()),
                       ('stress',check.reset_index())]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    prior=pd.read_csv(p1.ref.OUT/'results.csv').query("rule=='fixed85' and fee_bp==8").set_index('initial')
    current=base.query("rule=='fixed85'").set_index('initial')
    assert len(prior)==45 and (prior.final-current.final).abs().max()<1.e-6
    atomic_json(OUT/'validated.json',dict(status='PASS',runs=len(r),controls=45,
        hashes={f.name:digest(f) for f in [OUT/'plan.json',OUT/'inputs.parquet',*OUT.glob('*.csv')]}))
    print(s.round(2).to_string())
    print(check.round(2).to_string())
if __name__=='__main__':
    run()

