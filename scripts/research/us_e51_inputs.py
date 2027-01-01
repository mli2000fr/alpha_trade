"""Replay the former B29 bundle without modifying any stored model or prediction."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.per_symbol_selection import PerSymbolSelection, attach_calibration_auc, select_per_symbol
from backtesting.winner_pilot_sql import rescore
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path import directional, p2_predictions, predict
from modelFactory.oracle_path.train import (
    _XS_RANK_SOURCE_FEATURES,
    _xs_rank_column_name,
    digest,
    model_probabilities,
    restore_ranks,
)
from scripts.research.us_e50_inputs import KEY, OLD, OUT, PREVIOUS, e49, snapshot

MODELS = Path("artifacts/models")
ROOT = MODELS / PREVIOUS / "oracle_path"
DATES = nyse_sessions(e49.SIGNAL, e49.LAST)


def oracle(root, features):
    _, contract, profile, folds = predict.load_contract(MODELS, root.parent.name)
    symbols = contract["universe"]
    f = features.loc[features.symbol.isin(symbols) & features.date.isin(DATES)].copy()
    if f.duplicated(KEY).any() or set(f.date) != set(DATES):
        raise ValueError("Invalid features")
    predict.validate_prediction_coverage(f, symbols, DATES, contract, predict.prediction_coverage_ratio())
    f = restore_ranks(f, profile["generator_options"])
    cols = profile["feature_columns"]
    matrix = f[cols].replace([np.inf, -np.inf], np.nan).astype(np.float32)
    if matrix.isna().all(axis=1).any():
        raise ValueError("Empty feature vector")
    scores = f[KEY].copy()
    scores["fold_start"] = scores.date.map({d: predict.select_fold(d, folds) for d in DATES})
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
    return scores.sort_values(["date", "proba_extreme", "symbol"], ascending=[True, False, True])


def directions(engine, symbols):
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle_path.directional_metrics import predict as probability
    from modelFactory.oracle_path.labels import load_bars

    manifest, _ = directional.load_manifest(ROOT)
    selector = directional.ModelSelector(manifest)
    cfg = json.loads((ROOT / "protocol.json").read_bytes())["training_config"]["data"]
    start = cfg["training_start_date"]
    cal = nyse_sessions(start, e49.LAST)
    spy = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date=start, end_date=e49.LAST)
    rows = []
    for i in range(0, len(symbols), 25):
        bars = load_bars(engine, symbols[i : i + 25], start, e49.LAST)
        for s, b in bars.groupby("symbol"):
            m = selector.select(s, "long", DATES[0])
            if not m:
                continue
            if selector.select(s, "long", DATES[-1]) != m or pd.Timestamp(m["available"]) >= DATES[0]:
                raise ValueError("Version LONG")
            panel = directional.panels(b, spy, cal, feature_mode="compact_volatility")
            panel = panel[panel.date.isin(DATES)]
            if panel.empty:
                continue
            w = joblib.load(ROOT / m["file"])
            if w["features"] != manifest["features"]:
                raise ValueError("Variables LONG")
            rows.append(panel[KEY].assign(long_probability=probability(w, panel), long_model_sha256=m["sha256"]))
    return pd.concat(rows, ignore_index=True)


def select(scores, probs, root, *, top_n=179):
    ranked = scores.merge(probs, on=KEY, how="left", validate="1:1")
    ranked["short_probability"] = np.nan
    ranked = attach_calibration_auc(ranked, root)
    settings = PerSymbolSelection(oracle_top_n=top_n, long_top_n=10, min_long_probability=0.5, min_long_auc=0.5)
    return select_per_symbol(ranked, settings, apply_anti_sl=False)


def reprice(engine, ranked, ev_root, p2_root):
    x = ranked.loc[
        ranked.selected,
        ["date", "symbol", "rank", "long_probability", "oracle_rank", "fold_start", "long_model_sha256"],
    ].rename(columns={"date": "trade_date"})
    selected = rescore(engine, ev_root, ev_root.parent.name, x, {}, None, return_inputs=True)
    p2 = p2_predictions.score(p2_root, selected)
    return selected[[*x.columns, "ev"]].merge(
        p2[["trade_date", "symbol", "p2_score", "p2_sha256"]], on=["trade_date", "symbol"], validate="1:1"
    )


def run():
    from database.connection import get_sqlalchemy_engine

    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    _, contract, profile, _ = predict.load_contract(MODELS, PREVIOUS)
    _, new, other, _ = predict.load_contract(MODELS, e49.BATCH)
    if (
        set(contract["universe"]) != set(new["universe"]) | e49.REMOVED
        or profile["generator_options"] != other["generator_options"]
    ):
        raise ValueError("Not comparable")
    raw = OLD / "features.parquet"
    if not raw.exists():
        print("Oracle : calcul des variables sur les 1 790 titres", flush=True)
        f = predict.build_inference_features(
            engine, sorted(contract["universe"]), e49.SIGNAL, e49.LAST, profile["generator_options"]
        )
        f = f.drop(columns=[_xs_rank_column_name(c) for c in _XS_RANK_SOURCE_FEATURES], errors="ignore")
        f["date"] = pd.to_datetime(f.date).dt.normalize()
        f.to_parquet(raw, index=False)
    features = pd.read_parquet(raw)
    scores = oracle(ROOT, features)
    control = oracle(e49.ROOT, features)
    ref = pd.read_parquet(OUT / "ranks.parquet")
    a = ref.set_index(KEY).sort_index()
    b = control.set_index(KEY).sort_index()
    pd.testing.assert_index_equal(a.index, b.index)
    np.testing.assert_allclose(a.proba_extreme, b.proba_extreme, rtol=0, atol=1.0e-10)
    print("Oracle E49 reproduit", len(b), flush=True)
    names = sorted(set(scores.groupby("date").head(179).symbol) | set(control.groupby("date").head(179).symbol))
    probs = directions(engine, names)
    seen = probs.merge(ref[KEY + ["long_probability", "long_model_sha256"]], on=KEY, validate="1:1")
    if not seen.long_model_sha256_x.eq(seen.long_model_sha256_y).all():
        raise ValueError("Versions LONG modifiées")
    np.testing.assert_allclose(seen.long_probability_x, seen.long_probability_y, rtol=0, atol=1.0e-10)
    print("LONG communs vérifiés", len(seen), flush=True)
    ranked = select(scores, probs, ROOT)
    selected = reprice(engine, ranked, ROOT, ROOT)
    ranked.to_parquet(OLD / "ranks.parquet", index=False)
    selected.to_parquet(OLD / "scores.parquet", index=False)
    for name, ev, p2 in [("oracle", ROOT, ROOT), ("ev", e49.ROOT, ROOT)]:
        reprice(engine, ref, ev, p2).to_parquet(OLD / (name + ".parquet"), index=False)
    print("Reclassements EV et P2 terminés", flush=True)
    with engine.connect() as conn:
        conn.exec_driver_sql("START TRANSACTION READ ONLY")
        snapshot(conn, OLD, ranked, selected)
    engine.dispose()
    (OLD / "checks.json").write_text(
        json.dumps(
            {"old": PREVIOUS, "new": e49.BATCH, "oracle": len(b), "long": len(seen), "raw": digest(raw)}, indent=2
        )
    )


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        run()
