"""Frozen B TOP10: daily beta hedge25/50%, OLS versus fixed Ridge prior."""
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
from scripts.research.b_spy_hedge_20261210 import HedgeBroker,adapted_replay,beta_panels
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_b_spy_hedge/20261210-v1')
CASES={'CONTROL':'B TOP10 témoin','OLS25':'B + SPY 25 % — OLS','RIDGE25':'B + SPY 25 % — Ridge',
    'OLS50':'B + SPY 50 % — OLS','RIDGE50':'B + SPY 50 % — Ridge'}
# Public distributions: dividendhistory.org/payout/SPY/ retrieved2026-12-10;
# 2021Q4 onward cross-checked against stockanalysis.com/etf/spy/dividend/.
# No use of future distribution dates/amounts in selection or hedge targeting.
DISTRIBUTIONS='''2021-03-19,2021-04-30,1.277788
2021-06-18,2021-07-30,1.375875
2021-09-17,2021-10-29,1.428117
2021-12-17,2022-01-31,1.636431
2022-03-18,2022-04-29,1.366009
2022-06-17,2022-07-29,1.576871
2022-09-16,2022-10-31,1.596398
2022-12-16,2023-01-31,1.781400
2023-03-17,2023-04-28,1.506204
2023-06-16,2023-07-31,1.638367
2023-09-15,2023-10-31,1.583169
2023-12-15,2024-01-31,1.906073
2024-03-15,2024-04-30,1.594937
2024-06-21,2024-07-31,1.759024
2024-09-20,2024-10-31,1.745531
2024-12-20,2025-01-31,1.965548
2025-03-21,2025-04-30,1.695528
2025-06-20,2025-07-31,1.761117
2025-09-19,2025-10-31,1.831114
2025-12-19,2026-01-30,1.993368
2026-03-20,2026-04-30,1.796999
2026-06-18,2026-07-31,1.903516
2026-09-18,2026-10-30,1.888834'''


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        plan=archive.read(ROOT/'protocol.json');archive.verify(plan['files']);return plan
    old=archive.read(base.ROOT/'protocol.json');archive.verify(old['files'])
    inputs=ROOT/'inputs';inputs.mkdir(exist_ok=True)
    from io import StringIO
    distributions=pd.read_csv(StringIO(DISTRIBUTIONS),names=['ex_date','pay_date','amount'],parse_dates=['ex_date','pay_date'])
    if len(distributions)!=23 or not distributions.ex_date.is_unique or not distributions.pay_date.gt(distributions.ex_date).all():
        raise ValueError('Dividend qualification failed')
    distributions.to_parquet(inputs/'dividends.parquet',index=False)
    close=pd.read_parquet(archive.ROOT/'inputs/close.parquet')
    ols,ridge=beta_panels(close)
    ols.to_parquet(inputs/'beta-OLS.parquet');ridge.to_parquet(inputs/'beta-RIDGE.parquet')
    spy=pd.concat({n:pd.read_parquet(archive.ROOT/'inputs'/(n+'.parquet'),columns=['SPY']).SPY
        for n in ['open','high','low','close']},axis=1)
    used=spy.loc['2021-01-01':'2026-10-01']
    if used.isna().any().any() or (used<=0).any().any():raise ValueError('Missing canonical SPY prices')
    spy.to_parquet(inputs/'spy.parquet')
    paths=[Path(__file__),Path('scripts/research/b_spy_hedge_20261210.py'),
        Path('tests/test_b_spy_hedge.py'),ROOT/'sql-inventory.json',*inputs.glob('*.parquet')]
    plan={k:old[k] for k in ['start','end','initial_equity','reference','selection','annual_reset','protections','sizing',
        'price_basis','limitations','SQL_writes','broker_orders','GPT_calls','production_changes']}
    plan.update(cases=CASES,files={**old['files'],**{str(p):digest(p) for p in paths}},
        costs='All legs8bps; LONG financing6.5%/252 on cash minus blocked remaining short entry proceeds; SPY borrow assumed3%/252, zero short rebate; actual SPY dividend debt exdate/cash paydate.',
        beta='60 complete prior sessions, price returns; OLS covariance/variance. Ridge beta1 prior, standardized centered market regressor, alpha20 fixed. No thresholds tuned on test outcomes.',
        hedge='Once per daily official opening after LONG admissions; floor(max(beta-dollar exposure,0)*fraction/SPYopen); cover FIFO; shared gross capacity2x limits hedge, never sells LONGs to fund it. Daily native LONG admissions may also be reduced by total available margin. Existing hedge may remain after intraday LONG stops until next open.',
        risk_separation='Native LONG risk cap1x operates on LONG positions; broker capacity includes LONG+SHORT gross under2x. Short entry proceeds fully blocked for financing calculation.',
        marks='SPY official daily open/close only. Between them carry opening observation; no synthetic5m price. PRIMARY DD: all cases daily-close equity; mixed5m NAV DD retained only as unqualified diagnostic. No complete-session future gate.',
        borrow='3% assumed, no certified historical SPY borrow locates/recalls/rates; 2x gross buying power simplified, not complete broker maintenance-margin reproduction.',
        dividends_sources=['https://dividendhistory.org/payout/SPY/','https://stockanalysis.com/etf/spy/dividend/'],
        dividend_timing='Accrue at exdate before opening rebalance using previous-close short shares; negative claim until payable; final NAV includes unpaid2026Q3 liability.',
        provider_calls_during_replay=0,web_pages_read_for_dividends=2,provider_calls=0,
        control_gate='CONTROL daily equity and LONG trades must exactly reproduce frozen B; every session independent full-account NAV identity.',
        created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan);atomic_json(ROOT/'progress.json',dict(status='READY',total=5))
    return plan


def run_case(case,pilot=False):
    import backtesting.winner_intraday as native
    plan=prepare();folder=ROOT/('pilot' if pilot else 'cases')/case
    if (folder/'hedge-validation.json').exists():return
    inputs=ROOT/'inputs';out=folder/'result';out.mkdir(parents=True,exist_ok=True)
    method='RIDGE' if case.startswith('RIDGE') else 'OLS'
    HedgeBroker.settings=dict(fraction=0. if case=='CONTROL' else .25 if case.endswith('25') else .5,
        betas=pd.read_parquet(inputs/('beta-'+method+'.parquet')),spy=pd.read_parquet(inputs/'spy.parquet'),
        distributions=pd.read_parquet(inputs/'dividends.parquet'),borrow_rate=.03)
    with ExitStack() as stack:
        stack.enter_context(patch.object(base,'ROOT',ROOT));stack.enter_context(patch.object(base,'CASES',CASES))
        stack.enter_context(patch.object(base,'prepare',lambda:plan));stack.enter_context(patch.object(base,'validate',lambda *a:None))
        stack.enter_context(patch.object(native,'run_winner_replay',adapted_replay()))
        base.run_case(case,pilot)
    book=HedgeBroker.last_book
    pd.DataFrame(book.hedge_trades).to_csv(out/'hedge-trades.csv',index=False)
    pd.DataFrame(book.hedge_receipts).to_csv(out/'hedge-rebalances.csv',index=False)
    rec=pd.DataFrame(book.reconciliations);rec.to_csv(out/'wealth-reconciliation.csv',index=False)
    r=archive.read(out/'report.json');e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
    observed_dd=r['max_drawdown_pct']
    r.update(max_drawdown_pct=float(100*(e/e.cummax().clip(lower=4000)-1).min()),
        primary_drawdown_basis='DAILY_CLOSE_FOR_ALL_CASES',mixed_5m_drawdown_unqualified=observed_dd,
        hedge_fees=book.hedge_fees,hedge_borrow=book.borrow_cost,hedge_dividends=book.hedge_dividends,
        hedge_dividends_paid=book.hedge_dividends_paid,hedge_dividend_payable=sum(c['amount'] for c in book.hedge_claims),
        average_daily_long_exposure_pct=float(100*(rec.long_gross/rec.equity).mean()),
        average_daily_hedge_exposure_pct=float(100*(rec.hedge_gross/rec.equity).mean()),
        average_daily_total_exposure_pct=float(100*((rec.long_gross+rec.hedge_gross)/rec.equity).mean()),
        hedge_target_capped_sessions=int(sum(x['capped'] for x in book.hedge_receipts)),
        hedge_closed_legs=len(book.hedge_trades),hedge_open_quantity=book.hedge_quantity,
        long_trade_statistics_only=True,full_live_parity=False)
    atomic_json(out/'report.json',r)
    validate(case,pilot)


def validate(case,pilot=False):
    folder=ROOT/('pilot' if pilot else 'cases')/case;out=folder/'result'
    r=archive.read(out/'report.json');rec=pd.read_csv(out/'wealth-reconciliation.csv');ev=pd.read_csv(out/'events.csv')
    if not np.allclose(rec.equity,rec.expected,atol=2e-6,rtol=0):raise ValueError('Daily NAV reconciliation failed')
    fees=ev.loc[ev.event.isin(['BUY_FILL','SELL_FILL','HEDGE_SHORT_FILL','HEDGE_COVER_FILL']),'costs'].sum()
    if not np.isclose(fees,r['costs'],atol=2e-6,rtol=0):raise ValueError('All-leg fees mismatch')
    for event,key in [('FINANCING','margin_interest'),('HEDGE_BORROW_FEE','hedge_borrow'),('HEDGE_DIVIDEND_ACCRUAL','hedge_dividends')]:
        if not np.isclose(ev.loc[ev.event.eq(event),'costs'].sum(),r[key],atol=2e-6,rtol=0):raise ValueError(event+' mismatch')
    if case!='CONTROL':
        rb=pd.read_csv(out/'hedge-rebalances.csv')
        if not (pd.to_datetime(rb.history_end)<pd.to_datetime(rb.date)).all():raise ValueError('Future beta')
        if not ((rb.quantity%1==0)&rb.quantity.ge(0)&rb.quantity.le(rb.desired_quantity)).all():raise ValueError('Whole-share hedge invalid')
        if rb.gross_ratio.gt(2+1e-7).any():raise ValueError('Gross initial margin breach')
        hedge_events=ev.loc[ev.event.isin(['HEDGE_SHORT_FILL','HEDGE_COVER_FILL'])]
        opens=pd.read_parquet(ROOT/'inputs/spy.parquet')['open']
        from common.winner_pyramiding import regular_bounds
        from common.config_loader import replay_market_registry
        with replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)):
            for row in hedge_events.itertuples():
                stamp=pd.Timestamp(row.time);day=stamp.tz_convert('America/New_York').date()
                if stamp!=pd.Timestamp(regular_bounds(day)[0]) or float(row.price)!=float(opens.at[pd.Timestamp(day)]):
                    raise ValueError('Hedge fill outside official observed daily open')
    if case=='CONTROL' and not pilot:
        for name in ['equity-daily.csv','trades.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(archive.ROOT/'cases/B/result'/name))
    atomic_json(folder/'hedge-validation.json',dict(status='PASS',case=case,pilot=pilot,
        cash_and_nav_all_sessions=True,fees_borrow_dividends=True,causal_beta=True,
        whole_shares=True,opening_gross_cap2x=True,control_identical=case=='CONTROL' and not pilot,
        production_changes=False,report_sha256=digest(out/'report.json')))


def finish():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[];curves=[];annual=[]
    for case,label in CASES.items():
        validate(case);out=ROOT/'cases'/case/'result';r=archive.read(out/'report.json')
        names=['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','costs',
            'margin_interest','hedge_fees','hedge_borrow','hedge_dividends','hedge_dividend_payable',
            'average_daily_long_exposure_pct','average_daily_hedge_exposure_pct','average_daily_total_exposure_pct',
            'hedge_target_capped_sessions']
        rows.append(dict(case=case,label=label,**{n:r[n] for n in names}))
        e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
        curves.append(e.rename(label));opening=4000.
        trades=pd.read_csv(out/'trades.csv')
        for year,g in e.groupby(e.index.year):
            t=trades[pd.to_datetime(trades.exit_date,utc=True).dt.year.eq(year)]
            annual.append(dict(case=case,year=int(year),opening_equity=opening,final_equity=float(g.iloc[-1]),
                return_pct=100*(g.iloc[-1]/opening-1),max_close_drawdown_pct=100*(g/g.cummax().clip(lower=opening)-1).min(),
                closed_long_trades=len(t),long_win_pct=100*t.pnl.gt(0).mean()))
            opening=float(g.iloc[-1])
    chart=pd.concat(curves,axis=1);spy=pd.read_parquet(ROOT/'inputs/spy.parquet')['close']
    chart['SPY — prix, hors dividendes']=4000*spy.reindex(chart.index)/spy.loc[spy.index<chart.index[0]].iloc[-1]
    chart.to_csv(ROOT/'capital-comparison.csv');pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.DataFrame(annual).to_csv(ROOT/'annual-comparison.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=(14,9),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    chart.plot(ax=axes[0]);axes[0].set_ylabel('Capital ($)');axes[0].set_title('B TOP10 et couverture SPY permanente partielle — 2021–2026')
    (100*(chart/chart.cummax().clip(lower=4000)-1)).plot(ax=axes[1],legend=False)
    axes[1].set_ylabel('DD clôture (%)')
    for ax in axes:ax.grid(alpha=.25)
    fig.text(.09,.005,'Frais, emprunt SPY supposé3%/an et dividendes dus inclus. Pas de prix SPY intraday : DD aux clôtures uniquement. Recherche exploratoire.',fontsize=9)
    fig.tight_layout(rect=(0,.025,1,1));fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=5,total=5,results=rows,production_changes=False))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','all','finish'],required=True)
    p.add_argument('--case',choices=CASES);p.add_argument('--pilot',action='store_true');a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        prepare();(ROOT/'logs').mkdir(exist_ok=True);running=[];failed=[];queue=list(CASES)
        while running or queue:
            while queue and len(running)<3:
                case=queue.pop(0);stream=(ROOT/'logs'/(case+'.log')).open('ab')
                proc=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','case','--case',case],
                    stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                running.append((case,proc,stream))
            for case,proc,stream in running[:]:
                if proc.poll() is not None:
                    stream.close();running.remove((case,proc,stream))
                    if proc.returncode:failed.append(case)
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in running],queued=queue,failed=failed,
                completed=len(list((ROOT/'cases').glob('*/hedge-validation.json'))),total=5))
            if running:time.sleep(5)
        if failed:raise ValueError('Failed cases '+str(failed))
        finish()


if __name__=='__main__':main()
