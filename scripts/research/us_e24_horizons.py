"""E24. Pooled multi-horizon LONG estimates made before the opening purchase."""

import json
from datetime import UTC, datetime
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e23_perdants as prior
from scripts.research.us_e1_inputs import digest

prev = prior.prev
hist = prev.hist
E9 = hist.old.E9
DOC = Path("doc/backtesting/us_e24_horizons_20261223")
OUT = prev.data.RESEARCH / "us_e24_horizons/20261223-v2"
ARMS = ("reference", "individual", "seven", "direction", "risk_adjusted", "safety", "today", "e24")
TARGETS = ["up3", "up7", "up15", "adjusted", "stop3", "large", "rebound"]
FEATURES = {
    k: [c for c in hist.MODELS[name] if not c.startswith("long_")] for k, name in [("now", "today"), ("path", "e14")]
}
HORIZONS = {3: 0.3, 7: 0.5, 15: 0.2}
YEARS = range(2022, 2027)


def seal():
    prior.seal()
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e24_portfolio.py"),
        DOC / "protocole.md",
        prior.DOC / "manifest.json",
        E9 / "benchmark.parquet",
        E9 / "panel.json",
        prev.data.SPLITS,
        *sorted((E9 / "bars").glob("*.parquet")),
    ]
    for src, names in ((prior, ["protocol.json", "equity.csv"]), (prev, ["equity.csv", "orders.csv"])):
        hashes = json.loads((src.DOC / "manifest.json").read_bytes())["hashes"]
        for n in names:
            p = src.OUT / n
            if digest(p) != hashes[p.as_posix()]:
                raise ValueError(n)
            files.append(p)
    spec = {p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files}
    OUT.mkdir(exist_ok=True, parents=True)
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E24 protocol")
    else:
        with file.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def labels(past, opens, lows):
    """past ends at T; all columns except correction and scale flags are outcomes."""
    if past.shape != (len(opens), 35) or opens.shape[1] != 16 or lows.shape != (len(opens), 7):
        raise ValueError("Horizon")
    out = {"correction": past[:, -1] <= 0.97 * past[:, -6:-1].max(axis=1)}
    adj = 0.0
    ok = np.isfinite(past).all(axis=1)
    for h, w in HORIZONS.items():
        ret = opens[:, h] / opens[:, 0] * (1 - prev.FEE) / (1 + prev.FEE) - 1
        sigma = (past[:, -20:] / past[:, -20 - h : -h] - 1).std(axis=1, ddof=1)
        ok &= sigma > 0
        out[f"up{h}"] = np.where(np.isfinite(ret), ret > 0, np.nan)
        adj += w * np.clip(ret / np.where(sigma > 0, sigma, np.nan), -5, 5)
        if h == 7:
            out["rebound"] = np.where(
                out["correction"] & np.isfinite(ret) & np.isfinite(lows).all(axis=1),
                (ret >= 0.05) & (lows.min(axis=1) > 0.95 * opens[:, 0]),
                np.nan,
            )
    out.update(adjusted=adj, history=ok)
    return pd.DataFrame(out)


def panel():
    v = prev.inputs()
    cal = pd.DatetimeIndex(pd.read_parquet(E9 / "benchmark.parquet", columns=["date"]).date)
    splits = pd.read_csv(prev.data.SPLITS).drop_duplicates(["symbol", "event_ex_date"])
    results = []
    for item in json.loads((E9 / "panel.json").read_bytes()):
        b = pd.read_parquet(E9 / f"bars/{item['number']}.parquet")
        z = v[v.symbol.isin(b.symbol.unique())]
        if z.empty:
            continue
        names = z.symbol.unique()
        g = b.set_index(["symbol", "date"]).reindex(pd.MultiIndex.from_product([names, cal]))
        factor = g.adj_close.fillna(g.close) / g.close
        op, lo, c = [g[k] * factor for k in ("open", "low", "close")]
        good = g.is_filled.eq(0) & g.volume.gt(0) & lo.gt(0) & lo.le(op) & lo.le(c)
        split = np.ones(len(g))
        for row in splits[splits.symbol.isin(names)].itertuples():
            key = (row.symbol, pd.Timestamp(row.event_ex_date))
            if key in g.index:
                t = g.index.get_loc(key)
                if abs(op.iat[t] / c.iat[t - 1] * row.split_ratio - 1) < 0.15:
                    split[t] = row.split_ratio
        scale = split.reshape(len(names), -1).cumprod(axis=1).ravel()
        i = cal.get_indexer(z.date)
        j = pd.Index(names).get_indexer(z.symbol)
        if i.min() < 34 or j.min() < 0:
            raise ValueError("Missing signal")
        pos = i + len(cal) * j

        def window(s, offsets, i=i, pos=pos, good=good, scale=scale):
            w = i[:, None] + offsets
            a = (s.where(good).to_numpy() * scale)[pos[:, None] + np.minimum(offsets, len(cal) - 1 - i[:, None])]
            return np.where(w < len(cal), a, np.nan)

        opens = window(op, np.arange(1, 17))
        lows = window(lo, np.arange(1, 8))
        r = labels(window(c, np.arange(-34, 1)), opens, lows)
        # Discard targets spanning missing sessions or incompatible data vintages.
        consistent = good.copy()
        for col in ("instrument_id", "data_source", "data_adjustment"):
            consistent &= g[col].notna() & g[col].eq(g[col].shift())
        full = consistent.rolling(16, min_periods=16).sum().to_numpy()[pos + np.minimum(16, len(cal) - 1 - i)] == 16
        complete = full & (i + 16 < len(cal)) & np.isfinite(opens).all(axis=1)
        r.loc[~complete, ["up3", "up7", "up15", "adjusted", "rebound"]] = np.nan
        r["known"] = pd.Series(cal[np.minimum(i + 16, len(cal) - 1)]).where(complete)
        r.index = z.index
        results.append(r)
    extra = pd.concat(results, verify_integrity=True).sort_index()
    if not v.index.equals(extra.index):
        raise ValueError("Missing history")
    v = v.join(extra)
    v["valid"] = v.valid & v.history
    return v


def split(v, year):
    cutoff = pd.Timestamp(year, 1, 1)
    train = v.valid & v.known.lt(cutoff) & v.net.notna() & v.date.lt(cutoff)
    test = v.date.dt.year.eq(year)
    return train, test


def relative_score(frame, dates):
    """Sum exact half-ranks first. Dividing each term can break true ties."""
    ranks = frame.groupby(dates).rank(method="average")
    if not ranks.notna().eq(ranks.iloc[:, 0].notna(), axis=0).all().all():
        raise ValueError("Different ranking populations")
    n = ranks.iloc[:, 0].groupby(dates).transform("count")
    return ranks.sum(axis=1, skipna=False) / (n * len(frame.columns))


def combine(z):
    result = z.copy()
    result["individual"] = z.long_probability.where(z.valid)
    for label, arm in [("now", "today"), ("path", "e24")]:

        def pred(k, prefix=label):
            return z[prefix + "_" + k]

        direction = sum(w * pred(f"up{h}") for h, w in HORIZONS.items())
        excess = (pred("rebound") - z.prior_rebound).where(z.correction, 0).where(z.valid)
        frame = pd.DataFrame(
            {
                "direction": direction,
                "risk_adjusted": pred("adjusted"),
                "safety": 1 - pred("stop3"),
                "large": pred("large"),
                "rebound": excess,
            }
        )
        result[arm] = relative_score(frame, z.date)
        if label == "path":
            result["seven"] = pred("up7")
            result[["direction", "risk_adjusted", "safety"]] = frame[["direction", "risk_adjusted", "safety"]]
    return result


def calculate():
    seal()
    v = panel()
    records = []
    outputs = []
    for year in YEARS:
        train, test = split(v, year)
        z = v.loc[
            test, ["date", "symbol", "selected", "valid", "known", "net", "correction", "long_probability", *TARGETS]
        ].copy()
        z["prior_rebound"] = v.rebound[train].mean()
        for label, cols in FEATURES.items():
            a = v.loc[train, cols].to_numpy(dtype=np.float32)
            b = v.loc[test, cols].to_numpy(dtype=np.float32)
            for target in TARGETS:
                y = v.loc[train, target]
                use = y.notna()
                if target == "rebound":
                    assert use.equals(v.loc[train, "correction"])
                elif not use.all():
                    raise ValueError(target)
                cls = lgb.LGBMRegressor if target == "adjusted" else lgb.LGBMClassifier
                model = cls(**hist.OPTIONS).fit(a[use.to_numpy()], y[use]).booster_
                model.save_model(str(OUT / f"{year}_{label}_{target}.txt"))
                z[label + "_" + target] = np.where(z.valid, model.predict(b, num_threads=5), np.nan)
                records.append(
                    {
                        "year": year,
                        "model": label,
                        "target": target,
                        "features": len(cols),
                        "train": use.sum(),
                        "known": v.known.loc[y.index[use]].max(),
                        "symbols": v.symbol.loc[y.index[use]].nunique(),
                        "prior": y[use].mean(),
                        "scored": z.valid.sum(),
                    }
                )
        outputs.append(z)
        print(year, train.sum(), len(z), flush=True)
    table = pd.concat(outputs, ignore_index=True)
    combine(table).to_parquet(OUT / "candidates.parquet", index=False)
    selected = combine(table[table.selected].copy()).reset_index(drop=True)
    selected.to_parquet(OUT / "scores.parquet", index=False)
    pd.DataFrame(records).to_csv(DOC / "fits.csv", index=False)
    return selected
