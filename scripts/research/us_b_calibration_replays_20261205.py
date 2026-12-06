"""Capital replays for the three new isolated LONG score policies."""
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

import pandas as pd
from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research import us_b_calibration_refresh_20261205 as models
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=models.ROOT.parent/'model_replays'
CASES={'ANNUAL_POOL':'B annuel — calibration pool Oracle',
       'QUARTER_LOCAL':'B actualisé chaque trimestre — calibration locale',
       'QUARTER_POOL':'B actualisé chaque trimestre — calibration pool Oracle'}


def link(source,target):
    if target.exists():
        if digest(source)!=digest(target):raise ValueError('Changed local input')
        return
    try:os.link(source,target)
    except OSError:shutil.copyfile(source,target)


def prepare():
    if (ROOT/'protocol.json').exists():return
    if replay.read(models.ROOT/'selection-validation.json').get('status')!='PASS':raise ValueError('Selections not qualified')
    ROOT.mkdir(parents=True,exist_ok=True)
    plan=replay.read(replay.ROOT/'protocol.json');replay.verify(plan['files']);files=dict(plan['files'])
    for path in [Path(__file__),models.ROOT/'protocol.json',models.ROOT/'selection-validation.json',
                 models.ROOT/'pooled-calibrators.json',models.ROOT/'classification-by-year.csv']:
        files[str(path)]=digest(path)
    for case in CASES:
        folder=ROOT/'variants'/case;(folder/'inputs').mkdir(parents=True,exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions']:
            path=folder/'inputs'/(name+'.parquet');link(replay.ROOT/'inputs'/path.name,path);files[str(path)]=digest(path)
        path=folder/'inputs/signals-B.parquet';link(models.ROOT/'variants'/case/'signals.parquet',path);files[str(path)]=digest(path)
        link(replay.ROOT/'tapes.json',folder/'tapes.json');files[str(folder/'tapes.json')]=digest(folder/'tapes.json')
    plan.update(files=files,study='B29 LONG actualisation/calibration; identical corrected execution and portfolio rules',
                cases=CASES,baseline=str(replay.ROOT/'cases/B/result'),models_protocol=str(models.ROOT/'protocol.json'),
                eligibility_auc='Frozen local calibration AUC within each annual/quarterly pair; not the AUC of the pooled score',
                production_changes=False,SQL_writes=0,provider_calls=0,GPT_calls=0,broker_orders=0,
                independent_holdout=False,created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    for case in CASES:atomic_json(ROOT/'variants'/case/'protocol.json',plan)


def output(case):return ROOT/'variants'/case/'cases/B/result'


def run_case(case):
    root=ROOT/'variants'/case
    with patch.object(replay,'ROOT',root):
        replay.run_case('B')
        out=output(case);report=replay.read(out/'report.json')
        report.update(models_and_scores_unchanged=False,research_case=case,label=CASES[case],
                      Oracle_scores_unchanged=True,reference='B témoin TOP10, SL5/open11')
        atomic_json(out/'report.json',report)
        replay.validate_case('B')
    actual=replay.read(out/'configuration.json')['portfolio']
    expected=replay.read(replay.ROOT/'cases/B/result/configuration.json')['portfolio']
    if actual!=expected:raise ValueError('Portfolio configuration changed')
    atomic_json(out.parent/'model-validation.json',dict(status='PASS',case=case,
                same_portfolio_and_costs=True,source_selection_sha256=digest(root/'inputs/signals-B.parquet'),
                production_changes=False))


def finish():
    rows=[];curves=[];annual=[]
    specs=[('ANNUAL_CONTROL','B témoin — modèles annuels',replay.ROOT/'cases/B/result')]+[
        (c,label,output(c)) for c,label in CASES.items()]
    for case,label,out in specs:
        if replay.read(out.parent/'validation.json').get('status')!='PASS':raise ValueError('Unqualified result')
        r=replay.read(out/'report.json')
        rows.append(dict(case=case,label=label,**{k:r[k] for k in ['final_equity','return_pct','max_drawdown_pct',
                    'win_pct','closed_lot_trades','costs','average_gross_capital','average_gross_equity_ratio']}))
        curves.append(pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(case))
        annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual,ignore_index=True).to_csv(ROOT/'annual-comparison.csv',index=False)
    chart=pd.concat(curves,axis=1);chart.to_csv(ROOT/'capital-curves.csv')
    if chart.isna().any().any():raise ValueError('Mismatched calendars')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    for r in rows:
        e=chart[r['case']]
        axes[0].plot(e.index,e,label=f"{r['label']} : {r['return_pct']:+.2f}%")
        axes[1].plot(e.index,100*(e/e.cummax().clip(lower=4000)-1))
    axes[0].set_title('B29 — modèles annuels et actualisés, calibration locale et pool Oracle')
    axes[0].set_ylabel('Capital (USD)');axes[0].legend(fontsize=8);axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'validation.json',dict(status='PASS',cases=list(CASES),annual_control_identical=True,
                production_changes=False,independent_holdout=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',results=rows,completed=3,total=3))


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=list(CASES));a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case)
    elif a.phase=='finish':finish()
    else:
        prepare();(ROOT/'logs').mkdir(exist_ok=True)
        # Sequential capital replays limit memory while model inputs remain cached.
        for i,case in enumerate(CASES):
            if (output(case).parent/'model-validation.json').exists():continue
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=case,completed=i,total=3))
            with (ROOT/'logs'/(case+'.log')).open('ab') as stream:
                subprocess.run([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
                               stdout=stream,stderr=subprocess.STDOUT,check=True,
                               creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        finish()


if __name__=='__main__':main()
