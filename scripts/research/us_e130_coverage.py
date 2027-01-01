"""Contrôles des deux lots et des prédictions SQL publiées. Aucune écriture en base."""
from datetime import date
import json
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from backtesting.winner_campaign_replay import read_oracle_scores, validate_scores
from common.universe_files import load_universe_file_symbols, us_coverage_symbols
from common.q051_paper import profile_scope
from modelFactory.oracle_path.predict import (
    coverage_minimum, load_contract, prediction_coverage_ratio, validate_prediction_coverage,
)
from modelFactory.oracle_path.train import digest
from scripts.research.us_e127_data import DATES, OLD, NEW, WORK
from scripts.research.us_e130_universe import FILES, save
from service.q051_paper.coverage import fingerprint, timestamp, validate


def main():
    from database.connection import get_sqlalchemy_engine
    active, secondary = [load_universe_file_symbols("universe-file:" + file.as_posix()) for file in FILES]
    assert active == secondary and len(active) == len(set(active)) == 1626
    frame = pd.read_parquet(WORK / "features.parquet", columns=["date", "symbol"])
    ratio = prediction_coverage_ratio()
    result = pd.DataFrame(index=DATES)
    for batch in (NEW, OLD):
        root, protocol, _, folds = load_contract("artifacts/models", batch)
        trained = protocol["universe"]
        scope = us_coverage_symbols(trained)
        assert sorted(active) == scope
        minimum = coverage_minimum(len(scope), protocol, ratio)
        all_features = frame.loc[frame.symbol.isin(trained)]
        counts = all_features.groupby("date").symbol.nunique().reindex(DATES, fill_value=0)
        counts_new = all_features.loc[all_features.symbol.isin(scope)].groupby("date").symbol.nunique().reindex(DATES, fill_value=0)
        suffix = batch[-6:]
        result["avant_" + suffix] = counts
        result["avant_ok_" + suffix] = counts.ge(coverage_minimum(len(trained), protocol, ratio))
        result["apres_" + suffix] = counts_new
        result["apres_ok_" + suffix] = counts_new.ge(minimum)
        print(batch, "minimum", minimum, "observés min/max", counts_new.min(), counts_new.max(),
              "séances avant/après", result["avant_ok_" + suffix].sum(), result["apres_ok_" + suffix].sum())
        validate_prediction_coverage(all_features, trained, DATES[counts_new.ge(minimum)], protocol, ratio)
    save(result.rename_axis("date").reset_index(), "couverture_2026")
    # Les reçus datés sont vérifiés à leur heure d'origine, jamais réinjectés en production.
    samples = []
    for path in sorted(Path("artifacts/q051_paper").glob("q051-*/coverage.json")):
        record = json.loads(path.read_bytes())
        if record["model_universe"] != sorted(trained):
            continue
        day = date.fromisoformat(record["signal_day"])
        if not date(2026, 1, 1) <= day <= date(2026, 12, 31):
            continue
        if fingerprint(json.loads(path.with_name("alpaca_assets.json").read_bytes())) != record["source_payload_sha256"]:
            raise ValueError("Incohérence du catalogue archivé")
        with profile_scope("q051_p2_p4_v1"):
            eligible = validate(record, trained, [day], now=timestamp(record["observed_at"]))
        paper = us_coverage_symbols(trained, eligible=eligible)
        samples.append(dict(date=day, avant=len(eligible), paper=len(paper), backtest=len(scope), memes_titres=paper == scope))
    assert samples and all(r["memes_titres"] for r in samples)
    save(pd.DataFrame(samples).sort_values("date"), "recus_paper")
    print("Reçus concordants", len(samples))
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    with engine.connect() as conn:
        conn.execute(text("SET TRANSACTION READ ONLY"))
        rows = read_oracle_scores(conn, OLD, date(2026,12,31), date(2027,1,1), trained)
    top = protocol["directional_contract"]["oracle_top_n"]
    selected = validate_scores(rows, profile_hash=digest(root/"feature_profile.json"), folds=folds,
        expected_days=[date(2026,12,31)], top_n=top, horizon=10, universe_size=len(trained),
        min_coverage=ratio, coverage_symbols=scope, contract=protocol)
    print("SQL 31 décembre", len(rows), "dans le périmètre", rows.symbol.isin(scope).sum(), "Top", len(selected))


if __name__ == "__main__":
    main()
