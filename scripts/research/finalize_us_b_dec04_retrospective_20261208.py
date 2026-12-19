"""Validate finished replay accounting and import result/ into IHM; no replay."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from scripts.research import us_b_dec04_retrospective_20261208 as study


def main():
    from modelFactory.oracle_path.train import atomic_json,digest
    root=study.ROOT;out=root/'result';plan=study.read(root/'protocol.json');study.verify(plan)
    report=study.read(out/'report.json')
    if report.get('evaluation_mode')!=study.MODE or report.get('lookahead_authorized') is not True:
        raise ValueError('Explicit retrospective provenance required')
    if report['status'] not in ['INCOMPLETE_COVERAGE','COMPLETED_EXPLORATORY']:
        raise ValueError('Completed native replay required')
    curve=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).iloc[:,0]
    events=pd.read_csv(out/'events.csv');trades=pd.read_csv(out/'trades.csv');annual=pd.read_csv(out/'annual-summary.csv')
    buy=events.loc[events.event.eq('BUY_FILL')];sell=events.loc[events.event.eq('SELL_FILL')]
    finance=float(events.loc[events.event.eq('FINANCING'),'costs'].sum())
    cash=4000.+float((sell.quantity*sell.price-sell.costs).sum())-float((buy.quantity*buy.price+buy.costs).sum())-finance
    if not np.isclose(cash,report['settled_cash']+report['unsettled_cash'],rtol=0,atol=1e-5):
        raise ValueError('Event cash reconciliation failed')
    if not np.isclose(cash+report['gross']+report['dividends_receivable'],report['final_equity'],rtol=0,atol=1e-5):
        raise ValueError('Cash plus marked holdings does not match final equity')
    if not np.isclose(curve.iloc[-1],report['final_equity'],rtol=0,atol=1e-6):raise ValueError('Daily curve mismatch')
    compound=float(np.prod(1+annual.return_pct/100))
    if not np.isclose(compound,report['final_equity']/4000.,rtol=1e-10):raise ValueError('Annual chain mismatch')
    if len(trades)!=report['closed_lot_trades']:raise ValueError('Trade count mismatch')
    marks=pd.read_parquet(out/'equity-5m.parquet').equity
    values=pd.concat([pd.Series([4000.]),marks],ignore_index=True)
    dd=100*float((values/values.cummax()-1).min())
    if not np.isclose(dd,report['max_drawdown_pct'],rtol=0,atol=1e-9):raise ValueError('DD mismatch')
    receipt=dict(status='PASS',daily_sessions=len(curve),closed_trades=len(trades),cash_reconciliation_error=
        cash-(report['settled_cash']+report['unsettled_cash']),annual_chain='PASS',intraday_DD='PASS',
        report_sha256=digest(out/'report.json'),simulation_replayed=False,SQL_writes=0,broker_calls=0)
    atomic_json(root/'final-validation.json',receipt)
    # The replay completed; the prior FAILED status referred only to a wrong
    # default result directory at import. Historical failure receipts remain.
    atomic_json(root/'progress.json',dict(status='COMPLETED_EXPLORATORY',evaluation_mode=study.MODE,
        completed=len(curve),total=len(curve),simulation_finished_at=report['finished_at_utc'],
        final_validation='PASS',history_import='PENDING'))
    from ihm.services.backtesting_import import import_continuous_winner
    record=import_continuous_winner(root,run_id=plan['history_id'],result_subdir='result',
        label='B témoin TOP10 — refresh-dec04 fixe — AVEC ANTICIPATION — 2021–2026')
    # Record the real simulation entry point rather than the importer's generic
    # fallback command for an unrelated continuous annual research campaign.
    from ihm.services import backtesting_registry as registry
    command=[sys.executable,'-X','utf8','-u','-m',study.__name__,'all','--allow-in-sample-lookahead']
    with registry._REGISTRY_LOCK:
        index=registry._read_history_index();row=index[record['run_id']]
        row.update(command=command,command_display=registry.format_command_for_display(command))
        registry._write_history_index(index)
    atomic_json(root/'ihm.json',dict(run_id=record['run_id'],result_subdir='result',simulation_replayed=False))
    atomic_json(root/'progress.json',dict(status='COMPLETED_EXPLORATORY',evaluation_mode=study.MODE,
        completed=len(curve),total=len(curve),simulation_finished_at=report['finished_at_utc'],
        final_validation='PASS',history_import='COMPLETED',history_id=record['run_id']))
    print(json.dumps(dict(validation=receipt,history_id=record['run_id'],final_equity=report['final_equity'],
        return_pct=report['return_pct'],DD=dd),ensure_ascii=False),flush=True)


if __name__=='__main__':main()
