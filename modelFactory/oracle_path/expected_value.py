"""Annual net-return models for the H10 B bundle. Training does not change order routing."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .directional_features import compact_columns
from .train import atomic_json, digest


INPUTS = [*compact_columns('compact_volatility'), 'oracle_rank']
OPTIONS = dict(n_estimators=80, max_depth=3, num_leaves=8, learning_rate=.04,
               min_child_samples=500, reg_lambda=2., verbosity=-1, random_state=42,
               n_jobs=1, deterministic=True, force_col_wise=True)
HOLDOUT = 126


def contract_for(protocol):
    conf = protocol['directional_contract']
    if (protocol['horizon'] != 10 or conf['feature_mode'] != 'compact_volatility'
            or conf['stop_loss_pct'] != .05 or conf['fee_per_leg'] != .0008):
        raise ValueError('Espérance de gain — Oracle H10, B29, SL5 et frais de 0,08 % par côté requis.')
    return dict(version=1, features=INPUTS, options=OPTIONS, oracle_pool_fraction=.10,
                holdout_sessions=HOLDOUT, target='NET_LONG_OPEN1_SL5_OPEN11',
                heads=['prob', 'gain', 'loss'], automatic_reranking=False)


def ranked_pool(root, protocol):
    # oof_pool verifies fold availability and model/score checksums and orders
    # by descending amplitude, then symbol. Rank before discarding missing labels.
    from .anti_sl import oof_pool
    pool = oof_pool(root, protocol, fraction=protocol['expected_value_contract']['oracle_pool_fraction']).copy()
    pool['oracle_rank'] = pool.groupby('date').cumcount() + 1
    return {symbol: rows for symbol, rows in pool.groupby('symbol', sort=False)}


def split(panel, year):
    limit = pd.Timestamp(year, 1, 1)
    history = panel.loc[panel.available < limit]
    dates = sorted(history.date.unique())
    if len(dates) <= HOLDOUT:
        return history.iloc[:0], history
    boundary = dates[-HOLDOUT]
    return history.loc[history.available < boundary], history.loc[history.date >= boundary]


def fit_models(fit):
    from lightgbm import LGBMClassifier, LGBMRegressor
    positive = fit.net > 0
    models = {'prob': LGBMClassifier(**OPTIONS).fit(fit[INPUTS], positive.astype(int))}
    for name, mask in [('gain', positive), ('loss', ~positive)]:
        models[name] = LGBMRegressor(**OPTIONS).fit(fit.loc[mask, INPUTS], fit.loc[mask, 'net'].abs())
    return models


def score(models, frame):
    x = frame[INPUTS]
    prob = models['prob'].predict_proba(x)[:, 1]
    gain, loss = [models[name].predict(x).clip(min=0.) for name in ('gain', 'loss')]
    result = pd.DataFrame(dict(prob=prob, gain=gain, loss=loss,
                               ev=prob*gain - (1-prob)*loss), index=frame.index)
    if not np.isfinite(result.to_numpy()).all():
        raise ValueError('Espérance de gain non finie')
    return result


def train(root, progress):
    from sklearn.metrics import roc_auc_score
    root = Path(root)
    folder = root/'expected_value'
    if (folder/'manifest.json').exists():
        return load_manifest(root)
    protocol = json.loads((root/'protocol.json').read_text(encoding='utf-8'))
    directions = root/'directional/manifest.json'
    bundle = json.loads(directions.read_text(encoding='utf-8'))
    source = folder/'training-panel.parquet'
    if digest(source) != bundle['expected_value_training_sha256']:
        raise ValueError('Jeu d’entraînement du reclassement modifié')
    panel = pd.read_parquet(source)
    if (panel.duplicated(['date', 'symbol']).any() or not (panel.date < panel.available).all()
            or not np.isfinite(panel.net).all()):
        raise ValueError('Dates, doublons ou rendements invalides pour le reclassement')
    years = sorted({r['year'] for r in bundle['models'] if r['side'] == 'long'})
    records, skipped = [], []
    for i, year in enumerate(years):
        progress('expected_value', i, len(years), str(year))
        fit, check = split(panel, year)
        wins = int((fit.net > 0).sum())
        # Two minimum-size leaves in each conditional regression.
        if min(wins, len(fit)-wins) < 2*OPTIONS['min_child_samples']:
            skipped.append(dict(year=year, reason='INSUFFICIENT_MATURE_OOF', rows=len(fit)))
            continue
        models = fit_models(fit)
        diagnostic = score(models, check)
        y = check.net.gt(0)
        auc = float(roc_auc_score(y, diagnostic.prob)) if y.nunique() == 2 else None
        path = folder/f'ev-{year}.joblib'
        joblib.dump(models, path, compress=3)
        records.append(dict(year=year, file=path.relative_to(root).as_posix(), sha256=digest(path),
            fit_rows=len(fit), wins=wins, fit_start=str(fit.date.min().date()), fit_end=str(fit.date.max().date()),
            fit_available_max=str(fit.available.max().date()), check_start=str(check.date.min().date()),
            check_rows=len(check), available=str(check.available.max().date()), auc=auc,
            mean_estimate=float(diagnostic.ev.mean()), mean_realized=float(check.net.mean())))
    if not records:
        raise ValueError('Espérance de gain — historique Oracle hors échantillon insuffisant. '
                         'Allonger la période ou décocher le reclassement.')
    progress('expected_value', len(years), len(years), str(years[-1]))
    atomic_json(folder/'manifest.json', dict(status='COMPLETED', contract=protocol['expected_value_contract'],
        oracle_protocol_sha256=digest(root/'protocol.json'), directional_manifest_sha256=digest(directions),
        training_sha256=digest(source), models=records, skipped=skipped))
    return load_manifest(root)


def load_manifest(root):
    root = Path(root)
    protocol = json.loads((root/'protocol.json').read_text(encoding='utf-8'))
    manifest = json.loads((root/'expected_value/manifest.json').read_text(encoding='utf-8'))
    if (not protocol['training_config'].get('oracle_path_expected_value_enabled')
            or protocol.get('expected_value_contract') != contract_for(protocol)
            or manifest['contract'] != protocol['expected_value_contract']
            or manifest['oracle_protocol_sha256'] != digest(root/'protocol.json')
            or manifest['directional_manifest_sha256'] != digest(root/'directional/manifest.json')
            or manifest['status'] != 'COMPLETED' or not manifest['models']):
        raise ValueError('Manifeste du reclassement incompatible')
    years = set()
    for row in manifest['models']:
        year = row['year']
        if (year in years or row['file'] != f'expected_value/ev-{year}.joblib'
                or not (pd.Timestamp(row['fit_available_max']) < pd.Timestamp(row['check_start'])
                        <= pd.Timestamp(row['available']) < pd.Timestamp(year, 1, 1))
                or digest(root/row['file']) != row['sha256']):
            raise ValueError('Poids ou chronologie du reclassement invalides')
        years.add(year)
    return manifest
