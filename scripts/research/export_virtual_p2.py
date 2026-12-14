"""Package the frozen 2026 P2 heads and prepare 2027 from the archived B29 panel. Offline only."""

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import Booster, LGBMClassifier

from backtesting.winner_pilot_data import checked
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path.expected_value import INPUTS, OPTIONS, split

SOURCE = Path("artifacts/models/model-factory-20261213163023-2320eb/oracle_path")
DEST = Path("artifacts/virtual_models/p2-brut-v1")
ARCHIVE = Path("artifacts/research/us_p2_joint/20261213-v1/2026")
HEADS = ("early", "win", "tail")


def early_labels(fit):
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
            raise ValueError("Horizon inconsistant")

        def adjusted(col, k, prices=prices, days=days, take=take):
            p = prices.loc[pd.MultiIndex.from_arrays([calendar[days + k], take.symbol])]
            return (p[col] * (p.adj_close.fillna(p.close) / p.close)).to_numpy()

        entry = adjusted("open", 1)
        low = np.minimum(adjusted("low", 1), adjusted("low", 2))
        if not (np.isfinite(low + entry) & (low > 0) & (entry > 0)).all():
            raise ValueError("Cours non qualifiés")
        rows.append(pd.Series(low <= 0.95 * entry, index=take.index))
    early = pd.concat(rows, verify_integrity=True).reindex(fit.index)
    if early.isna().any() or (early & fit.net.gt(0)).any():
        raise ValueError("Labels incomplets ou incohérents")
    return early


def export(year, models, known, source, probe):
    strings = {}
    for h in HEADS:
        model = models[h]
        if model.feature_name_ != INPUTS:
            raise ValueError("Colonnes incompatibles")
        strings[h] = model.booster_.model_to_string()
        output = Booster(model_str=strings[h]).predict(probe, num_threads=1)
        np.testing.assert_allclose(output, model.predict_proba(probe)[:, 1], rtol=0, atol=1.0e-12)
    data = {"year": year, "known": known, "source": source, "inputs": INPUTS, "models": strings}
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


def main():
    panel_sha = "405768ba873cb1ad066a3a5a643d3313cd65ee1371c77a9e2ab06468f4541491"
    panel = pd.read_parquet(checked(SOURCE / "expected_value/training-panel.parquet", panel_sha))
    fit, val = split(panel, 2027)
    if len(fit) != 155207 or not fit.available.max() < val.date.min() or val.available.max().year >= 2027:
        raise ValueError("Découpage temporel invalide")
    original_sha = "f368d6eec9eb423d0b8b7c521058e96af4d7e44f37bdd1a5f33317ceacfe51b2"
    old = joblib.load(checked(ARCHIVE / "models.joblib", original_sha))
    export(2026, {h: old[h][0] for h in HEADS}, "2025-01-03", original_sha, val[INPUTS])
    targets = {"early": early_labels(fit), "win": fit.net > 0, "tail": fit.net > 0.20}
    models = {h: LGBMClassifier(**OPTIONS).fit(fit[INPUTS], target.astype(int)) for h, target in targets.items()}
    export(2027, models, str(fit.available.max().date()), panel_sha, val[INPUTS])


if __name__ == "__main__":
    main()
