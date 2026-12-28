"""E60. Rebuild historical, close-of-session ranking regimes before any portfolio replay."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import DATA, Prices
from scripts.research import us_e59_confiance as prev

DOC = Path("doc/backtesting/us_e60_regimes_20261227")
OUT = prev.BASE / "us_e60_regimes/20261227-v1"
PANEL = prev.BASE / "us_e3_tails/20261222-v2/panel.parquet"
MODES = ("usual", "gradual", "oracle", "reverse")
REGIMES = ("normal", "degraded", "inverted")
SEED = 60023
FEE = (8, 18)


def market():
    prev.verify()
    files = [(PANEL, "us_e7_calibration/20261223-v1", "sha256")]
    files.extend((DATA / (k + ".parquet"), "us_e10_suivi/20261223-v2", "hashes") for k in ("open", "low", "close"))
    for file, folder, key in files:
        hashes = json.loads((prev.BASE / folder / "protocol.json").read_bytes())[key]
        if prev.digest(file) != {Path(k): v for k, v in hashes.items()}[file]:
            raise ValueError(f"Market archive changed {file}")
    return Prices({k: pd.read_parquet(DATA / (k + ".parquet")) for k in ("open", "low", "close")})


def fast_spread(rows, prices, n):
    """Lag the mark to the close it becomes observable. No future membership filter."""
    i = prices.dates.get_indexer(rows.date)
    j = np.array([prices.cols[s] for s in rows.symbol])
    if (i < 0).any():
        raise ValueError("Missing signal date")
    valid = i + n < len(prices.dates)
    i, j = i[valid], j[valid]
    base = prices.open[i + 1, j]
    last = base
    ok = np.isfinite(base) & (base > 0)
    for k in range(1, n + 1):
        mark = prices.close[i + k, j]
        gap = prices.open[i + k, j] / last
        ok &= (np.abs(gap - 1) <= 0.45) & (np.abs(mark / last - 1) <= 0.45) & (mark > 0) & (prices.split[i + k, j] == 1)
        last = mark
    z = pd.DataFrame(
        {
            "date": prices.dates[i + n],
            "side": rows.side.to_numpy()[valid],
            "value": np.where(ok, last / base - 1, np.nan),
        }
    )
    g = z.groupby(["date", "side"]).value
    means = g.mean().where(g.count() == 10).unstack()
    return means.top - means.bottom


def classify(evidence):
    enough = evidence.notna().sum(axis=1) >= 2
    pos = evidence.gt(0.005).sum(axis=1)
    neg = evidence.lt(-0.005).sum(axis=1)
    persistent = neg.ge(2).rolling(3).sum().eq(3)
    return pd.Series(
        np.select([~enough | pos.ge(2), persistent], ["normal", "inverted"], "degraded"), index=evidence.index
    )


def monitor(raw, fast1, fast3):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Session order")
    x = pd.DataFrame(index=raw.index)
    x["slow"] = raw.spread.shift(11).rolling(10, min_periods=6).mean()
    for n, s in ((1, fast1), (3, fast3)):
        x[f"fast{n}"] = s.reindex(x.index).rolling(5, min_periods=3).mean()
    x["regime"] = classify(x)
    x["last_slow"] = x.index.to_series().shift(11)
    x["first"] = x.regime.ne(x.regime.shift())
    return x


def diagnose(d, raw):
    d = d.copy()
    d["spread"] = raw.spread
    d["next10"] = raw.spread.rolling(10).mean().shift(-9)
    d["edge10"] = raw.edge.rolling(10).mean().shift(-9)
    d.to_csv(DOC / "daily.csv", index_label="date")
    blocks = []
    for year in ["all", *d.index.year.unique()]:
        x = d if year == "all" else d[d.index.year == year]
        for group, y in (("all", x), ("first", x[x["first"]])):
            for regime in REGIMES:
                v = y[y.regime.eq(regime)]
                blocks.append(
                    {
                        "year": year,
                        "group": group,
                        "regime": regime,
                        "sessions": len(v),
                        "valid": v.next10.count(),
                        "negative": v.next10.lt(0).sum(),
                        "mean": v.next10.mean(),
                        "edge": v.edge10.mean(),
                    }
                )
    pd.DataFrame(blocks).to_csv(DOC / "detection.csv", index=False)
    monthly = pd.crosstab(d.index.strftime("%Y-%m"), d.regime)
    monthly["spread"] = d.spread.groupby(d.index.strftime("%Y-%m")).mean()
    monthly.to_csv(DOC / "months.csv")
    pair = pd.DataFrame({r: d.next10.where(d.regime.eq(r)) for r in ("normal", "inverted")})
    lo, hi = prev.contrast(pair)
    result = {
        "gap": pair.inverted.mean() - pair.normal.mean(),
        "lo": lo,
        "hi": hi,
        "valid": int(pair.inverted.count()),
        "episodes": int(pair.inverted[d["first"]].count()),
    }
    result["passed"] = bool(hi < 0 and result["valid"] >= 30 and result["episodes"] >= 10)
    (DOC / "detection.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(result, flush=True)


def order(oracle_ranks, regime, usual, oracle, long_rank, reverse):
    if regime == "normal":
        return dict.fromkeys(MODES, usual)
    k = len(usual)
    alpha = 0.5 if regime == "degraded" else 0.75
    if len(long_rank) < k:
        raise ValueError("Insufficient LONG pool")
    blended = sorted(
        long_rank, key=lambda s: ((1 - alpha) * long_rank[s] + alpha * oracle_ranks[s], oracle_ranks[s], s)
    )[:k]
    return {
        "usual": usual,
        "gradual": blended,
        "oracle": oracle[:k],
        "reverse": reverse if regime == "inverted" else usual,
    }


def strategies(g):
    g = g.sort_values(["oracle_rank", "symbol"])
    universe = g[~g.symbol.isin(["EXPI", "SATS"])]
    scores = universe[universe.long_auc.ge(0.5) & universe.long_probability.notna()].sort_values(
        ["long_probability", "oracle_rank", "symbol"], ascending=[False, True, True]
    )
    usual = scores[scores.selected].symbol.tolist()
    if scores.head(len(usual)).symbol.tolist() != usual or universe.selected.sum() != len(usual):
        raise ValueError("Original ranking")
    oracle = universe.symbol.tolist()
    oracle_ranks = {s: i for i, s in enumerate(scores.sort_values("oracle_rank").symbol)}
    per_symbol = {s: i for i, s in enumerate(scores.symbol)}
    reverse = scores.sort_values(["long_probability", "oracle_rank", "symbol"]).symbol.tolist()[: len(usual)]
    plans = {r: order(oracle_ranks, r, usual, oracle, per_symbol, reverse) for r in REGIMES}
    for p in plans.values():
        p.update(always_oracle=oracle[: len(usual)], always_reverse=reverse)
    return plans


def prepare():
    OUT.mkdir(exist_ok=True, parents=True)
    prices = market()
    raw = pd.read_csv(prev.COHORTS, index_col="date", parse_dates=True)
    p = pd.read_parquet(PANEL, columns=["date", "symbol", "selected", "oracle_rank", "long_probability", "long_auc"])
    p = p[p.date.isin(raw.index)]
    if not p.groupby("date").symbol.nunique().eq(179).all() or p.date.nunique() != len(raw):
        raise ValueError("Not a full Oracle pool")
    scores = p.dropna(subset=["long_probability"]).sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    )
    grouped = scores.groupby("date")
    ends = pd.concat([grouped.head(10).assign(side="top"), grouped.tail(10).assign(side="bottom")])
    labels = pd.read_parquet(prev.CANDIDATES, columns=["date", "symbol", "net"])
    g = ends.merge(labels, on=prev.KEY, validate="1:1", how="left").groupby(["date", "side"]).net
    v = g.mean().where(g.count() == 10).unstack()
    np.testing.assert_allclose(v.top - v.bottom, raw.spread, rtol=0, atol=1e-12)
    d = monitor(raw, fast_spread(ends, prices, 1), fast_spread(ends, prices, 3)).loc["2022":]
    plans = [strategies(g) for _, g in p[p.date.isin(d.index)].groupby("date", sort=True)]
    assert len(plans) == len(d)
    frozen = {"dates": d.index.strftime("%Y-%m-%d").tolist(), "regimes": d.regime.tolist(), "plans": plans}
    (OUT / "plans.json").write_text(json.dumps(frozen, allow_nan=False), encoding="utf-8")
    diagnose(d, raw)


if __name__ == "__main__":
    prepare()
