"""E59. Pre-open confidence built from sealed historical B29 cohorts and paths."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

DOC = Path("doc/backtesting/us_e59_confiance_20261227")
BASE = Path("artifacts/research")
OUT = BASE / "us_e59_confiance/20261227-v1"
CANDIDATES = BASE / "us_e15_fiabilite/20261223-v1/candidates.parquet"
COHORTS = DOC.parent / "us_e36_competence_20261226/cohorts.csv"
TRAJECTORY = DOC.parent / "us_e40_degradation_20261227/choices.csv"
PROPOSALS = DOC.parent / "us_e41_tailles_20261227/proposals.csv"
DAILY = BASE / "us_e10_suivi/20261223-v2/daily.csv"
KEY = ["date", "symbol"]
DIM = ["individual", "collective", "trajectory", "environment"]
HORIZONS = (3, 5, 10, 20)
SEED = 59027


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    sources = [
        (CANDIDATES, "us_e15_fiabilite_20261223"),
        (DAILY, "us_e10_suivi_20261223"),
        *((p, p.parent.name) for p in (COHORTS, TRAJECTORY, PROPOSALS)),
    ]
    for p, folder in sources:
        manifest = json.loads((DOC.parent / folder / "manifest.json").read_bytes())
        if digest(p) != {Path(k): v for k, v in manifest["hashes"].items()}[p]:
            raise ValueError(f"Different historical source: {p}")


def sizing(score):
    x = np.asarray(score, dtype=float)
    if not np.isfinite(x).all() or (x < 0).any() or (x > 100).any():
        raise ValueError("Invalid confidence")
    return np.searchsorted([20, 40, 60, 80], x, side="right") / 4


def scaled(x, unit):
    return 50 + 50 * np.tanh(x.fillna(0) / unit)


def individual(p, n, carry=0.25):
    v = p[f"version_n{n}"]
    t = p[f"ticker_n{n}"]
    if not (v.between(0, n) & t.between(v, n)).all():
        raise ValueError("Inconsistent version history")
    # Undo E15's 20 neutral observations before weighting prior versions.
    cur = -p[f"version_brier_diff{n}"] * (v + 20)
    total = -p[f"ticker_brier_diff{n}"] * (t + 20)
    return scaled((cur + carry * (total - cur)) / (20 + v + carry * (t - v)), 0.02)


def collective(raw):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Invalid session order")
    known = raw[["spread", "edge", "brier"]].shift(11)
    return scaled(known.rolling(10, min_periods=6).mean(), 0.01).mean(axis=1)


def closeness(values, dates, selected):
    result = pd.Series(50.0, index=selected.index)
    for year, ids in selected.groupby(selected.date.dt.year).groups.items():
        past = np.sort(values.loc[dates.dt.year < year].dropna().to_numpy())
        if not len(past):
            continue
        observed = values.loc[ids].dropna()
        rank = (np.searchsorted(past, observed, "left") + np.searchsorted(past, observed, "right")) / 2
        result.loc[observed.index] = 100 * (1 - rank / len(past))
    return result


def signals(data, raw, paths):
    p = data.loc[data.selected & data.date.dt.year.ge(2022)].copy()
    if not p.cal_end.lt(p.date).all() or p.version.isna().any():
        raise ValueError("Model not ready")
    p["environment"] = sum(closeness(data[k + "_distance"], data.date, p) for k in ("stock", "market")) / 2
    p["individual"] = (individual(p, 20) + individual(p, 60)) / 2
    p["new_only"] = (individual(p, 20, 0) + individual(p, 60, 0)) / 2
    p["collective"] = p.date.map(collective(raw))
    cols = [*KEY, "version", *[f"loss{n}" for n in HORIZONS]]
    p = p.merge(paths[cols], on=[*KEY, "version"], how="outer", validate="1:1", indicator=True)
    if not p["_merge"].eq("both").all():
        raise ValueError("Version or selection mismatch")
    p["trajectory"] = scaled(-p[[f"loss{n}" for n in HORIZONS]], 5).mean(axis=1)
    if not np.isfinite(p[DIM]).all().all():
        raise ValueError("Incomplete dimensions")
    p["confidence"] = p[DIM].mean(axis=1)
    p["factor"] = sizing(p.confidence)
    return p[
        [*KEY, "version", "long_probability", "version_n60", "ticker_n60", *DIM, "new_only", "confidence", "factor"]
    ]


def load():
    verify()
    raw = pd.read_csv(COHORTS, parse_dates=["date"], index_col="date", float_precision="round_trip")
    paths = pd.read_csv(TRAJECTORY, parse_dates=["date"], float_precision="round_trip")
    cols = [*KEY, "version", "selected", "cal_end", "long_probability", "stock_distance", "market_distance"]
    for prefix in ("ticker", "version"):
        cols.extend(f"{prefix}_{name}{n}" for name in ("n", "brier_diff") for n in (20, 60))
    data = pd.read_parquet(CANDIDATES, columns=cols)
    if not pd.DatetimeIndex(sorted(data.date.unique())).equals(raw.index):
        raise ValueError("Incomplete calendar")
    p = signals(data, raw, paths)
    OUT.mkdir(exist_ok=True, parents=True)
    p.to_csv(OUT / "signals.csv", index=False)
    return p, raw


def outcomes(p, raw):
    data = pd.read_parquet(CANDIDATES, columns=[*KEY, "available", "net", "prior", "version", "selected"])
    resolved = data.net.notna()
    # The final execution extends the signal calendar by one trading day.
    final = pd.read_csv(PROPOSALS, parse_dates=["entry"]).entry.max()
    calendar = raw.index.append(pd.DatetimeIndex([final]))
    if not np.array_equal(
        calendar.get_indexer(data.loc[resolved, "available"]), calendar.get_indexer(data.loc[resolved, "date"]) + 11
    ):
        raise ValueError("Maturity mismatch")
    x = p.merge(data[data.selected], on=[*KEY, "version"], validate="1:1", how="left")
    y = x.net.gt(0).astype(float).where(x.net.notna())
    x["skill"] = (x.prior - y) ** 2 - (x.long_probability - y) ** 2
    oracle = pd.read_csv(DAILY, parse_dates=["date"], index_col="date").oracle
    x["edge"] = x.net - x.date.map(oracle)
    x["win"] = y
    return x


def contrast(daily, block=40, repeats=2000):
    """Resample entire sessions jointly, including days with an empty group."""
    v = daily.to_numpy()
    rng = np.random.default_rng(SEED)
    gaps = []
    for _ in range(repeats):
        start = rng.integers(len(v), size=(len(v) + block - 1) // block)
        sample = v[((start[:, None] + np.arange(block)) % len(v)).ravel()[: len(v)]]
        if np.isfinite(sample).any(axis=0).all():
            gaps.append(np.diff(np.nanmean(sample, axis=0)).item())
    if not gaps:
        return (np.nan, np.nan)
    return np.quantile(gaps, [0.025, 0.975])


def diagnose(x, raw):
    dates = raw.index[raw.index.year >= 2022]
    stats = []
    for col in ["confidence", *DIM]:
        for metric in ("skill", "edge", "net", "win"):
            pair = pd.DataFrame(
                {
                    label: x[mask].groupby("date")[metric].mean()
                    for label, mask in (("low", x[col] < 40), ("high", x[col] >= 60))
                }
            ).reindex(dates)
            lo, hi = contrast(pair) if col == "confidence" else (np.nan, np.nan)
            stats.append(
                {
                    "component": col,
                    "metric": metric,
                    "low_days": pair.low.count(),
                    "high_days": pair.high.count(),
                    "low": pair.low.mean(),
                    "high": pair.high.mean(),
                    "gap": pair.high.mean() - pair.low.mean(),
                    "lo": lo,
                    "hi": hi,
                }
            )
    pd.DataFrame(stats).to_csv(DOC / "diagnostic.csv", index=False)
    d = x.groupby("date")[[*DIM, "confidence", "factor", "skill", "edge", "net"]].mean().reindex(dates)
    d["alert"] = d.confidence.lt(40).rolling(3).sum().eq(3)
    d["last_maturity"] = raw.index.to_series().shift(11).reindex(dates)
    d["spread"] = raw.spread
    ordered = x.sort_values(["date", "confidence", "symbol"])
    group = ordered.groupby("date")
    count = group.symbol.transform("size")
    rank = group.cumcount()
    complete = group.skill.transform("count").eq(count)
    for k in ("skill", "edge"):
        z = ordered[k]
        top = z[complete & (rank >= count - count // 4)].groupby(ordered.date).mean()
        bottom = z[complete & (rank < count // 4)].groupby(ordered.date).mean()
        d["within_" + k] = top - bottom
    d.to_csv(DOC / "daily.csv", index_label="date")
    d.drop(columns="last_maturity").groupby(d.index.strftime("%Y-%m")).mean().to_csv(DOC / "monthly.csv")
    x["cold"] = x.version_n60.eq(0)
    x["without_carry"] = x.confidence + (x.new_only - x.individual) / 4
    x["changed"] = sizing(x.without_carry) != x.factor
    x.groupby([x.date.dt.year, "cold"]).agg(
        rows=("confidence", "size"),
        different=("changed", "sum"),
        confidence=("confidence", "mean"),
        old_history=("ticker_n60", "mean"),
        skill=("skill", "mean"),
        edge=("edge", "mean"),
    ).to_csv(DOC / "versions.csv")
    x.groupby("factor").agg(
        rows=("confidence", "size"),
        resolved=("net", "count"),
        skill=("skill", "mean"),
        edge=("edge", "mean"),
        win=("win", "mean"),
        net=("net", "mean"),
    ).to_csv(DOC / "bands.csv")
    print(pd.DataFrame(stats).head(4).to_string(index=False), flush=True)


if __name__ == "__main__":
    p, raw = load()
    diagnose(outcomes(p, raw), raw)
