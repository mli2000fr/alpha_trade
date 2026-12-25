"""E15. Assess out-of-sample reliability of B29 per-symbol LONG scores."""

import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e14_formes as prev
from scripts.research.us_e9_panel import FEATURES
from scripts.research.us_e14_formes import KEY, OPTIONS, audit, digest, old, split
from scripts.research.us_e14_retour import DIR

DOC = Path("doc/backtesting/us_e15_fiabilite_20261223")
OUT = old.data.RESEARCH / "us_e15_fiabilite/20261223-v1"
JOBS = audit.ARCHIVE.parents[1] / "jobs"
META = ["fit_rows", "calibration_rows", "prior", "slope", "cal_brier", "age_days", "excess"]
MARKET = [c.startswith(("market_", "benchmark_")) for c in FEATURES]
DIST = [f"{label}_{stat}" for label in ("stock", "market") for stat in ("outside", "overshoot", "distance")]
HORIZONS = (20, 60)
STATS = ["n", "bias", "brier_diff", "gain"]


def names(label):
    return [f"{label}_{s}{h}" for h in HORIZONS for s in STATS]


MODELS = {"meta": prev.MODELS["e14"] + META}
MODELS["proximity"] = MODELS["meta"] + DIST
MODELS["version"] = MODELS["proximity"] + names("version")
MODELS["e15"] = MODELS["version"] + names("ticker")
ARMS = [*MODELS, "e14"]
TARGETS = ["net", "stop3", "win"]


def seal():
    prev.seal()
    OUT.mkdir(parents=True, exist_ok=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("candidates.parquet", "equity.csv", "scores.parquet", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Changed E14 input {path}")
    files = [
        DOC / "protocole.md",
        Path(__file__),
        Path(__file__).with_name("us_e15_portfolio.py"),
        prev.DOC / "manifest.json",
        DIR[10] / "daily.csv",
        old.E9 / "benchmark.parquet",
        old.E9 / "panel.json",
        audit.ARCHIVE / "rankings.parquet",
        audit.ARCHIVE / "models.json",
        *sorted(JOBS.glob("*/models.json")),
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    path = OUT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E15 protocol")
    else:
        with path.open("x", encoding="utf-8") as f:
            json.dump(
                {"utc": datetime.now(UTC).isoformat(), "hashes": hashes, "lightgbm": lgb.__version__}, f, indent=2
            )


def metadata(required):
    rows = {}
    for path in sorted(JOBS.glob("*/models.json")):
        for r in json.loads(path.read_bytes())["models"]:
            key = r["sha256"]
            if r["variant"] != "B" or key not in required or key in rows:
                continue
            path_model = (audit.ROOT / r["file"].replace(chr(92), "/")).resolve()
            if not path_model.is_relative_to(JOBS) or digest(path_model) != key or r["features"] != FEATURES:
                raise ValueError("B29 model mismatch")
            model = joblib.load(path_model)
            rows[key] = dict(
                fit_rows=r["fit_rows"],
                calibration_rows=r["calibration_rows"],
                prior=r["calibration"]["positive_rate"],
                cal_brier=r["calibration"]["brier"],
                slope=model["calibrator"].coef_.item(),
                cal_end=pd.Timestamp(r["available"]),
                **{f"{k}_{c}": model[k][c] for k in ("lo", "hi") for c in FEATURES},
            )
    if required != set(rows):
        raise ValueError("Missing version")
    return pd.DataFrame.from_dict(rows, orient="index")


def panel(v):
    index = v.set_index(KEY).index
    frames = []
    for item in json.loads((old.E9 / "panel.json").read_bytes()):
        path = old.E9 / "panels" / (item["number"] + ".parquet")
        if digest(path) != item["sha256"]:
            raise ValueError("Different E9 panel")
        x = pd.read_parquet(
            path, columns=[*KEY, "identity", *FEATURES], filters=[("date", ">=", v.date.min())]
        ).set_index(KEY)
        frames.append(x[x.index.isin(index)])
    return pd.concat(frames).reindex(index).reset_index(drop=True)


def proximity(x, lo, hi):
    z = np.divide(x - lo, hi - lo, where=hi - lo > 1e-12, out=np.full(x.shape, np.nan))
    result = {}
    for label, mask in [("stock", ~np.array(MARKET)), ("market", np.array(MARKET))]:
        dist = np.abs(z[:, mask] - 0.5)
        known = np.isfinite(dist)
        denom = known.sum(axis=1).astype(float)
        denom[denom == 0] = np.nan
        for stat, values in zip(
            ("outside", "overshoot", "distance"), (dist > 0.5, np.maximum(dist - 0.5, 0), dist), strict=True
        ):
            result[f"{label}_{stat}"] = np.where(known, values, 0).sum(axis=1) / denom
    return pd.DataFrame(result)


def memory(v, calendar, label):
    """Include the current close. Never count the latent outcome of a recent signal."""
    t = calendar.get_indexer(v.date)
    m = calendar.get_indexer(v.available)
    p = v.long_probability.to_numpy()
    net = v.net.to_numpy()
    y = (net > 0).astype(float)
    if (t < 0).any() or np.any(np.isfinite(net) & (m != t + 11)):
        raise ValueError("Maturity mismatch")
    values = np.column_stack([np.ones(len(t)), y - p, (p - y) ** 2 - (v.prior.to_numpy() - y) ** 2, net])
    result = np.zeros((len(t), len(HORIZONS), len(STATS)))
    keys = ["identity"] + (["version"] if label == "version" else [])
    for ids in v.groupby(keys, sort=False).indices.values():
        if np.any(np.diff(t[ids]) <= 0):
            raise ValueError("Identity collision or chronology error")
        ok = ids[np.isfinite(net[ids])]
        sums = np.vstack([np.zeros(len(STATS)), values[ok].cumsum(axis=0)])
        mature = m[ok]
        end = np.searchsorted(mature, t[ids], side="right")
        for j, h in enumerate(HORIZONS):
            start = np.searchsorted(mature, t[ids] - h, side="right")
            stats = sums[end] - sums[start]
            stats[:, 1:] /= stats[:, 0:1] + 20
            result[ids, j] = stats
    return pd.DataFrame(result.reshape(len(t), -1), columns=names(label))


def inputs():
    v = pd.read_parquet(prev.OUT / "candidates.parquet")
    ranks = pd.read_parquet(
        audit.ARCHIVE / "rankings.parquet",
        columns=[*KEY, "long_model_sha256", "model_sha256"],
        filters=[("oracle_rank", "<=", 179)],
    )
    v = v.merge(
        ranks.rename(columns={"long_model_sha256": "version", "model_sha256": "oracle_version"}),
        on=KEY,
        how="left",
        validate="1:1",
    )
    info = metadata(set(v.version))
    info.to_parquet(OUT / "metadata.parquet")
    print(len(info), "versions", flush=True)
    aligned = info.loc[v.version].reset_index(drop=True)
    if (aligned.cal_end >= v.date).any():
        raise ValueError("Calibration not known")
    raw = panel(v)
    v["identity"] = raw.identity
    v["age_days"] = (v.date - aligned.cal_end).dt.days
    v["excess"] = v.long_probability - aligned.prior
    v["win"] = v.net.gt(0).astype(float).where(v.net.notna())
    v = pd.concat([v, aligned[META[:5] + ["cal_end"]]], axis=1)
    bounds = [aligned[[f"{k}_{c}" for c in FEATURES]].to_numpy(dtype=float) for k in ("lo", "hi")]
    dist = proximity(raw[FEATURES].to_numpy(dtype=float), *bounds)
    cal = pd.DatetimeIndex(pd.read_parquet(old.E9 / "benchmark.parquet", columns=["date"]).date)
    return pd.concat([v, dist, memory(v, cal, "version"), memory(v, cal, "ticker")], axis=1)


def fit(v):
    records, outputs = [], []
    for year in old.YEARS:
        train, test = split(v, year)
        if train[TARGETS].isna().any().any():
            raise ValueError("Unqualified training row")
        result = test[
            [
                *KEY,
                "valid",
                *TARGETS,
                "available",
                "long_probability",
                "version",
                "identity",
                "cal_end",
                *META,
                *DIST,
                *names("version"),
                *names("ticker"),
            ]
        ].copy()
        for arm, cols in {**MODELS, "e14": prev.MODELS["e14"]}.items():
            x = train[cols].to_numpy(dtype=np.float32)
            z = test[cols].to_numpy(dtype=np.float32)
            for target in ["win"] if arm == "e14" else TARGETS:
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
    ref = pd.read_parquet(prev.OUT / "scores.parquet")
    assert scores.set_index(KEY).index.equals(ref.set_index(KEY).index)
    np.testing.assert_allclose(scores[TARGETS[:2]], ref[TARGETS[:2]], atol=1e-10)
    np.testing.assert_array_equal(scores.valid, ref.valid)
    scores["b29_win"] = scores.long_probability
    for col in ["e14", "e14_net", "e14_stop3"]:
        scores[col] = ref[col].to_numpy()
    scores.to_parquet(OUT / "scores.parquet", index=False)
    return scores


def calculate():
    seal()
    v = inputs()
    v.to_parquet(OUT / "candidates.parquet", index=False)
    return fit(v)
