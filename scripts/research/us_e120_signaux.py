"""E120. Build all features at J from the archived B5 data and daily bars."""

import numpy as np
import pandas as pd

from common.daily_bar_sources import select_daily_bars
from scripts.research.us_e120_gagnants import KEY, OUT, sim
from scripts.research.us_virtual30_train import ROOTS

FLAGS = ["A", "B", "C", "D1", "D2"]


def bars(names, close):
    # Same yearly source priority and historical repair overlay as us_virtual30_data.prices.
    chunks = []
    for key, start, end in [("7c13c0", "2020", "2026"), ("f84316", "2026", "2027")]:
        for path in sorted(ROOTS[key].glob("chunks/*/bars.parquet")):
            f = pd.read_parquet(
                path,
                columns=KEY + ["data_source", "is_filled", "high", "volume", "close"],
                filters=[("date", ">=", pd.Timestamp(start)), ("date", "<", pd.Timestamp(end))],
            )
            f = f[f.symbol.isin(names)]
            if f.duplicated(KEY).any():
                f = select_daily_bars(f)
            chunks.append(f[f.is_filled.eq(0)])
    raw = pd.concat(chunks)
    frames = {}
    for col in ["close", "volume", "high"]:
        data = (
            raw.pivot(index="date", columns="symbol", values=col)
            .reindex(index=close.index, columns=names)
            .astype(float)
        )
        data.update(pd.read_parquet(sim.b.DATA / f"{col}.parquet"))
        frames[col] = data
    same = np.isclose(frames["close"], close[names], rtol=1e-8, atol=1e-7)
    high = frames["high"].where(same & (frames["high"] >= frames["close"]))
    volume = frames["volume"].where(same & (frames["volume"] > 0))
    return high, volume


def features(close, high, volume, split, spy):
    """Inputs end at J. Use split factors only through that close."""
    if len(close) != 253:
        raise ValueError("253 closes through J required")
    # Convert past highs and volumes to J share units. A split at t affects only earlier bars.
    factors = split[1:][::-1].cumprod()[::-1]
    prior = high[:-1] / factors
    vol = volume[-25:] * np.r_[factors[-24:], 1.0]
    returns = close[-25:] * split[-25:] / close[-26:-1] - 1
    returns[np.abs(returns) >= 0.8] = np.nan
    relative = returns - (spy[-25:] / spy[-26:-1] - 1)
    result = {}
    for name, v in [("prix", returns), ("relative", relative), ("volume", vol)]:
        result[name + "_5"] = np.mean(v[-5:])
        result[name + "_20"] = np.mean(v[:-5])
    result["distance_252"] = close[-1] / np.max(prior) - 1
    result["distance_20"] = close[-1] / np.max(prior[-20:]) - 1
    return result


def score_history(scores, cal):
    f = scores.sort_values(["symbol", "date"]).dropna().copy()
    f["i"] = cal.get_indexer(f.date)
    assert f.i.ge(0).all() and not f.duplicated(KEY).any()
    assert pd.to_datetime(f.fold_start).le(f.date).all()
    g = f.groupby(["symbol", f.date.dt.year, "fold_start", "long_model_sha256"])
    f["distance_score"] = g.i.diff()
    for col in ["long_probability", "oracle_rank"]:
        f[col + "_avant"] = g[col].shift().where(f.distance_score.le(5))
    return f.drop(columns=["i", "fold_start", "long_model_sha256"])


def flags(f):
    def rising(name):
        a, b = f[name + "_5"], f[name + "_20"]
        return ((a > 0) & (a > b)).astype(float).where(a.notna() & b.notna())

    out = f.copy()
    out["A"] = rising("relative")
    out["B"] = rising("prix") * rising("volume")
    out["C"] = (
        ((f.long_probability > f.long_probability_avant) & (f.oracle_rank < f.oracle_rank_avant))
        .astype(float)
        .where(f.long_probability_avant.notna() & f.oracle_rank_avant.notna())
    )
    out["D1"] = f.distance_252.ge(-0.05 - 1e-12).astype(float).where(f.distance_252.notna())
    out["D2"] = f.distance_20.gt(0).astype(float).where(f.distance_20.notna())
    return out


def main():
    positions = pd.read_parquet(OUT / "positions.parquet")
    names = sorted(positions.symbol.unique())
    daily = {s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")}
    p = sim.b.Prices(daily)
    high, volume = bars(names, daily["close"])
    high.to_parquet(OUT / "high.parquet")
    volume.to_parquet(OUT / "volume.parquet")
    rows = []
    for r in positions.itertuples():
        i = p.dates.get_loc(r.date)
        assert i >= 252 and p.dates[i + 1] == r.entry
        sl = slice(i - 252, i + 1)
        k = p.cols[r.symbol]
        result = features(
            p.close[sl, k],
            high[r.symbol].to_numpy()[sl],
            volume[r.symbol].to_numpy()[sl],
            p.split[sl, k],
            p.close[sl, p.cols["SPY"]],
        )
        rows.append(result)
    scores = pd.read_parquet(
        sim.OUT / "enhanced.parquet",
        columns=KEY + ["fold_start", "long_model_sha256", "long_probability", "oracle_rank"],
    )
    z = positions.join(pd.DataFrame(rows)).merge(score_history(scores, p.dates), on=KEY, how="left", validate="1:1")
    assert z.long_probability.notna().all()
    z = flags(z)
    z["annee"] = z.entry.dt.year
    z.to_parquet(OUT / "diagnostic.parquet", index=False)
    print(z[FLAGS].agg(["count", "sum"]))


if __name__ == "__main__":
    main()
