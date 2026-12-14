"""Additional sensitivity with adverse fills. No calibration from later snapshots."""
from scripts.research.us_p5_execution_costs_20261214 import OUT, PLAN, p4, targets, market_costs, simulate, pd


def run():
    m=p4.runner.load_market()
    guides={p:targets(m,p) for p in PLAN['profiles']}
    names=sorted({s for guide in guides.values() for g in guide for s in g})
    costs=market_costs(m,names)
    results=[]
    for profile,guide in guides.items():
        for k in PLAN['capital']:
            for stress in (0,10):
                for policy in ('all','half'):
                    v,_,tr,*_=simulate(m,guide,costs,k,policy,stress,reprice=True)
                    results.append(dict(profile=profile,policy=policy,stress=stress,
                                        stops=sum(tr.exit_reason!='HORIZON_OPEN'),**v))
    r=pd.DataFrame(results)
    r.to_csv(OUT/'adverse-fills.csv',index=False)
    assert len(r)==60
    print(r[r.initial==4000][['profile','policy','stress','ret','dd','stops','halved']].round(2).to_string(index=False))
    cols=['profile','initial','stress']
    a,b=[r[r.policy==x].set_index(cols) for x in ('all','half')]
    print('improved',sum((b.ret>a.ret)&(b.dd>a.dd)),'better DD',sum(b.dd>a.dd))


if __name__=='__main__':
    run()

