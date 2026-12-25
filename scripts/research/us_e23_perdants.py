"""E23: estimate remaining stop risk and the cost of selling after H2 or H3."""

import json
from datetime import UTC, datetime
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e22_sorties as prior
from scripts.research.us_e1_inputs import digest

prev = prior.prev
DOC = Path("doc/backtesting/us_e23_perdants_20261223")
OUT = prev.data.RESEARCH / "us_e23_perdants/20261223-v1"
ARMS = ("reference", "flat2", "flat3", "weak3", "path3", "risk3", "guard2", "guard3", "price3")
DATA = ["open", "low", "high", "close", "volume"]
TARGETS = ["stop", "large", "edge"]


def seal():
    prior.seal()
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e23_portfolio.py"),
        DOC / "protocole.md",
        prior.DOC / "manifest.json",
        Path("scripts/research/us_e22_sorties.py"),
    ]
    for name in ("equity.csv", "orders.csv", "protocol.json"):
        path = prior.OUT / name
        if digest(path) != json.loads((prior.DOC / "manifest.json").read_bytes())["hashes"][path.as_posix()]:
            raise ValueError(name)
        files.append(path)
    files.extend([prev.data.DATA / f"{name}.parquet" for name in DATA])
    spec = {p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files}
    OUT.mkdir(exist_ok=True, parents=True)
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E23 protocol")
    else:
        with file.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def features(op, lo, hi, close, volume, market, normal):
    """Only completed bars, starting at entry. market is SPY since the same open."""
    p = op[:, 0]
    prior_close = np.column_stack([p, close[:, :-1]])
    r = close / p[:, None] - 1
    step = close / prior_close - 1
    vols = volume / normal[:, None]
    rel = r - market
    weak = (step[:, -1] < 0) & (vols[:, -1] > 1)
    failed = (r[:, 0] < 0) & (r[:, -1] <= r[:, 0])
    x = pd.DataFrame(
        {
            "move": r[:, -1],
            "relative": rel[:, -1],
            "market": market[:, -1],
            "peak": hi.max(axis=1) / p - 1,
            "bottom": lo.min(axis=1) / p - 1,
            "bounce": (close[:, -1] - lo.min(axis=1)) / p,
            "failed": failed.astype(float),
            "selling": weak.astype(float),
            "down_volume": np.mean(vols * (step < 0), axis=1),
            "fade": close[:, -1] / close[:, 0] - 1,
            "rel_change": rel[:, -1] - rel[:, 0],
        }
    )
    for j in range(op.shape[1]):
        for key, z in (
            ("relative", rel),
            ("change", step),
            ("vol", vols),
            ("gap", op / prior_close - 1),
            ("low", lo / p[:, None] - 1),
            ("high", hi / p[:, None] - 1),
        ):
            x[f"{key}_{j + 1}"] = z[:, j]
    return x


def panel(v, frames, h):
    calendar = frames[0].index
    idx = calendar.get_indexer(v.date)
    col = frames[0].columns.get_indexer(v.symbol)
    if idx.min() < 20 or col.min() < 0:
        raise ValueError("Unmatched data")
    keep = idx + h < len(calendar)
    idx, col = idx[keep], col[keep]
    meta = v.loc[keep, ["symbol", "selected", "date", "available", "stop", "large", "net", f"stop{h}"]].reset_index(
        drop=True
    )
    meta["entry"] = calendar[idx + 1]
    meta["decision"] = calendar[idx + h]
    days = idx[:, None] + np.arange(1, h + 1)
    raw = [f.to_numpy() for f in frames]
    op, lo, hi, close, volume = [a[days, col[:, None]] for a in raw]
    spy = frames[0].columns.get_loc("SPY")
    normal = raw[-1][idx[:, None] - np.arange(20), col[:, None]]
    with np.errstate(divide="ignore", invalid="ignore"):
        market = raw[3][days, spy] / raw[0][idx + 1, spy, None] - 1
        x = features(op, lo, hi, close, volume, market, normal.mean(axis=1))
    valid = (
        np.isfinite(x).all(axis=1)
        & (normal > 0).all(axis=1)
        & (volume > 0).all(axis=1)
        & (lo > 0).all(axis=1)
        & (lo <= np.minimum(op, close)).all(axis=1)
        & (hi >= np.maximum(op, close)).all(axis=1)
    )
    meta["valid"] = valid
    meta["h"] = h
    mature = meta.net.notna().to_numpy()
    immediate = raw[0][idx[mature] + h + 1, col[mature]] / op[mature, 0] * (1 - prev.FEE) / (1 + prev.FEE) - 1
    meta.loc[mature, "edge"] = meta.loc[mature, "net"] - immediate
    return meta, x


def split(meta, year, h):
    cutoff = pd.Timestamp(year, 1, 1)
    train = meta.valid & meta.available.lt(cutoff) & meta.net.notna() & meta[f"stop{h}"].eq(0)
    test = meta.valid & meta.selected & meta.entry.dt.year.eq(year)
    return train, test


def flags(z, h):
    flat = z.move.le(0)
    risk = flat & z.stop_hat.ge(0.60)
    z[f"flat{h}"] = flat
    z[f"guard{h}"] = risk & z.large_hat.lt(0.05) & z.edge_hat.le(-0.005)
    if h == 3:
        z["weak3"] = flat & z.relative.lt(0)
        z["path3"] = z.weak3 & (z.failed.eq(1) | z.selling.eq(1))
        z["risk3"] = risk
        z["price3"] = flat & z.price_stop.ge(0.60) & z.price_large.lt(0.05) & z.price_edge.le(-0.005)
    return z


def calculate():
    seal()
    v = prev.inputs()
    frames = [pd.read_parquet(prev.data.DATA / f"{name}.parquet") for name in DATA]
    for f in frames:
        if not f.index.equals(frames[0].index) or not f.columns.equals(frames[0].columns):
            raise ValueError("Alignment")
    predictions, records = [], []
    for h in (2, 3):
        m, x = panel(v, frames, h)
        for year in range(2022, 2027):
            train, test = split(m, year, h)
            z = m.loc[test, ["symbol", "entry", "decision", "h"]].join(
                x.loc[test, ["move", "relative", "failed", "selling"]]
            )
            for label, cols in [("path", list(x)), ("price", ["move"])]:
                if label == "price" and h == 2:
                    continue
                a, b = [x.loc[mask, cols].to_numpy(dtype=np.float32) for mask in (train, test)]
                for target in TARGETS:
                    y = m.loc[train, target]
                    if not np.isfinite(y).all():
                        raise ValueError("Missing target")
                    estimator = lgb.LGBMRegressor if target == "edge" else lgb.LGBMClassifier
                    model = estimator(**prev.hist.OPTIONS).fit(a, y).booster_
                    model.save_model(str(OUT / f"{year}_{h}_{label}_{target}.txt"))
                    col = target + "_hat" if label == "path" else "price_" + target
                    z[col] = model.predict(b, num_threads=4)
                    records.append(
                        {
                            "year": year,
                            "h": h,
                            "features": len(cols),
                            "target": target,
                            "model": label,
                            "train": len(y),
                            "known": m.available[train].max(),
                            "symbols": m.symbol[train].nunique(),
                            "mean": y.mean(),
                            "scored": len(z),
                        }
                    )
            predictions.append(flags(z, h))
            print(h, year, train.sum(), len(z), flush=True)
    out = pd.concat(predictions, ignore_index=True)
    out.to_parquet(OUT / "predictions.parquet", index=False)
    pd.DataFrame(records).to_csv(DOC / "fits.csv", index=False)
    return out
