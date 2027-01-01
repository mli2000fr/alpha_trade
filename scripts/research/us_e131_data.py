"""E131 · Comparaison sans publication des prédictions ni des décisions."""
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from common.universe_files import US_RETIRED_SYMBOLS, us_coverage_symbols
from modelFactory.oracle_path import predict
from scripts.research import us_e127_data as prior
from scripts.research.us_e127_data import DATES, OLD, KEY, read

WORK = Path("artifacts/research/us_e131")
DOC = Path("doc/backtesting/us_e131_20270101")
NEW = "model-factory-20270101153028-5a75ad"
ROOTS = {k: Path("artifacts/models") / batch / "oracle_path"
         for k, batch in (("reference", OLD), ("candidat", NEW))}
NAMES = sorted(Path("config/univers_batch/univers_filtred_tradable.txt").read_text().strip().split(","))
TOP = {"reference": 179, "candidat": 163}


def check():
    a, b = [read(root / "protocol.json") for root in ROOTS.values()]
    assert len(NAMES) == 1626 and NAMES == b["universe"] == us_coverage_symbols(a["universe"])
    assert b["split_check"]["revision"] == "E129-1"
    for info, end, size in [(a, "2026-12-24", 179), (b, "2026-12-31", 163)]:
        cfg = info["training_config"]
        assert cfg["data"].pop("training_end_date") == end
        assert cfg["data"]["training_start_date"] == "2020-01-01"
        assert info["directional_contract"].pop("oracle_top_n") == size
        for k in list(cfg):
            if k.endswith("artifacts_dir") or k == "batch_id":
                cfg.pop(k)
        for k in ("batch_id", "universe", "fingerprint", "split_check"):
            info.pop(k, None)
    if a != b:
        raise ValueError("Changement de protocole hors champ")


def coverage():
    features = pd.read_parquet(WORK / "features.parquet", columns=KEY)
    ratio = predict.prediction_coverage_ratio()
    assert ratio == .93
    frame = pd.DataFrame(index=DATES)
    for k, root in ROOTS.items():
        proto = read(root / "protocol.json")
        predict.validate_prediction_coverage(features, proto["universe"], DATES, proto, ratio)
        counts = features[features.symbol.isin(NAMES)].groupby("date").symbol.nunique()
        frame[k] = counts.reindex(DATES, fill_value=0)
    frame["signal_portefeuille"] = DATES <= DATES[-12]
    if not (DOC / "couverture.csv").exists():
        frame.to_csv(DOC / "couverture.csv", sep=";", index_label="date")
    print("Couverture", frame.min(), "dernier signal", DATES[-12])
    return DATES


def scope():
    return patch.multiple(prior, WORK=WORK, DOC=DOC, ROOTS=ROOTS, NEW=NEW,
                          EXCLUDED=US_RETIRED_SYMBOLS, check=check, coverage=coverage)


def panel_chunk(path):
    with scope():
        prior.panel_chunk(path)


def panel():
    from concurrent.futures import ProcessPoolExecutor
    files = sorted(ROOTS["candidat"].glob("chunks/*/bars.parquet"))
    assert len(files) == 66 and all(f.with_name("done.json").is_file() for f in files)
    bench = pd.read_parquet(WORK / "spy.parquet").set_index("date")
    assert bench.index.intersection(DATES).equals(DATES)
    # Same corrected prices for both arms, including the 2025 warm-up history.
    daily = pd.concat([pd.read_parquet(p, columns=KEY + ["open", "low", "close"],
                        filters=[("date", ">=", pd.Timestamp("2025-01-01"))]) for p in files])
    assert sorted(daily.symbol.unique()) == NAMES
    for field in ("open", "low", "close"):
        frame = daily.pivot(index="date", columns="symbol", values=field).reindex(bench.index).loc["2025":]
        assert frame.loc[DATES].notna().all().all()
        frame["SPY"] = bench[field]
        # Tapes are indexed from 2021. Retain the full calendar for exact offsets.
        frame = frame.reindex(bench.index)
        for arm in ROOTS:
            (WORK / arm).mkdir(exist_ok=True)
            frame.to_parquet(WORK / arm / f"{field}.parquet")
    (WORK / "panel").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i, _ in enumerate(pool.map(panel_chunk, files)):
            if i % 10 == 0:
                print("Variables LONG", i, flush=True)
    result = pd.read_parquet(WORK / "panel", columns=KEY)
    assert not result.duplicated(KEY).any() and set(result.symbol) <= set(NAMES)
    print(result.shape, result.date.min(), result.date.max())


def rank(arm):
    if arm == "temoin163":
        import shutil
        folder = WORK / arm
        folder.mkdir(exist_ok=True)
        for field in ("open", "low", "close"):
            shutil.copyfile(WORK / "reference" / f"{field}.parquet", folder / f"{field}.parquet")
        # Control on the same weights and variables as the active model.
        with patch.dict(ROOTS, {arm: ROOTS["reference"]}):
            top = prior.rank(arm, top_n=TOP["candidat"])
    else:
        top = prior.rank(arm, top_n=TOP[arm])
    assert top.date.nunique() == len(DATES) and set(top.symbol) <= set(NAMES)
    top.to_parquet(WORK / arm / "top_full.parquet", index=False)
    top.loc[top.date <= DATES[-12]].to_parquet(WORK / arm / "top.parquet", index=False)


if __name__ == "__main__":
    with scope(), threadpool_limits(limits=1):
        if sys.argv[1] == "snapshot":
            prior.snapshot()
        elif sys.argv[1] == "panel":
            panel()
        else:
            check()
            rank(sys.argv[1])
