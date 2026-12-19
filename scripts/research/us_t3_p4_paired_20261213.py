"""Execution comparison with identical adverse prices and random misses at each entry time."""
from scripts.research import us_t3_p4_execution_20261213 as p4
from scripts.research.us_t3_p4_execution_20261213 import pd, np, OUT, digest, atomic_json, ProcessPoolExecutor, json
from unittest.mock import patch

ADDITIONS={'cost0':('common',0,10,False),'cost5':('common',1,10,False),
           'F0':('common',0,10,True),'F5':('common',1,10,True)}

def batch(jobs):
    with patch.dict(p4.CASES,ADDITIONS):
        return p4.worker(jobs)

def main():
    p4.freeze()
    jobs=[]
    for profile in p4.PROFILES:
        for case in ADDITIONS:
            if case.startswith('F'):
                jobs.extend((profile,4000,case,s) for s in range(100))
            else:
                jobs.extend((profile,k,case,-1) for k in p4.tape.p1.MAIN)
    with ProcessPoolExecutor(max_workers=4) as pool:
        r=pd.DataFrame([row for part in pool.map(batch,[jobs[i::4] for i in range(4)]) for row in part])
    assert len(r)==870 and not r.duplicated(['profile','initial','case','random_id']).any()
    r.to_csv(OUT/'matched_execution.csv',index=False)
    atomic_json(OUT/'matched_validation.json',dict(script=digest(__file__),engine=digest(p4.__file__),
        runs=len(r),records=digest(OUT/'matched_execution.csv'),scope='common',masks=p4.SEED))
    print(r.query('initial==4000').groupby(['profile','case'])[['return_pct','dd_pct']].median().round(2).to_string())

if __name__=='__main__':main()

