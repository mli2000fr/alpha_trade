"""Diagnostic only: permute predicted unprofitable days within each B slate, P1-A at $4000."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'

from concurrent.futures import ProcessPoolExecutor
from scripts.research.us_p3_holding_time_20261214_replay import (
    load,runner,st,OUT,pd,np,pilot,orderbook)


def worker(ids):
    m=runner.load_market()
    f=load()
    groups=[g for g in f.groupby('i').indices.values() if len(g)>1]
    result=[]
    for seed in ids:
        rng=np.random.default_rng(140000+seed)
        permutation=np.arange(len(f))
        for g in groups:
            permutation[g]=rng.permutation(g)
        scores=f.assign(lost=f.lost.to_numpy()[permutation])
        g=pilot(m,scores,'lost',False)
        targets=orderbook(m,g,'P1A')
        v=st.simulate(m,'T3',4000,'mirror5',targets)[0]
        result.append(dict(seed=seed,ret=v['return_pct'],dd=v['dd_pct'],win=v['win_pct']))
        if len(result)%10==0:
            print('Done',ids[0],len(result),flush=True)
    return result


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows=sum(pool.map(worker,[range(50),range(50,100)]),[])
    f=pd.DataFrame(rows)
    f.to_csv(OUT/'placebos.csv',index=False)
    obs=pd.read_csv(OUT/'results.csv').query("profile=='P1A' and initial==4000 and fee_bp==8 and rule=='lost'").iloc[0]
    print(f.describe(),sum(f.ret>=obs.return_pct),sum((f.ret>=obs.return_pct)&(f.dd>=obs.dd_pct)))
