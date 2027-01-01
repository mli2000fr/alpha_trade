"""E127 · Deux contrats figés, mêmes données d'inférence, aucune publication."""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path import predict
from modelFactory.oracle_path.train import digest, model_probabilities, restore_ranks
from scripts.research import us_virtual30_data as data

WORK = Path("artifacts/research/us_e127_20270101")
DOC = Path("doc/backtesting/us_e127_20270101")
OLD = "model-factory-20261227104347-f84316"
NEW = "model-factory-20270101014824-caa8e0"
ROOTS = {k: Path("artifacts/models") / name / "oracle_path" for k, name in
         (("reference", OLD), ("candidat", NEW))}
DATES = nyse_sessions("2026-01-01", "2026-12-31")
KEY = ["date", "symbol"]
EXCLUDED = {"DD", "MLI"}


def read(path):
    return json.loads(path.read_bytes())


def check():
    a, b = [read(root / "protocol.json") for root in ROOTS.values()]
    assert len(b["universe"]) == 1786 and set(a["universe"]) == set(b["universe"]) | EXCLUDED
    assert not set(b["universe"]).intersection(EXCLUDED)
    assert b["split_check"]["revision"] == "E126-1"
    for info, end in [(a, "2026-12-24"), (b, "2026-12-31")]:
        cfg = info["training_config"]
        assert cfg["data"].pop("training_end_date") == end
        assert cfg["data"]["training_start_date"] == "2020-01-01"
        for k in list(cfg):
            if k.endswith("artifacts_dir") or k == "batch_id":
                cfg.pop(k)
        for k in ("batch_id", "universe", "fingerprint", "split_check"):
            info.pop(k, None)
    if a != b:
        raise ValueError("Changement de protocole hors champ")


def snapshot():
    from database.connection import get_sqlalchemy_engine
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle_path.split_checks import check_adjustments

    WORK.mkdir(parents=True, exist_ok=True)
    check()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    _, contract, profile, _ = predict.load_contract("artifacts/models", OLD)
    universe = sorted(contract["universe"])
    check_adjustments(engine, universe, "2020-01-01", "2026-12-31")
    raw = WORK / "features.parquet"
    spy = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date="2020-01-01", end_date="2026-12-31")
    assert spy.date.max() == DATES[-1]
    spy.to_parquet(WORK / "spy.parquet", index=False)
    if not raw.exists():
        features = predict.build_inference_features(
            engine, universe, "2026-01-02", "2026-12-31", profile["generator_options"])
        features = features.drop(columns=[c for c in features if c.endswith("_xs_rank")])
        features["date"] = pd.to_datetime(features.date)
        assert not features.duplicated(KEY).any() and set(features.symbol) <= set(universe)
        features.to_parquet(raw.with_suffix(".tmp"), index=False)
        raw.with_suffix(".tmp").replace(raw)
    engine.dispose()
    coverage()


def coverage():
    features = pd.read_parquet(WORK / "features.parquet", columns=KEY)
    ratio = predict.prediction_coverage_ratio()
    assert ratio == .93
    cov = pd.DataFrame(index=DATES)
    for k, root in ROOTS.items():
        universe = read(root / "protocol.json")["universe"]
        counts = features[features.symbol.isin(universe)].groupby("date").symbol.nunique()
        cov[k] = counts.reindex(DATES, fill_value=0)
        cov[k + "_ok"] = cov[k] >= np.ceil(len(universe) * ratio)
    cov["commun"] = cov.reference_ok & cov.candidat_ok
    cov.to_csv(DOC / "couverture.csv", index_label="date")
    dates = cov.index[cov.commun]
    print("Séances communes", len(dates), dates.min(), dates.max(), flush=True)
    if dates.empty or dates.max() > DATES[-12]:
        raise ValueError("Vérifier le calendrier de liquidation H10")
    return dates


def panel_chunk(path):
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional
    from scripts.research.us_e80_panel import personal

    dest = WORK / "panel" / (path.parent.name + ".parquet")
    if dest.exists():
        return
    bench = pd.read_parquet(WORK / "spy.parquet")
    cal = pd.DatetimeIndex(bench.date)
    cfg = directional.Settings(horizon_sessions=10)
    breaks = load_security_discontinuities()
    parts = []
    with threadpool_limits(limits=1):
        for s, g in pd.read_parquet(path).groupby("symbol", observed=True):
            f = directional.panels(g, bench, cal, feature_mode="compact_volatility")
            if f.empty:
                continue
            events = breaks.get(s, ())
            y = directional.labels(g, cal, cfg, events, include_net=True)
            x = f.set_index("date").reindex(cal).join(y.set_index("date")[["available", "long", "net"]])
            for event in events:
                x.loc[(cal > event.last_predecessor_date) &
                      (cal < event.first_successor_date + pd.offsets.BDay(252)), :] = np.nan
            parts.append(personal(x).loc["2026"].dropna(subset="symbol").rename_axis("date").reset_index())
    frame = pd.concat(parts, ignore_index=True)
    frame.to_parquet(dest.with_suffix(".tmp"), index=False)
    dest.with_suffix(".tmp").replace(dest)


def panel():
    from concurrent.futures import ProcessPoolExecutor

    files = sorted(ROOTS["candidat"].glob("chunks/*/bars.parquet"))
    assert len(files) == 72 and all(f.with_name("done.json").exists() for f in files)
    (WORK / "panel").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i, _ in enumerate(pool.map(panel_chunk, files)):
            if i % 10 == 0:
                print("Variables LONG", i, flush=True)
    f = pd.read_parquet(WORK / "panel")
    assert not f.duplicated(KEY).any() and not set(f.symbol).intersection(EXCLUDED)
    print("Panel", f.shape, f.date.min(), f.date.max())


def oracle(arm):
    root, protocol, profile, folds = predict.load_contract("artifacts/models", ROOTS[arm].parent.name)
    assert root.resolve() == ROOTS[arm].resolve()
    dates = coverage()
    raw = pd.read_parquet(WORK / "features.parquet")
    raw = raw.loc[raw.date.isin(dates) & raw.symbol.isin(protocol["universe"])]
    f = restore_ranks(raw, profile["generator_options"])
    predict.validate_prediction_coverage(f, protocol["universe"], dates, protocol, .93)
    columns = profile["feature_columns"]
    matrix = f[columns].replace([np.inf, -np.inf], np.nan).astype(np.float32)
    assert not matrix.isna().all(axis=1).any()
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
        assert names == columns
        scores.loc[g.index, "proba_extreme"] = model_probabilities(model, spec["backend"], matrix.loc[g.index])
    assert scores.proba_extreme.between(0, 1).all()
    print(arm, scores.groupby("fold_start").size())
    return scores[~scores.symbol.isin(EXCLUDED)].copy()


def rank(arm, *, top_n=179, oracle_scores=None, panel_dir=None):
    from modelFactory.oracle_path import directional
    from modelFactory.oracle_path.directional_metrics import predict as probability
    from scripts.research.us_e51_inputs import select

    root = ROOTS[arm]
    scores = oracle(arm) if oracle_scores is None else oracle_scores
    manifest, _ = directional.load_manifest(root)
    selector = directional.ModelSelector(manifest)
    needed = scores.sort_values(["date", "proba_extreme", "symbol"], ascending=[True, False, True])
    names = set(needed.groupby("date").head(top_n).symbol)
    features = pd.read_parquet(panel_dir if panel_dir is not None else WORK / "panel")
    rows = []
    for s, f in features[features.symbol.isin(names)].groupby("symbol"):
        m = selector.select(s, "long", DATES[0])
        if m is None:
            continue
        assert m == selector.select(s, "long", DATES[-1]) and pd.Timestamp(m["available"]) < DATES[0]
        path = root / m["file"]
        assert digest(path) == m["sha256"]
        weights = joblib.load(path)
        assert weights["features"] == manifest["features"]
        rows.append(f[KEY].assign(long_probability=probability(weights, f), long_model_sha256=m["sha256"]))
    daily = pd.concat(rows, ignore_index=True)
    daily.to_parquet(WORK / arm / "long.parquet", index=False)
    pool = needed.groupby("date").head(top_n)[KEY]
    ranks = select(scores, daily.merge(pool, on=KEY, validate="1:1"), root, top_n=top_n)
    ranks.to_parquet(WORK / arm / "ranks.parquet", index=False)
    x = ranks[ranks.oracle_rank.le(top_n)].copy()
    assert x.groupby("date").size().eq(top_n).all()
    assert x.selected.eq(x.long_rank.le(10) & x.long_probability.gt(.5) & x.long_auc.ge(.5)).all()
    x["long_auc_available_date"] = pd.to_datetime(x.long_auc_available_date)
    assert (x.loc[x.selected, "long_auc_available_date"] < x.loc[x.selected, "date"]).all()
    print(arm, "choix", x.selected.sum(), flush=True)
    x = x.merge(features, on=KEY, how="left", validate="1:1")
    return x


def prices():
    # Preserve the documented E126 execution archive, including the historical
    # NVDA share units and explicit splits. Use the same tape in both arms.
    benchmark = pd.read_parquet(WORK / "spy.parquet").set_index("date")
    files = sorted(ROOTS["candidat"].glob("chunks/*/bars.parquet"))
    assert len(files) == 72 and all(f.with_name("done.json").exists() for f in files)
    daily = pd.concat([pd.read_parquet(p, columns=KEY + ["open", "low", "close"],
                                       filters=[("date", ">=", pd.Timestamp("2026-01-01"))])
                       for p in files])
    for field in ("open", "low", "close"):
        a = pd.read_parquet(data.OUT / f"{field}.parquet")
        history = a.reindex(benchmark.index)
        assert a.index.equals(benchmark.index[:-1])
        fresh = daily.pivot(index="date", columns="symbol", values=field)
        history.update(fresh.loc["2026-10-19":])
        history["SPY"] = benchmark[field]
        for k in ROOTS:
            (WORK / k).mkdir(exist_ok=True)
            history.to_parquet(WORK / k / f"{field}.parquet")


if __name__ == "__main__":
    if sys.argv[1] == "snapshot":
        snapshot()
    elif sys.argv[1] == "panel":
        prices()
        panel()
    else:
        with threadpool_limits(limits=1):
            arm = sys.argv[1]
            rank(arm).to_parquet(WORK / arm / "top.parquet", index=False)
