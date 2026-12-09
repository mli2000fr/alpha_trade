"""Two matched B replays after the sealed, past-only video factor audit."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import json
import os
import subprocess
import sys
import time
from unittest.mock import patch

import pandas as pd
from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research import us_video_price_volume_20261205 as audit
from scripts.research.us_b_calibration_replays_20261205 import link
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=audit.ROOT/'replays'
CASES={'CONTROL':'B TOP10 — témoin','COMBINED':'B TOP10 — filtre prix-volume combiné'}


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files']);return
    if replay.read(audit.ROOT/'audit-validation.json')['status']!='PASS':raise ValueError('Audit not qualified')
    plan=replay.read(replay.ROOT/'protocol.json');replay.verify(plan['files']);files=dict(plan['files'])
    for path in [Path(__file__),Path(audit.__file__),audit.ROOT/'protocol.json',audit.ROOT/'audit-validation.json',
                 audit.ROOT/'collection.json',audit.ROOT/'signals-COMBINED.parquet']:
        files[str(path)]=digest(path)
    for case in CASES:
        folder=ROOT/'variants'/case;(folder/'inputs').mkdir(parents=True,exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions']:
            path=folder/'inputs'/(name+'.parquet');link(replay.ROOT/'inputs'/path.name,path);files[str(path)]=digest(path)
        src=replay.ROOT/'inputs/signals-B.parquet' if case=='CONTROL' else audit.ROOT/'signals-COMBINED.parquet'
        path=folder/'inputs/signals-B.parquet';link(src,path);files[str(path)]=digest(path)
        link(replay.ROOT/'tapes.json',folder/'tapes.json');files[str(folder/'tapes.json')]=digest(folder/'tapes.json')
    plan.update(files=files,study='Video price-volume; B versus one fixed combined filter',cases=CASES,
                feature_protocol=str(audit.ROOT/'protocol.json'),production_changes=False,SQL_writes=0,
                broker_orders=0,GPT_calls=0,independent_holdout=False,
                created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    for case in CASES:atomic_json(ROOT/'variants'/case/'protocol.json',plan)


def output(case):return ROOT/'variants'/case/'cases/B/result'


def run_case(case):
    root=ROOT/'variants'/case
    with patch.object(replay,'ROOT',root):
        replay.run_case('B')
        out=output(case);r=replay.read(out/'report.json')
        r.update(research_case=case,label=CASES[case],models_and_scores_unchanged=True,
                 signals_unchanged=case=='CONTROL',filter_protocol=str(audit.ROOT/'protocol.json'))
        atomic_json(out/'report.json',r);replay.validate_case('B')
    actual=replay.read(out/'configuration.json')['portfolio']
    expected=replay.read(replay.ROOT/'cases/B/result/configuration.json')['portfolio']
    if actual!=expected:raise ValueError('Portfolio configuration changed')
    if case=='CONTROL':
        for name in ['equity-daily.csv','events.csv','trades.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(replay.ROOT/'cases/B/result'/name))
    atomic_json(out.parent/'filter-validation.json',dict(status='PASS',case=case,
                identical_portfolio=True,control_identity=case=='CONTROL',source_selection_sha256=digest(root/'inputs/signals-B.parquet')))


def finish():
    rows=[];curves=[];annual=[]
    for case,label in CASES.items():
        out=output(case)
        if replay.read(out.parent/'filter-validation.json')['status']!='PASS':raise ValueError('Unqualified result')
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
    axes[0].set_title('Vidéo — trois mesures prix-volume après B TOP10, SL5/open11')
    axes[0].set_ylabel('Capital (USD)');axes[0].legend(fontsize=9);axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    excluded=pd.read_parquet(audit.ROOT/'selection-audit.parquet');excluded=excluded[excluded.exclude.eq(True)]
    factor=pd.read_parquet(audit.ROOT/'factor-panel.parquet')
    removed=excluded[['trade_date','symbol']].merge(factor[['date','symbol','net_return']],
              left_on=['trade_date','symbol'],right_on=['date','symbol'],how='left',validate='one_to_one')
    removed.to_csv(ROOT/'excluded-signal-outcomes.csv',index=False)
    # Standalone hypothetical outcomes cannot be summed into a portfolio return.
    evaluated=removed.net_return.dropna()
    exclusion=dict(total=len(removed),evaluable=len(evaluated),profitable=int(evaluated.gt(0).sum()),
                   losing=int(evaluated.lt(0).sum()),mean_standalone_net_return=float(evaluated.mean()) if len(evaluated) else None)
    atomic_json(ROOT/'validation.json',dict(status='PASS',cases=list(CASES),control_identical=True,
                no_ex_post_trade_removal=True,production_changes=False,excluded=exclusion))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',results=rows,completed=2,total=2))
    atomic_json(audit.ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',results=rows,excluded=exclusion))
    print(json.dumps(dict(results=rows,excluded=exclusion),ensure_ascii=False),flush=True)


def all_cases():
    audit.ROOT.mkdir(parents=True,exist_ok=True);logs=audit.ROOT/'logs';logs.mkdir(exist_ok=True)
    # The read-only SIP collector can run first in a separate process and resume its pages.
    deadline=time.monotonic()+3600
    while not (audit.ROOT/'collection.json').exists():
        state=replay.read(audit.ROOT/'progress.json')
        if state['status']=='COLLECTION_FAILED':raise ValueError('SIP collection failed; resume the collector first')
        if time.monotonic()>deadline:raise TimeoutError('No completed collection after one hour')
        time.sleep(5)
    if not (audit.ROOT/'audit-validation.json').exists():
        with (logs/'audit.log').open('ab') as stream:
            subprocess.run([sys.executable,'-X','utf8','-u','-m',audit.__name__,'--phase','audit'],
                           stdout=stream,stderr=subprocess.STDOUT,check=True,
                           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    prepare();active=[];failed=[]
    for case in CASES:
        if (output(case).parent/'filter-validation.json').exists():continue
        stream=(logs/(case+'.log')).open('ab')
        proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','scripts.research.us_video_replays_20261205',
               '--phase','case','--case',case],stdout=stream,stderr=subprocess.STDOUT,
               creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));active.append((case,proc,stream))
    while active:
        for item in active[:]:
            case,proc,stream=item
            if proc.poll() is not None:
                stream.close();active.remove(item)
                if proc.returncode:failed.append(case)
        atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in active],failed=failed,
                    completed=sum((output(c).parent/'filter-validation.json').exists() for c in CASES),total=2,
                    updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if active:time.sleep(5)
    if failed:raise ValueError('Failed replay: '+', '.join(failed))
    finish()


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=list(CASES));a=p.parse_args()
    try:
        if a.phase=='prepare':prepare()
        elif a.phase=='case':run_case(a.case)
        elif a.phase=='finish':finish()
        else:all_cases()
    except Exception as exc:
        if a.phase=='all':
            atomic_json(audit.ROOT/'workflow-failure.json',dict(status='FAILED',error=str(exc),
                     at_utc=datetime.now(timezone.utc).isoformat()))
        raise


if __name__=='__main__':main()
