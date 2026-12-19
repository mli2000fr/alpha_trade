"""Opt-in Oracle refit at a frozen cutoff. No test outcomes or SQL writes.

Historical walk-forward folds remain OOF. The extra terminal fold has no test
metrics: it is available only AFTER the last training/calibration observation.
"""
from pathlib import Path
import json

import pandas as pd

from . import SCORE, target_name
from .backend import candidates_for, resolve_backend, selection_policy, NAMES


def split_asof(dataset, asof, val_sessions, min_train_sessions):
    """Purge by outcome availability, including the train/validation boundary."""
    cutoff=pd.Timestamp(asof).normalize()
    good=dataset.loc[dataset.oracle_available_date.le(cutoff)].copy()
    dates=sorted(good.date.unique())
    if len(dates)<val_sessions+min_train_sessions:
        raise ValueError('Refresh Oracle: historique mature insuffisant')
    first_val=pd.Timestamp(dates[-val_sessions])
    train=good.loc[good.date.lt(first_val)&good.oracle_available_date.lt(first_val)]
    val=good.loc[good.date.ge(first_val)]
    if train.date.nunique()<min_train_sessions or val.date.nunique()<val_sessions:
        raise ValueError('Refresh Oracle: fenêtres purgées insuffisantes')
    if train.empty or val.empty or (train.oracle_available_date>=first_val).any():
        raise ValueError('Refresh Oracle: séparation temporelle invalide')
    return train,val


def fit_serving_fold(dataset, columns, cfg, root, progress):
    from .train import (atomic_json,digest,train_model,train_catboost,
        model_probabilities,metrics,select_champion)
    cutoff=pd.Timestamp(cfg.data.training_end_date).normalize()
    start=(cutoff+pd.Timedelta(days=1)).date().isoformat()
    root=Path(root);folder=root/'folds'/start;folder.mkdir(parents=True,exist_ok=True)
    marker=folder/'done.json'
    mode=resolve_backend(cfg.oracle_path_backend,enable_catboost=cfg.baseline.enable_catboost)
    required=candidates_for(mode);policy=selection_policy(cfg.oracle_path_backend)
    train,val=split_asof(dataset,cutoff,cfg.walk_forward.val_size,cfg.walk_forward.min_train_size)
    target=target_name(cfg.oracle_horizon)
    if any(f[target].nunique()<2 for f in [train,val]):
        raise ValueError('Refresh Oracle: cible constante')
    expected=dict(protocol_sha256=digest(root/'protocol.json'),asof=str(cutoff.date()),
        n_train=len(train),n_val=len(val),validation_start=str(val.date.min().date()))
    if marker.is_file():
        saved=json.loads(marker.read_text(encoding='utf-8'))
        if (saved.get('refresh')!=expected or set(saved.get('files',{}))!={NAMES[b] for b in required}
                or not all(digest(folder/n)==h for n,h in saved['files'].items())):
            raise ValueError('Refresh Oracle: checkpoint différent/corrompu')
        return saved['metrics']
    models={};validation={}
    for backend in required:
        progress('refresh_oracle',len(models),len(required),backend)
        model=(train_model if backend=='lightgbm' else train_catboost)(train,val,columns,cfg)
        frame=val[['date','symbol',target,'path_amplitude']].copy()
        frame[SCORE]=model_probabilities(model,backend,val[columns])
        validation[backend]=metrics(frame,horizon=cfg.oracle_horizon)
        model.save_model(str(folder/NAMES[backend]));models[backend]=model
    champion=select_champion(validation) if mode=='auto' else mode
    empty_metrics={k:None for k in validation[champion]}
    summary=dict(empty_metrics,fold_start=start,serving_only=True,training_asof=str(cutoff.date()),
        n_train=len(train),n_val=len(val),train_start=str(train.date.min().date()),
        train_end=str(train.date.max().date()),train_available_max=str(train.oracle_available_date.max()),
        val_start=str(val.date.min().date()),val_end=str(val.date.max().date()),
        val_available_max=str(val.oracle_available_date.max()),test_start=start,test_end=None,
        selected_backend=champion,validation_candidates=validation,test_candidates={})
    atomic_json(marker,dict(metrics=summary,refresh=expected,
        champion=dict(backend=champion,model_file=NAMES[champion],selection=policy),
        validation_candidates=validation,files={NAMES[b]:digest(folder/NAMES[b]) for b in required}))
    return summary
