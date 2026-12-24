"""E11. Estimate risk on the next five decision dates using only information at the close."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.research.us_e10_suivi import DOC as PREV_DOC
from scripts.research.us_e10_suivi import FEE, METRICS, audit, data, digest, monitor
from scripts.research.us_e10_suivi import OUT as PREV

DOC = Path("doc/backtesting/us_e11_early_20261223")
OUT = data.RESEARCH / "us_e11_early/20261223-v1"
FAST = ["gap1", "net1", "stop2", "win2", "net3", "change3", "persistent3"]
OPEN = FAST + ["net5", "oracle_diff5", "spy_diff5", "net10", "stop10"]
CLOSED = ["mature_" + col for col in METRICS]
MODELS = {"fast": FAST, "open_only": OPEN, "mature": CLOSED, "e11": OPEN + CLOSED}


def seal():
    prior = json.loads((PREV_DOC / "manifest.json").read_bytes())["hashes"]
    for file in [PREV / "daily.csv", PREV / "equity.csv", PREV / "protocol.json", PREV_DOC / "episodes.csv"]:
        if digest(file) != prior[str(file).replace("/", chr(92))]:
            raise ValueError(f"Changed E10 output {file}")
    paths = json.loads((PREV / "protocol.json").read_bytes())["hashes"]
    for name, expected in paths.items():
        if digest(Path(name)) != expected:
            raise ValueError(f"Changed historical source {name}")
    files = [
        DOC / "protocole.md",
        Path(__file__),
        Path(__file__).with_name("us_e11_portfolio.py"),
        PREV_DOC / "manifest.json",
    ]
    paths.update({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files})
    OUT.mkdir(parents=True, exist_ok=True)
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != paths:
            raise ValueError("Changed E11 protocol")
    else:
        with file.open("x", encoding="utf-8") as stream:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": paths}, stream, indent=2)


def marks(prices, i, j):
    """Emit cohort marks at actual observation time. No terminal eligibility field."""
    entry = prices.open[i + 1, j]
    stop = entry * 0.95
    valid = np.isfinite(entry) & (entry > 0)
    sold = np.zeros(len(i), bool)
    exit_price = np.full(len(i), np.nan)
    units = np.ones(len(i))
    previous = prices.close[i, j]
    gap = entry * prices.split[i + 1, j] / np.where(previous > 0, previous, np.nan) - 1
    for h in range(1, 11):
        # Mask the unfinished right edge without dropping these recent cohorts at earlier horizons.
        observed = i + h < len(prices.dates)
        t = np.minimum(i + h, len(prices.dates) - 1)
        if h > 1:
            units *= prices.split[t, j]
        op, low, close = (a[t, j] * units for a in (prices.open, prices.low, prices.close))
        valid &= observed & (sold | (np.isfinite(op + low) & (low > 0) & (low <= op)))
        hit = valid & ~sold & (low <= stop)
        exit_price[hit] = np.minimum(op, stop)[hit]
        sold |= hit
        px = np.where(sold, exit_price, close)
        net = np.where(valid & (px > 0) & np.isfinite(px), px / entry * (1 - FEE) / (1 + FEE) - 1, np.nan)
        if h == 1:
            initial = net
            yield h, {"gap1": np.where(valid, gap, np.nan), "net1": net}
        elif h == 2:
            yield h, {"stop2": np.where(valid, sold, np.nan), "win2": np.where(np.isfinite(net), net > 0, np.nan)}
        elif h == 3:
            yield (
                h,
                {
                    "net3": net,
                    "change3": net - initial,
                    "persistent3": np.where(np.isfinite(initial + net), (initial < 0) & (net < 0), np.nan),
                },
            )
        elif h == 5:
            yield h, {"net5": net}
        elif h == 10:
            yield h, {"net10": net, "stop10": np.where(valid, sold, np.nan)}


def snapshots(panel, prices, k):
    dates = k.index
    if not prices.dates[(prices.dates >= dates[0]) & (prices.dates <= dates[-1])].equals(dates):
        raise ValueError("Missing signal session")
    i = prices.dates.get_indexer(panel.date)
    j = np.array([prices.cols[s] for s in panel.symbol])
    if i.min() < 0 or i.max() + 1 >= len(prices.dates):
        raise ValueError("Missing entry date")
    groups = panel.groupby("date")
    if not groups.size().eq(179).all() or panel.duplicated(["date", "symbol"]).any():
        raise ValueError("Oracle membership")
    np.testing.assert_array_equal(groups.selected.sum().reindex(dates), k)
    result = []
    for h, values in marks(prices, i, j):
        raw = pd.DataFrame(values, index=panel.index)
        chosen = raw[panel.selected].groupby(panel.date)
        part = chosen.mean().where(chosen.count().eq(k, axis=0)).reindex(dates)
        if h == 5:
            oracle = raw.net5.groupby(panel.date)
            part["oracle_diff5"] = part.net5 - oracle.mean().where(oracle.count() >= 162)
            spy = prices.cols["SPY"]
            idx = prices.dates.get_indexer(dates[:-5])
            units = np.prod([prices.split[idx + n, spy] for n in range(2, 6)], axis=0)
            benchmark = prices.close[idx + 5, spy] * units / prices.open[idx + 1, spy] * (1 - FEE) / (1 + FEE) - 1
            part["spy_diff5"] = part.net5 - pd.Series(benchmark, index=dates[:-5])
        result.append(part.shift(h))
    return pd.concat(result, axis=1)


def labels(basket, calendar):
    idx = calendar.get_indexer(basket.index)
    if idx.min() < 0 or not np.all(np.diff(idx) == 1):
        raise ValueError("Non-contiguous signal grid")
    available = pd.Series(calendar, index=calendar).shift(-15).reindex(basket.index)
    value = basket.rolling(5, min_periods=3).mean().shift(-4).where(available.notna())
    return pd.DataFrame({"known": available, "forward": value, "loss": value.lt(0).astype(float).where(value.notna())})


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
    daily = pd.read_csv(PREV / "daily.csv", index_col="date", parse_dates=["date"])
    watch = monitor(daily)
    np.testing.assert_allclose(watch.factor, daily.factor)
    prices = data.Prices({s: pd.read_parquet(data.DATA / f"{s}.parquet") for s in ("open", "low", "close")})
    panel = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "selected"])
    early = snapshots(panel[panel.date >= daily.index[0]], prices, daily.k)
    features = early.join(watch[CLOSED])
    features.to_csv(OUT / "features.csv", index_label="date")
    target = labels(daily.basket, prices.dates)
    preds, fits = predict(features, target)
    (DOC / "fits.json").write_text(json.dumps(fits, indent=2, allow_nan=False))
    result = daily[["basket", "vs_oracle", "k", "big"]].join(target).join(preds)
    result["e10"] = watch.factor
    result.to_csv(OUT / "daily.csv", index_label="date")
    print("Nonmissing features", features.loc["2022":].count().to_dict(), flush=True)
    return result
