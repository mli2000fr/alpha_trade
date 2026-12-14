"""Annual own-stock profitability models inside a path Oracle batch.

Two branches are trained. Serving always ranks LONG only, after a fixed Oracle
TOP-N, with no refill outside that pool. No broker calls or research imports.
"""
from dataclasses import asdict, dataclass
from pathlib import Path
import json
import logging
import re

import numpy as np
import pandas as pd
from sqlalchemy import bindparam, text

from .named_prediction import predict_proba as named_predict_proba

LOG = logging.getLogger(__name__)
FEATURES = ['return_5d','return_10d','return_20d','momentum_60','rsi_14','adx_14',
    'atr20_pct','ema20_slope_10','ema50_slope_20','distance_ema20','distance_ema50',
    'range_position_20','range_position_50','vol_ratio_20_60','rolling_volatility_20',
    'relative_strength_20','relative_strength_60','benchmark_return_5','benchmark_return_20',
    'market_volatility_20','market_trend_strength_50']
DELTAS = ['return_5d','rsi_14','vol_ratio_20_60']
INPUTS = FEATURES + [c+'_delta5' for c in DELTAS]
SOURCE = 'oracle_path_long'
CONFIG_READER_VERSION = 2  # v2 consumes oracle_top_fraction before constructing the frozen Settings.


@dataclass(frozen=True)
class Settings:
    enabled: bool = False  # UI default only; each batch freezes an explicit opt-in
    oracle_top_n: int = 20
    selected_n: int = 5
    stop_loss_pct: float = .05
    horizon_sessions: int = 10
    fee_per_leg: float = .0008
    feature_mode: str = 'compact'
    model_selection: str = 'calendar_year'

    def __post_init__(self):
        if self.model_selection not in ('calendar_year', 'latest_available'):
            raise ValueError('Directional model_selection: calendar_year ou latest_available requis')
        if self.feature_mode not in ('compact','compact_volatility','oracle'):
            raise ValueError('Directional feature mode must be compact, compact_volatility or oracle')
        if type(self.enabled) is not bool or any(type(v) is not int for v in
                (self.oracle_top_n,self.selected_n,self.horizon_sessions)):
            raise ValueError('Bundle parcours : booléen et nombres entiers requis')
        if not 1 <= self.selected_n <= self.oracle_top_n or self.oracle_top_n < 20 or self.horizon_sessions not in (10,15,20):
            raise ValueError('Bundle parcours : pool >=20, TOP final <= pool, H10/H15/H20 requis')
        for name,lo,hi in [('stop_loss_pct',0,1),('fee_per_leg',0,.1)]:
            v=getattr(self,name)
            if isinstance(v,bool) or not np.isfinite(v) or not lo <= v < hi or (name=='stop_loss_pct' and v==0):
                raise ValueError('Bundle parcours : '+name+' invalide')


def settings(horizon=None,feature_mode=None,universe_size=None):
    from common.config_loader import load_config
    values=dict((load_config().get('oracle_path') or {}).get('directional') or {})
    fraction=values.pop('oracle_top_fraction',None)
    if fraction is not None:
        if type(fraction) not in (int,float) or not np.isfinite(fraction) or not 0 < fraction <= 1:
            raise ValueError('oracle_path.directional.oracle_top_fraction : fraction dans ]0,1] requise')
        if universe_size is not None and (type(universe_size) is not int or universe_size < 20):
            raise ValueError('Univers entier requis pour figer le TOP Oracle en pourcentage')
        # The UI reads enabled/horizon before it has resolved a universe.
        # Training always supplies the complete universe and freezes the count.
        if universe_size is not None:values['oracle_top_n']=int(np.ceil(universe_size*fraction))
    if horizon is not None:
        from . import validate_horizon
        values['horizon_sessions']=validate_horizon(horizon)
    if feature_mode is not None:values['feature_mode']=feature_mode
    return Settings(**values)


def enabled(protocol):
    return protocol.get('training_config',{}).get('oracle_path_directional_enabled',False) is True


class ModelSelector:
    """Opt-in mature-head routing; legacy batches retain annual selection."""
    def __init__(self, manifest):
        from bisect import bisect_left
        self.bisect_left = bisect_left
        self.policy = manifest.get('contract', {}).get('model_selection', 'calendar_year')
        if self.policy not in ('calendar_year', 'latest_available'):
            raise ValueError('Unknown directional model selection policy')
        self.annual = {(r['symbol'], r['year'], r['side']): r for r in manifest['models']}
        self.groups = {}
        for r in manifest['models']:
            self.groups.setdefault((r['symbol'], r['side']), []).append(r)
        for key, rows in self.groups.items():
            rows.sort(key=lambda r: (pd.Timestamp(r['available']), r['year']))
            self.groups[key] = ([pd.Timestamp(r['available']) for r in rows], rows)

    def select(self, symbol, side, day):
        day = pd.Timestamp(day)
        if self.policy == 'calendar_year':
            record = self.annual.get((symbol, day.year, side))
            if record is not None and pd.Timestamp(record['available']) >= day:
                raise ValueError('Modèle directionnel futur')
            return record
        dates, rows = self.groups.get((symbol, side), ([], []))
        index = self.bisect_left(dates, day) - 1
        return rows[index] if index >= 0 else None


def use_long_selection(protocol, requested=None):
    if requested is not None and type(requested) is not bool:
        raise ValueError('Sélection per-symbol LONG : booléen requis')
    if requested is True and not enabled(protocol):
        raise ValueError('Ce batch ne contient pas de modèles per-symbol LONG ; choisir un bundle parcours')
    if requested is False:
        from .anti_sl import enabled as anti_enabled
        if anti_enabled(protocol):raise ValueError('Batch anti-SL : conserver la sélection per-symbol LONG active pour appliquer le veto automatique.')
    return enabled(protocol) if requested is None else requested


def requested(artifacts_dir,batch):
    """Lightweight routing only. Consumers subsequently verify the full contract."""
    from .predict import model_root
    p=model_root(artifacts_dir,batch)/'protocol.json'
    return p.is_file() and enabled(json.loads(p.read_text(encoding='utf-8')))


def panels(bars,benchmark,calendar,*,feature_mode='compact'):
    from .directional_features import compact_columns,VOLATILITY_INPUTS,VOLATILITY_CONTEXT
    columns=compact_columns(feature_mode)
    from common.daily_bar_sources import select_daily_bars
    from modelFactory.features import compute_features
    bars=select_daily_bars(bars.copy()).sort_values('date')
    symbol=str(bars.symbol.iloc[0])
    grid=bars.set_index('date').reindex(calendar).rename_axis('date').reset_index()
    grid['symbol']=symbol
    for c in ['open','high','low','close','adj_close','volume','is_filled']:
        grid[c]=pd.to_numeric(grid[c],errors='coerce')
    if 'vwap' not in grid:grid['vwap']=grid.close
    good=(grid[['open','high','low','close']].notna().all(axis=1)
          &grid[['open','high','low','close']].gt(0).all(axis=1)&grid.is_filled.eq(0)
          &grid.volume.gt(0)&grid.instrument_id.notna())
    grid.loc[~good,['open','high','low','close','adj_close','volume','vwap']]=np.nan
    f=compute_features(grid,benchmark_df=benchmark,feature_set='expert',
        include_factors=feature_mode=='compact_volatility')
    f=f.set_index('date').reindex(calendar)
    for c in DELTAS:
        f[c+'_delta5']=(f[c]-f[c].shift(5)).where(f[c].notna().rolling(6).sum().eq(6))
    recent=good.rolling(60,min_periods=60).sum().eq(60).to_numpy()
    eligible=recent & f[INPUTS].notna().mean(axis=1).ge(.8).to_numpy()
    if feature_mode=='compact_volatility':
        eligible &= np.isfinite(f[VOLATILITY_INPUTS+VOLATILITY_CONTEXT].to_numpy(float)).all(axis=1)
    f=f.rename_axis('date').reset_index()[['date',*columns]]
    f['symbol']=symbol
    return f.loc[eligible].copy()


def labels(bars,calendar,contract,breaks=(),*,include_net=False,include_early=False):
    """Net outcome after SL or open(H+1), fully mature and identity/source qualified.

    SHORT excludes borrow/dividend/locate costs and is archived, never traded.
    Even an early stop label is conservatively available only on open(H+1).
    """
    a=bars.set_index('date').reindex(calendar)
    k=contract.horizon_sessions
    if len(a)<k+2:
        return pd.DataFrame(columns=['date','available','long','short']+
                            (['net'] if include_net else [])+(['early'] if include_early else []))
    raw=a[['open','high','low','close','adj_close','volume','is_filled']].apply(pd.to_numeric,errors='coerce')
    factor=raw.adj_close.fillna(raw.close)/raw.close
    p=raw[['open','high','low','close']].multiply(factor,axis=0)
    good=(np.isfinite(p).all(axis=1)&p.gt(0).all(axis=1)&factor.gt(0)
        &p.high.ge(p[['open','low','close']].max(axis=1))
        &p.low.le(p[['open','high','close']].min(axis=1))&raw.volume.gt(0)&raw.is_filled.eq(0))
    window=np.lib.stride_tricks.sliding_window_view
    valid=window(good.to_numpy(),k+2).all(axis=1)
    for c in ['instrument_id','data_source','data_adjustment']:
        codes=pd.factorize(a[c])[0]
        w=window(codes,k+2)
        valid &= (w==w[:,:1]).all(axis=1)&(w[:,0]>=0)
        if c!='instrument_id':
            valid &= ~window(a[c].astype(str).str.upper().isin(['UNKNOWN','']).to_numpy(),k+2).any(axis=1)
    o=window(p.open.to_numpy(float),k+2)
    hi=window(p.high.to_numpy(float),k+2)
    low=window(p.low.to_numpy(float),k+2)
    closes=window(p.close.to_numpy(float),k+2)
    ratios=closes[:,1:]/closes[:,:-1]
    valid &= ~((ratios>=20)|(ratios<=.05)).any(axis=1)
    n=len(valid);days=pd.DatetimeIndex(calendar[:n]);exits=pd.DatetimeIndex(calendar[k+1:])
    for e in breaks:valid &= ~((days<=e.last_predecessor_date)&(exits>=e.first_successor_date))
    out=pd.DataFrame(dict(date=days,available=exits))
    entry=o[:,1];fee=contract.fee_per_leg
    for side in ['long','short']:
        stop=entry*(1-contract.stop_loss_pct if side=='long' else 1+contract.stop_loss_pct)
        hit=(low[:,1:k+1]<=stop[:,None]) if side=='long' else (hi[:,1:k+1]>=stop[:,None])
        first=np.argmax(hit,axis=1)+1
        gap=o[np.arange(n),first]
        stopped=np.minimum(gap,stop) if side=='long' else np.maximum(gap,stop)
        exit_price=np.where(hit.any(axis=1),stopped,o[:,k+1])
        net=(exit_price*(1-fee)-entry*(1+fee)) if side=='long' else (entry*(1-fee)-exit_price*(1+fee))
        out[side]=np.where(valid,(net>0).astype(float),np.nan)
        if include_early and side=='long':
            # Same adjusted prices, continuity checks and open11 maturity as the net label.
            out['early']=np.where(valid,hit[:,:2].any(axis=1).astype(float),np.nan)
        if include_net and side=='long':
            with np.errstate(divide='ignore',invalid='ignore'):
                out['net']=np.where(valid,net/(entry*(1+fee)),np.nan)
    return out


def split(panel,year,side):
    a,b=pd.Timestamp(f'{year-1}-01-01'),pd.Timestamp(f'{year}-01-01')
    good=panel[panel[side].notna()]
    return (good[good.date.lt(a)&good.available.lt(a)],
            good[good.date.ge(a)&good.date.lt(b)&good.available.lt(b)])


def split_refresh(panel, asof, side, calibration_sessions=126):
    good=panel.loc[panel[side].notna()&panel.available.le(pd.Timestamp(asof))]
    dates=sorted(good.date.unique())
    if len(dates)<=calibration_sessions:
        return good.iloc[:0],good.iloc[:0]
    boundary=pd.Timestamp(dates[-calibration_sessions])
    return (good.loc[good.date.lt(boundary)&good.available.lt(boundary)],
            good.loc[good.date.ge(boundary)])


def train(cfg,engine,root,progress,*,oracle_features=None,benchmark=None,years=None):
    import joblib
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import make_pipeline
    from sklearn.linear_model import LogisticRegression
    from lightgbm import LGBMClassifier
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from .train import atomic_json,digest
    root=Path(root)
    protocol=json.loads((root/'protocol.json').read_text())
    contract=Settings(**protocol['directional_contract'])
    from .directional_features import input_columns,training_matrix,oracle_panels
    columns=input_columns(root,protocol)
    if contract.feature_mode=='oracle' and oracle_features is None:oracle_features=training_matrix(root)
    if contract.horizon_sessions!=protocol['horizon']:
        raise ValueError('Horizon du bundle différent de l’Oracle parcours')
    folder=root/'directional';folder.mkdir(exist_ok=True)
    marker=folder/'manifest.json'
    if marker.exists():
        previous=json.loads(marker.read_text())
        if previous.get('status')=='COMPLETED':
            return load_manifest(root)[0]  # validates every immutable model before resume
    atomic_json(marker,dict(status='RUNNING',oracle_protocol_sha256=digest(root/'protocol.json')))
    start,end=pd.Timestamp(cfg.data.training_start_date),pd.Timestamp(cfg.data.training_end_date)
    calendar=nyse_sessions(start.date(),end.date())
    bench=(benchmark.copy() if benchmark is not None else load_benchmark_bars(engine,
        benchmark_symbol=cfg.data.benchmark_symbol,start_date=str(start.date()),end_date=str(end.date())))
    benchmark_file=folder/'benchmark.parquet'
    bench.to_parquet(benchmark_file,index=False)
    registry=load_security_discontinuities()
    records=[];sources={};skipped=[];oos_files=[]
    feature_groups=(oracle_features.groupby('symbol',sort=False).indices if oracle_features is not None else {})
    files=sorted((root/'chunks').glob('*/bars.parquet'))
    ev_pool=None
    with_p2=bool(protocol.get('p2_contract'))
    if protocol.get('expected_value_contract'):
        from .expected_value import ranked_pool
        ev_pool=ranked_pool(root,protocol)
        ev_parts=[]
    total=len(protocol['universe']);done=0
    for file in files:
        sources[str(file.relative_to(root))]=digest(file)
        bars=pd.read_parquet(file);chunk_predictions=[]
        for symbol,g in bars.groupby('symbol'):
            if not re.fullmatch(r'[A-Z0-9.^_-]+',symbol):raise ValueError('Symbole de modèle invalide')
            progress('directional',done,total,symbol);done+=1
            symbol_features=(oracle_features.iloc[feature_groups[symbol]] if symbol in feature_groups
                else oracle_features.iloc[:0]) if oracle_features is not None else None
            f=(oracle_panels(g,calendar,symbol_features,columns) if contract.feature_mode=='oracle'
                else panels(g,bench,calendar,feature_mode=contract.feature_mode))
            outcomes=labels(g,calendar,contract,registry.get(symbol,()),include_net=ev_pool is not None,
                            include_early=with_p2)
            panel=f.merge(outcomes,on='date',validate='one_to_one')
            if ev_pool is not None and symbol in ev_pool:
                # Collect before per-symbol selection, including stocks with no qualified LONG model.
                examples=panel[panel.net.notna()].merge(ev_pool[symbol],on=['date','symbol'],validate='one_to_one')
                if not examples.empty:
                    ev_parts.append(examples[['date','symbol',*columns,'oracle_rank','available','net',
                                              *(['early'] if with_p2 else [])]])
            for year in range(start.year+2,end.year+2):
                # Deployment candidates do not rebuild unused historical heads.
                # Their history is in the frozen baseline; predictions before
                # the refresh cutoff explicitly have no directional head.
                if getattr(cfg,'oracle_path_refresh',False) and year!=end.year+1:continue
                if years is not None and year not in years:continue
                for side in ['long','short']:
                    refresh=(getattr(cfg,'oracle_path_refresh',False) and year==end.year+1)
                    fit,cal=(split_refresh(panel,end,side,cfg.walk_forward.val_size) if refresh
                        else split(panel,year,side))
                    if (len(fit)<756 or len(cal)<126 or
                        fit[side].value_counts().reindex([0.,1.],fill_value=0).min()<40 or
                        cal[side].value_counts().reindex([0.,1.],fill_value=0).min()<15):
                        skipped.append(dict(symbol=symbol,year=year,side=side,reason='INSUFFICIENT_HISTORY_OR_CLASSES'))
                        continue
                    lo,hi=fit[columns].quantile(.01),fit[columns].quantile(.99)
                    x=fit[columns].replace([np.inf,-np.inf],np.nan).clip(lo,hi,axis=1)
                    z=cal[columns].replace([np.inf,-np.inf],np.nan).clip(lo,hi,axis=1)
                    imputer=(SimpleImputer(strategy='median',keep_empty_features=True) if contract.feature_mode!='compact'
                        else SimpleImputer(strategy='median'))
                    model=make_pipeline(imputer.set_output(transform='pandas'),LGBMClassifier(
                        n_estimators=120,max_depth=3,num_leaves=7,learning_rate=.03,
                        min_child_samples=60,reg_alpha=1.,reg_lambda=10.,verbosity=-1,n_jobs=1,
                        random_state=cfg.reproducibility.seed))
                    model.fit(x,fit[side].astype(int))
                    cp=np.clip(named_predict_proba(model,z,columns)[:,1],1e-6,1-1e-6)
                    if np.std(cp)<=1e-6:
                        skipped.append(dict(symbol=symbol,year=year,side=side,reason='CONSTANT_CALIBRATION'))
                        continue
                    calibrator=LogisticRegression(C=1.,random_state=cfg.reproducibility.seed)
                    calibrator.fit(np.log(cp/(1-cp)).reshape(-1,1),cal[side].astype(int))
                    path=folder/symbol/f'{side}-{year}.joblib';path.parent.mkdir(exist_ok=True)
                    weights=dict(model=model,calibrator=calibrator,lo=lo,hi=hi)
                    if contract.feature_mode!='compact':weights['features']=columns
                    joblib.dump(weights,path,compress=3)
                    record=dict(symbol=symbol,year=year,side=side,file=str(path.relative_to(root)),
                        sha256=digest(path),fit_start=str(fit.date.min().date()),fit_end=str(fit.date.max().date()),
                        fit_available_max=str(fit.available.max().date()),calibration_start=str(cal.date.min().date()),
                        calibration_end=str(cal.date.max().date()),available=str(cal.available.max().date()),
                        fit_rows=len(fit),calibration_rows=len(cal))
                    if refresh:
                        record.update(training_policy='asof',refresh_asof=str(end.date()))
                    from .directional_metrics import model_metrics
                    record['metrics'],predictions=model_metrics(panel,weights,record,calendar,end,
                        horizon_sessions=contract.horizon_sessions)
                    if len(predictions):chunk_predictions.append(predictions)
                    records.append(record)
                    LOG.info('Parcours per-symbol %s %s %d entraîné fit=%d cal=%d',symbol,side,year,len(fit),len(cal))
        if chunk_predictions:
            frame=pd.concat(chunk_predictions,ignore_index=True)
            path=folder/'oos'/f'{file.parent.name}.parquet';path.parent.mkdir(exist_ok=True)
            frame.to_parquet(path,index=False)
            oos_files.append(dict(path=str(path.relative_to(root)),sha256=digest(path),rows=len(frame)))
    if not any(r['side']=='long' for r in records):raise ValueError('Aucun modèle LONG annuel qualifié')
    result=dict(status='COMPLETED',schema_version=1,contract=protocol['directional_contract'],features=columns,
        oracle_protocol_sha256=digest(root/'protocol.json'),source_hashes=sources,models=records,skipped=skipped,
        benchmark_file=str(benchmark_file.relative_to(root)),benchmark_sha256=digest(benchmark_file),
        oos_files=oos_files,
        selection_policy='ORACLE_TOP_N_THEN_LONG_TOP_N_NO_REFILL',serving_side='long',
        short_limitations='No borrow, locate or dividend costs; archived branch only')
    if contract.feature_mode=='oracle':
        result['oracle_feature_profile_sha256']=digest(root/'feature_profile.json')
    if ev_pool is not None:
        if not ev_parts:
            raise ValueError('Espérance de gain — aucun exemple Oracle hors échantillon exploitable.')
        ev_file=root/'expected_value/training-panel.parquet'
        ev_file.parent.mkdir(exist_ok=True)
        pd.concat(ev_parts,ignore_index=True).to_parquet(ev_file,index=False)
        result['expected_value_training_sha256']=digest(ev_file)
    if years is not None:result['requested_years']=sorted(years)
    atomic_json(marker,result)
    return result


def load_manifest(root):
    from .train import digest
    root=Path(root);path=root/'directional/manifest.json'
    m=json.loads(path.read_text(encoding='utf-8'))
    p=json.loads((root/'protocol.json').read_text(encoding='utf-8'))
    from .directional_features import input_columns
    columns=input_columns(root,p)
    if (not enabled(p) or p.get('horizon') not in (10,15,20)
        or m.get('contract',{}).get('horizon_sessions')!=p.get('horizon')
        or m.get('status')!='COMPLETED' or m.get('oracle_protocol_sha256')!=digest(root/'protocol.json')
        or m.get('features')!=columns or m.get('contract')!=p.get('directional_contract')
        or m.get('serving_side')!='long'):
        raise ValueError('Bundle parcours directionnel absent/incomplet/incompatible')
    Settings(**m['contract'])
    if m['contract'].get('feature_mode','compact')=='oracle' and m.get('oracle_feature_profile_sha256')!=digest(root/'feature_profile.json'):
        raise ValueError('Directional Oracle feature profile changed')
    if m.get('benchmark_file'):
        benchmark=(root/m['benchmark_file']).resolve()
        if not benchmark.is_relative_to(root.resolve()) or digest(benchmark)!=m.get('benchmark_sha256'):
            raise ValueError('Benchmark directionnel absent/corrompu')
    keys=set()
    for r in m['models']:
        key=(r['symbol'],r['year'],r['side'])
        path=(root/r['file']).resolve()
        if r.get('training_policy')=='asof':
            cutoff=pd.Timestamp(r.get('refresh_asof'))
            causal=(m['contract'].get('model_selection')=='latest_available'
                and p.get('training_config',{}).get('oracle_path_refresh') is True
                and str(cutoff.date())==p.get('refresh_contract',{}).get('asof')
                and pd.Timestamp(r['fit_start'])<=pd.Timestamp(r['fit_end'])
                and pd.Timestamp(r['fit_end'])<pd.Timestamp(r['fit_available_max'])
                and pd.Timestamp(r['fit_available_max'])<pd.Timestamp(r['calibration_start'])
                and pd.Timestamp(r['calibration_start'])<=pd.Timestamp(r['calibration_end'])
                and pd.Timestamp(r['calibration_end'])<pd.Timestamp(r['available'])<=cutoff)
        else:
            causal=(r.get('training_policy') in (None,'annual')
                and pd.Timestamp(r['fit_available_max'])<pd.Timestamp(f"{r['year']-1}-01-01")
                and pd.Timestamp(r['available'])<pd.Timestamp(f"{r['year']}-01-01"))
        if (key in keys or not path.is_relative_to(root.resolve()) or r['symbol'] not in p['universe']
            or r['side'] not in ['long','short'] or digest(path)!=r['sha256'] or not causal):
            raise ValueError('Modèle par titre corrompu ou non causal')
        keys.add(key)
    return m,digest(root/'directional/manifest.json')


def rank(scores,probabilities,contract):
    """Rank full observable amplitude universe, THEN consult own-stock LONG only."""
    a=scores.copy().rename(columns={'trade_date':'date'})
    a['date']=pd.to_datetime(a.date).dt.normalize()
    if a.duplicated(['date','symbol']).any() or not a.proba_extreme.between(0,1).all():
        raise ValueError('Oracle dupliqué ou score invalide')
    a=a.sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    a['oracle_rank']=a.groupby('date').cumcount()+1
    a=a.merge(probabilities,on=['date','symbol'],how='left',validate='one_to_one')
    eligible=a.oracle_rank.le(contract.oracle_top_n)&a.long_probability.notna()
    if not a.loc[eligible,'long_probability'].between(0,1).all():raise ValueError('Probabilité LONG invalide')
    ranked=a[eligible].sort_values(['date','long_probability','oracle_rank','symbol'],ascending=[True,False,True,True])
    # Join on decision keys, never depend on positional index alignment.
    ranks=ranked[['date','symbol']].assign(_rank=ranked.groupby('date').cumcount()+1)
    a=a.merge(ranks,on=['date','symbol'],how='left',validate='one_to_one').rename(columns={'_rank':'long_rank'})
    a['selected']=a.long_rank.le(contract.selected_n)
    a['reason']=np.where(a.oracle_rank.gt(contract.oracle_top_n),'OUTSIDE_ORACLE_POOL',
        np.where(a.long_probability.isna(),'MISSING_CAUSAL_LONG_MODEL_OR_FEATURES',
        np.where(a.selected,'SELECTED_LONG','BELOW_LONG_TOP_N')))
    return a


def infer(engine,root,scores,*,oracle_features=None,bar_frame=None,p2_inputs=None):
    import joblib
    from .labels import load_bars
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    m,checksum=load_manifest(root);c=Settings(**m['contract'])
    scores=scores.copy();scores['date']=pd.to_datetime(scores.date).dt.normalize()
    first,last=scores.date.min(),scores.date.max();start=first-pd.Timedelta(days=650)
    protocol=json.loads((Path(root)/'protocol.json').read_text())
    from . import anti_sl
    anti_active=anti_sl.enabled(protocol);anti_features=[]
    if c.feature_mode=='compact_volatility':
        # B z-scores normalize against up to 1260 sessions, plus the volatility
        # lookback itself. Keep the same origin as training; 650 calendar days
        # silently changes their historical normalization and fitted scores.
        start=pd.Timestamp(protocol['training_config']['data']['training_start_date'])
    from .directional_features import oracle_panels
    columns=m['features']
    if c.feature_mode=='oracle':
        if oracle_features is None:
            from .predict import build_inference_features
            profile=json.loads((Path(root)/'feature_profile.json').read_text(encoding='utf-8'))
            oracle_features=build_inference_features(engine,protocol['universe'],str(first.date()),str(last.date()),profile['generator_options'])
        bench=None
    else:
        bench=load_benchmark_bars(engine,benchmark_symbol=protocol['training_config']['data']['benchmark_symbol'],
            start_date=str(start.date()),end_date=str(last.date()))
    calendar=nyse_sessions(start.date(),last.date())
    selector=ModelSelector(m)
    feature_groups=(oracle_features.groupby('symbol',sort=False).indices if oracle_features is not None else {})
    names=sorted(set(scores.symbol));out=[];cache={}
    for offset in range(0,len(names),25):
        bars=(bar_frame[bar_frame.symbol.isin(names[offset:offset+25])].copy() if bar_frame is not None
            else load_bars(engine,names[offset:offset+25],str(start.date()),str(last.date())))
        for symbol,g in bars.groupby('symbol'):
            symbol_features=(oracle_features.iloc[feature_groups[symbol]] if symbol in feature_groups
                else oracle_features.iloc[:0]) if oracle_features is not None else None
            f=(oracle_panels(g,calendar,symbol_features,columns) if c.feature_mode=='oracle'
                else panels(g,bench,calendar,feature_mode=c.feature_mode))
            if anti_active:
                history=anti_sl.path_features(f,calendar)
                anti_features.append(history[history.date.between(first,last)])
            f=f[f.date.between(first,last)].set_index('date')
            if p2_inputs is not None and not f.empty:
                # Preserve raw B29 inputs before the per-symbol clipping transformation.
                p2_inputs.append(f.reset_index()[['date','symbol',*columns]])
            for row in scores[scores.symbol.eq(symbol)].itertuples():
                item=dict(date=row.date,symbol=symbol,long_probability=None,short_probability=None,long_model_sha256=None,short_model_sha256=None)
                for side in ['long','short']:
                    record=selector.select(symbol,side,row.date)
                    if record is None or row.date not in f.index:continue
                    if pd.Timestamp(record['available'])>=row.date:raise ValueError('Modèle directionnel futur')
                    # Models are local, hashed artifacts of the selected batch, never user uploads.
                    if record['file'] not in cache:cache[record['file']]=joblib.load(Path(root)/record['file'])
                    weights=cache[record['file']]
                    if weights.get('features',INPUTS)!=columns:raise ValueError('Directional weights feature order differs')
                    x=f.loc[[row.date],columns].replace([np.inf,-np.inf],np.nan).clip(weights['lo'],weights['hi'],axis=1)
                    prob=np.clip(named_predict_proba(weights['model'],x,columns)[:,1],1e-6,1-1e-6)
                    item[side+'_probability']=float(weights['calibrator'].predict_proba(np.log(prob/(1-prob)).reshape(-1,1))[0,1])
                    item[side+'_model_sha256']=record['sha256']
                out.append(item)
    cols=['date','symbol','long_probability','short_probability','long_model_sha256','short_model_sha256']
    result=rank(scores,pd.DataFrame(out,columns=cols),c)
    result['manifest_sha256']=checksum
    if anti_active:
        features=(pd.concat(anti_features,ignore_index=True) if anti_features else pd.DataFrame(columns=['date','symbol',*anti_sl.columns()]))
        risks=anti_sl.score_features(root,scores,features)
        result=anti_sl.apply_filter(result.merge(risks,on=['date','symbol'],validate='one_to_one'))
    return result


DDL='''CREATE TABLE IF NOT EXISTS alpha_trade.oracle_path_directional_predictions (
 prediction_date DATE NOT NULL, symbol VARCHAR(20) NOT NULL, batch_id VARCHAR(255) NOT NULL,
 long_probability DOUBLE NULL, short_probability DOUBLE NULL,
 long_model_sha256 CHAR(64) NULL, short_model_sha256 CHAR(64) NULL,
 manifest_sha256 CHAR(64) NOT NULL, oracle_rank INT NOT NULL, long_rank INT NULL,
 selected BOOLEAN NOT NULL, reason VARCHAR(80) NOT NULL,
 updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 PRIMARY KEY (prediction_date,symbol,batch_id)
)'''


def write_predictions(engine,frame,batch_id):
    cols=['long_probability','short_probability','long_model_sha256','short_model_sha256',
          'manifest_sha256','oracle_rank','long_rank','selected','reason']
    rows=[]
    for r in frame.to_dict('records'):
        row={k:(None if pd.isna(r[k]) else r[k]) for k in cols}
        row.update(prediction_date=str(pd.Timestamp(r['date']).date()),symbol=r['symbol'],batch_id=batch_id)
        rows.append(row)
    insert=text('INSERT INTO alpha_trade.oracle_path_directional_predictions ('+
        ','.join(['prediction_date','symbol','batch_id',*cols])+') VALUES ('+
        ','.join(':'+k for k in ['prediction_date','symbol','batch_id',*cols])+') ON DUPLICATE KEY UPDATE '+
        ','.join(k+'=VALUES('+k+')' for k in cols))
    with engine.begin() as conn:
        conn.execute(text(DDL))
        from .anti_sl import FIELDS
        if any(c in frame for c in FIELDS):
            if not set(FIELDS)<=set(frame):raise ValueError('Scores anti-SL incomplets à persister')
            from .anti_sl_store import write
            write(conn,frame,batch_id)
        if rows:conn.execute(insert,rows)
    LOG.info('Bundle parcours batch=%s : %d lignes, %d sélectionnées LONG, aucune sélection SHORT',
             batch_id,len(rows),int(frame.selected.sum()))


def validate_saved(root,oracle,saved):
    """Read-only consumers recompute the complete TOP20/TOP5 and verify lineage."""
    m,checksum=load_manifest(root);c=Settings(**m['contract'])
    a=oracle.copy().rename(columns={'trade_date':'date','prediction_date':'date'})
    a['date']=pd.to_datetime(a.date).dt.normalize()
    b=saved.copy().rename(columns={'prediction_date':'date'})
    b['date']=pd.to_datetime(b.date).dt.normalize()
    if (b.duplicated(['date','symbol']).any() or len(a)!=len(b)
        or set(zip(a.date,a.symbol))!=set(zip(b.date,b.symbol)) or not b.manifest_sha256.eq(checksum).all()):
        raise ValueError('Prédictions directionnelles incomplètes/dupliquées/autre contrat')
    selector=ModelSelector(m)
    for r in b.itertuples():
        for side in ['long','short']:
            prob=getattr(r,side+'_probability');checksum_model=getattr(r,side+'_model_sha256')
            if pd.isna(prob):
                if pd.notna(checksum_model):raise ValueError('Score absent avec modèle annoncé')
                continue
            record=selector.select(r.symbol,side,r.date)
            if (record is None or checksum_model!=record['sha256'] or not 0<=float(prob)<=1
                or pd.Timestamp(record['available'])>=r.date):
                raise ValueError('Score directionnel non causal ou autre modèle')
    columns=['date','symbol','long_probability','short_probability','long_model_sha256','short_model_sha256']
    computed=rank(a,b[columns],c).sort_values(['date','symbol']).reset_index(drop=True)
    from .anti_sl import enabled as anti_enabled,FIELDS,apply_filter
    protocol=json.loads((Path(root)/'protocol.json').read_text())
    if anti_enabled(protocol):
        from .anti_sl_store import validate
        risks=validate(root,a,b)
        computed=apply_filter(computed.merge(risks,on=['date','symbol'],validate='one_to_one'))
    archived=b.sort_values(['date','symbol']).reset_index(drop=True)
    for col in ['oracle_rank','long_rank','selected','reason']:
        if not computed[col].fillna(-1).eq(archived[col].fillna(-1)).all():
            raise ValueError('Classement directionnel archivé incompatible : '+col)
    return computed


def read_predictions(engine,root,oracle,batch_id,*,cutoff=None):
    from datetime import datetime,timezone
    a=oracle.copy().rename(columns={'trade_date':'date','prediction_date':'date'})
    days=pd.to_datetime(a.date)
    now=cutoff or datetime.now(timezone.utc)
    if now.tzinfo is None:raise ValueError('Cutoff directionnel UTC requis')
    mysql=engine.dialect.name=='mysql'
    predicate='UNIX_TIMESTAMP(updated_at)<=:epoch' if mysql else 'updated_at<=:cutoff'
    query=text('SELECT * FROM oracle_path_directional_predictions WHERE batch_id=:batch '
        'AND prediction_date BETWEEN :start AND :end AND symbol IN :symbols AND '+predicate
        ).bindparams(bindparam('symbols',expanding=True))
    with engine.connect() as conn:
        saved=pd.read_sql(query,conn,params=dict(batch=batch_id,start=days.min().date(),end=days.max().date(),
            symbols=sorted(set(a.symbol)),epoch=now.timestamp(),cutoff=now.astimezone(timezone.utc).replace(tzinfo=None)))
    from .anti_sl import enabled as anti_enabled
    if anti_enabled(json.loads((Path(root)/'protocol.json').read_text())):
        from .anti_sl_store import read
        risks=read(engine,root,a,batch_id,cutoff=now)
        saved['prediction_date']=pd.to_datetime(saved.prediction_date).dt.normalize()
        saved=saved.merge(risks.rename(columns={'date':'prediction_date'}),on=['prediction_date','symbol'],validate='one_to_one')
    return validate_saved(root,a,saved)


def selected_predictions(engine,root,oracle,batch_id):
    a=read_predictions(engine,root,oracle,batch_id)
    return a[a.selected].sort_values(['date','long_rank']).copy()
