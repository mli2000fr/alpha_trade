"""Freeze the P5 assumptions before observing any simulated results."""
from scripts.research import us_b_allocation_20261213 as replay
from scripts.research.us_b_marginal_capital_20261213 import folder,CAPITALS,p3,digest,atomic_json
from pathlib import Path
OUT=Path('artifacts/research/us_p5_cdar/20261213-v1')
RULES=['base','positive','A','B','C','D']
PLAN=dict(cases=['T0','T3'],capitals=list(CAPITALS),sessions=1443,signals=10492,
    start='2021-01-04',end='2026-10-01',lookback=60,tail_count=3,cap=.20,penalty=.05,
    risk='Mean of worst three underwater amounts over 60 additive daily returns, including initial peak zero. Fixed stock weights. Previous close is the last observation.',
    rules=dict(base='Reproduce frozen integer controls.',positive='Only EV>0, same rank and sizing.',
    A='Independent integer sizing in priority order, largest feasible size under cap. No forced sales.',
    B='At J close average baseline rank and rank by smallest incremental CDaR at 20% within positive names. Base ties, nonpositive last and unchanged. No cap.',
    C='In original priority order maximize incremental weight times EV minus .05 times positive incremental CDaR under cap. Integer lots, zero allowed. Prefer smaller in ties.',
    D='C with budget reduced by remaining loss to stops of prior positions after open exits, once per opening, no forced sales.'),
    boundary='44 missing EV at year boundaries: original rank retained, positive control accepts them, C and D use maximum permitted size under their budget.',
    inputs='Same B candidates, opening price convention and costs as T0/T3. Stops, concentration and previous earnings remain unchanged.',
    assessment='Return >250%, intraday DD magnitude <25%, focus on 2022 and 2025, across all five balances. Annual return and drawdowns, worst 5% 63-day drawdowns, time underwater, realized CDaR, exposure and matched controls.')
def prepare():
    assert not (OUT/'plan.json').exists()
    assert p3.read(replay.OUT/'validation.json')['status']=='PASS'
    assert len(p3.load_expectations())==10492
    files=[Path(__file__),Path(replay.__file__),Path(p3.__file__),p3.SIGNALS,p3.PRICES,replay.OUT/'cache.json']
    for case in PLAN['cases']:
        for k in CAPITALS:
            files.extend(folder(k,case)/f for f in ['curve.parquet','daily.csv','trades.csv','events.csv'])
    OUT.mkdir(exist_ok=True,parents=True)
    atomic_json(OUT/'plan.json',dict(plan=PLAN,hashes={str(f):digest(f) for f in files}))
    print('Plan frozen',digest(OUT/'plan.json'))
if __name__=='__main__':prepare()
