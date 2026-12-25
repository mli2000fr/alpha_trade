"""Annual E14 nonlinear LONG return and risk models. No online data or model tuning."""

import json
from datetime import UTC, datetime
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research.us_e14_panel import DAY, DOC, FORMS, KEY, OUT, STATS, audit, digest, old

HORIZONS = (5, 10, 20)
NOW = DAY + ["proba_extreme", "oracle_rank", "long_probability", "long_auc"]
HISTORY = [
    f"{label}_{stat}{h}" for label in ("oracle", "long") for h in HORIZONS for stat in ("delta", "slope", "drop", "n")
]
MODELS = {"today": NOW, "summary": NOW + STATS, "shapes": NOW + STATS + FORMS, "e14": NOW + STATS + FORMS + HISTORY}
TARGETS = ["net", "stop3", "large"]
ARMS = [*MODELS, "e13", "summary10"]
OPTIONS = {
    "n_estimators": 60,
    "num_leaves": 12,
    "min_child_samples": 300,
    "learning_rate": 0.045,
    "reg_lambda": 10.0,
    "random_state": 20261223,
    "verbosity": -1,
    "n_jobs": 6,
    "deterministic": True,
    "force_col_wise": True,
}


def seal():
    old.seal()
    files = [
        DOC / "protocole.md",
        DOC / "retour.csv",
        OUT / "retour.json",
        OUT / "panel.parquet",
        old.DOC / "manifest.json",
        *[Path(__file__).with_name(f"us_e14_{name}.py") for name in ("panel", "retour", "formes", "portfolio")],
    ]
    for name, value in json.loads((OUT / "retour.json").read_bytes()).items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different retrospective data {name}")
    prior = json.loads((old.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("equity.csv", "scores.parquet", "protocol.json"):
        path = old.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E13 data {name}")
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    path = OUT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E14 protocol")
    else:
        with path.open("x", encoding="utf-8") as f:
            json.dump(
                {"utc": datetime.now(UTC).isoformat(), "hashes": hashes, "lightgbm": lgb.__version__}, f, indent=2
            )


def score_path(values, models, i, j, label):
    """Use only the last h calendar sessions in the same model vintage."""
    result = {}
    offset = np.arange(max(HORIZONS))
    rows = i[:, None] - offset
    safe = np.maximum(0, rows)
    score = values[safe, j[:, None]]
    ids = models[safe, j[:, None]]
    valid = (rows >= 0) & (ids == ids[:, [0]]) & (ids >= 0) & np.isfinite(score)
    for h in HORIZONS:
        ok = valid[:, :h]
        count = ok.sum(axis=1)
        enough = (count >= 3) & ok[:, 0]
        lag = -offset[:h]
        total = np.maximum(count, 1)
        mean = (lag * ok).sum(axis=1) / total
        centered = (lag - mean[:, None]) * ok
        slope = (np.where(ok, score[:, :h], 0) * centered).sum(axis=1) / np.maximum((centered**2).sum(axis=1), 1)
        first = np.where(ok, offset[:h], 0).max(axis=1)
        delta = score[:, 0] - score[np.arange(len(i)), first]
        drop = score[:, 0] - np.where(ok, score[:, :h], -np.inf).max(axis=1)
        for key, value in [("delta", delta), ("slope", slope), ("drop", drop)]:
            result[f"{label}_{key}{h}"] = np.where(enough, value, np.nan)
        result[f"{label}_n{h}"] = count
    return result


def inputs():
    cols = [
        *KEY,
        "proba_extreme",
        "model_sha256",
        "model_available_date",
        "long_probability",
        "long_model_sha256",
        "long_auc_available_date",
    ]
    rank = pd.read_parquet(audit.ARCHIVE / "rankings.parquet", columns=cols)
    if not rank.model_available_date.lt(rank.date).all():
        raise ValueError("Oracle not known")
    q = rank[rank.long_probability.notna()]
    if not pd.to_datetime(q.long_auc_available_date).lt(q.date).all() or q.long_model_sha256.isna().any():
        raise ValueError("Unknown LONG model")
    panel = pd.read_parquet(OUT / "panel.parquet")
    v = panel[panel.long_probability.notna()].copy().reset_index(drop=True)
    if v.selected.sum() != panel.selected.sum():
        raise ValueError("Unscored B29 selection")
    dates = pd.DatetimeIndex(rank.date.unique()).sort_values()
    calendar = pd.read_parquet(old.E9 / "benchmark.parquet", columns=["date"]).date
    if not dates.equals(pd.DatetimeIndex(calendar[calendar.between(dates.min(), dates.max())])):
        raise ValueError("Exchange calendar mismatch")
    symbols = pd.Index(rank.symbol.unique())
    i, j = dates.get_indexer(v.date), symbols.get_indexer(v.symbol)
    ri, rj = dates.get_indexer(rank.date), symbols.get_indexer(rank.symbol)
    if min(i.min(), j.min()) < 0 or rank.duplicated(KEY).any():
        raise ValueError("Unmatched candidate")
    extra = {}
    for label, col, model in [
        ("oracle", "proba_extreme", "model_sha256"),
        ("long", "long_probability", "long_model_sha256"),
    ]:
        values = np.full((len(dates), len(symbols)), np.nan)
        ids = np.full(values.shape, -1, dtype=np.int32)
        values[ri, rj] = rank[col].to_numpy(dtype=float)
        ids[ri, rj] = pd.factorize(rank[model])[0]
        if label == "oracle":
            v[col] = values[i, j]
        else:
            np.testing.assert_allclose(v[col], values[i, j], atol=1e-12)
        extra.update(score_path(values, ids, i, j, label))
    return v.join(pd.DataFrame(extra))


def split(v, year):
    cutoff = pd.Timestamp(year, 1, 1)
    train = v.valid & v.net.notna() & v.available.lt(cutoff) & v.date.lt(cutoff)
    test = v.date.dt.year.eq(year) & v.selected
    return v.loc[train], v.loc[test]


def fit(v):
    records, outputs = [], []
    for year in old.YEARS:
        train, test = split(v, year)
        if train[TARGETS].isna().any().any():
            raise ValueError("Unqualified training row")
        result = test[[*KEY, "valid", *TARGETS, "available"]].copy()
        for arm, cols in MODELS.items():
            x = train[cols].to_numpy(dtype=np.float32)
            z = test[cols].to_numpy(dtype=np.float32)
            for target in TARGETS:
                model = lgb.LGBMRegressor(**OPTIONS) if target == "net" else lgb.LGBMClassifier(**OPTIONS)
                model.fit(x, train[target])
                booster = model.booster_
                booster.save_model(str(OUT / f"{year}_{arm}_{target}.txt"))
                pred = booster.predict(z, num_threads=6)
                result[arm + "_" + target] = np.where(test.valid, pred, np.nan)
                if target == "net":
                    calibration = booster.predict(x[train.selected.to_numpy()], num_threads=6)
                    lo, hi = np.quantile(calibration, [0.10, 0.25])
                    result[arm] = np.where(
                        test.valid, np.select([pred <= lo, pred <= hi], [0.5, 0.7], default=1.0), 1.0
                    )
                    records.append(
                        {
                            "arm": arm,
                            "year": year,
                            "train": len(train),
                            "known": train.available.max(),
                            "calibration": len(calibration),
                            "cols": len(cols),
                            "q10": lo,
                            "q25": hi,
                            "long_history": int(test.long_delta20.notna().sum()),
                            "test": len(test),
                        }
                    )
        outputs.append(result)
        print(year, len(train), len(test), flush=True)
    pd.DataFrame(records).to_csv(DOC / "fits.csv", index=False)
    scores = pd.concat(outputs, ignore_index=True)
    ref = pd.read_parquet(old.OUT / "scores.parquet")
    assert scores.set_index(KEY).index.equals(ref.set_index(KEY).index)
    np.testing.assert_allclose(scores[TARGETS], ref[TARGETS], atol=1e-10)
    np.testing.assert_array_equal(scores.valid, ref.valid)
    for arm in ("e13", "summary10"):
        for suffix in ["", *["_" + t for t in TARGETS]]:
            scores[arm + suffix] = ref[arm + suffix].to_numpy()
    scores.to_parquet(OUT / "scores.parquet", index=False)
    return scores


def calculate():
    seal()
    v = inputs()
    v.to_parquet(OUT / "candidates.parquet", index=False)
    return fit(v)
