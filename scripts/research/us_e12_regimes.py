"""E12. Market state known after the close, before any directional selection."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.research import us_e11_early as previous
from scripts.research.us_e9_panel import ROOT as E9
from scripts.research.us_e10_suivi import audit, data, digest

DOC = Path("doc/backtesting/us_e12_regimes_20261223")
OUT = data.RESEARCH / "us_e12_regimes/20261223-v1"
ETF = data.RESEARCH / "us_sector_residual_reversion/20261019-v1/etf-bars.parquet"
RANKING = audit.ARCHIVE / "rankings.parquet"
MARKET = ["above20", "above50", "rising", "dispersion", "corr20", "vol20", "spy20"]
ORACLE = ["top10", "contrast", "leaders"]
SECTORS = ["sector_disp", "rotation"]
LEVELS = MARKET + ORACLE + SECTORS


def trajectories(cols):
    return [*cols, *(f"{c}_d{lag}" for lag in (5, 10, 20) for c in cols)]


MODELS = {
    "market": trajectories(MARKET),
    "levels": LEVELS,
    "no_sector": trajectories(MARKET + ORACLE),
    "inversion": trajectories(LEVELS),
    "e12": trajectories(LEVELS),
}


def seal():
    prior = json.loads((previous.DOC / "manifest.json").read_bytes())["hashes"]
    for file in [previous.OUT / name for name in ("daily.csv", "equity.csv", "protocol.json")]:
        if digest(file) != prior[file.as_posix()]:
            raise ValueError(f"Changed E11 archive {file}")
    previous.seal()
    files = [
        DOC / "protocole.md",
        Path(__file__),
        Path(__file__).with_name("us_e12_portfolio.py"),
        previous.DOC / "manifest.json",
        previous.OUT / "protocol.json",
        E9 / "benchmark.parquet",
        ETF,
        *sorted((E9 / "bars").glob("*.parquet")),
    ]
    hashes = {file.resolve().relative_to(audit.ROOT).as_posix(): digest(file) for file in files}
    OUT.mkdir(exist_ok=True, parents=True)
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E12 sources or protocol")
    else:
        with file.open("x", encoding="utf-8") as stream:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, stream, indent=2)


def mean_correlation(returns, window=20, minimum=2):
    """Mean of off-diagonal correlations from the sum of unit-length demeaned vectors."""
    a = returns.to_numpy()
    values = np.full(len(a), np.nan)
    for i in range(window, len(a) + 1):
        block = a[i - window : i]
        b = block[:, np.isfinite(block).all(axis=0)]
        b = b - b.mean(axis=0)
        norm = np.sqrt((b * b).sum(axis=0))
        ok = norm > 1e-12
        n = ok.sum()
        if n >= minimum:
            total = (b[:, ok] / norm[ok]).sum(axis=1)
            values[i - 1] = (total @ total - n) / (n * (n - 1))
    return pd.Series(values, index=returns.index)


def market_state(r, spy, minimum=2):
    price = (1 + r.fillna(0)).cumprod()
    result = pd.DataFrame(index=r.index)
    for length in (20, 50):
        ma = price.rolling(length).mean()
        good = r.rolling(length - 1).count().eq(length - 1)
        result[f"above{length}"] = (
            price.gt(ma).astype(float).where(good).mean(axis=1).where(good.sum(axis=1) >= minimum)
        )
    valid = r.count(axis=1) >= minimum
    result["rising"] = r.gt(0).astype(float).where(r.notna()).mean(axis=1).where(valid)
    result["dispersion"] = r.std(axis=1).where(valid)
    result["corr20"] = mean_correlation(r, minimum=minimum)
    result["vol20"] = spy.pct_change(fill_method=None).rolling(20).std()
    result["spy20"] = spy.pct_change(20, fill_method=None)
    return result


def sector_state(close):
    ret = close.pct_change(20, fill_method=None).where(close.rolling(21).count().eq(21))
    valid = ret.notna().all(axis=1)
    leaders = ret.rank(axis=1, ascending=False, method="first").le(3)
    new = (leaders & ~leaders.shift(5, fill_value=False)).sum(axis=1) / 3
    return pd.DataFrame(
        {"sector_disp": ret.std(axis=1).where(valid), "rotation": new.where(valid & valid.shift(5, fill_value=False))}
    )


def oracle_state(rank, r, spy):
    if not rank.model_available_date.lt(rank.date).all() or rank.duplicated(["date", "symbol"]).any():
        raise ValueError("Unreleased Oracle or duplicates")
    g = rank.groupby("date")
    if not g.size().eq(179).all() or not g.oracle_rank.nunique().eq(179).all():
        raise ValueError("Oracle ranks")
    top = rank[rank.oracle_rank <= 10]
    mean = top.groupby("date").proba_extreme.mean()
    member = top.pivot(index="date", columns="symbol", values="oracle_rank").notna()
    prior = member.reindex(index=r.index, columns=r.columns, fill_value=False).shift(1, fill_value=False)
    extra = r.where(prior).mean(axis=1).where(r.where(prior).count(axis=1) == 10) - spy.pct_change(fill_method=None)
    return pd.DataFrame({"top10": mean, "contrast": mean - g.proba_extreme.mean(), "leaders": extra})


def inputs(dates):
    benchmark = pd.read_parquet(E9 / "benchmark.parquet").set_index("date").loc["2020":]
    spy = benchmark.close.where(benchmark.is_filled.eq(0))
    if not spy.loc[dates.min() : dates.max()].index.equals(dates) or spy.isna().any():
        raise ValueError("Incomplete market calendar")
    parts = []
    for path in sorted((E9 / "bars").glob("*.parquet")):
        bars = pd.read_parquet(
            path, columns=["date", "symbol", "open", "close", "is_filled"], filters=[("date", ">=", spy.index.min())]
        )
        bars = bars[bars.is_filled.eq(0) & bars.close.gt(0)]
        close = bars.pivot(index="date", columns="symbol", values="close").reindex(spy.index)
        op = bars.pivot(index="date", columns="symbol", values="open").reindex(spy.index)
        ratio = close.pct_change(fill_method=None) + 1
        for row in pd.read_csv(data.SPLITS).drop_duplicates(["symbol", "event_ex_date"]).itertuples():
            d, s = pd.Timestamp(row.event_ex_date), row.symbol
            if (
                s in close
                and d in close.index
                and abs(op.at[d, s] * row.split_ratio / close[s].shift().at[d] - 1) < 0.15
            ):
                ratio.at[d, s] *= row.split_ratio
        parts.append(ratio - 1)
    raw = pd.concat(parts, axis=1, verify_integrity=True)
    if raw.shape[1] != 1790:
        raise ValueError("Market coverage")
    r = raw.where(raw.abs() < 0.8).clip(-0.3, 0.3)
    rank = pd.read_parquet(
        RANKING,
        columns=["date", "symbol", "model_available_date", "oracle_rank", "proba_extreme"],
        filters=[("oracle_rank", "<=", 179)],
    )
    if not set(rank.symbol) <= set(r.columns):
        raise ValueError("Missing Oracle tickers")
    etf = pd.read_parquet(ETF)
    close = etf[etf.is_filled.eq(0)].pivot(index="date", columns="symbol", values="close").reindex(spy.index)
    if close.shape[1] != 11 or close.pct_change(fill_method=None).abs().ge(0.2).any().any():
        raise ValueError("Invalid sector data")
    state = market_state(r, spy, minimum=500).join(oracle_state(rank, r, spy)).join(sector_state(close))
    x = pd.concat([state, *(state.diff(lag).add_suffix(f"_d{lag}") for lag in (5, 10, 20))], axis=1).loc[dates]
    x.to_csv(OUT / "features.csv", index_label="date")
    pd.DataFrame(
        {
            "stocks": r.count(axis=1),
            "outliers": raw.abs().ge(0.8).sum(axis=1),
            "capped": r.abs().eq(0.3).sum(axis=1),
            "etfs": close.count(axis=1),
        }
    ).loc[dates].to_csv(OUT / "coverage.csv")
    return x, spy.index


def targets(v, calendar):
    common = v.basket.notna() & v.vs_oracle.notna()
    net = previous.labels(v.basket.where(common), calendar)
    rel = previous.labels(v.vs_oracle.where(common), calendar)
    slope = previous.labels(v.spread, calendar)
    return pd.DataFrame(
        {
            "known": net.known,
            "event": net.loss * rel.loss,
            "inverted": slope.loss,
            "future_net": net.forward,
            "future_edge": rel.forward,
            "future_spread": slope.forward,
        }
    )


def predict(features, target):
    output, fits = [], []
    for year in features.index.year.unique():
        if year < 2022:
            continue
        test = features.index.year == year
        fold = pd.DataFrame(index=features.index[test])
        for name, cols in MODELS.items():
            label = "inverted" if name == "inversion" else "event"
            train = target.known.lt(pd.Timestamp(year, 1, 1)) & target[label].notna()
            y = target.loc[train, label]
            fold["base_" + label] = y.mean()
            x = features.loc[train, cols]
            x = x.loc[:, x.count() >= 100]
            z = features.loc[test, x.columns]
            median = x.median()
            scale = StandardScaler()
            values = scale.fit_transform(x.fillna(median)).clip(-4, 4)
            model = LogisticRegression(C=0.01, tol=1e-9, max_iter=1000).fit(values, y)
            cuts = np.quantile(model.predict_proba(values)[:, 1], [0.65, 0.90, 0.98])
            p = model.predict_proba(scale.transform(z.fillna(median)).clip(-4, 4))[:, 1]
            fold["p_" + name] = p
            fold[name] = np.where(
                z.notna().any(axis=1), np.choose(np.searchsorted(cuts, p, side="right"), [1, 0.85, 0.7, 0.5]), 1.0
            )
            fits.append(
                {
                    "year": int(year),
                    "arm": name,
                    "label": label,
                    "train": len(y),
                    "known": str(target.known[train].max().date()),
                    "last": str(y.index.max().date()),
                    "mean": scale.mean_.tolist(),
                    "scale": scale.scale_.tolist(),
                    "median": median.tolist(),
                    "columns": x.columns.tolist(),
                    "base": y.mean(),
                    "cuts": cuts.tolist(),
                    "weights": model.coef_[0].tolist(),
                    "bias": model.intercept_[0],
                }
            )
        output.append(fold)
    return pd.concat(output), fits


def calculate():
    seal()
    v = pd.read_csv(previous.PREV / "daily.csv", index_col="date", parse_dates=["date"])
    past = pd.read_csv(previous.OUT / "daily.csv", index_col="date", parse_dates=["date"])
    if not v.index.equals(past.index):
        raise ValueError("Different E10 and E11 dates")
    x, calendar = inputs(v.index)
    target = targets(v, calendar)
    preds, fits = predict(x, target)
    (DOC / "fits.json").write_text(json.dumps(fits, indent=2, allow_nan=False))
    result = (
        v[["k", "wins", "basket", "vs_oracle", "spread", "big"]].join(past[["e10", "e11"]]).join(target).join(preds)
    )
    result.to_csv(OUT / "daily.csv", index_label="date")
    return result, x
