"""E52. Build an isolated, read-only snapshot of E49 scores on eligible sessions."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path import predict
from modelFactory.oracle_path.train import digest, model_probabilities
from scripts.research.us_e50_inputs import KEY, e49
from scripts.research.us_e50_inputs import OUT as BASE

OUT = Path("artifacts/research/us_e52_hybride/20261227-v1")
DOC = Path("doc/backtesting/us_e52_hybride_20261227")
LAST = "2026-12-24"
DATES = nyse_sessions(e49.SIGNAL, LAST)


def coverage(frame, universe, ratio):
    if frame.duplicated(KEY).any() or set(frame.symbol) - set(universe):
        raise ValueError("Invalid feature population")
    counts = frame.groupby("date").symbol.nunique().reindex(DATES, fill_value=0)
    return pd.DataFrame(
        {"count": counts, "ratio": counts / len(universe), "eligible": counts >= np.ceil(len(universe) * ratio)}
    )


def compute():
    from database.connection import get_sqlalchemy_engine

    root, protocol, profile, folds = predict.load_contract("artifacts/models", e49.BATCH)
    universe = sorted(protocol["universe"])
    if len(universe) != 1788 or set(universe) & e49.REMOVED:
        raise ValueError("E49 universe")
    raw = OUT / "features.parquet"
    if not raw.exists():
        engine = get_sqlalchemy_engine(db_name="alpha_trade")
        try:
            print("Calcul E49 sur 1 788 titres", flush=True)
            data = predict.build_inference_features(engine, universe, e49.SIGNAL, LAST, profile["generator_options"])
            data.to_parquet(raw, index=False)
        finally:
            engine.dispose()
    f = pd.read_parquet(raw)
    f["date"] = pd.to_datetime(f.date).dt.normalize()
    ratio = predict.prediction_coverage_ratio()
    if ratio != 0.93:
        raise ValueError("Threshold changed")
    c = coverage(f, universe, ratio)
    c.to_csv(DOC / "coverage.csv", index_label="date")
    print(
        c.groupby(c.eligible.ne(c.eligible.shift()).cumsum()).apply(
            lambda g: (g.index.min(), g.index.max(), len(g), g["eligible"].iloc[0])
        ),
        flush=True,
    )
    dates = c.index[c.eligible].intersection(DATES[:-1])
    predict.validate_prediction_coverage(f, universe, dates, protocol, ratio)
    f = f.loc[f.date.isin(dates)].copy()
    cols = profile["feature_columns"]
    matrix = f[cols].replace([np.inf, -np.inf], np.nan).astype(np.float32)
    if matrix.isna().all(axis=1).any():
        raise ValueError("Empty feature vector")
    scores = f[KEY].copy()
    scores["fold_start"] = scores.date.map({d: predict.select_fold(d, folds) for d in dates})
    for key, g in scores.groupby("fold_start"):
        spec = folds[key]
        if spec["backend"] == "catboost":
            from catboost import CatBoostClassifier

            model = CatBoostClassifier().load_model(spec["model_file"])
            names = model.feature_names_
        else:
            import lightgbm as lgb

            model = lgb.Booster(model_file=spec["model_file"])
            names = model.feature_name()
        if names != cols:
            raise ValueError("Feature mismatch")
        scores.loc[g.index, "proba_extreme"] = model_probabilities(model, spec["backend"], matrix.loc[g.index])
    a = pd.read_parquet(BASE / "ranks.parquet").set_index(KEY).sort_index()
    b = scores[scores.date <= pd.Timestamp(e49.LAST)].set_index(KEY).sort_index()
    pd.testing.assert_index_equal(a.index, b.index)
    np.testing.assert_allclose(a.proba_extreme, b.proba_extreme, rtol=0, atol=1.0e-10)
    scores.to_parquet(OUT / "oracle.parquet", index=False)
    (OUT / "lineage.json").write_text(
        json.dumps(
            {"batch": e49.BATCH, "protocol": digest(root / "protocol.json"), "raw": digest(raw), "checks": len(a)},
            indent=2,
        )
    )
    print("Scores E49 vérifiés", len(a), len(scores), flush=True)


if __name__ == "__main__":
    compute()
