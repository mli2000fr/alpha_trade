"""Four predeclared matched B replays, local frozen data only."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd
from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_pipeline_improvements/20261205-v1/risk')
SOURCE=replay.ROOT
CASES={'B_CONTROL':'B témoin — identité',
       'B_FIXED60':'B — budget fixe à 60 %',
       'B_VOL20_EMP':'B — Vol20 covariance empirique',
       'B_VOL20_LW':'B — Vol20 covariance Ledoit–Wolf'}


def link(source,target):
    if target.exists():
        if digest(source)!=digest(target):raise ValueError('Changed local input '+str(target))
        return
    try:os.link(source,target)
    except OSError:shutil.copyfile(source,target)


def prepare():
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files']);return
    ROOT.mkdir(parents=True,exist_ok=True)
    plan=replay.read(SOURCE/'protocol.json');replay.verify(plan['files'])
    files=dict(plan['files'])
    for path in [Path(__file__),Path('scripts/research/b_stabilized_budget_20261205.py'),
                 SOURCE/'cases/B/validation.json',SOURCE/'cases/B/result/report.json',
                 SOURCE/'cases/B/result/equity-daily.csv',SOURCE/'cases/B/result/trades.csv',
                 SOURCE/'cases/B/result/events.csv']:
        files[str(path)]=digest(path)
    for case in CASES:
        folder=ROOT/'variants'/case;(folder/'inputs').mkdir(parents=True,exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions','signals-B']:
            path=folder/'inputs'/(name+'.parquet');link(SOURCE/'inputs'/path.name,path)
            files[str(path)]=digest(path)
        link(SOURCE/'tapes.json',folder/'tapes.json');files[str(folder/'tapes.json')]=digest(folder/'tapes.json')
    plan.update(files=files,study='Matched B sizing, fixed60 versus Vol20 empirical and stabilized covariance',
                cases=CASES,training_changes=False,signals_unchanged=True,production_changes=False,
                fixed60=dict(risk_per_trade_pct=.0075,max_position_weight=.12,max_gross_exposure=.6),
                covariance=dict(target=.2,lookback=60,ddof=1,annualization=252,
                                stabilized='sklearn Ledoit-Wolf scaled identity, analytical shrinkage'),
                held_positions='No forced selling; same SL5/open11',
                GPT_calls=0,SQL_writes=0,broker_orders=0,independent_holdout=False,
                created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    for case in CASES:atomic_json(ROOT/'variants'/case/'protocol.json',plan)
    atomic_json(ROOT/'progress.json',dict(status='READY',total=4,completed=0))


def output(case):return ROOT/'variants'/case/'cases/B/result'


def run_case(case,pilot=False):
    import backtesting.winner_portfolio_budget as policies
    from scripts.research.b_stabilized_budget_20261205 import portfolio_limit
    from contextlib import ExitStack
    root=ROOT/'variants'/case
    original_config=replay.witness.configuration
    original_factory=policies.replay_protections
    def configuration():
        cfg=original_config()
        if case=='B_FIXED60':
            cfg.risk_config.risk_per_trade_pct=.0075
            cfg.risk_config.max_position_weight=.12
            cfg.risk_config.max_gross_exposure=.6
        return cfg
    def factory(close,**kwargs):
        if kwargs.get('target') is not None or kwargs.get('regime') is not False:
            raise ValueError('Unexpected baseline overlay')
        return original_factory(close,**{**kwargs,'target':.2 if case.startswith('B_VOL20') else None})
    with ExitStack() as stack:
        stack.enter_context(patch.object(replay,'ROOT',root))
        stack.enter_context(patch.object(replay.witness,'configuration',configuration))
        stack.enter_context(patch.object(policies,'replay_protections',factory))
        if case=='B_VOL20_LW':stack.enter_context(patch.object(policies,'portfolio_limit',portfolio_limit))
        replay.run_case('B',pilot=pilot)
    folder=root/('pilot' if pilot else 'cases')/'B';out=folder/'result'
    if not pilot and case=='B_CONTROL':
        for name in ['equity-daily.csv','trades.csv','events.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(SOURCE/'cases/B/result'/name))
    if case.startswith('B_VOL20'):
        a=pd.read_csv(out/'portfolio-risk-decisions.csv')
        if (a.final_quantity>a.native_quantity).any():raise ValueError('Budget increased native quantity')
        if not (pd.to_datetime(a.history_end)<pd.to_datetime(a.time,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()).all():
            raise ValueError('Future covariance')
        if case=='B_VOL20_LW' and not a.covariance_estimator.eq('ledoit_wolf_scaled_identity').all():
            raise ValueError('Stabilized estimator not applied')
    atomic_json(folder/'budget-validation.json',dict(status='PASS',case=case,pilot=pilot,
                control_identical=case=='B_CONTROL' and not pilot,prices_and_accounting='PASS'))


def finish():
    rows=[];curves=[];annual=[]
    for case,label in CASES.items():
        out=output(case);proof=replay.read(out.parent/'budget-validation.json')
        if proof.get('status')!='PASS' or proof.get('pilot'):raise ValueError('Unqualified result '+case)
        r=replay.read(out/'report.json')
        rows.append(dict(case=case,label=label,**{k:r[k] for k in ['final_equity','return_pct','max_drawdown_pct',
                    'win_pct','closed_lot_trades','costs','average_gross_capital','average_gross_equity_ratio']}))
        curves.append(pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(case))
        annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual,ignore_index=True).to_csv(ROOT/'annual-comparison.csv',index=False)
    chart=pd.concat(curves,axis=1);chart.to_csv(ROOT/'capital-curves.csv')
    if chart.isna().any().any():raise ValueError('Unequal calendars')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    for row in rows:
        e=chart[row['case']]
        axes[0].plot(e.index,e,label=f"{row['label']} : {row['return_pct']:+.2f}%")
        axes[1].plot(e.index,100*(e/e.cummax().clip(lower=4000)-1))
    axes[0].set_title('B TOP10 — budgets de risque appariés, 2021–octobre 2026')
    axes[0].set_ylabel('Capital (USD)');axes[0].legend(fontsize=8)
    axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'validation.json',dict(status='PASS',cases=list(CASES),production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=4,total=4,results=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def all_cases(workers):
    prepare();(ROOT/'logs').mkdir(exist_ok=True);pending=list(CASES);active=[];failed=[]
    while pending or active:
        while pending and len(active)<workers:
            case=pending.pop(0)
            if (output(case).parent/'budget-validation.json').exists():continue
            stream=(ROOT/'logs'/(case+'.log')).open('ab')
            proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
                    stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((case,proc,stream))
        for item in active[:]:
            case,proc,stream=item
            if proc.poll() is not None:
                stream.close();active.remove(item)
                if proc.returncode:failed.append(case)
        atomic_json(ROOT/'progress.json',dict(status='REPLAYING',total=4,
                    completed=sum((output(c).parent/'budget-validation.json').exists() for c in CASES),
                    running=[c for c,_,_ in active],pending=pending,failed=failed,
                    updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if active:time.sleep(5)
    if failed:raise ValueError('Failed: '+', '.join(failed))
    finish()


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=list(CASES));p.add_argument('--workers',type=int,default=2)
    p.add_argument('--pilot',action='store_true');a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:all_cases(a.workers)


if __name__=='__main__':main()
