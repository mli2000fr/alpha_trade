"""Publish the research P3-B regressor and train its 2027 successor offline."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import Booster, LGBMRegressor

from backtesting.winner_pilot_data import checked
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path.expected_value import INPUTS, OPTIONS, split
from scripts.research.export_virtual_p2 import SOURCE
from scripts.research.us_p3_holding_time_20261214 import duration

DEST = Path("artifacts/virtual_models/p3b-v1")
ARCHIVE = Path("artifacts/research/us_p3_holding_time/20261214-v1/2026")


def lost_sessions(fit):
    calendar = pd.DatetimeIndex(nyse_sessions("2020-01-01", "2026-10-30"))
    rows = []
    for path in sorted(SOURCE.glob("chunks/*/bars.parquet")):
        expected = json.loads(path.with_name("done.json").read_bytes())["files"][path.name]
        bars = pd.read_parquet(checked(path, expected))
        take = fit.loc[fit.symbol.isin(bars.symbol.unique())]
        if take.empty:
            continue
        prices = bars.set_index(["date", "symbol"])
        days = calendar.get_indexer(take.date)
        if (days < 0).any() or not (calendar[days + 11] == take.available).all():
            raise ValueError("Échéance open11 incohérente")

        def adjusted(col, k, prices=prices, days=days, take=take):
            p = prices.loc[pd.MultiIndex.from_arrays([calendar[days + k], take.symbol])]
            return (p[col] * (p.adj_close.fillna(p.close) / p.close)).to_numpy()

        entry = adjusted("open", 1)
        lows = np.column_stack([adjusted("low", k) for k in range(1, 11)])
        if not (np.isfinite(lows).all() and np.isfinite(entry).all() and (lows > 0).all() and (entry > 0).all()):
            raise ValueError("Prix non qualifiés")
        if ((take.net.to_numpy() > 0) & (lows.min(axis=1) <= entry*.95)).any():
            raise ValueError("Stop incohérent")
        rows.append(pd.Series(np.where(take.net <= 0, duration(entry, lows), 0), index=take.index))
    lost = pd.concat(rows, verify_integrity=True).reindex(fit.index)
    if not lost.between(0, 10).all() or not np.isfinite(fit.net).all():
        raise ValueError("Durées incomplètes")
    return lost


def export(year, model, known, source, probe):
    if model.feature_name_ != INPUTS:
        raise ValueError("Colonnes incompatibles")
    raw = model.booster_.model_to_string()
    output = Booster(model_str=raw).predict(probe, num_threads=1)
    np.testing.assert_allclose(output, model.predict(probe), rtol=0, atol=1e-12)
    data = dict(year=year, known=known, source=source, inputs=INPUTS, lost=raw)
    payload = json.dumps(data, sort_keys=True, allow_nan=False).encode()
    DEST.mkdir(exist_ok=True, parents=True)
    file = DEST / f"{year}.json"
    if file.exists():
        if payload != file.read_bytes():
            raise ValueError(f"Autre modèle déjà publié pour {year}")
    else:
        with file.open("xb") as f:
            f.write(payload)
    print(year, known, hashlib.sha256(payload).hexdigest(), flush=True)


if __name__ == "__main__":
    panel_sha = "405768ba873cb1ad066a3a5a643d3313cd65ee1371c77a9e2ab06468f4541491"
    panel = pd.read_parquet(checked(SOURCE / "expected_value/training-panel.parquet", panel_sha))
    fit, val = split(panel, 2027)
    if len(fit) != 155207 or not fit.available.max() < val.date.min() or val.available.max().year >= 2027:
        raise ValueError("Découpage temporel invalide")
    original_sha = "cfca20aabc362bc806f0977d4cea546863f82f61d860b3bdc3201bc0fa0d57b6"
    old = joblib.load(checked(ARCHIVE / "models.joblib", original_sha))
    export(2026, old["lost"], "2025-01-03", original_sha, val[INPUTS])
    model = LGBMRegressor(**OPTIONS).fit(fit[INPUTS], lost_sessions(fit))
    export(2027, model, str(fit.available.max().date()), panel_sha, val[INPUTS])

