"""User-authorized same-weight 2021..today B TOP10 replay, explicitly in sample.

No serving predictions, broker orders or SQL writes. Future-trained weights and
calibration AUCs remain honestly dated in research files. Production causal
selectors are never patched. All phases have durable, hash-checked checkpoints.
"""
import argparse
from contextlib import contextmanager
from dataclasses import asdict,replace
from datetime import datetime,UTC,date,timedelta
import json
import logging
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
import requests
from sqlalchemy import text,bindparam

ROOT=Path('artifacts/research/us_b_dec04_retrospective/20261208-v1').resolve()
MODEL=Path('artifacts/research/us_b_model_refresh/20261207-v1/models/model-factory-20261207-refresh-dec04/oracle_path').resolve()
MODE='RETROSPECTIVE_LOOKAHEAD_USER_AUTHORIZED'
WARNING='Poids et AUC appris avec des données de la période testée : résultat rétrospectif avec anticipation, pas une validation hors échantillon.'


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def progress(phase,done=0,total=0,item=None,**extra):
    from modelFactory.oracle_path.train import atomic_json
    state=dict(status='RUNNING',phase=phase,completed=done,total=total,item=item,
        evaluation_mode=MODE,updated_at=datetime.now(UTC).isoformat(),**extra)
    atomic_json(ROOT/'progress.json',state)
    logging.info('%s %s/%s %s',phase,done,total,item)


def heads(manifest):
    result={}
    for r in manifest['models']:
        if r['side']!='long':continue
        if r['symbol'] not in result or (r['available'],r['year'])>(result[r['symbol']]['available'],result[r['symbol']]['year']):
            result[r['symbol']]=r
    return result


def qualified_prices(frame):
    values=frame[['open','high','low','close','volume']].apply(pd.to_numeric,errors='coerce')
    good=(np.isfinite(values).all(axis=1)&values[['open','high','low','close']].gt(0).all(axis=1)
        &values.volume.ge(0)&values.high.ge(values[['open','close','low']].max(axis=1))
        &values.low.le(values[['open','close','high']].min(axis=1)))
    if frame.duplicated(['date','symbol']).any():raise ValueError('Duplicate provider daily prices')
    return frame.loc[good].copy()


def rank(frame,universe_size):
    """Fixed TOP10%, then TOP10 LONG, strict score/inclusive calibration AUC.

    Future availability is disclosed, never falsified into a historical date.
    """
    a=frame.sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True]).copy()
    if a.duplicated(['date','symbol']).any():raise ValueError('Duplicate score keys')
    if not a.proba_extreme.between(0,1).all():raise ValueError('Invalid Oracle probability')
    if (a.long_probability.notna()&~a.long_probability.between(0,1)).any():raise ValueError('Invalid LONG probability')
    a['oracle_rank']=a.groupby('date').cumcount()+1
    pool=a.loc[a.oracle_rank.le(math.ceil(universe_size*.1))&a.long_probability.notna()].copy()
    pool=pool.sort_values(['date','long_probability','oracle_rank','symbol'],ascending=[True,False,True,True])
    pool['long_rank']=pool.groupby('date').cumcount()+1
    a=a.merge(pool[['date','symbol','long_rank']],on=['date','symbol'],how='left',validate='one_to_one')
    a['selected']=a.long_rank.le(10)&a.long_probability.gt(.5)&a.long_auc.ge(.5)
    a['rank']=a.long_rank;a['side']='long';a['oracle_amplitude_rank']=a.oracle_rank
    a['reason']=np.where(a.selected,'SELECTED_LONG_LOOKAHEAD',np.where(a.long_rank.gt(10)|a.long_rank.isna(),
        'OUTSIDE_FIXED_TOP10_OR_MISSING_MODEL',np.where(~a.long_probability.gt(.5),'LONG_SCORE_NOT_ABOVE_05','LONG_AUC_BELOW_05')))
    a['evaluation_mode']=MODE
    return a


def configuration(plan):
    from backtesting.simulator import BacktestConfig
    from backtesting.trading_constraints import TradingConstraintConfig
    from common.q051_paper import profile_scope,risk_config,execution_config
    from scripts.research.resume_us_b_model_refresh_20261207 import simulation_config
    with profile_scope(plan['profile_id']):
        execution=simulation_config(replace(execution_config('default'),dry_run=True,
            simulated_account_equity=4000.,simulated_margin_buying_power_multiplier=2.))
        return BacktestConfig(start_date=date.fromisoformat(plan['start']),end_date=date.fromisoformat(plan['end']),
            initial_equity=4000.,risk_config=risk_config(4000.),exec_config=execution,use_canonical_costs=True,
            winner_drawdown_controller_enabled=False,winner_daily_entry_enabled=True,
            cost_round_trip_bps=16.,margin_interest_rate_annual=.065,
            trading_constraints=TradingConstraintConfig(account_type='margin',swing_only=False))


def prepare():
    from database.connection import get_sqlalchemy_engine
    from common.q051_paper import reference
    from common.market_calendar import get_market_calendar
    from service.q051_paper.coverage import latest_completed
    from modelFactory.oracle_path.predict import load_contract
    from modelFactory.oracle_path.directional import load_manifest
    from modelFactory.oracle_path.train import digest,atomic_json
    if (ROOT/'protocol.json').exists():return read(ROOT/'protocol.json')
    ROOT.mkdir(parents=True,exist_ok=True)
    _,p,f,folds=load_contract(MODEL.parent,MODEL.parent.name)
    m,_=load_manifest(MODEL);latest=folds[max(folds,key=pd.Timestamp)]
    if p['horizon']!=10 or len(f['feature_columns'])!=173 or len(m['features'])!=29:
        raise ValueError('Expected final H10 Oracle173/B29 bundle')
    closed=latest_completed(datetime.now(UTC))
    with get_sqlalchemy_engine(db_name='alpha_trade').connect() as c:
        end=c.execute(text("SELECT MAX(date) FROM stock_bars_daily WHERE is_filled=0 AND date<=:closed"),dict(closed=closed)).scalar()
    if end is None:raise ValueError('No completed daily prices')
    start=date(2021,1,1);cal=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
    sessions=[s.session_date for s in cal.sessions(start-timedelta(days=14),end) if s.is_open]
    actual=[d for d in sessions if d>=start];prior=max(d for d in sessions if d<actual[0])
    ref=reference('q051_b_witness_v1');ref['winner_policy']=ref['winner'];ref['arguments']=dict(cost_per_leg_bps=8.,margin_interest_annual=.065)
    files=[Path(__file__),Path('modelFactory/oracle_path/directional.py'),Path('modelFactory/oracle_path/directional_metrics.py'),
        Path('modelFactory/oracle_path/predict.py'),Path('backtesting/winner_intraday.py'),
        Path('backtesting/winner_daily_protection.py'),Path('scripts/research/resume_us_b_model_refresh_20261207.py'),
        Path('config/strategies/q051_b_reference.json'),MODEL/'protocol.json',MODEL/'feature_profile.json',MODEL/'directional/manifest.json']
    plan=dict(start=str(start),end=str(end),signal_days=[str(d) for d in [prior]+actual[:-1]],
        batch_id=MODEL.parent.name,model_root=str(MODEL),universe=p['universe'],initial_equity=4000.,
        profile_id='q051_b_witness_v1',reference=ref,oracle_model=latest,
        heads={s:{k:r.get(k) for k in ['year','available','file','sha256','fit_start','fit_end','calibration_start','calibration_end']}
            for s,r in heads(m).items()},sources={str(v.resolve()):digest(v) for v in files},
        evaluation_mode=MODE,lookahead_authorized=True,independent_holdout=False,warning=WARNING,
        annual_models={str(y):dict(batch_id=MODEL.parent.name,same_fixed_weights=True) for y in range(2021,end.year+1)},
        annual_reset=False,oracle_top_fraction=.10,long_top_n=10,min_long_probability=.50,min_long_auc=.50,
        GPT_enabled=False,anti_sl=False,volatility_budget=False,regime_filter=False,
        SQL_writes=0,broker_calls=0,history_id='20261208_b_dec04_retrospective',
        oracle_model_available_date=max(latest['metrics'][k] for k in ['train_available_max','val_available_max']),
        source_price_preference='canonical daily rows; exact missing-key recovery separately archived',
        price_recovery='SIP first, then Yahoo; random 1..5s between Yahoo calls; stop on access denial/rate limit; unresolved held-price gaps block replay')
    atomic_json(ROOT/'protocol.json',plan);return plan


def verify(plan):
    from modelFactory.oracle_path.train import digest
    for file,h in plan['sources'].items():
        if digest(file)!=h:raise ValueError('Frozen research source changed: '+file)


@contextmanager
def isolated(allow_prices=False):
    from backtesting.isolation import ReadOnlyReplay
    os.environ.pop('SSLKEYLOGFILE',None)
    original=requests.Session.request
    def request(session,method,url,*a,**kw):
        from urllib.parse import urlparse
        host=urlparse(url).hostname
        if not allow_prices or method.upper()!='GET' or host not in ['data.alpaca.markets','query1.finance.yahoo.com']:
            raise RuntimeError('No broker, LLM or unqualified HTTP in retrospective study')
        return original(session,method,url,*a,**kw)
    with ReadOnlyReplay(ROOT).install(),patch.object(requests.Session,'request',request):yield


def generate(plan):
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle.dataset import build_feature_matrix
    from modelFactory.oracle_path.directional import panels
    from modelFactory.oracle_path.directional_metrics import predict
    from modelFactory.oracle_path.labels import load_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle_path.train import atomic_json,digest
    p=read(MODEL/'protocol.json');profile=read(MODEL/'feature_profile.json');m=read(MODEL/'directional/manifest.json')
    h=heads(m);engine=get_sqlalchemy_engine(db_name='alpha_trade')
    first=plan['signal_days'][0];last=plan['signal_days'][-1];origin=p['training_config']['data']['training_start_date']
    calendar=nyse_sessions(date.fromisoformat(origin),date.fromisoformat(last))
    bench=load_benchmark_bars(engine,benchmark_symbol='SPY',start_date=origin,end_date=last)
    universe=plan['universe'];total=math.ceil(len(universe)/25)
    for number,offset in enumerate(range(0,len(universe),25)):
        folder=ROOT/'chunks'/f'{number:04}';folder.mkdir(parents=True,exist_ok=True);marker=folder/'done.json'
        progress('FEATURES_AND_LONG',number,total,','.join(universe[offset:offset+25]))
        if marker.exists():
            for name,checksum in read(marker)['files'].items():
                if digest(folder/name)!=checksum:raise ValueError('Corrupt feature checkpoint')
            continue
        names=universe[offset:offset+25]
        f=build_feature_matrix(engine,names,start_date=first,end_date=last,
            generator_options={**profile['generator_options'],'enable_cross_sectional_ranks':False})
        f=f.loc[pd.to_datetime(f.date).between(pd.Timestamp(first),pd.Timestamp(last))].copy()
        # Keep float64 until full-universe ranks, as native inference does.
        f.to_parquet(folder/'features.parquet',index=False)
        bars=load_bars(engine,names,origin,last);parts=[]
        for symbol,g in bars.groupby('symbol'):
            if symbol not in h:continue
            r=h[symbol]
            if digest(MODEL/r['file'])!=r['sha256']:raise ValueError('Changed LONG weights')
            panel=panels(g,bench,calendar,feature_mode='compact_volatility')
            panel=panel.loc[panel.date.between(pd.Timestamp(first),pd.Timestamp(last))]
            if panel.empty:continue
            w=joblib.load(MODEL/r['file'])
            if w.get('features')!=m['features']:raise ValueError('Incorrect B29 feature order')
            result=panel[['date','symbol']].copy();result['long_probability']=predict(w,panel)
            result['long_auc']=r['metrics']['calibration']['auc'];result['long_model_available_date']=r['available']
            result['long_model_sha256']=r['sha256'];result['long_model_year']=r['year'];parts.append(result)
        columns=['date','symbol','long_probability','long_auc','long_model_available_date','long_model_sha256','long_model_year']
        longs=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame(columns=columns)
        longs.to_parquet(folder/'long.parquet',index=False)
        atomic_json(marker,dict(symbols=names,rows=len(f),files={name:digest(folder/name) for name in ['features.parquet','long.parquet']}))
    progress('FEATURES_AND_LONG',total,total,'COMPLETE')


def score(plan):
    from modelFactory.oracle_path.train import restore_ranks,model_probabilities,atomic_json,digest
    profile=read(MODEL/'feature_profile.json');fold=plan['oracle_model'];columns=profile['feature_columns']
    if fold['backend']=='lightgbm':
        import lightgbm as lgb
        model=lgb.Booster(model_file=fold['model_file']);actual=model.feature_name()
    else:
        from catboost import CatBoostClassifier
        model=CatBoostClassifier().load_model(fold['model_file']);actual=model.feature_names_
    if actual!=columns or digest(fold['model_file'])!=fold['model_sha256']:raise ValueError('Oracle weights/features changed')
    dates=pd.to_datetime(plan['signal_days']);years=sorted(set(dates.year));selected=[];coverage=[]
    folders=sorted((ROOT/'chunks').iterdir())
    for i,year in enumerate(years):
        destination=ROOT/'scores'/f'{year}.parquet';destination.parent.mkdir(exist_ok=True)
        seal=destination.with_suffix('.seal.json');progress('ORACLE_AND_RANK',i,len(years),str(year))
        if destination.exists() and seal.exists():
            if digest(destination)!=read(seal)['sha256']:raise ValueError('Changed scored checkpoint')
            ranked=pd.read_parquet(destination)
        else:
            scope=dates[dates.year==year];lo=scope.min();hi=scope.max();parts=[];longs=[]
            filters=[('date','>=',lo),('date','<=',hi)]
            for folder in folders:
                for name,checksum in read(folder/'done.json')['files'].items():
                    if digest(folder/name)!=checksum:raise ValueError('Input checkpoint changed')
                parts.append(pd.read_parquet(folder/'features.parquet',filters=filters))
                longs.append(pd.read_parquet(folder/'long.parquet',filters=filters))
            f=restore_ranks(pd.concat(parts,ignore_index=True),profile['generator_options'])
            a=f[['date','symbol']].copy();a['proba_extreme']=model_probabilities(model,fold['backend'],
                f[columns].replace([np.inf,-np.inf],np.nan).astype(np.float32));del f
            a=a.merge(pd.concat(longs,ignore_index=True),on=['date','symbol'],how='left',validate='one_to_one')
            a['oracle_model_sha256']=fold['model_sha256'];a['oracle_model_available_date']=plan['oracle_model_available_date']
            ranked=rank(a,len(plan['universe']));ranked.to_parquet(destination,index=False)
            atomic_json(seal,dict(sha256=digest(destination),evaluation_mode=MODE))
        selected.append(ranked.loc[ranked.selected].copy())
        counts=ranked.groupby('date').symbol.nunique().reindex(dates[dates.year==year],fill_value=0)
        coverage.append(pd.DataFrame(dict(date=counts.index,scored=counts.to_numpy(),model_universe=len(plan['universe']))))
    chosen=pd.concat(selected,ignore_index=True).rename(columns={'date':'trade_date'})
    chosen['rank']=chosen['rank'].astype(int)
    (ROOT/'result').mkdir(exist_ok=True);chosen.to_parquet(ROOT/'signals.parquet',index=False)
    chosen.to_csv(ROOT/'result/signals.csv',index=False)
    pd.concat(coverage,ignore_index=True).to_csv(ROOT/'result/oracle-coverage.csv',index=False)
    if chosen.empty:raise ValueError('No LONG signals')
    atomic_json(ROOT/'selection.json',dict(signals=len(chosen),symbols=int(chosen.symbol.nunique()),
        evaluation_mode=MODE,signals_sha256=digest(ROOT/'signals.parquet')))


def prices(plan):
    from database.connection import get_sqlalchemy_engine
    from backtesting.winner_data import daily_bars
    from modelFactory.oracle_path.train import atomic_json,digest
    from modelFactory.oracle.build_labels import nyse_sessions
    from service.alpaca.daily_history import fetch_daily_history
    from common.verified_http import verified_session
    from scripts.research.repair_us_b_model_refresh_prices_20261207 import yahoo_frame,append_missing
    from scripts.research.repair_us_b_model_refresh_prices_v3_20261207 import qualify_overlap
    from zoneinfo import ZoneInfo
    engine=get_sqlalchemy_engine(db_name='alpha_trade');signals=pd.read_parquet(ROOT/'signals.parquet')
    names=sorted(set(signals.symbol)|{'SPY'});folder=ROOT/'prices';folder.mkdir(exist_ok=True)
    if (folder/'seal.json').exists():
        if digest(folder/'daily.parquet')!=read(folder/'seal.json')['sha256']:raise ValueError('Price cache changed')
        return
    with engine.connect() as c:
        daily=daily_bars(c,names,(pd.Timestamp(plan['start'])-pd.Timedelta(days=650)).date(),date.fromisoformat(plan['end']))
        sectors=pd.read_sql(text('SELECT symbol,sector FROM stock_metadata WHERE symbol IN :names').bindparams(bindparam('names',expanding=True)),c,params=dict(names=names))
        actions=pd.read_sql(text('SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency FROM corporate_actions_events '
            'WHERE symbol IN :names AND ex_date BETWEEN :start AND :end').bindparams(bindparam('names',expanding=True)),
            c,params=dict(names=names,start=plan['start'],end=plan['end']))
    daily.to_parquet(folder/'primary.parquet',index=False);sectors.to_parquet(folder/'sectors.parquet',index=False);actions.to_parquet(folder/'actions.parquet',index=False)
    calendar=nyse_sessions(date.fromisoformat(plan['signal_days'][0]),date.fromisoformat(plan['end']));needed=set()
    for r in signals.itertuples():
        pos=calendar.get_loc(pd.Timestamp(r.trade_date));needed.update((r.symbol,pd.Timestamp(day)) for day in calendar[pos+1:pos+12])
    existing=set(zip(daily.symbol,pd.to_datetime(daily.date)));gaps=sorted(needed-existing)
    pd.DataFrame(gaps,columns=['symbol','date']).to_csv(folder/'initial-gaps.csv',index=False)
    receipts=[];symbols=sorted({s for s,d in gaps})
    for i,symbol in enumerate(symbols):
        progress('RECOVER_PRICES',i,len(symbols),symbol)
        dates=[d for s,d in gaps if s==symbol];lo=min(dates)-pd.Timedelta(days=14);hi=max(dates)
        from hashlib import sha256
        local=folder/('symbol-'+sha256(symbol.encode()).hexdigest()[:20])
        local.mkdir(exist_ok=True);cache=local/'qualified.parquet';cache_seal=local/'qualified.seal.json'
        atomic_json(local/'identity.json',dict(symbol=symbol))
        if cache.exists() and cache_seal.exists():
            if digest(cache)!=read(cache_seal)['sha256']:raise ValueError('Recovered price cache changed')
            recovery=pd.read_parquet(cache)
        else:
            started=time.monotonic();recovery=pd.DataFrame()
            try:
                raw=fetch_daily_history(symbol,start=str(lo.date()),end=str(hi.date()))
                atomic_json(local/'sip.json',raw);receipts.append(dict(symbol=symbol,provider='alpaca_sip',rows=len(raw)))
                if raw:
                    recovery=pd.DataFrame([dict(symbol=symbol,date=pd.Timestamp(r['t']).tz_convert('America/New_York').tz_localize(None).normalize(),
                        open=r['o'],high=r['h'],low=r['l'],close=r['c'],volume=r['v'],is_filled=0,data_adjustment='split',data_source='alpaca_sip_research') for r in raw])
                    recovery=qualified_prices(recovery)
            except Exception as exc:receipts.append(dict(symbol=symbol,provider='alpaca_sip',error_type=type(exc).__name__))
            if recovery.empty:
                time.sleep(random.uniform(1,5))
                with verified_session() as session:
                    response=session.get('https://query1.finance.yahoo.com/v8/finance/chart/'+symbol.replace('.','-'),
                        params=dict(period1=int(lo.tz_localize('America/New_York').timestamp()),period2=int((hi+pd.Timedelta(days=1)).tz_localize('America/New_York').timestamp()),interval='1d',events='div,splits'),
                        headers={'User-Agent':'Mozilla/5.0 AlphaTrade-Research/1.0'},timeout=30)
                receipts.append(dict(symbol=symbol,provider='yahoo',http_status=response.status_code))
                if response.status_code in (401,403,429):
                    atomic_json(folder/'recovery.json',dict(status='BLOCKED_PROVIDER',calls=receipts));raise RuntimeError('Yahoo access/rate limit; recovery stopped')
                response.raise_for_status();payload=response.json();atomic_json(local/'yahoo.json',payload)
                recovery=yahoo_frame(payload,symbol.replace('.','-'));recovery['symbol']=symbol
            check=qualify_overlap(daily,recovery,symbol);atomic_json(local/'validation.json',check)
            recovery.to_parquet(cache,index=False);atomic_json(cache_seal,dict(sha256=digest(cache)))
            receipts.append(dict(symbol=symbol,qualified_rows=len(recovery),elapsed_seconds=time.monotonic()-started))
        daily,_=append_missing(daily,recovery)
        atomic_json(folder/'recovery.json',dict(status='RUNNING',calls=receipts))
    residual=needed-set(zip(daily.symbol,pd.to_datetime(daily.date)))
    if residual:
        pd.DataFrame(sorted(residual),columns=['symbol','date']).to_csv(folder/'unresolved-gaps.csv',index=False)
        raise ValueError('Unresolved daily prices: '+str(sorted(residual)[:10]))
    daily.to_parquet(folder/'daily.parquet',index=False)
    atomic_json(folder/'recovery.json',dict(status='COMPLETED',calls=receipts,exclusions=0))
    atomic_json(folder/'seal.json',dict(sha256=digest(folder/'daily.parquet'),SQL_writes=0,entry_exclusions=0))


def replay(plan):
    from database.connection import get_sqlalchemy_engine
    from backtesting.simulator import BacktestEngine,BacktestResult
    from backtesting.winner_campaign_replay import SqlIntradaySource,metrics
    from modelFactory.oracle_path.train import atomic_json
    out=ROOT/'result';cfg=configuration(plan);atomic_json(out/'configuration.json',dict(portfolio=asdict(cfg),evaluation_mode=MODE))
    daily=pd.read_parquet(ROOT/'prices/daily.parquet');pivots={k:daily.pivot(index='date',columns='symbol',values=k).astype(float) for k in ['open','high','low','close','volume']}
    sectors=pd.read_parquet(ROOT/'prices/sectors.parquet');actions=pd.read_parquet(ROOT/'prices/actions.parquet');signals=pd.read_parquet(ROOT/'signals.parquet')
    def tick(done,total,day):progress('REPLAYING',done,total,str(day))
    with get_sqlalchemy_engine(db_name='alpha_trade').connect() as c:
        result=BacktestEngine(cfg).run(open_df=pivots['open'],close=pivots['close'],high=pivots['high'],low=pivots['low'],volume=pivots['volume'],
            signals_df=signals,sector_map=sectors.set_index('symbol').sector.to_dict(),intraday_source=SqlIntradaySource(c,discard_unqualified=True,allow_daily_fallback=True),
            winner_research_assumptions=True,winner_progress=tick,winner_corporate_actions=actions.to_dict('records'))
    result.equity_curve.rename('equity').to_csv(out/'equity-daily.csv');result.intraday_equity_curve.to_parquet(out/'equity-5m.parquet',index=False)
    result.closed_trades_df.to_csv(out/'trades.csv',index=False);result.trade_events_df.to_csv(out/'events.csv',index=False);result.drawdown_breaker_df.to_csv(out/'risk-5m.csv',index=False)
    report=metrics(result,4000.);annual=[];opening=4000.
    for year in sorted(set(result.equity_curve.index.year)):
        curve=result.equity_curve[result.equity_curve.index.year==year];t=result.closed_trades_df;m=result.intraday_equity_curve
        part=BacktestResult(equity_curve=curve,closed_trades_df=t[pd.to_datetime(t.exit_date,utc=True).dt.year.eq(year)],
            intraday_equity_curve=m[pd.to_datetime(m.timestamp,utc=True).dt.year.eq(year)],tracker_snapshot={'winner_replay':dict(status=report['status'],full_live_parity=False)})
        annual.append(dict(year=int(year),**metrics(part,opening)));opening=float(curve.iloc[-1])
    pd.DataFrame(annual).to_csv(out/'annual-summary.csv',index=False)
    coverage=pd.read_csv(out/'oracle-coverage.csv');low=coverage.scored.lt(math.ceil(len(plan['universe'])*.93))
    if low.any():report['status']='INCOMPLETE_COVERAGE'
    report.update(evaluation_mode=MODE,lookahead_authorized=True,independent_holdout=False,warning=WARNING,
        annual_reset=False,initial_equity=4000.,annual_models=plan['annual_models'],selected_signals=len(signals),
        oracle_coverage_insufficient_dates=int(low.sum()),SQL_writes=0,broker_calls=0,
        limitations=[WARNING,'Univers actuel statique, historiques révisés, couverture historique variable.',
            'Cours journaliers et protections 5m qualifiées sinon OHLC conservateur ; aucune parité live certifiée.',
            'Même poids sur toutes les années ; mêmes AUC de calibration futures, aucune optimisation des seuils.',
            'Frais 8 pb par opération et financement 6,5 % annuel ; capital final valorisé, sans liquidation finale imposée.',
            'Historique de récupération des cours réel et séparé ; aucune exclusion fondée sur disponibilité future.'],
        finished_at_utc=datetime.now(UTC).isoformat())
    atomic_json(out/'report.json',report)
    spy=pivots['close']['SPY'].loc[result.equity_curve.index].dropna();spy=(4000.*spy/spy.iloc[0]).rename('SPY')
    spy.to_csv(out/'spy.csv')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(13,6));ax.plot(result.equity_curve,label='B dec04 TOP10 — rétrospectif, avec anticipation');ax.plot(spy,label='SPY cours seuls')
    ax.set_title('2021–2026 — mêmes poids entraînés en 2026 — test avec anticipation');ax.set_ylabel('Capital USD');ax.legend();ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(out/'comparison.png',dpi=150);plt.close(fig)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('phase',choices=['prepare','generate','score','prices','replay','all'])
    parser.add_argument('--allow-in-sample-lookahead',action='store_true');args=parser.parse_args(argv)
    if not args.allow_in_sample_lookahead:raise ValueError('Explicit --allow-in-sample-lookahead required')
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
    from modelFactory.oracle_path.train import atomic_json
    if args.phase=='prepare':
        p=prepare();print(json.dumps({k:p[k] for k in ['batch_id','start','end','evaluation_mode']}));return
    plan=read(ROOT/'protocol.json');verify(plan)
    if args.phase=='all':
        for phase in ['generate','score','prices','replay']:
            progress(phase.upper())
            with (ROOT/(phase+'.stdout.log')).open('ab') as out,(ROOT/(phase+'.stderr.log')).open('ab') as err:
                process=subprocess.run([sys.executable,'-X','utf8','-u','-m',__spec__.name,phase,'--allow-in-sample-lookahead'],
                    stdout=out,stderr=err,check=False,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if process.returncode:
                error=ROOT/(phase+'-failure.json');detail=read(error).get('error') if error.exists() else 'inspect phase logs'
                raise RuntimeError(f'{phase} failed: {detail}')
        verify(plan);atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',evaluation_mode=MODE))
        from ihm.services.backtesting_import import import_continuous_winner
        receipt=import_continuous_winner(ROOT,run_id=plan['history_id'],
            label='B témoin TOP10 — refresh-dec04 fixe — AVEC ANTICIPATION — 2021–2026')
        atomic_json(ROOT/'ihm.json',dict(run_id=receipt['run_id']));return
    with isolated(allow_prices=args.phase=='prices'):
        {'generate':generate,'score':score,'prices':prices,'replay':replay}[args.phase](plan)


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error_type=type(exc).__name__,error=str(exc),phase=sys.argv[1:],evaluation_mode=MODE)
        atomic_json(ROOT/'progress.json',failure)
        atomic_json(ROOT/((sys.argv[1] if len(sys.argv)>1 else 'entry')+'-failure.json'),failure)
        raise
