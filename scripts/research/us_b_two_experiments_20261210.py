"""Matched annual-model B TOP10 experiments; frozen local data, no production I/O."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd
import requests

from scripts.research import us_q051_price_repair_20261129 as archive
from scripts.research.b_partial_downside_20261210 import calibration, downside_limit, adapted_split_replay
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest

ROOT = Path('artifacts/research/us_b_two_experiments/20261210-v1')
CASES = {'CONTROL':'B TOP10 témoin H10', 'SPLIT':'B TOP10 — moitié H5, solde H15',
    'VOL20':'B TOP10 — budget volatilité 20 %', 'DOWNSIDE':'B TOP10 — budget de baisses communes'}


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (ROOT/'protocol.json').exists():
        return archive.read(ROOT/'protocol.json')
    close = pd.read_parquet(archive.ROOT/'inputs/close.parquet')
    target, normalizer = calibration(close)
    normalizer.to_csv(ROOT/'pre2021-normalization.csv', index=False)
    paths = [archive.ROOT/'inputs'/f'{name}.parquet' for name in
        ['open','high','low','close','volume','actions','sectors','signals-B']]
    paths += [archive.ROOT/'tapes.json', archive.ROOT/'cases/B/result/report.json',
        archive.ROOT/'cases/B/result/equity-daily.csv', archive.ROOT/'cases/B/result/trades.csv',
        Path(__file__),Path('scripts/research/b_partial_downside_20261210.py')]
    for module in ['winner_intraday','winner_portfolio_budget','winner_daily_entry','winner_daily_protection']:
        paths.append(Path('backtesting')/(module+'.py'))
    paths.append(Path('execution_engine/winner_runtime.py'))
    plan = dict(start='2021-01-01', end='2026-10-01', initial_equity=4000., cases=CASES,
        reference='B29, annual causal models, frozen original scores and ranks; TOP179 Oracle -> TOP10 LONG; score>.50/AUCcal>=.50',
        selection=str(archive.ROOT/'inputs/signals-B.parquet'), annual_reset=False,
        protections='SL5; no TP/trailing/reinforcement/confirmation; full entry J+1 daily open; no B4/regime',
        sizing='1.25% entry risk, 20% position cap, 20 positions, min50USD, buy cap1x, margin capacity2x',
        costs='8bps per leg; financing6.5% annual; native cash/dividend accounting',
        split='For >=2 shares: floor(q/2) at open6; residual at open16; one share open11; standing SL5 retained. No refill of LONG ranking.',
        downside='Uncentered PSD second moment of component min(return,0), last60 complete prior sessions, only new buys reduced',
        downside_target=target, ordinary_target=.20,
        normalization='20% times median downside/ordinary risk of equal-weight complete-history baskets; 2019–2020 only, minimum20 names; no test outcomes',
        normalization_observations=len(normalizer), normalization_start=str(normalizer.date.min()),
        normalization_end=str(normalizer.date.max()), exposure_equality_guaranteed=False,
        price_basis=archive.read(archive.ROOT/'protocol.json')['daily_basis'],
        limitations='Retrospective universe/current sectors; incomplete intraday replaced with qualified daily OHLC; years already explored, not independent holdout',
        provider_calls=0, SQL_writes=0, broker_orders=0, GPT_calls=0, production_changes=False,
        files={str(p):digest(p) for p in paths}, created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    return plan


def run_case(case, pilot=False):
    from backtesting.simulator import BacktestEngine, BacktestResult
    from backtesting.winner_campaign_replay import metrics
    import backtesting.winner_intraday as native
    import backtesting.winner_portfolio_budget as policies
    from backtesting.isolation import ReadOnlyReplay
    from common.config_loader import replay_market_registry
    plan = prepare(); archive.verify(plan['files'])
    folder = ROOT/('pilot' if pilot else 'cases')/case
    if (folder/'validation.json').exists():
        return
    out = folder/'result'; out.mkdir(parents=True,exist_ok=True)
    cfg = archive.witness.configuration()
    if pilot: cfg.end_date=pd.Timestamp('2021-02-26').date()
    fields = {n:pd.read_parquet(archive.ROOT/'inputs'/(n+'.parquet')) for n in ['open','high','low','close','volume']}
    sectors=pd.read_parquet(archive.ROOT/'inputs/sectors.parquet')
    actions=pd.read_parquet(archive.ROOT/'inputs/actions.parquet')
    signals=pd.read_parquet(archive.ROOT/'inputs/signals-B.parquet')
    budget=policies.PortfolioRiskPolicy(fields['close'],target=(plan['downside_target'] if case=='DOWNSIDE' else .20)) if case in ('VOL20','DOWNSIDE') else None
    atomic_json(folder/'protocol.json',{**plan,'case':case})
    atomic_json(out/'configuration.json',dict(profile=case,portfolio=asdict(cfg)))
    def tick(done,total,day):
        atomic_json(folder/'progress.json',dict(status='REPLAYING',completed=done,total=total,last_date=str(day),updated_at_utc=datetime.now(timezone.utc).isoformat()))
    with ExitStack() as stack:
        stack.enter_context(ReadOnlyReplay(folder).install())
        stack.enter_context(replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)))
        stack.enter_context(patch.object(requests.Session,'request',archive.no_http))
        if case=='SPLIT':stack.enter_context(patch.object(native,'run_winner_replay',adapted_split_replay()))
        if case=='DOWNSIDE':stack.enter_context(patch.object(policies,'portfolio_limit',downside_limit))
        result=BacktestEngine(cfg).run(open_df=fields['open'],close=fields['close'],high=fields['high'],low=fields['low'],volume=fields['volume'],
            signals_df=signals,sector_map=sectors.set_index('symbol').sector.to_dict(),intraday_source=archive.Tape('B'),
            winner_research_assumptions=True,winner_progress=tick,winner_corporate_actions=actions.to_dict('records'),
            winner_entry_risk_policy=budget)
        result.equity_curve.rename('equity').to_csv(out/'equity-daily.csv')
        result.intraday_equity_curve.to_parquet(out/'equity-5m.parquet',index=False)
        result.closed_trades_df.to_csv(out/'trades.csv',index=False)
        result.trade_events_df.to_csv(out/'events.csv',index=False)
        if budget:pd.DataFrame(budget.receipts).to_csv(out/'portfolio-risk-decisions.csv',index=False)
        report=metrics(result,4000.);annual=[];opening=4000.
        for year in sorted(set(result.equity_curve.index.year)):
            e=result.equity_curve[result.equity_curve.index.year==year];t=result.closed_trades_df;m=result.intraday_equity_curve
            part=BacktestResult(equity_curve=e,closed_trades_df=t[pd.to_datetime(t.exit_date,utc=True).dt.year.eq(year)],
                intraday_equity_curve=m[pd.to_datetime(m.timestamp,utc=True).dt.year.eq(year)],
                tracker_snapshot={'winner_replay':dict(status=report['status'],full_live_parity=False)})
            annual.append(dict(year=int(year),**metrics(part,opening)));opening=float(e.iloc[-1])
        pd.DataFrame(annual).to_csv(out/'annual-summary.csv',index=False)
        report.update(case=case,label=CASES[case],**{k:plan[k] for k in ['provider_calls','SQL_writes','broker_orders','GPT_calls','production_changes']})
        atomic_json(out/'report.json',report)
    validate(case,pilot)
    atomic_json(folder/'progress.json',dict(status='COMPLETED_EXPLORATORY'))


def validate(case,pilot=False):
    from scripts.research.us_q051_feature_groups_replay_20261116 import validate_case as accounting
    folder=ROOT/('pilot' if pilot else 'cases')/case; out=folder/'result'
    report=accounting(folder);trades=pd.read_csv(out/'trades.csv');events=pd.read_csv(out/'events.csv')
    fields={n:pd.read_parquet(archive.ROOT/'inputs'/(n+'.parquet')) for n in ['open','low','high']}
    for t in trades.itertuples():
        for stamp,price in [(t.entry_date,t.entry_price),(t.exit_date,t.exit_price)]:
            date=pd.Timestamp(stamp).tz_convert('America/New_York').tz_localize(None).normalize()
            op,lo,hi=[fields[n].at[date,t.symbol] for n in ['open','low','high']]
            if not np.isfinite([op,lo,hi]).all() or not lo*.99-.02<=price<=hi*1.01+.02:
                raise ValueError(f'Price qualification failed {t.symbol}/{stamp}/{price}')
    fees=events.loc[events.event.isin(['BUY_FILL','SELL_FILL']),'costs'].sum()
    if not np.isclose(fees,report['costs'],atol=1e-6,rtol=0):raise ValueError('Fee mismatch')
    if not pilot and case=='CONTROL':
        for file in ['equity-daily.csv','trades.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/file),pd.read_csv(archive.ROOT/'cases/B/result'/file))
    if case=='SPLIT':
        from common.market_calendar import get_market_calendar
        from common.config_loader import replay_market_registry
        with replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)):
            cal=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
            for t in trades[trades.exit_reason.isin(['RESEARCH_H5','RESEARCH_H15'])].itertuples():
                a=pd.Timestamp(t.entry_date).tz_convert('America/New_York').date(); b=pd.Timestamp(t.exit_date).tz_convert('America/New_York').date()
                held=len(cal.session_dates(a,b))-1
                if held!=(5 if t.exit_reason=='RESEARCH_H5' else 15):raise ValueError('Split horizon mismatch')
    if case in ('VOL20','DOWNSIDE'):
        audit=pd.read_csv(out/'portfolio-risk-decisions.csv')
        if (audit.final_quantity>audit.native_quantity).any():raise ValueError('Overlay enlarged native size')
        used=audit.status.eq('QUALIFIED')
        if not (pd.to_datetime(audit.loc[used,'history_end']).dt.date < pd.to_datetime(audit.loc[used,'time'],utc=True).dt.date).all():
            raise ValueError('Future risk inputs')
    atomic_json(folder/'validation.json',dict(status='PASS',accounting=True,prices=True,fees=True,
        control_identical=case=='CONTROL' and not pilot,case=case,report_sha256=digest(out/'report.json')))


def finish():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[]; curves=[];annual=[]
    for case,label in CASES.items():
        validate(case);out=ROOT/'cases'/case/'result';report=archive.read(out/'report.json')
        names=['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','average_gross_capital',
            'maximum_gross_capital','average_gross_equity_ratio','average_winning_pnl','average_losing_pnl','costs']
        # A partial sale is a leg. Also publish full campaign outcome win rate.
        t=pd.read_csv(out/'trades.csv');ev=pd.read_csv(out/'events.csv');completed={}
        buys=ev.loc[ev.event.eq('BUY_FILL')].copy();buys['stamp']=pd.to_datetime(buys.time,utc=True)
        for cid,g in t.groupby('campaign_id'):
            matches=buys[buys.symbol.eq(g.symbol.iloc[0]) & buys.stamp.eq(pd.Timestamp(g.entry_date.iloc[0]))]
            if len(matches)!=1:raise ValueError('Ambiguous campaign purchase lineage')
            if int(g.quantity.sum())==int(matches.quantity.iloc[0]):completed[cid]=float(g.pnl.sum())
        closed=pd.Series(completed,dtype=float)
        rows.append(dict(case=case,label=label,**{n:report.get(n) for n in names},
            closed_campaigns=len(closed),campaign_win_pct=float(100*closed.gt(0).mean())))
        curves.append(pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(label))
        a=pd.read_csv(out/'annual-summary.csv');a['case']=case;annual.append(a)
    frame=pd.concat(curves,axis=1);close=pd.read_parquet(archive.ROOT/'inputs/close.parquet').SPY
    spy=close.reindex(frame.index);prev=close.loc[close.index<frame.index[0]].iloc[-1]
    frame['SPY — prix, hors dividendes']=4000*spy/prev
    frame.to_csv(ROOT/'capital-comparison.csv');pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual).to_csv(ROOT/'annual-comparison.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=(14,9),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    frame.plot(ax=axes[0]);axes[0].set_ylabel('Capital ($)');axes[0].set_title('B TOP10 : sorties partielles et budget de baisses communes — 2021–2026')
    drawdown=100*(frame/frame.cummax().clip(lower=4000.)-1)
    drawdown.plot(ax=axes[1],legend=False);axes[1].set_ylabel('DD clôture (%)')
    for ax in axes:ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=4,total=4,results=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=CASES);p.add_argument('--pilot',action='store_true');a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        prepare();logs=ROOT/'logs';logs.mkdir(exist_ok=True);running=[]
        for case in CASES:
            stream=(logs/(case+'.log')).open('ab')
            proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            running.append((case,proc,stream))
        failed=[]
        while running:
            for case,proc,stream in running[:]:
                if proc.poll() is not None:
                    stream.close();running.remove((case,proc,stream))
                    if proc.returncode:failed.append(case)
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in running],failed=failed,
                completed=len(list((ROOT/'cases').glob('*/validation.json'))),total=4))
            if running:time.sleep(5)
        if failed:raise ValueError('Failed cases '+str(failed))
        finish()


if __name__=='__main__':main()
