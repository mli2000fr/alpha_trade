"""E123. Reconstruct as-of LONG histories without crossing model vintages."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e112_univers import CACHE, VINTAGES
from scripts.research.us_e122_retours import KEY, SCORES, sim
from scripts.research.us_e122_retours import OUT as SOURCE
from scripts.research.us_virtual30_train import PANEL, ROOTS

DOC = Path("doc/backtesting/us_e123_probabilites_20261231")
OUT = sim.OUT / "e123"
END = pd.Timestamp("2026-09-30")


def indicators(matrix):
    """Rolling ranks include J. Removing its unit rank gives the midrank against the previous 60."""
    delta = matrix.rolling(5).mean() - matrix.shift(5).rolling(20).mean()
    pct = (matrix.rolling(61).rank(method="average") - 1) / 60
    return delta.mask(delta.abs() < 1e-12, 0), pct


def features(frame, calendar):
    assert calendar.year.nunique() == 1
    matrix = frame.pivot(index="date", columns="symbol", values="p").reindex(calendar)
    i = calendar.get_indexer(frame.date)
    col = matrix.columns.get_indexer(frame.symbol)
    assert (i >= 0).all() and (col >= 0).all()
    return [v.to_numpy()[i, col] for v in indicators(matrix)]


def year_data(year, cal, raw, labels):
    source = pd.read_parquet(CACHE / f"{year}.parquet")
    records = json.loads((ROOTS[VINTAGES[year]] / "directional/manifest.json").read_bytes())["models"]
    models = {r["symbol"]: r for r in records if r["side"] == "long" and r["year"] == year}
    available = source.symbol.map({s: pd.Timestamp(r["available"]) for s, r in models.items()})
    assert available.lt(source.date).all() and source.p.between(0, 1).all()
    assert not source.duplicated(KEY).any()
    assert raw.long_auc_available_date.lt(raw.date).all()
    for symbol, identity in raw[["symbol", "long_model_sha256"]].drop_duplicates().itertuples(index=False):
        expected = (
            models[symbol]["sha256"]
            if year == 2026
            else hashlib.sha256(f"CONTROL|{symbol}|{year}".encode()).hexdigest()
        )
        assert identity == expected
    z = source.merge(labels, on=KEY, how="left", validate="1:1")
    assert z.available.eq(z.fin).where(z.net.notna(), True).all()
    assert z.loc[z.net.notna(), "long"].eq(z.loc[z.net.notna(), "net"].gt(0)).all()
    z = z.drop(columns=["long", "available", "fin"])
    z["delta"], z["pct"] = features(z, cal)
    oracle = z.merge(raw, on=KEY, how="left", validate="1:1", suffixes=("_univers", ""))
    assert oracle.long_probability.count() == len(raw)
    oracle["ecart"] = (oracle.p - oracle.long_probability).abs()
    oracle["p"] = oracle.long_probability.fillna(oracle.p)
    oracle["delta_mixte"], oracle["pct_mixte"] = features(oracle, cal)
    oracle = oracle[oracle.long_probability.notna()].copy()
    np.testing.assert_allclose(oracle.net_univers, oracle.net, atol=1e-8, rtol=0, equal_nan=True)
    oracle["delta_archive"], oracle["pct_archive"] = features(oracle, cal)
    oracle = oracle.drop(columns=["net_univers", "long_model_sha256"])
    oracle = oracle.rename(
        columns={"delta": "delta_recalcul", "pct": "pct_recalcul", "delta_mixte": "delta", "pct_mixte": "pct"}
    )
    return z, oracle


def main():
    grid = pd.read_parquet(sim.OUT / "close.parquet", columns=["SPY"]).index
    f = pd.read_parquet(
        SOURCE / "observations.parquet",
        columns=[*KEY, "net", "long_probability", "long_auc_available_date", "oracle_rank", "B", "B29", "B5"],
    ).dropna(subset=["long_probability"])
    f = f.merge(pd.read_parquet(SCORES, columns=[*KEY, "long_model_sha256"]), on=KEY, validate="1:1")
    assert f.long_auc_available_date.lt(f.date).all()
    labels = pd.read_parquet(
        PANEL,
        columns=[*KEY, "net", "long", "available"],
        filters=[("date", ">=", pd.Timestamp("2021-01-04")), ("date", "<=", END)],
    )
    idx = grid.get_indexer(labels.date)
    assert (idx >= 0).all()
    labels["fin"] = grid[idx + 11]
    OUT.mkdir(exist_ok=True, parents=True)
    rows = []
    for year in VINTAGES:
        cal = grid[(grid.year == year) & (grid <= END)]
        raw = f[(f.date.dt.year == year) & (f.date <= END)]
        z, oracle = year_data(year, cal, raw, labels[labels.date.dt.year.eq(year)])
        z.to_parquet(OUT / f"univers_{year}.parquet", index=False)
        rows.append(oracle)
        print(year, len(z), z.net.count(), len(oracle), oracle.ecart.gt(1e-5).sum(), flush=True)
    extra = f[f.date > END].drop(columns="long_model_sha256").copy()
    extra["p"] = extra.long_probability
    x = pd.concat([*rows, extra], ignore_index=True)
    assert len(x) == len(f) and not x.duplicated(KEY).any()
    x.to_parquet(OUT / "oracle.parquet", index=False)


if __name__ == "__main__":
    main()
