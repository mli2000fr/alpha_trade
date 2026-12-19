"""Independent B counterfactuals: net loss streak, 80% entry cap, short penalty.

No fit/LLM/provider/broker calls or production changes. Earnings scenario is
explicitly NOT_RUN: historical forecasts were not archived before decisions.
"""
import argparse
from contextlib import ExitStack
from dataclasses import replace
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_b_two_experiments_20261210 as base
from scripts.research import us_q051_price_repair_20261129 as archive
from scripts.research.b_targeted_protection_20261210 import installed,TwoStopPenalty
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_b_targeted_protection/20261210-v1')
CASES={'CONTROL':'B TOP10 témoin', 'NET_STREAK':'B — pertes consécutives après frais',
    'CAP80':'B — plafond des nouveaux achats 80 %', 'TWO_SL_HALF10':'B — deux SL/30 séances, demi-taille 10 séances'}


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        plan=archive.read(ROOT/'protocol.json');archive.verify(plan['files']);return plan
    old=archive.read(base.ROOT/'protocol.json');archive.verify(old['files'])
    audit=archive.read(ROOT/'earnings-calendar-audit.json')
    years={int(r['year']):r for r in audit['years']}
    if any(int(years[y]['versions_observed_before_event']) for y in range(2021,2026)):
        raise ValueError('Calendar evidence changed; review before fixing protocol')
    paths=[Path(__file__),Path('scripts/research/b_targeted_protection_20261210.py'),
        Path('tests/test_b_targeted_protection.py'),ROOT/'earnings-calendar-audit.json',
        Path('execution_engine/winner_live_risk.py'),Path('risk_management/concentration.py')]
    plan={**old,'cases':CASES,'files':{**old['files'],**{str(p):digest(p) for p in paths}},
        'study':'B TOP10 independent local risk protections',
        'normalization':None,'downside_target':None,
        'variants':dict(NET_STREAK='Native FIFO consecutive-loss counter; charge actual8bps both legs to price PnL. Same native streak/blacklist/trade-window limits. Excludes dividend/financing attribution; other cases retain original gross convention.',
            CAP80='Only native max_gross_exposure for NEW entries changes1.0->0.8; entry risk1.25%, position20%, margin capacity2x unchanged. No forced sales; price drift may exceed80%.',
            TWO_SL_HALF10='After any two actually executed STOP/STOP_GAP exits in last30NYSEsessions inclusive, halve the native approved quantity (floor). Applies from known stop through next10sessions; resume11th; new qualifying stop restarts10sessions. Same fixed TOP10, no promotion, no forced sales. Other native controls unchanged.'),
        'earnings_scenario':dict(status='NOT_RUN_HISTORICAL_SCHEDULE_UNQUALIFIED',
            intended_rule='Half new entry if a scheduled earnings event falls between entry and open11, only forecast versions known before the order.',
            reason='Current calendar versions for2021–2025 all observed2026. No historical forecast-version table. Actual event dates cannot substitute for schedules known at J.',
            audit=str(ROOT/'earnings-calendar-audit.json')),
        'control_gate':'Exact archived B trades and daily equity; all variants unchanged prices, models, fees and native approval.',
        'optimization':'Research in-memory deadline fast path before due_open-10min only; full control identity required.',
        'evaluation_window':dict(start='2024-11-26',end='2025-04-08',role='Diagnostic only; parameters not selected on this window'),
        'created_at_utc':datetime.now(timezone.utc).isoformat()}
    atomic_json(ROOT/'protocol.json',plan)
    atomic_json(ROOT/'progress.json',dict(status='READY',total=4,earnings=plan['earnings_scenario']['status']))
    return plan


def run_case(case,pilot=False):
    from backtesting.simulator import BacktestEngine
    from common.config_loader import replay_market_registry
    from common.market_calendar import get_market_calendar
    plan=prepare();native_config=archive.witness.configuration;native_run=BacktestEngine.run
    with replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)):
        cal=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
        sessions=cal.session_dates(pd.Timestamp('2020-01-01').date(),pd.Timestamp('2027-01-01').date())
    ledger=TwoStopPenalty(sessions) if case=='TWO_SL_HALF10' else None
    def configuration():
        cfg=native_config()
        if case=='CAP80':cfg.risk_config=replace(cfg.risk_config,max_gross_exposure=.8)
        return cfg
    def run(engine,*args,**kwargs):
        if kwargs.get('winner_entry_risk_policy') is not None:raise ValueError('Unexpected sizing overlay')
        if ledger:kwargs['winner_entry_risk_policy']=ledger
        return native_run(engine,*args,**kwargs)
    folder=ROOT/('pilot' if pilot else 'cases')/case
    if (folder/'targeted-validation.json').exists():return
    with ExitStack() as stack:
        stack.enter_context(patch.object(base,'ROOT',ROOT));stack.enter_context(patch.object(base,'CASES',CASES))
        stack.enter_context(patch.object(base,'prepare',lambda:plan))
        stack.enter_context(patch.object(archive.witness,'configuration',configuration))
        stack.enter_context(patch.object(BacktestEngine,'run',run))
        changed=stack.enter_context(installed(ledger,net_losses=case=='NET_STREAK'))
        base.run_case(case,pilot)
    out=folder/'result'
    atomic_json(out/'net-concentration-differences.json',changed)
    if ledger:
        atomic_json(out/'penalty-triggers.json',ledger.triggers)
        pd.DataFrame(ledger.receipts).to_csv(out/'penalty-sizing.csv',index=False)
        receipts=pd.DataFrame(ledger.receipts)
        if (receipts.final_quantity>receipts.native_quantity).any():raise ValueError('Penalty enlarged native size')
        t=pd.read_csv(out/'trades.csv')
        for event in ledger.triggers:
            found=t[t.campaign_id.eq(event['campaign_id']) & t.exit_reason.isin(['STOP','STOP_GAP'])]
            if len(found)!=1 or pd.Timestamp(found.exit_date.iloc[0])!=pd.Timestamp(event['known_at']):
                raise ValueError('Penalty uses unavailable or hypothetical stop')
    atomic_json(folder/'targeted-validation.json',dict(status='PASS',case=case,pilot=pilot,
        control_identity=case=='CONTROL' and not pilot,no_position_enlargement=True,production_changes=False))


def finish():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plan=prepare();rows=[];curves=[];annual=[];windows=[]
    for case,label in CASES.items():
        folder=ROOT/'cases'/case;out=folder/'result'
        if archive.read(folder/'targeted-validation.json').get('pilot'):raise ValueError('Pilot is not final')
        with patch.object(base,'ROOT',ROOT):base.validate(case)
        report=archive.read(out/'report.json')
        keys=['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','average_gross_capital',
            'maximum_gross_capital','average_gross_equity_ratio','average_winning_pnl','average_losing_pnl','costs']
        e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
        rows.append(dict(case=case,label=label,**{k:report[k] for k in keys}))
        curves.append(e.rename(label));annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
        left=pd.Timestamp(plan['evaluation_window']['start']);right=pd.Timestamp(plan['evaluation_window']['end'])
        segment=e.loc[left:right];before=e.loc[e.index<left];after=e.loc[e.index>right]
        t=pd.read_csv(out/'trades.csv');exit=pd.to_datetime(t.exit_date,utc=True)
        trades=t[(exit.dt.tz_localize(None).dt.normalize()>=left)&(exit.dt.tz_localize(None).dt.normalize()<=right)]
        windows.append(dict(case=case,window_start=str(left.date()),window_end=str(right.date()),
            window_return_pct=100*(segment.iloc[-1]/segment.iloc[0]-1),
            window_close_dd_pct=100*(segment/segment.cummax()-1).min(),
            before_return_pct=100*(before.iloc[-1]/4000-1),
            after_return_pct=100*(after.iloc[-1]/segment.iloc[-1]-1),
            closed_trades=len(trades),win_pct=100*trades.pnl.gt(0).mean()))
    chart=pd.concat(curves,axis=1)
    spy=pd.read_parquet(archive.ROOT/'inputs/close.parquet',columns=['SPY']).SPY
    chart['SPY — prix, hors dividendes']=4000*spy.reindex(chart.index)/spy.loc[spy.index<chart.index[0]].iloc[-1]
    chart.to_csv(ROOT/'capital-comparison.csv');pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual).to_csv(ROOT/'annual-comparison.csv',index=False)
    pd.DataFrame(windows).to_csv(ROOT/'window-comparison.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=(14,9),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    chart.plot(ax=axes[0]);axes[0].set_ylabel('Capital ($)');axes[0].set_title('B TOP10 — protections ciblées, 2021–2026')
    (100*(chart/chart.cummax().clip(lower=4000)-1)).plot(ax=axes[1],legend=False)
    axes[1].set_ylabel('DD clôture (%)')
    for ax in axes:ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=4,total=4,
        earnings=plan['earnings_scenario']['status'],results=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=CASES);p.add_argument('--pilot',action='store_true');a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        plan=prepare();(ROOT/'logs').mkdir(exist_ok=True);running=[];failed=[]
        for case in CASES:
            stream=(ROOT/'logs'/(case+'.log')).open('ab')
            proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            running.append((case,proc,stream))
        while running:
            for case,proc,stream in running[:]:
                if proc.poll() is not None:
                    stream.close();running.remove((case,proc,stream))
                    if proc.returncode:failed.append(case)
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in running],failed=failed,
                completed=len(list((ROOT/'cases').glob('*/targeted-validation.json'))),total=4,
                earnings=plan['earnings_scenario']['status']))
            if running:time.sleep(5)
        if failed:raise ValueError('Failed cases '+str(failed))
        finish()


if __name__=='__main__':main()
