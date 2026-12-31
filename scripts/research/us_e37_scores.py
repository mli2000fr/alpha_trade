"""E37. Reconstruct daily B29 probabilities without labels, including non-Oracle days."""
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path.directional_metrics import predict
from scripts.research import us_e36_competence as e36
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e9_panel import FEATURES, ROOT as E9

DOC = Path("doc/backtesting/us_e37_scores_20261226")
OUT = e36.prev.ROOT / "us_e37_scores/20261226-v1"
JOBS = e36.prev.ROOT / "us_q051_feature_groups/20261116-lot1/jobs"
CANDIDATES = e36.CANDIDATES
IDS = ["date", "symbol"]
COLS = [*IDS, "identity", "version", "cal_end", "oracle_rank", "selected", "long_probability", "long_auc"]
ARMS = ["rarity", "trend", "accel", "blend"]
WINDOWS = (63, 126, 252)
TOL = 1e-8


def seal():
    e36.seal()
    files = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd())]
    for manifest, paths in [
        (e36.DOC / "manifest.json", [e36.OUT / "equity.csv", e36.OUT / "protocol.json"]),
        (DOC.parent / "us_e15_fiabilite_20261223/manifest.json",
         [CANDIDATES, CANDIDATES.parent / "protocol.json"]),
        (CANDIDATES.parent / "protocol.json", [E9 / "panel.json", *sorted(JOBS.glob("*/models.json"))]),
    ]:
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        for p in paths:
            if digest(p) != expected[p]:
                raise ValueError(f"Different source {p}")
        files.extend([manifest, *paths])
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in files}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E37 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def candidates():
    p = pd.read_parquet(CANDIDATES, columns=COLS, filters=[("date", ">=", pd.Timestamp("2022-01-01"))])
    if (p.duplicated(IDS).any() or not p.cal_end.lt(p.date).all() or p[COLS].isna().any().any()
            or not p.oracle_rank.between(1, 179).all() or not p.long_probability.between(0, 1).all()):
        raise ValueError("Invalid archive")
    return p.sort_values(["date", "long_probability", "oracle_rank", "symbol"],
                         ascending=[True, False, True, True]).reset_index(drop=True)


def models():
    return {r["sha256"]:r for path in sorted(JOBS.glob("*/models.json"))
            for r in json.loads(path.read_bytes())["models"] if r["variant"] == "B"}


def history(scores, observed, dates):
    """Only observations up to and including each decision are used."""
    a = scores.sort_index()
    if not a.index.is_unique or not dates.isin(a.index).all():
        raise ValueError("Score calendar")
    row = pd.DataFrame(index=dates)
    ma = a.rolling(5).mean()
    for name, shift in [("A", 10), ("B", 5), ("C", 0)]:
        row[name] = ma.shift(shift).reindex(dates)
    row["trend"] = row.C-row.A
    row["accel"] = row.C-2*row.B+row.A
    for label, h, series in [(str(h), h, a) for h in WINDOWS]+[("oracle", 126, a.where(observed))]:
        window = series.rolling(h+1, min_periods=1)
        n = window.count().sub(1).where(series.notna(), 0)
        # Mid-rank of earlier values relative to today's score, removing today's self-rank.
        pct = (window.rank(method="average")-1)/n.where(n >= 20)
        row["n"+label] = n.reindex(dates).astype(int)
        row["pct"+label] = pct.reindex(dates)
    return row


def build(group, panel, calendar, record):
    code = group.version.iloc[0]
    path = Path(record["file"]).resolve()
    if (not path.is_relative_to(JOBS.resolve()) or digest(path) != code or record["features"] != FEATURES
            or not group.cal_end.eq(pd.Timestamp(record["available"])).all()):
        raise ValueError("Version mismatch")
    weights = joblib.load(path)
    if weights["features"] != FEATURES:
        raise ValueError("Inconsistent feature order")
    dates = pd.DatetimeIndex(group.date)
    allowed = calendar[(calendar.year == dates[0].year) & (calendar > group.cal_end.iloc[0])
                       & (calendar <= dates.max())]
    z = panel[panel.date.isin(allowed)]
    if not dates.isin(z.date).all():
        raise ValueError("Missing daily predictors")
    scores = pd.Series(predict(weights, z), index=z.date).reindex(allowed)
    archived = group.set_index("date").long_probability
    error = (scores.loc[dates]-archived).abs()
    if error.isna().any():
        raise ValueError("Nonfinite predictions")
    scores.loc[dates] = archived.where(error.le(TOL))
    observed = scores.index.isin(dates)
    out = history(scores, observed, dates)
    out["error"] = error
    out.index = group.index
    return out, len(z)


def calculate():
    seal()
    p = candidates()
    calendar = pd.read_csv(e36.OUT / "equity.csv", index_col=0, parse_dates=True).index[:-1]
    if not calendar.equals(pd.DatetimeIndex(p.date.unique())):
        raise ValueError("Signal calendar")
    registry = models()
    by_name = {s:g for s,g in p.groupby("symbol")}
    parts, rows = [], []
    with threadpool_limits(limits=1):
        for i, item in enumerate(json.loads((E9 / "panel.json").read_bytes())):
            path = E9 / "panels" / (item["number"]+".parquet")
            if digest(path) != item["sha256"]:
                raise ValueError("Changed features")
            panel = pd.read_parquet(path, columns=[*IDS, "identity", *FEATURES],
                                    filters=[("date", ">=", calendar.min())])
            for s, frame in panel.groupby("symbol", observed=True):
                if s not in by_name:
                    continue
                x = by_name[s]
                for (year, identity, code), g in x.groupby([x.date.dt.year, "identity", "version"]):
                    features, n = build(g, frame[frame.identity == identity], calendar, registry[code])
                    parts.append(features)
                    rows.append(dict(year=year, symbol=s, version=code, scored=n, matches=len(g),
                                     divergent=features.error.gt(TOL).sum(), max_error=features.error.max()))
            if i % 12 == 0:
                print(i, "chunks", len(rows), "models", flush=True)
    levels = pd.concat(parts, verify_integrity=True).sort_index()
    if not levels.index.equals(p.index):
        raise ValueError("Incomplete panel")
    p.join(levels).to_parquet(OUT / "features.parquet", index=False)
    report = pd.DataFrame(rows)
    report.to_csv(DOC / "reconstruction.csv", index=False)
    print(report[["scored", "matches", "divergent"]].sum(), flush=True)


if __name__ == "__main__":
    calculate()
