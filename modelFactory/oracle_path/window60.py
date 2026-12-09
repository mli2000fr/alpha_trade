"""Opt-in research window contract. No existing bundle or serving route changed.

Training and inference share chronological J-60..J vectors. A missing price
session never becomes a synthetic candle; learned fills concern indicators only.
"""
from dataclasses import asdict,dataclass
import hashlib
import json

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class WindowContract:
    version:int=1
    previous_sessions:int=60
    normalization:str='adjusted_OHLC_over_previous_adjusted_close_minus1;volume_over_previous20_mean_minus1'
    indicator_mode:str='compact24'

    def __post_init__(self):
        if self.previous_sessions!=60 or self.indicator_mode not in ('compact24','anti44'):
            raise ValueError('Window60 requires J-60..J and compact24 or anti44 inputs')


BAR_COLUMNS=['bar_open_return','bar_high_return','bar_low_return','bar_close_return','bar_volume_relative20']


def step_columns(contract=None):
    contract=contract or WindowContract()
    from .directional import INPUTS
    if contract.indicator_mode=='anti44':
        from .anti_sl import columns as anti_columns
        return [*anti_columns(),*BAR_COLUMNS]
    return [*INPUTS,*BAR_COLUMNS]


def columns(contract=None):
    return [f'lag{lag:03d}__{name}' for lag in range(60,-1,-1) for name in step_columns(contract)]


def contract_hash(contract=None):
    contract=contract or WindowContract()
    return hashlib.sha256(json.dumps(dict(contract=asdict(contract),features=columns(contract)),sort_keys=True).encode()).hexdigest()


def windows(bars,features,calendar,contract=None):
    """One symbol only. Return aligned metadata and row-major float32 matrix."""
    from common.daily_bar_sources import select_daily_bars
    contract=contract or WindowContract()
    a=select_daily_bars(bars.copy()).sort_values('date')
    if a.symbol.nunique()!=1 or a.date.duplicated().any():raise ValueError('Ambiguous window symbol/dates')
    symbol=str(a.symbol.iloc[0]);days=pd.DatetimeIndex(calendar)
    a=a.set_index('date').reindex(days)
    f=features.set_index('date').reindex(days)
    raw=a[['open','high','low','close','adj_close','volume','is_filled']].apply(pd.to_numeric,errors='coerce')
    factor=raw.adj_close.fillna(raw.close)/raw.close
    prices=raw[['open','high','low','close']].mul(factor,axis=0)
    valid=(np.isfinite(prices).all(axis=1)&prices.gt(0).all(axis=1)&raw.volume.gt(0)&raw.is_filled.eq(0)
        &a.instrument_id.notna()&a.data_source.notna()&a.data_adjustment.notna()
        &prices.high.ge(prices[['open','close']].max(axis=1))&prices.low.le(prices[['open','close']].min(axis=1)))
    for name,source in zip(BAR_COLUMNS[:4],['open','high','low','close']):
        f[name]=prices[source]/prices.close.shift(1)-1
    f[BAR_COLUMNS[-1]]=raw.volume/raw.volume.shift(1).rolling(20,min_periods=20).mean()-1
    step=f[step_columns(contract)].replace([np.inf,-np.inf],np.nan)
    indicators=[c for c in step_columns(contract) if c not in BAR_COLUMNS]
    eligible=valid&step[BAR_COLUMNS].notna().all(axis=1)&f[indicators].notna().mean(axis=1).ge(.8)
    complete=eligible.rolling(61,min_periods=61).sum().eq(61).to_numpy()
    for field in ['instrument_id','data_source','data_adjustment']:
        codes=pd.factorize(a[field])[0]
        if len(codes)>=61:
            identity=np.lib.stride_tricks.sliding_window_view(codes,61)
            stable=(identity==identity[:,:1]).all(axis=1)&(identity[:,0]>=0)
            complete[60:] &= stable
    if len(days)<61:return pd.DataFrame(columns=['date','symbol']),np.empty((0,len(columns(contract))),np.float32)
    # np.sliding_window_view produces (date,feature,time); preserve explicit
    # oldest-to-newest order, identical at fit and predict.
    view=np.lib.stride_tricks.sliding_window_view(step.to_numpy(np.float32),61,axis=0).transpose(0,2,1)
    mask=complete[60:]
    matrix=np.ascontiguousarray(view[mask].reshape(-1,len(columns(contract))),dtype=np.float32)
    metadata=pd.DataFrame(dict(date=days[60:][mask],symbol=symbol))
    return metadata,matrix


def _transform(matrix,weights):
    contract=WindowContract(**weights.get('input_contract',{}))
    if (weights.get('contract_sha256')!=contract_hash(contract) or weights.get('features')!=columns(contract)
            or matrix.shape[1]!=len(columns(contract))):
        raise ValueError('Prediction window contract differs from trained J-60..J inputs')
    x=np.array(matrix,dtype=np.float32,copy=True)
    np.clip(x,weights['lo'],weights['hi'],out=x)
    for i in range(x.shape[1]):
        mask=~np.isfinite(x[:,i]);x[mask,i]=weights['fill'][i]
    return x


def predict(weights,matrix):
    x=_transform(matrix,weights)
    p=np.clip(weights['model'].predict_proba(pd.DataFrame(x,columns=weights['features']))[:,1],1e-6,1-1e-6)
    return weights['calibrator'].predict_proba(np.log(p/(1-p)).reshape(-1,1))[:,1]


def fit(fit_x,fit_y,cal_x,cal_y,seed=42,jobs=1,contract=None):
    from lightgbm import LGBMClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score,brier_score_loss
    contract=contract or WindowContract();names=columns(contract)
    # Column-wise quantiles bound peak RAM for the pooled anti-SL matrix.
    bounds=np.empty((3,fit_x.shape[1]),np.float32)
    for i in range(fit_x.shape[1]):
        v=fit_x[:,i];v=v[np.isfinite(v)]
        bounds[:,i]=np.quantile(v,[.01,.5,.99]) if len(v) else 0.
    w=dict(contract_sha256=contract_hash(contract),input_contract=asdict(contract),features=names,lo=bounds[0],fill=bounds[1],hi=bounds[2])
    x=_transform(fit_x,w);z=_transform(cal_x,w)
    model=LGBMClassifier(n_estimators=120,max_depth=3,num_leaves=7,learning_rate=.03,min_child_samples=60,
        reg_alpha=1.,reg_lambda=10.,verbosity=-1,n_jobs=jobs,random_state=seed)
    model.fit(pd.DataFrame(x,columns=names),np.asarray(fit_y,dtype=int))
    p=np.clip(model.predict_proba(pd.DataFrame(z,columns=names))[:,1],1e-6,1-1e-6)
    if np.std(p)<=1e-6:return None,dict(reason='CONSTANT_CALIBRATION')
    calibrator=LogisticRegression(C=1.,random_state=seed).fit(np.log(p/(1-p)).reshape(-1,1),np.asarray(cal_y,dtype=int))
    w.update(model=model,calibrator=calibrator)
    calibrated=calibrator.predict_proba(np.log(p/(1-p)).reshape(-1,1))[:,1]
    return w,dict(auc=float(roc_auc_score(cal_y,calibrated)),brier=float(brier_score_loss(cal_y,calibrated)),
        n=len(cal_y),positives=int(np.sum(cal_y)))
