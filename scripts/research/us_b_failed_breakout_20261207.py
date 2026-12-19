"""One predeclared first-session invalidation exit, in isolated B research only."""
import argparse
from datetime import datetime,timezone
import inspect
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd
from scripts.research import us_q051_price_repair_20261129 as reference
from scripts.research.us_b_calibration_replays_20261205 import link
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_b_failed_breakout/20261207-v1')
CASES={'CONTROL':'B TOP10 — témoin','INVALIDATION':'B TOP10 — cassure invalidée première séance'}
REASON='FIRST_SESSION_FAILED_BREAKOUT'


def reference_files(files):
    """Accept only the proven LF->CRLF reencoding of the archived runner."""
    result=dict(files);notes=[]
    for name,expected in files.items():
        path=Path(name);actual=digest(path)
        if actual==expected:continue
        normalized=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        if path.resolve()!=Path(reference.__file__).resolve() or normalized!=expected:
            raise ValueError('Frozen source differs beyond runner line endings: '+name)
        result[name]=actual
        notes.append(dict(path=name,archived_sha256=expected,current_sha256=actual,
                          current_LF_sha256=normalized,classification='IDENTICAL_SOURCE_TEXT_CRLF_ONLY'))
    return result,notes


def candidates(signals,high,close):
    if not high.index.equals(close.index) or not high.columns.equals(close.columns):raise ValueError('Different price grids')
    if high.index.has_duplicates or high.columns.has_duplicates or not high.index.is_monotonic_increasing:
        raise ValueError('Ambiguous historical prices')
    h=high.where(np.isfinite(high)&high.gt(0));c=close.where(np.isfinite(close)&close.gt(0))
    level=h.rolling(20,min_periods=20).max().shift(1)
    rows=high.index.get_indexer(pd.to_datetime(signals.trade_date));cols=high.columns.get_indexer(signals.symbol)
    if (rows<0).any() or (cols<0).any():raise ValueError('Signal outside frozen prices')
    out=signals[['trade_date','symbol']].copy();out['resistance']=level.to_numpy()[rows,cols]
    out['signal_close']=c.to_numpy()[rows,cols]
    out['qualified']=np.isfinite(out.resistance)&np.isfinite(out.signal_close)
    out['breakout']=out.qualified&out.signal_close.gt(out.resistance)
    return out


def close_campaign(record,store,repo,book,config,stamp):
    """Native cancel/reconcile/EXIT/fill bookkeeping; no horizon mutation."""
    from backtesting.winner_intraday import ReplayBroker,MemoryCampaignStore
    from execution_engine.winner_runtime import WinnerCampaignRuntime,TERMINAL
    from execution_engine.winner_broker import make_intent
    from execution_engine.models import IntentRole
    if not isinstance(book,ReplayBroker) or not isinstance(store,MemoryCampaignStore):
        raise ValueError('Research invalidation exits require an in-memory replay')
    rt=WinnerCampaignRuntime(store,repo,book,config,market=lambda *_:{},risk=lambda *_:{},now=stamp)
    row=store.get(record['state']['campaign_id']);rt.state,rt.version=row['state'],row['version']
    original_due=rt.state['due_open'];rt.reconcile();rt.reconcile_lots()
    if rt.pending():raise ValueError('Unresolved operation before invalidation exit')
    for lot in rt.state['lots']:
        if not lot['remaining']:continue
        for field in ('stop_order_id','tp_order_id'):
            if lot.get(field):
                raw=book.cancel(lot[field]);rt.apply_lot_sale(lot,raw);rt.save()
                if raw['status'] not in TERMINAL:raise ValueError('Protection cancel unconfirmed')
    quantity=sum(l['remaining'] for l in rt.state['lots'])
    if quantity:
        position=next((p for p in book.positions() if p['symbol']==rt.state['symbol']),None)
        if position is None or position['side']!='long' or position['qty']!=quantity:
            raise ValueError('Invalidation lot/broker mismatch')
        intent=make_intent(rt.state,rt.state['campaign_id']+'-research-failed-breakout',quantity=quantity,
              side='sell',role=IntentRole.EXIT,order_type='market',price=book.marks[rt.state['symbol']])
        op=rt.reserve('EXIT',intent,booked_quantity=0,execution_timing='NEXT_OFFICIAL_OPEN',exit_reason=REASON)
        order=book.submit(rt.state,intent);op.update(status='SUBMITTED',broker_id=order.broker_order_id);rt.save();rt.reconcile()
    if any(l['remaining'] for l in rt.state['lots']):raise ValueError('Incomplete invalidation exit')
    if rt.state['due_open']!=original_due:raise ValueError('Native horizon changed')
    rt.state['status']='CLOSED';rt.save()
    return quantity


class Invalidation:
    def __init__(self,panel,close,*,enabled):
        self.lookup={(pd.Timestamp(r.trade_date).date(),r.symbol):r for r in panel.itertuples()}
        self.close=close;self.enabled=enabled;self.pending={};self.receipts=[];self.seen=set()

    def observe(self,day,closing,store,book,calendar):
        from common.winner_pyramiding import aware,regular_bounds
        previous=calendar.previous_session(day)
        for record in store.rows(active_only=False):
            state=record['state'];key=state['campaign_id'];first=state.get('first_fill_at')
            if not first or aware(first).astimezone(__import__('zoneinfo').ZoneInfo('America/New_York')).date()!=day or key in self.seen:continue
            self.seen.add(key);symbol=state['symbol'];row=self.lookup.get((previous,symbol))
            receipt=dict(campaign_id=key,symbol=symbol,signal_date=str(previous),entry_day=str(day),
                  observed_at=closing.isoformat(),enabled=self.enabled)
            if row is None or not row.qualified:
                receipt.update(status='UNKNOWN_HISTORY_KEEP_NATIVE');self.receipts.append(receipt);continue
            receipt.update(resistance=float(row.resistance),signal_close=float(row.signal_close),breakout=bool(row.breakout))
            if not row.breakout:
                receipt.update(status='NOT_A_SIGNAL_DAY_BREAKOUT');self.receipts.append(receipt);continue
            if not any(l['remaining'] for l in state['lots']):
                receipt.update(status='NATIVE_EXIT_FIRST_SESSION');self.receipts.append(receipt);continue
            value=float(self.close.at[pd.Timestamp(day),symbol])
            if not math.isfinite(value) or value<=0:
                receipt.update(status='UNKNOWN_FIRST_CLOSE_KEEP_NATIVE');self.receipts.append(receipt);continue
            receipt.update(first_close=value,invalidated=value<float(row.resistance))
            if value>=row.resistance:
                receipt.update(status='LEVEL_HELD_KEEP_NATIVE');self.receipts.append(receipt);continue
            due=regular_bounds(calendar.next_session(day))[0]
            receipt.update(status='SCHEDULED' if self.enabled else 'CONTROL_WOULD_EXIT',due=due.isoformat())
            self.receipts.append(receipt)
            if self.enabled:self.pending[key]=receipt

    def execute(self,stamp,store,repo,book,config,bars):
        from common.winner_pyramiding import aware
        for key,receipt in list(self.pending.items()):
            due=aware(receipt['due'])
            if stamp<due:continue
            if stamp!=due:raise ValueError('Missed invalidation opening; no later favorable substitution')
            if not aware(receipt['observed_at'])<stamp:raise ValueError('Future invalidation evidence')
            record=store.get(key);symbol=receipt['symbol']
            if symbol not in bars:raise ValueError('No observed opening for invalidation exit')
            before=len(book.trades)
            quantity=close_campaign(record,store,repo,book,config,stamp)
            receipt.update(status='EXECUTED' if quantity else 'STANDING_EXIT_FIRST',executed_at=stamp.isoformat(),quantity=quantity,
                  exit_price=float(bars[symbol]['open']) if quantity else None)
            for trade in book.trades[before:]:
                trade.update(invalidation_observed_at=receipt['observed_at'],invalidation_resistance=receipt['resistance'])
            del self.pending[key]


def adapted_replay(policy):
    """Two checked call sites, worker memory only; never edits the native engine."""
    import backtesting.winner_intraday as native
    source=inspect.getsource(inspect.unwrap(native.run_winner_replay))
    opening='            book.resolve(bars, opening=True)'
    closing='        # Financing convention mirrors BacktestEngine: annual /252 sessions.'
    if source.count(opening)!=1 or source.count(closing)!=1:raise ValueError('Native adapter anchors changed')
    source=source.replace(opening,opening+'\n            if offset==0:\n                research_exit.execute(stamp,store,repo,book,exec_cfg,bars)')
    source=source.replace(closing,'        research_exit.observe(day,closing,store,book,calendar)\n'+closing)
    namespace=dict(native.__dict__,research_exit=policy)
    exec(compile(source,'<isolated_research_failed_breakout>','exec'),namespace)
    return namespace['run_winner_replay']


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():reference.verify(reference.read(ROOT/'protocol.json')['files']);return
    plan=reference.read(reference.ROOT/'protocol.json');files,reencoding=reference_files(plan['files'])
    high=pd.read_parquet(reference.ROOT/'inputs/high.parquet');close=pd.read_parquet(reference.ROOT/'inputs/close.parquet')
    signals=pd.read_parquet(reference.ROOT/'inputs/signals-B.parquet');panel=candidates(signals,high,close)
    panel.to_parquet(ROOT/'candidate-audit.parquet',index=False)
    for path in [Path(__file__),Path('tests/test_us_b_failed_breakout_research.py'),ROOT/'candidate-audit.parquet',
                 reference.ROOT/'cases/B/validation.json',reference.ROOT/'cases/B/result/report.json',
                 reference.ROOT/'cases/B/result/equity-daily.csv',reference.ROOT/'cases/B/result/trades.csv']:
        files[str(path)]=digest(path)
    for case in CASES:
        folder=ROOT/'variants'/case;(folder/'inputs').mkdir(parents=True,exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions','signals-B']:
            target=folder/'inputs'/(name+'.parquet');link(reference.ROOT/'inputs'/target.name,target);files[str(target)]=digest(target)
        target=folder/'tapes.json';link(reference.ROOT/'tapes.json',target);files[str(target)]=digest(target)
    counts=panel.groupby(pd.to_datetime(panel.trade_date).dt.year).agg(signals=('symbol','size'),
             qualified=('qualified','sum'),breakouts=('breakout','sum'))
    counts.to_csv(ROOT/'candidate-counts.csv')
    plan.update(files=files,cases=CASES,source_reencoding=reencoding,study='B TOP10: one first-session failed-breakout exit',
        rule=dict(resistance='max(high[J-20..J-1]), complete 20 official sessions; frozen at J',
          qualifies='close[J] strictly above resistance',entry='Unchanged native daily open J+1 for ALL B candidates',
          trigger='Held after native first-session protections and close[J+1] strictly below frozen resistance',
          exit='Official open J+2; standing SL gap fills first; journaled whole remaining quantity',
          unknowns='Keep native position and log; never delete future-incomplete paths',
          capital='Freed capital available after sale, before native new daily entries',
          reentry='Native rules unchanged; no added blacklist',threshold_search=False),
        baseline=str(reference.ROOT/'cases/B/result'),production_changes=False,SQL_writes=0,provider_calls=0,
        GPT_calls=0,broker_orders=0,independent_holdout=False,created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    if (ROOT/'workflow-failure.json').exists():
        (ROOT/'workflow-failure.json').rename(ROOT/'preflight-line-ending-failure.json')
    for case in CASES:atomic_json(ROOT/'variants'/case/'protocol.json',plan)
    atomic_json(ROOT/'progress.json',dict(status='READY',total=2,completed=0,
                signals=len(panel),breakouts=int(panel.breakout.sum()),unknown=int((~panel.qualified).sum())))


def output(case):return ROOT/'variants'/case/'cases/B/result'


def run_case(case,pilot=False):
    import backtesting.winner_intraday as native
    root=ROOT/'variants'/case
    close=pd.read_parquet(root/'inputs/close.parquet');panel=pd.read_parquet(ROOT/'candidate-audit.parquet')
    policy=Invalidation(panel,close,enabled=case=='INVALIDATION')
    with patch.object(reference,'ROOT',root),patch.object(native,'run_winner_replay',adapted_replay(policy)):
        reference.run_case('B',pilot=pilot)
        folder=root/('pilot' if pilot else 'cases')/'B';out=folder/'result'
        pd.DataFrame(policy.receipts).to_csv(out/'invalidation-decisions.csv',index=False)
        atomic_json(out/'invalidation-pending.json',policy.pending)
        report=reference.read(out/'report.json');report.update(research_case=case,label=CASES[case],
              signals_unchanged=True,exit_policy_changed=case=='INVALIDATION',research_protocol=str(ROOT/'protocol.json'))
        atomic_json(out/'report.json',report);reference.validate_case('B',pilot=pilot)
    if not pilot:
        if reference.read(out/'configuration.json')['portfolio']!=reference.read(reference.ROOT/'cases/B/result/configuration.json')['portfolio']:
            raise ValueError('Native portfolio configuration changed')
        if case=='CONTROL':
            for name in ['equity-daily.csv','trades.csv','events.csv']:
                pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(reference.ROOT/'cases/B/result'/name))
        decisions=pd.DataFrame(policy.receipts)
        executed=decisions[decisions.status.eq('EXECUTED')] if len(decisions) else decisions
        if len(executed):
            if not (pd.to_datetime(executed.observed_at,utc=True)<pd.to_datetime(executed.executed_at,utc=True)).all():
                raise ValueError('Noncausal realized exit')
        atomic_json(out.parent/'exit-validation.json',dict(status='PASS',case=case,control_identical=case=='CONTROL',
                    native_configuration_identical=True,decisions=len(decisions),early_exits=len(executed),
                    pending_at_terminal=len(policy.pending),no_horizon_mutation=True))


def finish():
    rows=[];curves=[];annual=[]
    for case,label in CASES.items():
        out=output(case);proof=reference.read(out.parent/'exit-validation.json')
        if proof['status']!='PASS':raise ValueError('Unqualified replay')
        r=reference.read(out/'report.json')
        rows.append(dict(case=case,label=label,early_exits=proof['early_exits'],**{k:r[k] for k in
            ['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','costs',
             'average_winning_pnl','average_losing_pnl','average_winning_holding_days','average_losing_holding_days',
             'average_gross_capital','average_gross_equity_ratio']}))
        curves.append(pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(case))
        annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual,ignore_index=True).to_csv(ROOT/'annual-comparison.csv',index=False)
    chart=pd.concat(curves,axis=1);chart.to_csv(ROOT/'capital-curves.csv')
    if chart.isna().any().any():raise ValueError('Different calendars')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    for r in rows:
        e=chart[r['case']];axes[0].plot(e.index,e,label=f"{r['label']} : {r['return_pct']:+.2f}%")
        axes[1].plot(e.index,100*(e/e.cummax().clip(lower=4000)-1))
    axes[0].set_title('B TOP10 — invalidation de cassure première séance, SL5/open11')
    axes[0].set_ylabel('Capital (USD)');axes[0].legend(fontsize=9);axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    # Matched original positions isolate missed winners from capital/reentry effects.
    decisions=pd.read_csv(output('CONTROL')/'invalidation-decisions.csv')
    targets=decisions[decisions.status.eq('CONTROL_WOULD_EXIT')]
    trades=pd.read_csv(output('CONTROL')/'trades.csv')
    opening=pd.read_parquet(reference.ROOT/'inputs/open.parquet');matched=[]
    for row in targets.itertuples():
        g=trades[trades.campaign_id.eq(row.campaign_id)]
        for t in g.itertuples():
            day=pd.Timestamp(row.due).tz_convert('America/New_York').tz_localize(None).normalize()
            price=float(opening.at[day,row.symbol]) if day in opening.index else np.nan
            if not np.isfinite(price) or pd.Timestamp(t.exit_date)<pd.Timestamp(row.due):continue
            # Do not credit a counterfactual early sale with later dividends.
            # The frozen B control has no dividend-bearing lots; fail if that changes.
            if t.dividends!=0:raise ValueError('Matched dividend entitlement needs a dated counterfactual')
            early=t.quantity*(price-t.entry_price)-t.entry_fees-t.quantity*price*.0008
            matched.append(dict(campaign_id=row.campaign_id,symbol=row.symbol,entry_date=t.entry_date,
                early_exit_date=row.due,early_exit_price=price,native_exit_date=t.exit_date,
                native_exit_price=t.exit_price,quantity=t.quantity,native_pnl=t.pnl,early_pnl=early,
                delta_pnl=early-t.pnl,native_winner=t.pnl>0,early_winner=early>0,
                definition='Fixed original quantity, excludes financing attribution; not a portfolio return'))
    m=pd.DataFrame(matched);m.to_csv(ROOT/'matched-control-exits.csv',index=False)
    stats=dict(evaluable=len(m),native_winners=int(m.native_winner.sum()) if len(m) else 0,
              early_winners=int(m.early_winner.sum()) if len(m) else 0,
              fixed_quantity_pnl_difference=float(m.delta_pnl.sum()) if len(m) else 0.)
    atomic_json(ROOT/'validation.json',dict(status='PASS',control_identical=True,production_changes=False,
                no_ex_post_trade_removal=True,matched_original_positions=stats))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=2,total=2,results=rows,matched=stats))
    print(json.dumps(dict(results=rows,matched=stats),ensure_ascii=False),flush=True)


def all_cases():
    prepare();(ROOT/'logs').mkdir(exist_ok=True);active=[];failed=[]
    for case in CASES:
        if (output(case).parent/'exit-validation.json').exists():continue
        stream=(ROOT/'logs'/(case+'.log')).open('ab')
        proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
             stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        active.append((case,proc,stream))
    while active:
        for item in active[:]:
            case,proc,stream=item
            if proc.poll() is not None:
                stream.close();active.remove(item)
                if proc.returncode:failed.append(case)
        atomic_json(ROOT/'progress.json',dict(status='REPLAYING',total=2,
             completed=sum((output(c).parent/'exit-validation.json').exists() for c in CASES),
             running=[c for c,_,_ in active],failed=failed,updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if active:time.sleep(5)
    if failed:raise ValueError('Failed: '+', '.join(failed))
    finish()


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=list(CASES));p.add_argument('--pilot',action='store_true');a=p.parse_args()
    try:
        if a.phase=='prepare':prepare()
        elif a.phase=='case':run_case(a.case,a.pilot)
        elif a.phase=='finish':finish()
        else:all_cases()
    except Exception as exc:
        if a.phase=='all':atomic_json(ROOT/'workflow-failure.json',dict(status='FAILED',error=str(exc),at_utc=datetime.now(timezone.utc).isoformat()))
        raise


if __name__=='__main__':main()
