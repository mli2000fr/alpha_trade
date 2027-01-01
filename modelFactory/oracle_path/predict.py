"""Serve path-amplitude scores, strictly causal folds, no directional inference."""
from pathlib import Path
import json
import logging
from hashlib import sha256

import numpy as np
import pandas as pd
from sqlalchemy import text

from modelFactory.oracle.dataset import build_feature_matrix
from modelFactory.oracle_path import HORIZON, target_name, mode_name, validate_horizon
from modelFactory.oracle_path.train import digest, restore_ranks, model_probabilities, select_champion
from modelFactory.oracle_path.backend import CHOICES, NAMES, DECLARATIONS, candidates_for, selection_policy

LOGGER = logging.getLogger(__name__)


def model_root(artifacts_dir, batch_id):
    batch = str(batch_id or '').strip()
    if not batch or Path(batch).name != batch or '/' in batch or '\\' in batch:
        raise ValueError('Batch Oracle parcours invalide')
    root = Path(artifacts_dir)
    return (root if root.name == batch else root/batch)/'oracle_path'


def load_contract(artifacts_dir, batch_id):
    root = model_root(artifacts_dir, batch_id)
    required = ('protocol.json', 'feature_profile.json', 'report.json')
    missing = [name for name in required if not (root/name).is_file()]
    if missing:
        state = {}
        if (root/'progress.json').is_file():
            try:
                state = json.loads((root/'progress.json').read_text(encoding='utf-8'))
            except (OSError, ValueError):
                pass
        detail = f" Dernier état enregistré : {state.get('status', 'inconnu')}"
        if state.get('phase'):
            detail += f" ; phase {state['phase']}"
        if state.get('completed') is not None and state.get('total') is not None:
            detail += f" ; {state['completed']}/{state['total']} titres"
        raise ValueError(f'Modèle Oracle parcours {batch_id} non prêt : fichiers absents '
                         f"{', '.join(missing)}.{detail}. "
                         'Terminer ou reprendre l’entraînement avant ML Predict ; '
                         'aucune prédiction avec un bundle incomplet.')
    protocol, profile, report = [json.loads((root/n).read_text(encoding='utf-8'))
        for n in required]
    frozen = {k: v for k, v in protocol.items() if k != 'fingerprint'}
    if protocol.get('fingerprint') != sha256(json.dumps(frozen, sort_keys=True, default=str).encode()).hexdigest():
        raise ValueError('Empreinte du protocole Oracle parcours invalide')
    horizon = validate_horizon(protocol.get('horizon'))
    target, mode = target_name(horizon), mode_name(horizon)
    if (protocol.get('batch_id') != batch_id or protocol.get('mode') != mode
            or protocol.get('target') != target
            or report.get('status') != 'completed' or report.get('batch_id') != batch_id
            or report.get('mode') != mode or profile.get('mode') != mode
            or report.get('horizon', horizon) != horizon
            or any(p.get('serving_ready') is not True for p in (protocol, profile, report))):
        raise ValueError(f'Contrat Oracle parcours terminé H{horizon} requis')
    columns = profile.get('feature_columns') or []
    if not columns or len(columns) != len(set(columns)) or profile.get('target') != target:
        raise ValueError('Profil Oracle parcours invalide')
    if profile.get('generator_options') != protocol.get('generator_options'):
        raise ValueError('Générateur du profil différent du training')
    from .directional import enabled, load_manifest
    if enabled(protocol):
        load_manifest(root)
        if report.get('directional_manifest_sha256')!=digest(root/'directional/manifest.json'):
            raise ValueError('Manifeste directionnel différent du rapport publié')
    from .anti_sl import enabled as anti_sl_enabled,load_manifest as load_anti_sl
    if anti_sl_enabled(protocol):
        load_anti_sl(root)
        if report.get('anti_sl_manifest_sha256')!=digest(root/'anti_sl/manifest.json'):
            raise ValueError('Manifeste anti-SL différent du rapport publié')
    if protocol.get('training_config',{}).get('oracle_path_expected_value_enabled'):
        from .expected_value import load_manifest as load_expected_value
        load_expected_value(root)
        if report.get('expected_value_manifest_sha256')!=digest(root/'expected_value/manifest.json'):
            raise ValueError('Manifeste du reclassement différent du rapport publié')
    requested=protocol.get('training_backend')
    if requested is not None:
        if (requested not in CHOICES or protocol.get('backend')!=DECLARATIONS[requested]
                or profile.get('training_backend')!=requested or report.get('training_backend')!=requested
                or protocol.get('champion_selection')!=selection_policy(requested)):
            raise ValueError('Contrat de backend Oracle parcours incohérent')
    folds = {}
    for folder in sorted((root/'folds').iterdir()):
        if not (folder/'done.json').is_file():
            continue
        done = json.loads((folder/'done.json').read_text(encoding='utf-8'))
        champion = done.get('champion') or {'backend': 'lightgbm', 'model_file': 'path_model.txt'}
        backend, name = champion.get('backend'), champion.get('model_file')
        if {'lightgbm': 'path_model.txt', 'catboost': 'catboost_model.cbm'}.get(backend) != name:
            raise ValueError('Backend/poids Oracle parcours invalide')
        if requested is not None:
            required=candidates_for(requested)
            validation=done.get('validation_candidates',{})
            if (set(validation)!=set(required) or champion.get('selection')!=selection_policy(requested)
                    or (requested!='auto' and backend!=requested)):
                raise ValueError('Backend du fold différent du choix explicite Oracle parcours')
            if requested=='auto' and select_champion(validation)!=backend:
                raise ValueError('Sélection automatique Oracle parcours invalide')
            for candidate_backend in required:
                candidate=NAMES[candidate_backend]
                checksum=done.get('files',{}).get(candidate)
                if not checksum or not (folder/candidate).is_file() or digest(folder/candidate)!=checksum:
                    raise ValueError('Poids du backend Oracle parcours absents/corrompus')
        if protocol.get('backend') == 'lightgbm_catboost_cpu':
            validation = done.get('validation_candidates', {})
            if (set(validation) != {'lightgbm', 'catboost'} or select_champion(validation) != backend
                    or champion.get('selection') != 'validation_auc; exact_tie_lightgbm'):
                raise ValueError('Sélection de champion Oracle parcours invalide')
            for candidate in ('path_model.txt', 'catboost_model.cbm'):
                checksum = done.get('files', {}).get(candidate)
                if not checksum or not (folder/candidate).is_file() or digest(folder/candidate) != checksum:
                    raise ValueError('Comparaison Oracle parcours incomplète/corrompue')
        expected = done.get('files', {}).get(name)
        if not expected or not (folder/name).is_file() or digest(folder/name) != expected:
            raise ValueError(f'Poids Oracle parcours corrompus : {folder.name}')
        metrics = done['metrics']
        if metrics.get('fold_start') != folder.name:
            raise ValueError('Fold Oracle parcours ambigu')
        folds[folder.name] = dict(metrics=metrics, model_file=str(folder/name), model_sha256=expected, backend=backend)
    if not folds or len(folds) != int(report.get('n_folds', -1)):
        raise ValueError('Folds Oracle parcours incomplets')
    return root, protocol, profile, folds


def discover_path_batches(artifacts_dir='artifacts/models'):
    """List completed technically connected models; inference still validates hashes."""
    result = []
    for p in Path(artifacts_dir).glob('*/oracle_path/report.json'):
        try:
            report = json.loads(p.read_text(encoding='utf-8'))
            if report.get('status') == 'completed' and report.get('serving_ready') is True:
                result.append(p.parent.parent.name)
        except (OSError, ValueError, TypeError):
            continue
    return sorted(result)


def first_causal_date(folds):
    """Earliest date bound; no model may see a label available on its signal day."""
    bounds = []
    for fold in folds.values():
        metrics = fold['metrics']
        dates = [pd.Timestamp(metrics.get(k)) for k in ('fold_start', 'train_available_max', 'val_available_max')]
        if all(pd.notna(value) for value in dates):
            bounds.append(max(dates[0].normalize(), max(dates[1:]).normalize() + pd.Timedelta(days=1)))
    if not bounds:
        raise ValueError('Aucun fold Oracle parcours avec disponibilité qualifiée')
    return min(bounds)


def select_fold(day, folds):
    day = pd.Timestamp(day)
    eligible = []
    for name, fold in folds.items():
        metrics = fold['metrics']
        if pd.Timestamp(metrics['fold_start']) <= day and all(
            pd.notna(pd.Timestamp(metrics.get(k))) and pd.Timestamp(metrics[k]) < day
            for k in ('train_available_max', 'val_available_max')):
            eligible.append(name)
    if not eligible:
        first = first_causal_date(folds)
        raise ValueError(f'Aucun fold causal avant {day.date()}; début minimal compatible : {first.date()}. '
                         "La période antérieure sert à l'entraînement/validation, pas à une prédiction hors échantillon.")
    return max(eligible, key=pd.Timestamp)


def build_inference_features(engine, universe, start, end, options):
    # Build XS ranks on the TRAINING population, not on the selected/scored
    # subset or on chunks. Never load any future path or target to predict.
    parts = []
    for offset in range(0, len(universe), 25):
        frame = build_feature_matrix(engine, universe[offset:offset+25], start_date=start,
            end_date=end, generator_options={**options, 'enable_cross_sectional_ranks': False})
        if not frame.empty:
            parts.append(frame.loc[pd.to_datetime(frame.date).between(pd.Timestamp(start), pd.Timestamp(end))])
    if not parts:
        return pd.DataFrame()
    return restore_ranks(pd.concat(parts, ignore_index=True), options)


def prediction_coverage_ratio():
    """Operational inference guard, independent of frozen training-label coverage."""
    from common.config_loader import load_config
    value=(load_config().get('oracle_path') or {}).get('min_prediction_coverage_ratio',.95)
    if type(value) not in (int,float) or not np.isfinite(value) or not 0 < value <= 1:
        raise ValueError('oracle_path.min_prediction_coverage_ratio doit appartenir à ]0,1].')
    return float(value)


def coverage_minimum(size, protocol, ratio, *, top_n=0):
    import math
    if not size or not 0 < ratio <= 1:
        raise ValueError("Couverture Oracle invalide")
    return max(int(protocol.get('min_daily_universe',20)),
               int(protocol.get('directional_contract',{}).get('oracle_top_n',20)),
               top_n, math.ceil(size * ratio))


def validate_prediction_coverage(features, universe, days, protocol, ratio):
    from common.universe_files import us_coverage_symbols
    universe = us_coverage_symbols(universe)
    minimum = coverage_minimum(len(universe), protocol, ratio)
    failures=[]
    for day in days:
        observed=set(features.loc[features.date.eq(pd.Timestamp(day)),'symbol']) & set(universe)
        missing=sorted(set(universe)-observed)
        if missing:
            LOGGER.warning('Couverture Oracle %s : %d/%d (%.2f%%), minimum %d (%.2f%%), absents=%s',
                str(pd.Timestamp(day).date()),len(observed),len(universe),100*len(observed)/len(universe),
                minimum,100*ratio,','.join(missing))
        if len(observed)<minimum:
            failures.append(f'{pd.Timestamp(day).date()} : {len(observed)}/{len(universe)}, '
                f'minimum {minimum} ({ratio:.2%}), absents={",".join(missing)}')
    if failures:
        raise ValueError('Bundle parcours : couverture Oracle insuffisante avant le classement TOP20 ; '
            +' ; '.join(failures)+' ; seuil dans config.yaml/oracle_path.min_prediction_coverage_ratio')


_LINEAGE_DDL = """CREATE TABLE IF NOT EXISTS alpha_trade.oracle_path_prediction_lineage (
 prediction_date DATE NOT NULL, symbol VARCHAR(20) NOT NULL, batch_id VARCHAR(255) NOT NULL,
 fold_start DATE NOT NULL, model_available_date DATE NOT NULL,
 target_name VARCHAR(64) NOT NULL, target_horizon INT NOT NULL,
 model_sha256 CHAR(64) NOT NULL, feature_profile_sha256 CHAR(64) NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(prediction_date,symbol,batch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""


def write_path_predictions(engine, scores, batch_id, *, horizon=HORIZON):
    """Score and lineage commit atomically; terminal labels always NULL."""
    from modelFactory.oracle.predictions_store import ensure_oracle_predictions_table, _INSERT
    if scores.empty:
        return 0
    target = target_name(horizon)
    rows = []
    for r in scores.to_dict('records'):
        if not 0 <= float(r['proba_extreme']) <= 1 or pd.Timestamp(r['model_available_date']) >= pd.Timestamp(r['date']):
            raise ValueError('Score ou disponibilité Oracle parcours invalide')
        rows.append(dict(prediction_date=str(r['date'])[:10], symbol=r['symbol'], batch_id=batch_id,
            proba_extreme=float(r['proba_extreme']), future_return=None, oracle_extreme10=None,
            fold_start=r['fold_start'], model_available_date=r['model_available_date'],
            target_name=target, target_horizon=horizon, model_sha256=r['model_sha256'],
            feature_profile_sha256=r['feature_profile_sha256']))
    ensure_oracle_predictions_table(engine)
    with engine.begin() as conn:
        conn.execute(text(_LINEAGE_DDL))
    insert = text("""INSERT INTO alpha_trade.oracle_path_prediction_lineage
        (prediction_date,symbol,batch_id,fold_start,model_available_date,target_name,target_horizon,
         model_sha256,feature_profile_sha256)
        VALUES (:prediction_date,:symbol,:batch_id,:fold_start,:model_available_date,:target_name,
          :target_horizon,:model_sha256,:feature_profile_sha256)
        ON DUPLICATE KEY UPDATE fold_start=VALUES(fold_start),model_available_date=VALUES(model_available_date),
         model_sha256=VALUES(model_sha256),feature_profile_sha256=VALUES(feature_profile_sha256)""")
    with engine.begin() as conn:
        conn.execute(_INSERT, rows)
        conn.execute(insert, rows)
    return len(rows)


def predict_oracle_path_history(engine, batch_id, start_date, end_date, *, artifacts_dir='artifacts/models',
                                symbols=None, horizon=None, persist_chunk_dates=20, paper_serving_coverage=None):
    from .directional import enabled
    root, protocol, profile, folds = load_contract(artifacts_dir, batch_id)
    trained_horizon = protocol['horizon']
    if horizon is not None and validate_horizon(horizon) != trained_horizon:
        raise ValueError(f'Oracle parcours : horizon demandé H{horizon} incompatible avec le modèle H{trained_horizon}')
    if pd.Timestamp(start_date) > pd.Timestamp(end_date):
        raise ValueError('Plage Oracle parcours inversée')
    if getattr(getattr(engine, 'url', None), 'database', None) not in (None, 'alpha_trade'):
        raise ValueError('Oracle parcours US : base alpha_trade requise')
    universe = sorted(set(protocol['universe']))
    wanted = set(universe if symbols is None else [str(s).strip().upper() for s in symbols])
    if not wanted or wanted-set(universe):
        raise ValueError(f'Univers vide ou hors contrat du modèle : {sorted(wanted-set(universe))[:20]}')
    if enabled(protocol) and wanted!=set(universe):
        from common.universe_files import matches_us_model_universe
        if not matches_us_model_universe(wanted, universe):
            raise ValueError('Bundle parcours : utiliser l’univers entier du modèle avant le TOP Oracle, sans reclasser un sous-ensemble')
        # Full lineage is required by saved rankings. Entry filters enforce retirements.
        LOGGER.info("Contrat historique complet pour les rangs, titres retirés de la sélection US : %s",
                    sorted(set(universe) - wanted))
        wanted = set(universe)
    from modelFactory.oracle.build_labels import nyse_sessions
    sessions = nyse_sessions(pd.Timestamp(start_date).date(), pd.Timestamp(end_date).date())
    if not len(sessions):
        raise ValueError('Aucune séance US demandée')
    coverage_universe = universe
    if paper_serving_coverage is not None:
        from service.q051_paper.coverage import validate
        if not enabled(protocol) or wanted != set(universe):
            raise ValueError('Couverture PAPER : bundle et univers complet requis')
        coverage_universe = validate(paper_serving_coverage, universe, sessions)
    if enabled(protocol):
        from common.universe_files import us_coverage_symbols
        coverage_universe = us_coverage_symbols(coverage_universe)
        wanted = set(us_coverage_symbols(wanted))
    # Preflight the entire range before writing: never use a future first fold.
    schedule = {day: select_fold(day, folds) for day in sessions}
    columns = profile['feature_columns']
    profile_hash = digest(root/'feature_profile.json')
    coverage_ratio=prediction_coverage_ratio() if enabled(protocol) else None
    from . import p2_predictions
    with_p2 = enabled(protocol) and p2_predictions.enabled(protocol)
    p2_rows = p2_missing = p2_failures = 0
    cache, persisted, observed = {}, 0, set()
    for offset in range(0, len(sessions), max(1, int(persist_chunk_dates))):
        chunk = sessions[offset:offset+max(1, int(persist_chunk_dates))]
        # Preserve the frozen feature basis. Only the retained rows reach model inference.
        features = build_inference_features(engine, universe, str(chunk[0].date()), str(chunk[-1].date()),
            profile['generator_options'])
        if features.empty or set(columns)-set(features):
            raise ValueError('Features Oracle parcours absentes/incomplètes')
        features['date'] = pd.to_datetime(features.date).dt.normalize()
        features = features.loc[features.symbol.isin(wanted) & features.date.isin(chunk)].copy()
        if features.duplicated(['date', 'symbol']).any() or set(chunk)-set(features.date):
            raise ValueError('Séance absente ou clés de features dupliquées')
        if enabled(protocol):
            validate_prediction_coverage(features,coverage_universe,chunk,protocol,coverage_ratio)
        features[columns] = features[columns].replace([np.inf, -np.inf], np.nan).astype(np.float32)
        if features[columns].isna().all(axis=1).any():
            raise ValueError('Ligne de features entièrement manquante')
        scores = features[['date', 'symbol']].copy()
        scores['fold_start'] = scores.date.map(schedule)
        for name, group in scores.groupby('fold_start'):
            if name not in cache:
                if folds[name]['backend'] == 'catboost':
                    from catboost import CatBoostClassifier
                    cache[name] = CatBoostClassifier().load_model(folds[name]['model_file'])
                    feature_names = cache[name].feature_names_
                else:
                    import lightgbm as lgb
                    cache[name] = lgb.Booster(model_file=folds[name]['model_file'])
                    feature_names = cache[name].feature_name()
                if feature_names != columns:
                    raise ValueError('Ordre des features différent du modèle')
            values = model_probabilities(cache[name], folds[name]['backend'], features.loc[group.index, columns])
            scores.loc[group.index, 'proba_extreme'] = values
            metrics = folds[name]['metrics']
            available = max(pd.Timestamp(metrics[k]) for k in ('train_available_max', 'val_available_max'))
            scores.loc[group.index, 'model_available_date'] = str(available.date())
            scores.loc[group.index, 'model_sha256'] = folds[name]['model_sha256']
        scores['feature_profile_sha256'] = profile_hash
        if enabled(protocol):
            from .directional import infer, write_predictions
            p2_inputs = []
            directional_scores=infer(engine,root,scores,**({'p2_inputs':p2_inputs} if with_p2 else {}))
            write_predictions(engine,directional_scores,batch_id)
        persisted += write_path_predictions(engine, scores, batch_id, horizon=trained_horizon)
        if with_p2:
            try:
                count, missing = p2_predictions.publish(engine,root,batch_id,protocol,directional_scores,p2_inputs)
                p2_rows += count
                p2_missing += missing
                LOGGER.info('P2 brut · %d candidats B enregistrés, %d sans modèle annuel disponible',count,missing)
            except Exception:
                if paper_serving_coverage is None and protocol.get('p2_contract'):
                    raise
                p2_failures += 1
                LOGGER.warning('Prédictions P2 virtuelles indisponibles pour %s à %s. Classement PAPER inchangé.',
                               chunk[0],chunk[-1],exc_info=True)
        observed.update(scores.symbol)
        LOGGER.info('Oracle parcours batch=%s dates=%s/%s persistés=%s', batch_id,
            min(offset+len(chunk), len(sessions)), len(sessions), persisted)
    return dict(status='completed', batch_id=batch_id, n_rows=persisted, n_dates=len(sessions),
        n_symbols=len(observed), target=protocol['target'], horizon=trained_horizon, directional=enabled(protocol),
        min_prediction_coverage_ratio=coverage_ratio,
        **(dict(p2_rows=p2_rows,p2_unavailable=p2_missing,p2_failed_chunks=p2_failures) if with_p2 else {}),
        coverage_scope=(paper_serving_coverage['scope'] if paper_serving_coverage is not None else
                        'us_sip_universe' if len(coverage_universe) != len(universe) else 'model_universe'),
        coverage_universe_count=len(coverage_universe), model_universe_count=len(universe),
        selection_policy='ORACLE_TOP_N_THEN_LONG_TOP_N' if enabled(protocol) else 'AMPLITUDE_ONLY')
