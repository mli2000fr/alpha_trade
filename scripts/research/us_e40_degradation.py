"""E40. Reconstruct causal LONG paths on B29 choices, without outcome columns."""

import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path.directional_metrics import predict
from scripts.research.us_e9_panel import FEATURES, digest
from scripts.research.us_e9_panel import ROOT as E9
from scripts.research.us_e39_sensitivity import DOC as D39
from scripts.research.us_e39_sensitivity import OUT as A39

DOC = Path("doc/backtesting/us_e40_degradation_20261227")
OUT = Path("artifacts/research/us_e40_degradation/20261227-v1")
JOBS = A39.parents[1] / "us_q051_feature_groups/20261116-lot1/jobs"
LABELS = A39.parents[1] / "us_e15_fiabilite/20261223-v1/candidates.parquet"
REF = A39 / "equity.csv"
WINDOWS = (3, 5, 10, 20)
ARMS = [f"d{n}" for n in WINDOWS]
IDS = ["date", "symbol"]


def freeze(path, files):
    hashes = {f.as_posix(): digest(f) for f in files}
    if path.exists():
        if hashes != json.loads(path.read_bytes())["hashes"]:
            raise ValueError(f"Different E40 inputs for {path}")
    else:
        with path.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, f, indent=2)


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = [REF, D39 / "choices.csv", E9 / "panel.json"]
    hashes = json.loads((D39 / "manifest.json").read_bytes())["hashes"]
    hashes.update(json.loads((A39 / "protocol.json").read_bytes())["hashes"])
    for f in sources:
        if digest(f) != hashes[f.as_posix()]:
            raise ValueError(f"Different input {f}")
    freeze(OUT / "protocol.json", [*sources, DOC / "protocole.md", Path("scripts/research/us_e40_degradation.py")])


def trajectory(scores):
    """n close-to-close changes require n+1 finite scores on the market calendar."""
    if not scores.index.is_unique or not scores.index.is_monotonic_increasing:
        raise ValueError("Invalid calendar")
    delta = scores.diff()
    declines = delta.lt(0).astype(float).where(delta.notna())
    result = {}
    for n in (1, *WINDOWS):
        count = declines.rolling(n).sum()
        result[f"down{n}"] = count
        result[f"loss{n}"] = ((scores.shift(n) - scores) * 100).where(count.notna())
    return pd.DataFrame(result)


def skip(panel, n, points=5, persistence=True, common=False):
    cover = panel[f"loss{20 if common else n}"].notna()
    falling = panel[f"loss{n}"].ge(points - 1e-10)
    if persistence:
        falling &= panel[f"down{n}"].ge((3 * n + 4) // 5)
    return cover & falling & panel.current.gt(0.5)


def signals(p):
    z = p.copy()
    z["day"] = skip(p, 1)
    for n in WINDOWS:
        z[f"d{n}"] = skip(p, n)
        z[f"simple{n}"] = skip(p, n, persistence=False)
        z[f"low{n}"] = skip(p, n, 3)
        z[f"high{n}"] = skip(p, n, 7)
        z[f"common{n}"] = skip(p, n, common=True)
    return z


def rebuild(g, frame, calendar, record):
    path = Path(record["file"]).resolve()
    if (
        not path.is_relative_to(JOBS.resolve())
        or digest(path) != g.version.iloc[0]
        or record["features"] != FEATURES
        or not g.cal_end.eq(pd.Timestamp(record["available"])).all()
        or g.date.dt.year.nunique() != 1
    ):
        raise ValueError("Inconsistent weights or calibration")
    weights = joblib.load(path)
    if weights["features"] != FEATURES:
        raise ValueError("Feature mismatch")
    days = calendar[
        (calendar.year == g.date.iloc[0].year) & (calendar > g.cal_end.iloc[0]) & (calendar <= g.date.max())
    ]
    frame = frame[frame.date.isin(days)]
    scores = pd.Series(predict(weights, frame), index=frame.date).reindex(days)
    error = scores.reindex(g.date).to_numpy() - g.current.to_numpy()
    if not np.isfinite(error).all() or np.abs(error).max() > 1e-8:
        raise ValueError(f"Score mismatch for {g.symbol.iloc[0]}")
    if not scores.dropna().between(0, 1).all():
        raise ValueError("Invalid score")
    scores.loc[g.date] = g.current.to_numpy()
    x = trajectory(scores).loc[g.date].set_axis(g.index)
    x["error"] = np.abs(error)
    return x


def main():
    seal()
    cols = [*IDS, "version", "identity", "cal_end", "current", "long_probability"]
    p = pd.read_csv(D39 / "choices.csv", usecols=cols, parse_dates=["date", "cal_end"], float_precision="round_trip")
    calendar = pd.DatetimeIndex(pd.read_csv(REF, usecols=["date"], parse_dates=["date"]).date[:-1])
    if (
        p.duplicated(IDS).any()
        or not p.date.isin(calendar).all()
        or not p.cal_end.lt(p.date).all()
        or not p.current.eq(p.long_probability).all()
        or not p.current.gt(0.5).all()
    ):
        raise ValueError("Invalid slate")
    registry = {
        m["sha256"]: m
        for f in sorted(JOBS.glob("*/models.json"))
        for m in json.loads(f.read_bytes())["models"]
        if m["variant"] == "B"
    }
    by_name = dict(iter(p.groupby("symbol")))
    parts = []
    with threadpool_limits(limits=1):
        for chunk in json.loads((E9 / "panel.json").read_bytes()):
            path = E9 / "panels" / (chunk["number"] + ".parquet")
            if digest(path) != chunk["sha256"]:
                raise ValueError(f"Different panel {path}")
            panel = pd.read_parquet(
                path, columns=[*IDS, "identity", *FEATURES], filters=[("date", ">=", calendar.min())]
            )
            for s, frame in panel.groupby("symbol", observed=True):
                if s in by_name:
                    for (identity, version), g in by_name[s].groupby(["identity", "version"]):
                        parts.append(rebuild(g, frame[frame.identity == identity], calendar, registry[version]))
    features = pd.concat(parts, verify_integrity=True).sort_index()
    if not features.index.equals(p.index):
        raise ValueError("Incomplete panel")
    z = signals(p.join(features))
    z.to_csv(DOC / "choices.csv", index=False)
    print(len(z), len(parts), z.error.max(), z[ARMS].sum().to_dict())


if __name__ == "__main__":
    main()
