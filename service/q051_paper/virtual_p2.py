"""P2 brut scoring shared by research, virtual books and the dedicated PAPER profile."""

import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

MODE = "P2"
ROOT = Path(__file__).resolve().parents[2] / "artifacts/virtual_models/p2-brut-v1"
HEADS = ("early", "win", "tail")
HASHES = {
    2026: "1abc4c7bab7ad9304276f41d9ca15445b6bcd6fe8eeb632aee7ba3deba7a28f7",
    2027: "050d1df51dda01cb99b77d44c43b159a02779692c776d121cb64cd36ba898a50",
}


def model_id(day):
    if day.year not in HASHES:
        raise ValueError(f"P2 brut virtuel indisponible pour les signaux {day.year}")
    return HASHES[day.year]


def resolve_model(root, day):
    """Keep the original weights for pre-P2 batches only."""
    protocol = json.loads((root / "protocol.json").read_bytes())
    if ("p2_contract" in protocol or protocol.get("training_config", {}).get("oracle_path_p2_enabled")
            or (root / "p2/manifest.json").exists()):
        from modelFactory.oracle_path.p2 import published_model

        return published_model(root, day.year)
    return ROOT / f"{day.year}.json", model_id(day)


def paper_model(root, batch, day):
    """Only this pre-P2 B29 batch is paired with the externally frozen heads."""
    protocol = json.loads((root / "protocol.json").read_bytes())
    if protocol.get("batch_id") != batch:
        raise ValueError("P2 PAPER : identité du batch incohérente")
    if "p2_contract" in protocol:
        if protocol["p2_contract"].get("paper_profile") != "q051_p2_p4_v1":
            raise ValueError("Modèle P2 réservé aux simulations")
    elif batch != "model-factory-20261213163023-2320eb":
        raise ValueError("P2 PAPER : entraîner les modèles P2 dans le batch sélectionné")
    weights = resolve_model(root, day)
    predict(pd.DataFrame(), day, weights=weights)
    return weights


def predict(frame, day, *, weights=None):
    """Use exactly the B29 features and Oracle ranks fed to the EV model for J."""
    from lightgbm import Booster

    from modelFactory.oracle_path.expected_value import INPUTS

    path, expected = weights if weights is not None else (ROOT / f"{day.year}.json", model_id(day))
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError("Empreinte invalide du modèle P2 brut")
    data = json.loads(payload)
    if (
        data["year"] != day.year
        or date.fromisoformat(data["known"]) >= day
        or data["inputs"] != INPUTS
        or set(data["models"]) != set(HEADS)
    ):
        raise ValueError("Contrat P2 brut incompatible")
    if frame.empty:
        return {}
    if (
        frame.symbol.duplicated().any()
        or len(frame) > 10
        or not frame.trade_date.dt.date.eq(day).all()
        or not np.isfinite(frame.oracle_rank).all()
        or (frame.oracle_rank < 1).any()
    ):
        raise ValueError("Sélection B incompatible avec P2 brut")
    preds = pd.DataFrame(index=frame.symbol.to_list())
    for name in HEADS:
        model = Booster(model_str=data["models"][name])
        if model.feature_name() != INPUTS:
            raise ValueError("Variables P2 incompatibles")
        preds[name] = model.predict(frame[INPUTS], num_threads=1, validate_features=True)
    if not ((preds >= 0) & (preds <= 1)).all().all():
        raise ValueError("Sortie P2 brute non valide")
    preds["score"] = joint_score(preds)
    return preds.to_dict(orient="index")


def joint_score(preds):
    n = len(preds)
    ranks = preds.rank(method="average")
    # Keep ties exact. Normalize only after adding the half-integer ranks.
    return (ranks.win + ranks["tail"] - ranks.early - (n + 1) / 2) * 2 / 3 / max(1, n - 1)


def order(t3, scores):
    if set(t3) != set(scores):
        raise ValueError("Les candidats P2 et T3 sont différents")
    if not t3:
        return []
    joint = pd.Series([scores[s]["score"] for s in t3], index=t3)
    if not joint.between(-1, 1).all():
        raise ValueError("Rang P2 hors limites")
    total = joint.rank(ascending=False, method="average") + np.arange(len(t3))
    return total.sort_values(kind="stable").index.tolist()


def coefficient(p1_a, score):
    if not -1 <= score <= 1:
        raise ValueError("Score P2 hors limites")
    return min(1.0, p1_a * (1 + 0.2 * score))


def adjust(decision, scores):
    decision["p2_scores"] = scores
    for target in decision["targets"]:
        coeff = target["coeff"]
        coeff[MODE] = coefficient(coeff["P1-A"], scores[target["symbol"]]["score"])
    return decision
