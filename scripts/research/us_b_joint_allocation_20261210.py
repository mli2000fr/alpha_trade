"""Matched B/native, B/sequential-C and B/joint-C; isolated local research."""
import argparse
from contextlib import ExitStack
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
from scripts.research import us_b_c_budget_20261130 as previous
from scripts.research.b_joint_allocation_20261210 import JointAllocation
from scripts.research.b_targeted_protection_20261210 import installed
from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_b_joint_allocation/20261210-v1')
CASES={'CONTROL':'B TOP10 témoin','SEQUENTIAL_C':'B + C séquentiel','JOINT_C':'B + C allocation commune'}
STATES=previous.ROOT/'variants/B_C/inputs/states.parquet'


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        plan=archive.read(ROOT/'protocol.json');archive.verify(plan['files']);return plan
    old=archive.read(base.ROOT/'protocol.json');archive.verify(old['files'])
    paths=[Path(__file__),Path('scripts/research/b_joint_allocation_20261210.py'),
        Path('scripts/research/b_targeted_protection_20261210.py'),Path('tests/test_b_joint_allocation.py'),
        Path('scripts/research/q051_modulated_budget_20261130.py'),Path('scripts/research/q051_adaptive_budget_20261130.py'),
        STATES,previous.ROOT/'validation.json']
    for case in ['B_CONTROL','B_C']:
        out=previous.result_path(case)
        paths.extend(out/n for n in ['equity-daily.csv','trades.csv','events.csv'])
    plan={k:old[k] for k in ['start','end','initial_equity','reference','selection','annual_reset','protections','sizing','costs',
        'price_basis','limitations','provider_calls','SQL_writes','broker_orders','GPT_calls','production_changes']}
    plan.update(cases=CASES,files={**old['files'],**{str(p):digest(p) for p in paths}},
        study='B TOP10 identical C states/targets; sequential versus one common coefficient for new daily basket',
        states=str(STATES),targets='25% normal,20% alert; same prior-close C states. Lookback60, sample covariance*252.',
        joint_protocol='Probe native risk without creating orders, against same pre-buy snapshot; rank-stable existing slot cap; solve one lambda in[0,1] for complete remaining basket using covariance, cash, gross cap and full-proposal fee reserve. Floor shares and remove below-minimum notionals; check rounded portfolio risk; no redistribution or promotion.',
        actual_admission='Run unchanged native admission again with planned per-symbol quantity ceiling. Any further native veto/reduction remains authoritative and is journalled.',
        held_positions='Unchanged SL5/open11, no resizing/liquidation of held positions; existing risk above target blocks new basket.',
        share_rounding='Whole shares; common planned scale is approximate after floors/minimum notional/native reapproval. No fractional-trading assumption.',
        portfolio_snapshot='All planning inputs observable at same official J+1 opening; covariance/state only through signal J; no future intraday completeness gate.',
        control_gate='B and sequential-C must reproduce their archived trades, daily equity and events exactly.',
        test_scope='2021–2026 already explored; no new independent holdout, training or parameter grid.',
        created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan);atomic_json(ROOT/'progress.json',dict(status='READY',total=3))
    return plan


def run_case(case,pilot=False):
    from backtesting.simulator import BacktestEngine
    plan=prepare();native_run=BacktestEngine.run
    close=pd.read_parquet(archive.ROOT/'inputs/close.parquet');states=pd.read_parquet(STATES)
    policy=(JointAllocation(close,states) if case=='JOINT_C' else ModulatedBudget(close,states) if case=='SEQUENTIAL_C' else None)
    folder=ROOT/('pilot' if pilot else 'cases')/case
    if (folder/'joint-validation.json').exists():return
    def run(engine,*args,**kwargs):
        if kwargs.get('winner_entry_risk_policy') is not None:raise ValueError('Unexpected existing overlay')
        kwargs['winner_entry_risk_policy']=policy
        return native_run(engine,*args,**kwargs)
    with ExitStack() as stack:
        stack.enter_context(patch.object(base,'ROOT',ROOT));stack.enter_context(patch.object(base,'CASES',CASES))
        stack.enter_context(patch.object(base,'prepare',lambda:plan))
        stack.enter_context(patch.object(BacktestEngine,'run',run));stack.enter_context(installed())
        if case=='JOINT_C':stack.enter_context(policy.installed())
        base.run_case(case,pilot)
    out=folder/'result'
    if policy is not None:pd.DataFrame(policy.receipts).to_csv(out/'allocation-decisions.csv',index=False)
    if case=='JOINT_C':
        pd.DataFrame(policy.days).to_csv(out/'daily-joint-budget.csv',index=False)
        pd.DataFrame(policy.plans).to_csv(out/'candidate-plans.csv',index=False)
    validate(case,pilot)


def validate(case,pilot=False):
    folder=ROOT/('pilot' if pilot else 'cases')/case;out=folder/'result'
    with patch.object(base,'ROOT',ROOT):base.validate(case,pilot)
    if not pilot and case in ('CONTROL','SEQUENTIAL_C'):
        expected=previous.result_path('B_CONTROL' if case=='CONTROL' else 'B_C')
        for name in ['equity-daily.csv','trades.csv','events.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(expected/name))
    details={}
    if case=='JOINT_C':
        days=pd.read_csv(out/'daily-joint-budget.csv');plans=pd.read_csv(out/'candidate-plans.csv')
        receipts=pd.read_csv(out/'allocation-decisions.csv')
        if days.reason.eq('UNQUALIFIED_JOINT_HISTORY').any():raise ValueError('Incomplete covariance; cannot compare silently')
        if not days.scale.between(0,1).all():raise ValueError('Invalid common scalar')
        eligible=plans[plans.slot_eligible]
        expected=np.floor(eligible.quantity*eligible.scale).astype(int)
        if ((eligible.planned_quantity!=expected)&eligible.planned_quantity.ne(0)).any():raise ValueError('Not a common scalar')
        if (receipts.final_quantity>receipts.planned_quantity).any():raise ValueError('Filled more than joint ceiling')
        numeric=days[days.prior_day.notna()] if 'prior_day' in days else pd.DataFrame()
        positive=numeric[numeric.approved_vol.le(numeric.target+1e-10)]
        planned_positive=set(plans.loc[plans.planned_quantity.gt(0),'time'])
        invalid=numeric[(numeric.approved_vol>numeric.target+1e-10)&numeric.time.isin(planned_positive)]
        if len(invalid):raise ValueError('Rounded common basket exceeds target')
        if len(numeric) and not (pd.to_datetime(numeric.history_end)<pd.to_datetime(numeric.time,utc=True).dt.tz_localize(None).dt.normalize()).all():
            raise ValueError('Future joint covariance')
        events=pd.read_csv(out/'events.csv');buys=events[events.event.eq('BUY_FILL')].copy()
        merged=buys.merge(plans[['time','symbol','planned_quantity']],on=['time','symbol'],how='left',validate='one_to_one')
        if merged.planned_quantity.isna().any() or (merged.quantity>merged.planned_quantity).any():
            raise ValueError('Actual buy outside initial basket')
        details=dict(days=len(days),candidate_plans=len(plans),positive_plans=int(plans.planned_quantity.gt(0).sum()),
            zero_plans=int(plans.planned_quantity.eq(0).sum()),actual_buys=len(buys),
            further_native_reductions=int((receipts.final_quantity<receipts.planned_quantity).sum()),
            integer_risk_adjustments=int(numeric.integer_adjustment_steps.fillna(0).sum()) if len(numeric) else 0)
    atomic_json(folder/'joint-validation.json',dict(status='PASS',case=case,pilot=pilot,
        exact_archived_control=case in ('CONTROL','SEQUENTIAL_C') and not pilot,
        accounting_prices_fees=True,details=details,production_changes=False))


def finish():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[];curves=[];annual=[];opportunities=[]
    baseline=pd.read_csv(ROOT/'cases/CONTROL/result/trades.csv')
    for case,label in CASES.items():
        validate(case);out=ROOT/'cases'/case/'result';r=archive.read(out/'report.json')
        keys=['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','average_gross_capital',
            'maximum_gross_capital','average_gross_equity_ratio','average_winning_pnl','average_losing_pnl','costs']
        rows.append(dict(case=case,label=label,**{k:r[k] for k in keys}))
        e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
        curves.append(e.rename(label));annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
        events=pd.read_csv(out/'events.csv');buys=events[events.event.eq('BUY_FILL')].copy()
        buys['entry_date']=buys.time
        matched=baseline.merge(buys[['symbol','entry_date','quantity']],on=['symbol','entry_date'],how='left',
            suffixes=('','_variant'),validate='one_to_one')
        missed=matched[matched.quantity_variant.isna()]
        opportunities.append(dict(case=case,baseline_entries_missing=len(missed),baseline_winners_missing=int(missed.pnl.gt(0).sum()),
            baseline_losers_missing=int(missed.pnl.lt(0).sum()),baseline_pnl_missing=float(missed.pnl.sum()),
            warning='Diagnostic at baseline quantities, not an executable add-back'))
        matched.to_csv(ROOT/(case+'-baseline-opportunities.csv'),index=False)
    chart=pd.concat(curves,axis=1);spy=pd.read_parquet(archive.ROOT/'inputs/close.parquet',columns=['SPY']).SPY
    chart['SPY — prix, hors dividendes']=4000*spy.reindex(chart.index)/spy.loc[spy.index<chart.index[0]].iloc[-1]
    chart.to_csv(ROOT/'capital-comparison.csv');pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual).to_csv(ROOT/'annual-comparison.csv',index=False)
    pd.DataFrame(opportunities).to_csv(ROOT/'opportunity-comparison.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=(14,9),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    chart.plot(ax=axes[0]);axes[0].set_ylabel('Capital ($)');axes[0].set_title('B TOP10 : budget séquentiel ou allocation commune — 2021–2026')
    (100*(chart/chart.cummax().clip(lower=4000)-1)).plot(ax=axes[1],legend=False)
    axes[1].set_ylabel('DD clôture (%)')
    for ax in axes:ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=3,total=3,results=rows,
        opportunities=opportunities,production_changes=False))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=CASES);p.add_argument('--pilot',action='store_true');a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        prepare();(ROOT/'logs').mkdir(exist_ok=True);running=[];failed=[]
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
                completed=len(list((ROOT/'cases').glob('*/joint-validation.json'))),total=3))
            if running:time.sleep(5)
        if failed:raise ValueError('Failed cases '+str(failed))
        finish()


if __name__=='__main__':main()
