"""E112-A. Score every available annual LONG model before Oracle selection."""

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from scripts.research.us_virtual30_train import OUT, PANEL, ROOTS

DOC = Path("doc/backtesting/us_e112_signaux_20261231")
CACHE = Path("artifacts/research/us_e112_signaux/20261231-v1")
VINTAGES = dict(enumerate(("bc4fd1", "5b9245", "b08fe0", "eb2be4", "9fd354", "f84316"), 2021))


def compute(year):
    import joblib
    from threadpoolctl import threadpool_limits

    from modelFactory.oracle_path.directional_metrics import predict

    root = ROOTS[VINTAGES[year]]
    records = json.loads((root / "directional/manifest.json").read_bytes())["models"]
    models = {r["symbol"]: r for r in records if r["side"] == "long" and r["year"] == year}
    start = pd.Timestamp(year, 1, 1)
    end = min(pd.Timestamp(year, 12, 31), pd.Timestamp("2026-09-30"))
    scores = []
    from scripts.research.us_e80_panel import BASE

    with threadpool_limits(1):
        for path in sorted(PANEL.glob("*.parquet")):
            data = pd.read_parquet(
                path, columns=["symbol", "date", *BASE], filters=[("date", ">=", start), ("date", "<=", end)]
            )
            for symbol, g in data.groupby("symbol", observed=True):
                if symbol not in models or symbol in ("SATS", "EXPI"):
                    continue
                rec = models[symbol]
                path_model = root / rec["file"]
                assert hashlib.sha256(path_model.read_bytes()).hexdigest() == rec["sha256"]
                assert pd.Timestamp(rec["available"]) < g.date.min()
                scores.append(g[["date", "symbol"]].assign(p=predict(joblib.load(path_model), g)))
    z = pd.concat(scores, ignore_index=True)
    assert not z.duplicated(["date", "symbol"]).any() and z.p.between(0, 1).all()
    z.to_parquet(CACHE / f"{year}.parquet", index=False)
    archived = pd.read_parquet(
        OUT / "enhanced.parquet",
        columns=["date", "symbol", "long_probability"],
        filters=[("date", ">=", start), ("date", "<=", end)],
    ).dropna()
    match = archived.merge(z, how="left", validate="1:1")
    diff = (match.long_probability - match.p).abs()
    return {
        "year": year,
        "root": root.parent.name,
        "models": len(models),
        "symbols": z.symbol.nunique(),
        "rows": len(z),
        "archived": len(match),
        "matched": int(diff.count()),
        "within_1e_5": int(diff.lt(1e-5).sum()),
        "mae": diff.mean(),
        "max_abs": diff.max(),
    }


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = []
        for row in pool.map(compute, VINTAGES):
            print(row, flush=True)
            rows.append(row)
    pd.DataFrame(rows).to_csv(DOC / "univers.csv", sep=";", decimal=",", encoding="utf-8-sig", index=False)
