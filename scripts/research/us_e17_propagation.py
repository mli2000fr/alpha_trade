"""E17. Loss propagation across cohorts and within a fixed cohort."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.research import us_e16_collectif as prev
from scripts.research.us_e11_early import audit, data, digest, marks

DOC = Path("doc/backtesting/us_e17_propagation_20261223")
OUT = data.RESEARCH / "us_e17_propagation/20261223-v1"

SERIES = [f"{c}_{h}" for h in prev.HORIZONS for c in ("top_loss", "excess")]
SPEED = [f"{c}_{m}" for c in SERIES for m in ("speed", "accel")]
PATH = SPEED + [f"{c}_{m}" for c in SERIES for m in ("persistence", "turn")]
FIXED = [f"fixed_{h}_{m}" for h in (3, 5) for m in ("new", "recovered", "still")] + [
    "fixed_accel",
    "fixed_persistent",
    "fixed_turn",
]
MODELS = {
    arm: prev.MODELS["e16"] + cols
    for arm, cols in {"speed": SPEED, "paths": PATH, "fixed": FIXED, "e17": PATH + FIXED}.items()
}
ARMS = ["e11", "h3", "e16", *MODELS]


def seal():
    prev.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("features.csv", "equity.csv", "daily.csv", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E16 archive {name}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e17_portfolio.py"),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        audit.PANEL,
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E17 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def paths(frame):
    result = {}
    for col in SERIES:
        level = frame[col]
        ok = level.rolling(4).count().eq(4)
        delta = level.diff()
        prior = level.shift() - level.shift(3)
        result[col + "_speed"] = level.diff(3).where(ok)
        result[col + "_accel"] = (delta - delta.shift(2)).where(ok)
        result[col + "_persistence"] = np.sign(delta).rolling(3).mean().where(ok)
        result[col + "_turn"] = delta.where(delta * prior < 0, 0.0).where(ok)
    return pd.DataFrame(result)


def cohort(dates, net, index, h):
    """Match titles at all required marks before counting transitions. Publish only at t+h."""
    points = [1, 3] if h == 3 else [1, 3, 5]
    ok = np.isfinite(np.column_stack([net[k] for k in points])).all(axis=1)
    first, previous, now = (net[k] < 0 for k in [1, points[-2], h])
    prefix = f"fixed_{h}_"
    values = {prefix + "new": ~previous & now, prefix + "recovered": previous & ~now, prefix + "still": previous & now}
    if h == 5:
        values["fixed_persistent"] = first & previous & now
        values["first"] = first
    rows = pd.DataFrame(values, dtype=float)
    rows.loc[~ok, :] = np.nan
    by_date = rows.groupby(np.asarray(dates))
    enough = by_date.count().iloc[:, 0] >= 0.9 * by_date.size()
    stats = by_date.mean().loc[enough]
    if h == 5:
        old_change = stats.fixed_5_still + stats.fixed_5_recovered - stats.pop("first")
        new_change = stats.fixed_5_new - stats.fixed_5_recovered
        stats["fixed_accel"] = new_change - old_change
        stats["fixed_turn"] = new_change.where(old_change * new_change < 0, 0.0)
    return stats.reindex(index).shift(h)


def fixed_paths(panel, prices, index, prior):
    ranked = prev.groups(panel)
    grouped = ranked.groupby("date")
    if not grouped.size().reindex(index).eq(179).all():
        raise ValueError("Membership")
    t = prices.dates.get_indexer(index)
    if t.min() < 0 or not np.all(np.diff(t) == 1) or t.max() + 1 >= len(prices.dates):
        raise ValueError("Calendar gap")
    top = ranked[ranked.top]
    i = prices.dates.get_indexer(top.date)
    j = np.array([prices.cols[s] for s in top.symbol])
    net = {h: values[f"net{h}"] for h, values in marks(prices, i, j) if h in prev.HORIZONS}
    for h, values in net.items():
        obs = pd.Series(np.where(np.isfinite(values), values < 0, np.nan)).groupby(top.date.to_numpy())
        rate = obs.mean().where(obs.count() >= 0.9 * obs.size()).reindex(index).shift(h)
        np.testing.assert_allclose(rate, prior[f"top_loss_{h}"], atol=1e-12, rtol=0)
    return pd.concat([cohort(top.date, net, index, h) for h in (3, 5)], axis=1)


def predict(features, target):
    """Freeze model, imputation and risk cutoffs strictly before each test year."""
    output, fits = [], []
    for year in features.index.year.unique():
        if year < 2022:
            continue
        train = target.known.lt(pd.Timestamp(year, 1, 1)) & target.loss.notna()
        test = features.index.year == year
        y = target.loss[train]
        fold = pd.DataFrame({"base": y.mean()}, index=features.index[test])
        for name, cols in MODELS.items():
            x, z = features.loc[train, cols], features.loc[test, cols]
            median = x.median().fillna(0.0)
            scaler = StandardScaler()
            X = scaler.fit_transform(x.fillna(median))
            model = LogisticRegression(C=0.01, max_iter=1000, tol=1e-9).fit(X, y)
            cuts = np.quantile(model.predict_proba(X)[:, 1], [0.65, 0.90, 0.98])
            p = model.predict_proba(scaler.transform(z.fillna(median)))[:, 1]
            fold["p_" + name] = p
            fold[name] = np.where(
                z.notna().any(axis=1), np.choose(np.searchsorted(cuts, p, side="right"), [1, 0.85, 0.7, 0.5]), 1.0
            )
            fits.append(
                {
                    "year": int(year),
                    "model": name,
                    "train": len(y),
                    "last": str(y.index.max().date()),
                    "known": str(target.known[train].max().date()),
                    "base": y.mean(),
                    "cuts": cuts.tolist(),
                    "columns": cols,
                    "median": median.tolist(),
                    "mean": scaler.mean_.tolist(),
                    "scale": scaler.scale_.tolist(),
                    "weights": model.coef_[0].tolist(),
                    "bias": model.intercept_[0],
                }
            )
        output.append(fold)
    return pd.concat(output), fits


def calculate():
    seal()
    daily = pd.read_csv(prev.OUT / "daily.csv", index_col="date", parse_dates=["date", "known"])
    prior = pd.read_csv(prev.OUT / "features.csv", index_col="date", parse_dates=["date"])
    if not daily.index.equals(prior.index):
        raise ValueError("Changed dates")
    prices = data.Prices({s: pd.read_parquet(data.DATA / f"{s}.parquet") for s in ("open", "low", "close")})
    panel = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "oracle_rank", "long_probability"])
    fixed = fixed_paths(panel[panel.date.isin(daily.index)], prices, daily.index, prior)
    x = prior.join(paths(prior)).join(fixed)
    target = prev.prev.labels(daily.basket, prices.dates)
    np.testing.assert_allclose(target.loss, daily.loss)
    pd.testing.assert_series_equal(target.known, daily.known)
    preds, fits = predict(x, target)
    daily = daily.join(preds.drop(columns="base"))
    x.to_csv(OUT / "features.csv", index_label="date")
    daily.to_csv(OUT / "daily.csv", index_label="date")
    (DOC / "fits.json").write_text(json.dumps(fits, indent=2, allow_nan=False))
    return daily
