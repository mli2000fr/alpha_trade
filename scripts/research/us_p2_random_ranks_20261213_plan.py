"""Paired, deterministic permutations of archived daily B candidates."""
from scripts.research import us_b_allocation_20261213 as replay
from scripts.research.us_b_marginal_capital_20261213 import folder,CAPITALS,p3,digest,atomic_json
from pathlib import Path
import numpy as np
import pandas as pd
OUT=Path('artifacts/research/us_p2_random_ranks/20261213-v1')
BFILE=p3.PRICES.parent/'signals-B.parquet'
RULES=['all','positive']
N=1000
SEED=20261213
PLAN=dict(trials=N,capitals=list(CAPITALS),seed=SEED,variant=RULES,
    controls=['T0','T3','B'],calendar='2021-01-04 to 2026-10-01',sessions=1443,candidates=10492,
    shuffle='PCG64 seed [20261213, draw ID 0..999], random key per candidate, independent by signal date. Same key across capital levels and experiments. Preserve 44 unscored boundary candidates.',
    all='Random order over entire daily shortlist before position and capacity checks.',
    positive='Shuffle only EV>0, keep other names last in original EV order.',
    book='Archived integer B execution. Same sell/stop/gap, dividend, financing, concentration, fee, leverage, price and intraday fallback conventions.',
    tests=['net total return','intraday DD','simultaneous >= return and >= signed DD','win rate','exposure','annual realized portfolio returns'],
    aggregate='Compare medians across the five capital levels within each draw. Do not treat them as independent observations. Count random outcomes as good or better, including ties. Monte Carlo corrected tail=(count+1)/(N+1). Exploratory only.')
def prepare():
    assert not (OUT/'plan.json').exists()
    assert p3.read(replay.OUT/'validation.json')['status']=='PASS'
    assert len(p3.load_expectations())==10492
    assert digest(BFILE)==p3.read(p3.EV/'B/protocol.json')['signal_hash']
    files=[Path(__file__),Path(replay.__file__),Path(p3.__file__),p3.SIGNALS,p3.PRICES,BFILE,replay.OUT/'cache.json']
    for d in [folder(k,c) for k in CAPITALS for c in ('T0','T3')]+[p3.EV/'B']:
        files.extend(d/f for f in ['curve.parquet','daily.csv','trades.csv','events.csv'])
        if (d/'priorities.csv').exists():files.append(d/'priorities.csv')
    OUT.mkdir(exist_ok=True,parents=True)
    atomic_json(OUT/'plan.json',dict(plan=PLAN,hashes={str(f):digest(f) for f in files}))
    print('Plan',digest(OUT/'plan.json'))
if __name__=='__main__':prepare()
