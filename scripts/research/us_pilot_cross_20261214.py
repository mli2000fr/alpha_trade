"""Paired factorial study of compatible T3 pilot layers. Only archived research inputs."""
from itertools import product
from pathlib import Path
import json
from scripts.research import us_p3_holding_time_20261214_replay as p3
from scripts.research.us_p3_holding_time_20261214_replay import pd,np,runner,p4,costs

OUT=Path('artifacts/research/us_pilot_cross/20261214-v1')
PLAN=dict(
    base='Same annual B shortlist -> EV -> T3 five-slot pilot, SL5 open11, no GPT',
    sizing=['T3','P1A','P1B'], switches=['P3B lost EV penalty','P2 rank','P2 size','P4 half weight'],
    formula='min(1, sizing * (1 + 0.2 * P2 rank score if size else 1)) * (0.5 when P4 triggered else 1)',
    capital=[4000,2000,6000,8000,10000], costs=['8bp','18bp','P5'],
    diagnostics='Higher net return and no deeper DD than P2, matched by capital and cost. Inspect 2025 and 2026 separately. No fitting.',
    limit='Exploratory. Same old data used across 48 configurations. Whole shares. No account or model changes.')


def generate(m):
    score=p3.load()
    flags=pd.read_parquet(p4.OUT/'cohorts.parquet',columns=['session','symbol','stock'])
    for lost,rank in product((False,True),repeat=2):
        g=p3.pilot(m,score,'lost' if lost else 'base',rank)
        g=g.merge(flags,on=['session','symbol'],how='left',validate='1:1')
        assert g.stock.notna().all()
        for sizing,size,fade in product(PLAN['sizing'],(False,True),(False,True)):
            name=sizing+('+P3B' if lost else '')+('+rank' if rank else '')+('+size' if size else '')+('+P4' if fade else '')
            coeff={'T3':1.,'P1A':g.a,'P1B':g.blend75}[sizing]
            x=g.copy()
            x['a']=np.minimum(1.,coeff*(1+.2*g.score if size else 1.))*np.where(g.stock&fade,.5,1.)
            assert x.a.gt(0.).all() and x.a.le(1.).all()
            yield name,runner.guide(m,x,False)


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    spec=OUT/'plan.json'
    if spec.exists():
        assert json.loads(spec.read_text())==PLAN
    else:
        spec.write_text(json.dumps(PLAN,indent=2))
    m=runner.load_market()
    guides=dict(generate(m))
    assert len(guides)==48
    prices=costs.market_costs(m,sorted({s for ts in guides.values() for g in ts for s in g}))
    ref=pd.read_csv(p3.OUT/'results.csv')
    refs={'P1A':'P1A','P1A+rank+size':'P2','P1A+P4':'P4'}
    refs.update({n.replace('P1A','P1A+P3B'):v for n,v in list(refs.items())})
    three=pd.read_csv(p3.OUT/'variable-costs.csv')
    result=[]
    curves=pd.DataFrame(index=[day[0] for day in m.days])
    for name,guide in guides.items():
        for k,fee in product(PLAN['capital'],PLAN['costs']):
            rate={'8bp':8.,'18bp':18.,'P5':None}[fee]
            v,_,_,_,daily=costs.simulate(m,guide,prices,k,'all',flat=rate)
            if name in refs:
                rule='lost' if 'P3B' in name else 'base'
                if rate is None:
                    r=three.loc[three.initial.eq(k)&three.rule.eq(rule)&three.profile.eq(refs[name])].iloc[0]
                    check=r.final,r.dd,r.win
                else:
                    r=ref.loc[ref.initial.eq(k)&ref.fee_bp.eq(rate)&ref.rule.eq(rule)&ref.profile.eq(refs[name])].iloc[0]
                    check=r.final,r.dd_pct,r.win_pct
                np.testing.assert_allclose([v['final'],v['dd'],v['win']],check,rtol=0,atol=1.e-6)
            d=daily.set_index(pd.to_datetime(daily.date)).equity
            years=d.groupby(d.index.year).last()
            annual=100*(years/years.shift(1,fill_value=k)-1)
            if k==4000 and fee=='8bp':
                curves[name]=d.values
            result.append(dict(name=name,cost=fee,**v,**{'y'+str(y):ret for y,ret in annual.items()}))
        if len(result)%90==0:
            print(len(result),'of 720',flush=True)
            pd.DataFrame(result).to_csv(OUT/'results.csv',index=False)
    curves.to_csv(OUT/'curves.csv',index_label='date')
    r=pd.DataFrame(result)
    assert len(r)==720 and not r.duplicated(['name','cost','initial']).any()
    assert abs(curves['T3'].iloc[-1]-15463.56)<.005 and abs(curves['P1B'].iloc[-1]-11534.43)<.005
    target=r[r.name=='P1A+rank+size'].set_index(['initial','cost'])
    s=r.join(target[['ret','dd']],on=['initial','cost'],rsuffix='_p2')
    s['better']=(s.ret>s.ret_p2+1.e-7)&(s.dd>=s.dd_p2-1.e-7)
    s['under30']=s.dd.ge(-30)
    summary=s.groupby('name').agg(min_ret=('ret','min'),worst_dd=('dd','min'),better=('better','sum'),
                                  under30=('under30','sum'),min_2026=('y2026','min'))
    summary=r[r.initial.eq(4000)&r.cost.eq('8bp')].set_index('name').join(summary).sort_values('ret',ascending=False)
    summary.to_csv(OUT/'summary.csv')
    print(summary[['ret','dd','win','y2025','y2026','better','worst_dd']].head(10).round(2).to_string())
    print('All checks passed, including 90 matched references and T3/P1B.')


if __name__=='__main__':
    run()

