"""Reproduce the P3 T3 replay with the same four additional initial equities as T0."""
from scripts.research import us_b_marginal_20261213 as p3
from scripts.research import us_b_ev_capital_20261212 as refs
from scripts.research.us_b_ev_capital_report_20261212 import verify_inputs
from scripts.research.us_concentrated_historical_tapes import digest,atomic_json
from pathlib import Path
from unittest.mock import patch
import sys
import hashlib

OUT=Path('artifacts/research/us_b_marginal_capital/20261213-v1')
CAPITALS=refs.CAPITALS


def folder(k,case):
    assert case in ('T0','T3') and k in CAPITALS
    if k==4000:
        return p3.OUT/case
    return refs.folder(k,'RERANK') if case=='T0' else OUT/str(k)/case


def freeze():
    assert p3.read(p3.OUT/'validation.json')['status']=='PASS'
    assert p3.read(p3.OUT/'T3/design.json')['script']==digest(p3.__file__)
    prior=p3.read(refs.ROOT/'validated.json')
    assert prior['status']=='PASS' and prior['output']==digest(refs.ROOT/'comparison.csv')
    assert prior['daily_sha256']==digest(refs.ROOT/'daily.csv')
    for f,h in p3.read(refs.ROOT/'plan.json')['sources'].items():
        if digest(f)!=h:
            assert Path(f).suffix=='.py' and hashlib.sha256(Path(f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,f
    files=[Path(__file__),Path(p3.__file__),Path(refs.__file__),Path(p3.driver.__file__),p3.SIGNALS,p3.PRICES,refs.ROOT/'comparison.csv',
           refs.ROOT/'daily.csv',p3.OUT/'validation.json',p3.OUT/'comparison.csv']
    for k in CAPITALS:
        verify_inputs(k,'RERANK')
        for case in (('T0','T3') if k==4000 else ('T0',)):
            path=folder(k,case)
            assert p3.read(path/'validated.json')['status']=='PASS'
            assert p3.read(path/'protocol.json')==p3.read(refs.folder(k,'RERANK')/'protocol.json')
            files.extend(path/f for f in ('protocol.json','trades.csv','curve.parquet','events.csv',
                'daily.csv','report.json','balance-check.json','isolation.json','validated.json'))
    plan=dict(capitals=list(CAPITALS),base='T0',tested='T3',reused=4000,signals=len(p3.load_expectations()),
        rule='Same 60 closes-to-closes returns, 20% hypothetical weight, EV<=0 kept in original order.',
        comparisons=['paired return and intraday DD','win rate','exposure','2024-11-26 to 2025-04-08',
                     'worst 5% rolling quarter DD','annual comparisons','attribution on matched trades'],
        sources={str(f):digest(f) for f in files})
    OUT.mkdir(exist_ok=True,parents=True)
    if (OUT/'plan.json').exists():
        assert plan==p3.read(OUT/'plan.json')
    else:
        atomic_json(OUT/'plan.json',plan)
    print('Verified controls',CAPITALS,plan['signals'])


def run(k):
    if k not in CAPITALS or k==4000:
        raise ValueError('Not a new capital scenario')
    refs.archive.verify(p3.read(OUT/'plan.json')['sources'])
    # Load annual scores from their original, validated location. The P3 driver also
    # uses EV/RERANK to validate the account parameters at the end of each run.
    scores=p3.load_expectations()
    ref=refs.folder(k,'RERANK')
    with patch.object(p3,'OUT',OUT/str(k)),patch.object(p3,'EV',ref.parent), \
            patch.object(p3,'load_expectations',return_value=scores), \
            patch.dict(p3.driver.CASES,{'B':('B',k,20)}):
        p3.run('T3')
    path=folder(k,'T3')
    assert p3.read(path/'protocol.json')==p3.read(ref/'protocol.json')
    print('Completed',k,flush=True)


if __name__=='__main__':
    freeze() if sys.argv[1]=='freeze' else run(int(sys.argv[1]))
