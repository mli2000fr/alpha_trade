"""One-batch replay. Only previously published Oracle and B predictions may be consumed."""
from collections import defaultdict
from datetime import timedelta
from math import ceil
import json
import logging

import numpy as np
import pandas as pd
from sqlalchemy import bindparam, text

from backtesting.winner_campaign_replay import (
    SqlIntradaySource, atomic_json, read_oracle_scores, validate_scores)
from backtesting.winner_pilot_data import Prices, EV, STEP, checked
from backtesting.winner_pilot_book import RESEARCH_BATCH

LOG = logging.getLogger(__name__)
EV_2026_SHA = 'fda604201b6464f6aa7f9f6e6c899f2a2850564351f5e783107a57754f858368'


def model_files(root, batch):
    from modelFactory.oracle_path.expected_value import load_manifest
    if (root/'expected_value/manifest.json').is_file():
        return {r['year']:(root/r['file'],r['sha256']) for r in load_manifest(root)['models']}
    if batch==RESEARCH_BATCH:
        return {2026:(EV/'2026/models.joblib',EV_2026_SHA)}
    raise ValueError('Ce batch ne contient pas le reclassement par espérance de gain')


def rescore(engine, root, batch, selected, protocol, output, *, return_inputs=False):
    import joblib
    from modelFactory.oracle_path.expected_value import INPUTS, score
    from modelFactory.oracle_path.labels import load_bars
    from modelFactory.oracle_path.directional import panels
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions

    files = model_files(root, batch)
    years = set(selected.trade_date.dt.year)
    if years-set(files):
        raise ValueError(f'Années de signal sans modèle d’espérance dans ce batch ({sorted(years-set(files))})')
    protocol['expected_value_models'] = {str(y):dict(path=str(files[y][0]),sha256=files[y][1]) for y in years}
    start = json.loads((root/'protocol.json').read_bytes())['training_config']['data']['training_start_date']
    end = str(selected.trade_date.max().date())
    calendar = nyse_sessions(start,end)
    spy = load_benchmark_bars(engine,benchmark_symbol='SPY',start_date=start,end_date=end)
    symbols = sorted(set(selected.symbol))
    features = []
    for k in range(0,len(symbols),25):
        if output is not None:
            atomic_json(output/'progress.json',dict(status='RUNNING',phase='EXPECTED_VALUE',completed=k,total=len(symbols)))
        LOG.info('Calcul des caractéristiques B, %d/%d titres',k,len(symbols))
        bars = load_bars(engine,symbols[k:k+25],start,end)
        for symbol,g in bars.groupby('symbol'):
            f = panels(g,spy,calendar,feature_mode='compact_volatility')
            features.append(f[f.date.isin(selected.loc[selected.symbol==symbol,'trade_date'])])
    x = selected.merge(pd.concat(features).rename(columns={'date':'trade_date'}),
                       on=['symbol','trade_date'],validate='one_to_one')
    if len(x)!=len(selected):
        raise ValueError('Caractéristiques B indisponibles pour une partie du TOP10')
    for year,group in x.groupby(x.trade_date.dt.year):
        models = joblib.load(checked(*files[year]))
        if set(models)!={'prob','gain','loss'} or any(m.feature_name_!=INPUTS for m in models.values()):
            raise ValueError('Modèle d’espérance de gain incompatible avec B')
        x.loc[group.index,'ev'] = score(models,group).ev
    x = x.sort_values(['trade_date','ev','oracle_rank','symbol'],ascending=[True,False,True,True])
    x['rank'] = x.groupby('trade_date').cumcount()+1
    if return_inputs:
        return x[list(dict.fromkeys([*selected.columns,'ev',*INPUTS]))]
    return x[[*selected.columns,'ev']]


def p2_replay_scores(conn,root,batch,slate,protocol):
    """Reuse complete saved days. Older forecasts may predate P2 storage."""
    from modelFactory.oracle_path import p2_predictions as p2
    fields = [*p2.FIELDS,'p2_sha256']
    if slate.empty:
        return slate.reindex(columns=[*slate.columns,*fields])
    saved = p2.read(conn,batch,slate.trade_date.unique())
    stored = slate.trade_date.isin(saved.trade_date)
    if not saved.empty:
        p2.verify(root,slate.loc[stored],saved)
    # The EV pass already reconstructed B29 at signal time. Check lineage and
    # numeric equality so a changed market history cannot silently mix sources.
    calculated = p2.score(root,slate)
    if not saved.empty:
        a = saved.set_index(p2.KEYS)
        b = calculated.set_index(p2.KEYS).loc[a.index]
        if not np.allclose(a[p2.FIELDS],b[p2.FIELDS],rtol=0,atol=1.e-12):
            raise ValueError('Les scores P2 diffèrent des variables B actuelles. Vérifier les cours et relancer ML Predict.')
    new = calculated.loc[~calculated.trade_date.isin(saved.trade_date)]
    scores = pd.concat([saved,new],ignore_index=True) if len(saved) and len(new) else (saved if len(saved) else new)
    protocol.update(p2_stored=len(saved),p2_recomputed=len(new),
                    p2_models={str(d.year):sha for d,sha in zip(scores.trade_date,scores.p2_sha256,strict=True)})
    LOG.info('P2 brut · %d scores archivés vérifiés, %d calculés en lecture seule',len(saved),len(new))
    return slate.merge(scores[[*p2.KEYS,*fields]],on=p2.KEYS,validate='1:1')


def daily_tape(source, prices, high, session, i, symbols, *, repair_replay=False):
    frame = source(session.session_date,symbols)
    groups = {} if frame.empty else dict(tuple(frame.groupby('symbol')))
    times = pd.date_range(session.open_at_utc,session.close_at_utc,freq=STEP,inclusive='left')
    result = {}
    for symbol in symbols:
        k = prices.cols[symbol]
        op,lo,hi,cl = (grid[i,k] for grid in (prices.open,prices.low,high,prices.close))
        if not (np.isfinite([op,lo,hi,cl]).all() and 0<lo<=min(op,cl)<=max(op,cl)<=hi):
            raise ValueError(f'Cours journaliers invalides pour {symbol} le {session.session_date}')
        g = groups.get(symbol)
        if repair_replay:
            from backtesting.winner_pilot_intraday import qualify
            result[symbol] = qualify(g,times,(op,lo,hi,cl))
            continue
        if g is not None and pd.DatetimeIndex(pd.to_datetime(g.timestamp,utc=True)).equals(times):
            x = g[['open','low','high','close','volume']].to_numpy(dtype=float)
            o,l,h,c,_ = x.T
            if (np.isfinite(x).all() and (x>0).all() and (l<=np.minimum(o,c)).all()
                    and (h>=np.maximum(o,c)).all() and abs(op/o[0]-1)<=.01+1e-12):
                result[symbol] = False,x[:,[0,1,3]]
                continue
        x = np.full((len(times),3),op)
        x[-1,1:] = [lo,cl]
        result[symbol] = True,x
    return result


def simulate_batch(args,output,config,protocol,simulate):
    from functools import partial
    from backtesting.per_symbol_selection import PerSymbolSelection, attach_calibration_auc, select_per_symbol
    from backtesting.winner_data import daily_bars
    from common.market_calendar import get_market_calendar
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.predict import load_contract
    from modelFactory.oracle_path.directional import read_predictions
    from modelFactory.oracle_path.train import digest

    batch = args.oracle_batch_id
    root, contract, _, folds = load_contract(args.artifacts_dir,batch)
    if contract['horizon']!=10 or contract.get('directional_contract',{}).get('feature_mode')!='compact_volatility':
        raise ValueError('Choisir un bundle B29 Oracle H10')
    universe = contract['universe']
    from common.universe_files import us_coverage_symbols
    coverage_symbols = us_coverage_symbols(universe)
    protocol.update(coverage_count=len(coverage_symbols), coverage_basis="CURRENT_US_SIP_STATIC")
    top = ceil(len(universe)*.10)
    protocol.update(oracle_top_n=top,min_oracle_coverage=args.min_oracle_coverage,
                    model_protocol_sha256=digest(root/'protocol.json'))
    cal = get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
    grid = [s for s in cal.sessions(args.start_date-timedelta(days=180),args.end_date) if s.is_open]
    days = pd.DatetimeIndex([s.session_date for s in grid])
    first = days.searchsorted(pd.Timestamp(args.start_date))
    if first<61 or first>=len(grid):
        raise ValueError('Période ou historique du calendrier insuffisant')
    signal_days = list(days[first-1:-1].date)
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    try:
        with engine.connect() as conn, conn.begin():
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            if conn.execute(text('SELECT DATABASE()')).scalar()!='alpha_trade':
                raise ValueError('Base US requise')
            oracle = read_oracle_scores(conn,batch,signal_days[0],grid[-1].session_date,universe)
            validate_scores(oracle,profile_hash=digest(root/'feature_profile.json'),folds=folds,
                            expected_days=signal_days,top_n=top,horizon=10,universe_size=len(universe),
                            min_coverage=args.min_oracle_coverage,coverage_symbols=coverage_symbols,contract=contract)
            ranked = attach_calibration_auc(read_predictions(engine,root,oracle,batch),root)
            settings = PerSymbolSelection(oracle_top_n=top,long_top_n=min(10,top),min_long_probability=.5,min_long_auc=.5)
            ranked = select_per_symbol(ranked,settings,apply_anti_sl=False)
            ranked.to_csv(output/'per-symbol-ranking.csv',index=False)
            identity = ['fold_start','long_model_sha256'] if config.uses_p4 else []
            selected = ranked.loc[ranked.selected,['date','symbol','rank','long_probability','oracle_rank',*identity]].copy()
            selected.rename(columns={'date':'trade_date'},inplace=True)
            selected.trade_date = pd.to_datetime(selected.trade_date)
            p2 = config.uses_p2
            original = list(selected.columns)
            if config.expected_value and not selected.empty:
                selected = rescore(engine,root,batch,selected,protocol,output,return_inputs=p2)
            else:
                selected['ev'] = np.nan
            if p2:
                from modelFactory.oracle_path.p2_predictions import FIELDS
                selected = p2_replay_scores(conn,root,batch,selected,protocol)
                selected = selected[[*original,'ev',*FIELDS,'p2_sha256']]
            # P2 verification needs the exact historical cohort, including retired names.
            from common.universe_files import US_RETIRED_SYMBOLS
            protocol['retired_symbols'] = sorted(US_RETIRED_SYMBOLS.intersection(universe))
            selected = selected.loc[~selected.symbol.isin(US_RETIRED_SYMBOLS)].copy()
            symbols = sorted(set(selected.symbol) | ({'SPY'} if config.mixed_protection else set())) or ['SPY']
            bars = daily_bars(conn,symbols,days[0].date(),days[-1].date())
            daily = {k:bars.pivot(index='date',columns='symbol',values=k).astype(float).reindex(
                index=days,columns=symbols) for k in ('open','low','close','high')}
            prices = Prices(daily)
            actions = pd.read_sql(text('SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency '
                'FROM corporate_actions_events WHERE symbol IN :symbols AND ex_date BETWEEN :start AND :end')
                .bindparams(bindparam('symbols',expanding=True)),conn,params=dict(
                    symbols=symbols,start=args.start_date,end=args.end_date))
            div = defaultdict(list)
            for t in actions.itertuples():
                day = pd.Timestamp(t.ex_date).date()
                if (t.ca_type not in ('cash_dividend','special_dividend') or t.currency!='USD'
                        or pd.isna(t.payable_date) or pd.Timestamp(t.payable_date).date()<day
                        or pd.isna(t.amount_per_share) or not np.isfinite(float(t.amount_per_share))
                        or t.amount_per_share<=0):
                    div[day].append((t.symbol,None,None))
                else:
                    div[day].append((t.symbol,float(t.amount_per_share),pd.Timestamp(t.payable_date).date()))
            source = SqlIntradaySource(conn,discard_unqualified=True,allow_daily_fallback=True)
            sessions = []
            for i,session in enumerate(grid[first:],first):
                reader = partial(daily_tape,source,prices,daily['high'].values,session,i,repair_replay=True)
                n = int((session.close_at_utc-session.open_at_utc)/STEP)
                sessions.append((session.session_date,i,pd.Timestamp(session.open_at_utc),n,reader,div[session.session_date]))
            result = simulate(args,output,config,prices,selected,sessions)
            atomic_json(output/'intraday-inputs.json',source.receipts)
            return result
    finally:
        engine.dispose()
