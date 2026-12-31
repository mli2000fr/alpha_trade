"""Prepare E49 without changing the deployed model or creating a PAPER selection."""

import json
from datetime import date
from pathlib import Path

from common.q051_paper import profile_scope
from modelFactory.oracle_path.train import atomic_json, digest
from scripts.research.us_e49_replay import BATCH, LAST, OUT, REMOVED, ROOT, SIGNAL


def validate():
    from modelFactory.oracle_path.p2 import published_model
    from modelFactory.oracle_path.predict import select_fold
    from service.q051_paper.pilot import weights_file
    from service.q051_paper.pipeline import contract

    archive = Path("doc/backtesting/us_e49_univers_20261227/e49_1788.txt")
    expected = archive.read_text(encoding="utf-8-sig").strip().split(",")
    with profile_scope("q051_p2_p4_v1"):
        root, protocol = contract(BATCH, "artifacts/models", date(2026, 12, 28))
    if (
        root.resolve() != ROOT.resolve()
        or protocol["batch_id"] != BATCH
        or len(expected) != 1788
        or sorted(protocol["universe"]) != sorted(expected)
        or REMOVED.intersection(expected)
        or "AGNT" not in expected
        or protocol["directional_contract"]["oracle_top_n"] != 179
    ):
        raise ValueError("Univers E49 incompatible")
    report = json.loads((root / "report.json").read_bytes())
    if report["status"] != "completed" or not report["serving_ready"] or report["batch_id"] != BATCH:
        raise ValueError("Entraînement incomplet")
    from modelFactory.oracle_path.predict import load_contract

    _, _, _, folds = load_contract("artifacts/models", BATCH)
    for day in (date.fromisoformat(SIGNAL), date(2026, 12, 28), date(2027, 1, 4)):
        print(
            day, select_fold(day, folds), weights_file(root, BATCH, day), published_model(root, day.year)[1], flush=True
        )
    return protocol


def prepare():
    from sqlalchemy import text

    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle_path.predict import predict_oracle_path_history

    validate()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        with engine.connect() as conn:
            status = conn.execute(
                text("SELECT status FROM model_training_batch WHERE batch_id=:b"), {"b": BATCH}
            ).scalar_one()
            if status != "completed":
                raise ValueError(f"Entraînement en base : {status}")
        result = predict_oracle_path_history(engine, BATCH, SIGNAL, LAST, horizon=10, persist_chunk_dates=126)
        if (
            result["n_dates"] != len(nyse_sessions(SIGNAL, LAST))
            or not result["directional"]
            or not result["p2_rows"]
            or result["p2_unavailable"]
            or result["p2_failed_chunks"]
        ):
            raise ValueError(f"Prédictions incomplètes {result}")
        result.update(protocol_sha256=digest(ROOT / "protocol.json"), first=SIGNAL, last=LAST)
        atomic_json(OUT / "predictions.json", result)
        print(result, flush=True)
    finally:
        engine.dispose()


if __name__ == "__main__":
    prepare()
