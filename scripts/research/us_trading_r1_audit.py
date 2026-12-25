"""Descriptive price-only check of Trading-R1 appendix S1 on archived B29 entries.
No language model inference. No future-derived thresholds, training or trading.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import Prices
from scripts.research import us_e22_sorties as study
from scripts.research.us_e1_inputs import digest

DOC = Path("doc/backtesting/us_trading_r1_20261223")
TICKERS = ["NVDA", "AAPL", "MSFT", "AMZN", "META", "SPY"]
CATEGORIES = ["strong_sell", "sell", "hold", "buy", "strong_buy"]


def score(price):
    ema = price.ewm(span=3).mean()
    total = 0.0
    for lag, weight in [(3, 0.3), (7, 0.5), (15, 0.2)]:
        change = ema.pct_change(lag, fill_method=None)
        sigma = change.rolling(20).std()
        total = total + weight * change / sigma.where(sigma > 0)
    # Never carry a stale observation into a window containing missing prices.
    return total.where(price.rolling(35).count().eq(35))


def classify(x):
    past = x.shift(1).rolling(252, min_periods=126)
    limits = [past.quantile(q) for q in (0.03, 0.15, 0.53, 0.85)]
    return sum(x.ge(t).astype(int) for t in limits).where(limits[0].notna() & x.notna())


def summary(g):
    return {
        "n": len(g),
        "symbols": g.symbol.nunique(),
        "stop_rate": g.reason.str.startswith("STOP").mean(),
        "up15_rate": g.net.ge(0.15).mean(),
        "positive_rate": g.net.gt(0).mean(),
        "mean_net": g.net.mean(),
        "median_net": g.net.median(),
        "sum_pnl": g.pnl.sum(),
    }


def main():
    archive = study.OUT
    files = [archive / name for name in ("orders.csv", "matched.csv")]
    hashes = json.loads((study.DOC / "manifest.json").read_bytes())["hashes"]
    for path in files:
        assert digest(path) == hashes[path.as_posix()]
    buys = pd.read_csv(files[0]).query("mode=='account' and arm=='reference' and bp==8 and reason=='OPEN'")[
        ["day", "symbol"]
    ]
    buys = buys.rename(columns={"day": "entry"}).reset_index(drop=True)
    closed = pd.read_csv(files[1]).query("arm=='reference' and bp==8")
    fields = ["open", "low", "close"]
    paths = [study.prev.data.DATA / f"{name}.parquet" for name in fields]
    px = Prices({name: pd.read_parquet(path) for name, path in zip(fields, paths, strict=True)})
    names = sorted(buys.symbol.unique())
    cols = [px.cols[s] for s in names]
    series = pd.DataFrame(px.close[:, cols] * np.cumprod(px.split[:, cols], axis=0), index=px.dates, columns=names)
    x = score(series)
    group = classify(x)
    k = px.dates.get_indexer(pd.to_datetime(buys.entry)) - 1
    j = series.columns.get_indexer(buys.symbol)
    assert min(k) >= 0 and min(j) >= 0
    buys["signal"] = series.index[k]
    buys["score"] = x.to_numpy()[k, j]
    buys["category"] = pd.Series(group.to_numpy()[k, j]).map(dict(enumerate(CATEGORIES))).fillna("unavailable")
    # Check that cutting off future observations cannot change existing classifications.
    for year in range(2022, 2026):
        short = score(series.loc[: str(year)])
        pd.testing.assert_frame_equal(short, x.loc[: str(year)])
        pd.testing.assert_frame_equal(classify(short), group.loc[: str(year)])
    z = buys.merge(closed, on=["symbol", "entry"], how="left", validate="1:1")
    assert z.net.notna().sum() == len(closed) and z.category.notna().all()
    z["published_asset"] = z.symbol.isin(TICKERS)
    z["published_window"] = z.entry.between("2024-06-01", "2024-08-31")
    DOC.mkdir(parents=True, exist_ok=True)
    z.to_csv(DOC / "entries.csv", index=False)
    rows = []
    for label, q in [
        ("all", z),
        *z.groupby(z.entry.str[:4]),
        ("decline", z[z.entry.between("2024-11-28", "2025-04-08")]),
    ]:
        v = q[q.net.notna()]
        for name, sub in [
            ("all", v),
            *v.groupby("category"),
            ("negative", v[v.category.isin(CATEGORIES[:2])]),
            ("positive", v[v.category.isin(CATEGORIES[-2:])]),
        ]:
            rows.append({"period": label, "category": name, **summary(sub)})
    report = pd.DataFrame(rows)
    report.to_csv(DOC / "results.csv", index=False)
    files.extend(
        [
            *paths,
            study.prev.data.SPLITS,
            Path("backtesting/winner_pilot_data.py"),
            Path(__file__),
            DOC / "entries.csv",
            DOC / "results.csv",
        ]
    )
    (DOC / "checks.json").write_text(
        json.dumps({f.resolve().relative_to(study.prev.audit.ROOT).as_posix(): digest(f) for f in files}, indent=2)
    )
    print(pd.crosstab(z.published_window, z.published_asset))
    print(report.query("period=='all' or category in ['positive','negative']").round(5).to_string(index=False))


if __name__ == "__main__":
    main()
