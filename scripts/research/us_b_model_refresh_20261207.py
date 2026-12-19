"""Frozen B model refresh experiment. SQL read-only; no broker/LLM/provider calls.

Run all phases with a separate process per heavy fit, so memory is released.
The production model and config.yaml are never updated by this script.
"""
import argparse
from contextlib import ExitStack
from dataclasses import asdict, fields, is_dataclass, replace
from datetime import date, datetime, UTC
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import typing
from unittest.mock import patch

import numpy as np
import pandas as pd

ROOT=Path('artifacts/research/us_b_model_refresh/20261207-v1').resolve()
BASE=Path('artifacts/models/model-factory-20261118172104-2f6a31/oracle_path').resolve()
SOURCE_FILES=[Path(__file__),Path('modelFactory/oracle_path/directional.py'),
    Path('modelFactory/oracle_path/directional_metrics.py'),Path('modelFactory/oracle_path/serving_refresh.py'),
    Path('modelFactory/oracle_path/train.py'),Path('backtesting/per_symbol_selection.py'),
    Path('config/strategies/q051_b_reference.json'),BASE/'protocol.json',BASE/'feature_profile.json',
    BASE/'directional/manifest.json',Path('config.yaml')]


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def restore(default, values):
    hints=typing.get_type_hints(type(default));names={f.name for f in fields(default)};out={}
    for k,v in values.items():
        if k not in names:raise ValueError('Unknown frozen config field: '+k)
        prior=getattr(default,k);hint=hints.get(k)
        if is_dataclass(prior) and isinstance(v,dict):v=restore(prior,v)
        elif v is not None and (hint is date or 'datetime.date' in str(hint)):v=date.fromisoformat(v)
        elif v is not None and (hint is Path or 'pathlib.Path' in str(hint)):v=Path(v)
        out[k]=v
    return replace(default,**out)


def prepare():
    from sqlalchemy import text
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.train import atomic_json,digest
    from modelFactory.oracle.build_labels import nyse_sessions
    if (ROOT/'plan.json').exists():return read(ROOT/'plan.json')
    ROOT.mkdir(parents=True,exist_ok=True)
    engine=get_sqlalchemy_engine(db_name='alpha_trade')
    with engine.connect() as c:
        latest=c.execute(text("SELECT MAX(date) FROM stock_bars_daily WHERE is_filled=0")).scalar()
    if latest!=date(2026,12,4):raise ValueError('Inspect and freeze a new plan for the changed latest date')
    sessions=nyse_sessions(date(2026,9,30),latest)
    # Signal J needs the entry on J+1 and the full open(H+1) outcome.
    last_mature=pd.Timestamp(sessions[-12]).date().isoformat()
    base=read(BASE/'protocol.json');profile=read(BASE/'feature_profile.json')
    if len(profile['feature_columns'])!=173 or len(base['universe'])!=1790:
        raise ValueError('Unexpected base model contract')
    plan=dict(status='PREPARED',base_batch=base['batch_id'],universe=base['universe'],
        sources={str(p.resolve()):digest(p) for p in SOURCE_FILES},
        validation_asof='2026-09-30',current_asof=str(latest),
        signal_start='2026-10-01',signal_end=last_mature,replay_end=str(latest),
        initial_equity=4000.,profile='q051_b_witness_v1',oracle_fraction=.10,long_top_n=10,
        min_long_probability=.50,min_long_auc=.50,research_min_coverage=.90,
        models=dict(validation='model-factory-20261207-refresh-sep30',
                    current='model-factory-20261207-refresh-dec04'),
        model_directory=str(ROOT/'models'),automatic_promotion=False,
        provider_calls=0,LLM_calls=0,broker_orders=0,SQL_writes=0,
        limitations=['Recent chronological evaluation, already explored research period, not a pristine research holdout.',
            'Static current universe, current revised daily data, no strict historical PIT certification.',
            'Coverage floor 90% of the fixed universe for research only; the PAPER coverage rule is unchanged.',
            'Historical smoke WF limited to one fold; the terminal deployment fold is evaluated only after its cutoff.',
            'No GPT/manual decisions reconstructed; comparison isolates B models.'])
    atomic_json(ROOT/'plan.json',plan)
    return plan


def verify(plan):
    from modelFactory.oracle_path.train import digest
    for name,h in plan['sources'].items():
        if digest(name)!=h:raise ValueError('Changed frozen study source: '+name)


def train_candidate(which,plan):
    from modelFactory.config import TrainingConfig
    from modelFactory.oracle_path.train import train_oracle_path,atomic_json
    from modelFactory.oracle_path.predict import load_contract
    from database.connection import get_sqlalchemy_engine
    p=read(BASE/'protocol.json');cfg=restore(TrainingConfig(),p['training_config'])
    batch=plan['models'][which];end=plan[which+'_asof']
    destination=ROOT/'models'/batch
    if (destination/'oracle_path/report.json').exists():
        load_contract(destination,batch);return
    cfg=replace(cfg,data=replace(cfg.data,training_end_date=date.fromisoformat(end)),
        batch_id=batch,artifacts_dir=destination,max_workers=4,oracle_path_anti_sl_enabled=False,
        oracle_path_refresh=True,walk_forward=replace(cfg.walk_forward,max_splits=1))
    atomic_json(ROOT/(which+'-configuration.json'),asdict(cfg))
    train_oracle_path(cfg,get_sqlalchemy_engine(db_name='alpha_trade'),batch,plan['universe'])
    root,protocol,profile,folds=load_contract(destination,batch)
    if profile['feature_columns']!=read(BASE/'feature_profile.json')['feature_columns']:
        raise ValueError('Oracle feature definition changed')
    m=read(root/'directional/manifest.json')
    heads=[r for r in m['models'] if r.get('training_policy')=='asof' and r['side']=='long']
    if not heads:raise ValueError('No refreshed LONG heads qualified')
    atomic_json(ROOT/(which+'-validation.json'),dict(status='PASS',batch=batch,
        oracle_features=len(profile['feature_columns']),directional_features=len(m['features']),
        refreshed_long_heads=len(heads),latest_fold=max(folds),asof=end,
        model_selection=m['contract']['model_selection'],SQL_writes=0,production_changed=False))


def predict_files(model_root, output, plan, engine):
    from modelFactory.oracle_path import predict as p, directional as d
    from modelFactory.oracle_path.train import atomic_json
    output.mkdir(parents=True,exist_ok=True)
    if (output/'prediction.json').exists():
        return pd.read_parquet(output/'oracle.parquet'),pd.read_parquet(output/'directional.parquet')
    oracle_parts=[];direction_parts=[]
    def oracle_writer(engine,frame,batch_id,**kw):oracle_parts.append(frame.copy());return len(frame)
    def direction_writer(engine,frame,batch_id):direction_parts.append(frame.copy())
    with patch.object(p,'write_path_predictions',oracle_writer),patch.object(d,'write_predictions',direction_writer),\
            patch.object(p,'prediction_coverage_ratio',lambda:plan['research_min_coverage']):
        result=p.predict_oracle_path_history(engine,model_root.parent.name,plan['signal_start'],plan['signal_end'],
            artifacts_dir=model_root.parent,persist_chunk_dates=100)
    oracle=pd.concat(oracle_parts,ignore_index=True);direction=pd.concat(direction_parts,ignore_index=True)
    # Full native lineage validation, including the selected directional head.
    d.validate_saved(model_root,oracle,direction)
    oracle.to_parquet(output/'oracle.parquet',index=False);direction.to_parquet(output/'directional.parquet',index=False)
    atomic_json(output/'prediction.json',result)
    return oracle,direction


def compare(plan):
    from database.connection import get_sqlalchemy_engine
    from sqlalchemy import text,bindparam
    from modelFactory.oracle_path.train import atomic_json
    from modelFactory.oracle_path.directional import validate_saved
    from backtesting.per_symbol_selection import attach_calibration_auc,select_per_symbol,PerSymbolSelection
    from backtesting.winner_campaign_replay import SqlIntradaySource,metrics
    from backtesting.winner_data import daily_bars
    from backtesting.simulator import BacktestConfig,BacktestEngine
    from backtesting.trading_constraints import TradingConstraintConfig
    from common.q051_paper import profile_scope,risk_config,execution_config,reference
    engine=get_sqlalchemy_engine(db_name='alpha_trade');models={
        'BASE':BASE,'REFRESH':ROOT/'models'/plan['models']['validation']/'oracle_path'}
    settings=PerSymbolSelection(oracle_top_n=179,long_top_n=10,allow_short=False,
        min_long_probability=.5,min_long_auc=.5)
    selected={};reports={}
    for case,root in models.items():
        folder=ROOT/'comparison'/case;oracle,directional=predict_files(root,folder,plan,engine)
        verified=validate_saved(root,oracle,directional)
        ranked=select_per_symbol(attach_calibration_auc(verified,root),settings,apply_anti_sl=False)
        ranked.to_parquet(folder/'ranking.parquet',index=False)
        chosen=ranked.loc[ranked.selected].rename(columns={'date':'trade_date'}).copy()
        chosen['oracle_amplitude_rank']=chosen.oracle_rank;selected[case]=chosen
        chosen.to_csv(folder/'signals.csv',index=False)
    # Identical daily prices, fees, risk, account, calendar and intraday source.
    symbols=sorted(set(plan['universe'])|{'SPY'})
    start=(pd.Timestamp(plan['signal_start'])+pd.offsets.BDay(1)).date();end=date.fromisoformat(plan['replay_end'])
    with engine.connect() as c:
        bars=daily_bars(c,symbols,(pd.Timestamp(start)-pd.Timedelta(days=650)).date(),end)
        pivots={k:bars.pivot(index='date',columns='symbol',values=k).astype(float)
            for k in ['open','high','low','close','volume']}
        sectors=pd.read_sql(text('SELECT symbol,sector FROM stock_metadata WHERE symbol IN :symbols').bindparams(
            bindparam('symbols',expanding=True)),c,params=dict(symbols=symbols))
        actions=pd.read_sql(text('SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency '
            'FROM corporate_actions_events WHERE symbol IN :symbols AND ex_date BETWEEN :start AND :end').bindparams(
            bindparam('symbols',expanding=True)),c,params=dict(symbols=symbols,start=start,end=end))
        for case,signals in selected.items():
            folder=ROOT/'comparison'/case
            if (folder/'report.json').exists():reports[case]=read(folder/'report.json');continue
            with profile_scope(plan['profile']):
                cfg=BacktestConfig(start_date=start,end_date=end,initial_equity=4000.,risk_config=risk_config(4000.),
                    exec_config=replace(execution_config('default'),dry_run=True,simulated_account_equity=4000.,
                        simulated_margin_buying_power_multiplier=2.),use_canonical_costs=True,
                    winner_drawdown_controller_enabled=False,winner_daily_entry_enabled=True,
                    cost_round_trip_bps=16.,margin_interest_rate_annual=.065,
                    trading_constraints=TradingConstraintConfig(account_type='margin',swing_only=False))
                atomic_json(folder/'configuration.json',asdict(cfg))
                def tick(done,total,day):atomic_json(folder/'progress.json',dict(status='REPLAYING',completed=done,total=total,last_date=str(day)))
                result=BacktestEngine(cfg).run(open_df=pivots['open'],close=pivots['close'],high=pivots['high'],
                    low=pivots['low'],volume=pivots['volume'],signals_df=signals,
                    sector_map=sectors.set_index('symbol').sector.to_dict(),
                    intraday_source=SqlIntradaySource(c,discard_unqualified=True,allow_daily_fallback=True),
                    winner_research_assumptions=True,winner_progress=tick,winner_corporate_actions=actions.to_dict('records'))
                report=metrics(result,4000.);reports[case]=report
                result.equity_curve.rename('equity').to_csv(folder/'equity-daily.csv')
                result.closed_trades_df.to_csv(folder/'trades.csv',index=False)
                result.trade_events_df.to_csv(folder/'events.csv',index=False)
                atomic_json(folder/'report.json',report)
    atomic_json(ROOT/'comparison.json',dict(status='COMPLETED_EXPLORATORY',results=reports,
        signal_start=plan['signal_start'],signal_end=plan['signal_end'],replay_end=plan['replay_end'],
        automatic_promotion=False,LLM_calls=0,production_changed=False,limitations=plan['limitations']))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['prepare','validation','comparison','current','all'])
    args=parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
    from modelFactory.oracle_path.train import atomic_json
    if args.phase=='prepare':
        print(json.dumps(prepare(),default=str,ensure_ascii=False));return
    plan=read(ROOT/'plan.json');verify(plan)
    if args.phase=='all':
        for phase in ['validation','comparison','current']:
            atomic_json(ROOT/'progress.json',dict(status='RUNNING',phase=phase,pid=os.getpid(),updated_at=datetime.now(UTC).isoformat()))
            with (ROOT/(phase+'.stdout.log')).open('ab') as out,(ROOT/(phase+'.stderr.log')).open('ab') as err:
                subprocess.run([sys.executable,'-X','utf8','-u','-m',__spec__.name,phase],check=True,stdout=out,stderr=err,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        verify(plan)
        atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',automatic_promotion=False))
        return
    from backtesting.isolation import ReadOnlyReplay
    import requests
    # Do not export session TLS secrets inherited from a desktop debug hook.
    os.environ.pop('SSLKEYLOGFILE',None)
    def no_http(*a,**kw):raise RuntimeError('No provider, LLM or broker HTTP in this study')
    with ReadOnlyReplay(ROOT).install(),patch.object(requests.Session,'request',no_http):
        if args.phase=='comparison':compare(plan)
        else:train_candidate(args.phase,plan)


if __name__=='__main__':
    try:main()
    except Exception as exc:
        if ROOT.exists():
            from modelFactory.oracle_path.train import atomic_json
            atomic_json(ROOT/'failure.json',dict(status='FAILED',error=str(exc),phase=sys.argv[1:],
                observed_at=datetime.now(UTC).isoformat()))
        raise
