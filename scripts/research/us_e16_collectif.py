"""E16. Measure simultaneous losses across distinct LONG models at each close."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.research import us_e11_early as prev
from scripts.research.us_e11_early import audit, data, digest, marks

DOC = Path("doc/backtesting/us_e16_collectif_20261223")
OUT = data.RESEARCH / "us_e16_collectif/20261223-v1"
HORIZONS = (1, 3, 5)
METRICS = ["market_loss", "top_loss", "severe", "median", "excess", "inversion", "selected_loss"]


def columns(h):
    return [f"{c}_{h}{suffix}" for suffix in ("", "_mean3", "_change") for c in METRICS]


MODELS = {f"h{h}": columns(h) for h in HORIZONS}
MODELS["breadth"] = sum(MODELS.values(), [])
MODELS["e16"] = prev.MODELS["e11"] + MODELS["breadth"]
ARMS = ["e10", "mature", "e11", "rule", *MODELS]


def seal():
    prev.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("features.csv", "equity.csv", "daily.csv", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E11 archive {name}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e16_portfolio.py"),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        audit.PANEL,
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E16 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def groups(panel):
    if panel.duplicated(["date", "symbol"]).any():
        raise ValueError("Duplicate signal")
    ranked = panel.sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    ).reset_index(drop=True)
    g = ranked.groupby("date")
    n = g.long_probability.transform("count")
    pos = g.cumcount()
    ranked["top"] = (n >= 40) & (pos < n // 4)
    ranked["bottom"] = (n >= 40) & (pos >= n - n // 4) & (pos < n)
    return ranked


def measure(panel, net):
    x = pd.Series(net, index=panel.index)
    ret = x.where(np.isfinite(x))

    def summarize(mask):
        z = ret[mask]
        dates = panel.date[mask]
        g = z.groupby(dates)
        enough = g.count() >= 0.9 * g.size()
        loss = z.lt(0).where(z.notna()).groupby(dates).mean().where(enough)
        severe = z.le(-0.02).where(z.notna()).groupby(dates).mean().where(enough)
        return loss.astype(float), severe.astype(float), g.median().where(enough)

    market = summarize(panel.date.notna())[0]
    top, severe, median = summarize(panel.top)
    bottom = summarize(panel.bottom)[0]
    chosen = summarize(panel.selected)[0]
    return pd.concat([market, top, severe, median, top - market, top - bottom, chosen], axis=1, keys=METRICS)


def delayed(raw, index, h):
    observed = raw.reindex(index).shift(h).add_suffix(f"_{h}")
    short = observed.rolling(3, min_periods=3).mean()
    trend = short - observed.rolling(10, min_periods=8).mean()
    return pd.concat([observed, short.add_suffix("_mean3"), trend.add_suffix("_change")], axis=1)


def features(panel, prices, k):
    ranked = groups(panel)
    daily = ranked.groupby("date")
    if not daily.size().eq(179).all() or not daily.selected.sum().eq(k).all():
        raise ValueError("Membership")
    t = prices.dates.get_indexer(k.index)
    if t.min() < 0 or not np.all(np.diff(t) == 1) or t.max() + 1 >= len(prices.dates):
        raise ValueError("Calendar gap")
    i = prices.dates.get_indexer(ranked.date)
    j = np.array([prices.cols[s] for s in ranked.symbol])
    blocks = []
    for h, values in marks(prices, i, j):
        if h in HORIZONS:
            blocks.append(delayed(measure(ranked, values[f"net{h}"]), k.index, h))
    return pd.concat(blocks, axis=1)


def rule(x):
    votes = sum((x[f"top_loss_{h}"].ge(0.6) & x[f"excess_{h}"].ge(0.05)).astype(int) for h in HORIZONS)
    return np.where(votes >= 2, 0.7, 1.0)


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
    prices = data.Prices({s: pd.read_parquet(data.DATA / f"{s}.parquet") for s in ("open", "low", "close")})
    panel = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "selected", "oracle_rank", "long_probability"])
    fresh = features(panel[panel.date >= daily.index[0]], prices, daily.k)
    x = prior.join(fresh)
    if not x.index.equals(daily.index):
        raise ValueError("Different E11 calendar")
    target = prev.labels(daily.basket, prices.dates)
    np.testing.assert_allclose(target.loss, daily.loss)
    pd.testing.assert_series_equal(target.known, daily.known)
    preds, fits = predict(x, target)
    daily = daily.join(preds.drop(columns="base"))
    daily["rule"] = rule(fresh)
    x.to_csv(OUT / "features.csv", index_label="date")
    daily.to_csv(OUT / "daily.csv", index_label="date")
    (DOC / "fits.json").write_text(json.dumps(fits, indent=2, allow_nan=False))
    return daily
