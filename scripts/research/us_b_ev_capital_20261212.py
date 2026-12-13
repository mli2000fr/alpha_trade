"""Paired B and net expectation sizing experiment, fixed signals only."""
from pathlib import Path
import sys
from unittest.mock import patch
from threadpoolctl import threadpool_limits
import pandas as pd
from scripts.research import us_b_qualification_20261212 as driver
from scripts.research.us_b_qualification_20261212 import archive, atomic_json, digest

ORIGINAL = Path('artifacts/research/us_b_expected_value/20261212-v1')
ROOT = Path('artifacts/research/us_b_ev_capital/20261212-v1')
CAPITALS = (2000,4000,6000,8000,10000)
SIGNALS = {'B':archive.ROOT/'inputs/signals-B.parquet','RERANK':ORIGINAL/'RERANK.parquet'}


def folder(capital, case):
    if capital not in CAPITALS or case not in SIGNALS:
        raise ValueError('Scenario outside protocol')
    return ORIGINAL/case if capital==4000 else ROOT/str(capital)/case


def freeze():
    ROOT.mkdir(exist_ok=True,parents=True)
    archive.verify(archive.read(ORIGINAL/'plan.json')['sources'])
    keys = ['trade_date','symbol']
    frames = []
    files = [Path(__file__),Path(driver.__file__),ORIGINAL/'plan.json',*SIGNALS.values()]
    for arm,path in SIGNALS.items():
        root = folder(4000,arm)
        if archive.read(root/'validated.json')['status']!='PASS' or archive.read(root/'protocol.json')['signal_hash']!=digest(path):
            raise ValueError('Unverified base')
        files.extend(root/name for name in ('protocol.json','validated.json','daily.csv','trades.csv','curve.parquet','events.csv','report.json'))
        frame = pd.read_parquet(path)
        if frame.duplicated(keys).any() or not frame.selected.all() or not frame.side.eq('long').all():
            raise ValueError('Slate invalid')
        frames.append(frame[keys].sort_values(keys).reset_index(drop=True))
    pd.testing.assert_frame_equal(*frames)
    plan = dict(initial_usd=list(CAPITALS),cases=list(SIGNALS),slots=20,
        reference='4000: validated original B and RERANK, read only',
        change='Only initial account equity, in sizing, simulated execution and engine. No scaled PnLs.',
        measures=['net return','intraday DD','close DD','win rate','exposure','yearly differences','order overlap'],
        signals=len(frames[0]),sources={str(p):digest(p) for p in files})
    if (ROOT/'plan.json').exists() and plan!=archive.read(ROOT/'plan.json'):
        raise ValueError('Frozen protocol changed')
    atomic_json(ROOT/'plan.json',plan)
    print('Verified',len(frames[0]),'same symbol-date pairs')


def run(capital,case):
    path = folder(capital,case)
    if capital==4000:
        raise ValueError('Reference is read-only')
    archive.verify(archive.read(ROOT/'plan.json')['sources'])
    path.mkdir(exist_ok=False,parents=True)
    with patch.dict(driver.CASES,{'B':('B',capital,20)}):
        driver.run('B',signal_file=SIGNALS[case],output_folder=path)
    print('Finished',capital,case,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        if sys.argv[1]=='freeze':
            freeze()
        else:
            run(int(sys.argv[1]),sys.argv[2])
