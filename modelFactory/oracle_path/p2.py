"""Three annual P2 classifiers for virtual books and the optional P2 + P4 PAPER profile."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import expected_value as ev
from .train import atomic_json, digest

HEADS = ("early", "win", "tail")


def contract_for(protocol, *, paper=False):
    if not protocol["training_config"].get("oracle_path_expected_value_enabled") or protocol.get(
        "expected_value_contract"
    ) != ev.contract_for(protocol):
        raise ValueError("P2 brut requiert le reclassement par espérance de gain H10/B29.")
    return {
        "version": 2 if paper else 1,
        "features": ev.INPUTS,
        "options": ev.OPTIONS,
        "heads": list(HEADS),
        "early_sessions": 2,
        "net_thresholds": [0.0, 0.20],
        "holdout_sessions": ev.HOLDOUT,
        "calibration": "none",
        "virtual_only": not paper,
        **({"paper_profile": "q051_p2_p4_v1"} if paper else {}),
    }


def _context(root):
    protocol = json.loads((root / "protocol.json").read_bytes())
    if not protocol["training_config"].get("oracle_path_p2_enabled") or protocol.get("p2_contract") != contract_for(
        protocol, paper=protocol.get("p2_contract", {}).get("version") == 2
    ):
        raise ValueError("Contrat P2 brut absent ou incompatible")
    parent = ev.load_manifest(root)
    return parent, {
        "contract": protocol["p2_contract"],
        "oracle_protocol_sha256": digest(root / "protocol.json"),
        "expected_value_manifest_sha256": digest(root / "expected_value/manifest.json"),
        "training_sha256": parent["training_sha256"],
    }


def _targets(df):
    return {"early": df.early.astype(int), "win": df.net > 0, "tail": df.net > 0.20}


def train(root, progress):
    from lightgbm import LGBMClassifier
    from sklearn.metrics import roc_auc_score

    root = Path(root)
    marker = root / "p2/manifest.json"
    if marker.is_file():
        return load_manifest(root)
    parent, context = _context(root)
    source = root / "expected_value/training-panel.parquet"
    if digest(source) != context["training_sha256"]:
        raise ValueError("Données d’entraînement P2 modifiées")
    panel = pd.read_parquet(source)
    if (
        "early" not in panel
        or not panel.early.isin([0, 1]).all()
        or (panel.early.eq(1) & panel.net.gt(0)).any()
        or not np.isfinite(panel.net).all()
        or panel.duplicated(["date", "symbol"]).any()
        or not (panel.date < panel.available).all()
    ):
        raise ValueError("Échantillon P2 incomplet ou incohérent")
    records, skipped = [], []
    for i, row in enumerate(parent["models"]):
        year = row["year"]
        fit, check = ev.split(panel, year)
        if (
            len(fit) != row["fit_rows"]
            or len(check) != row["check_rows"]
            or not fit.available.max() < check.date.min() <= check.available.max() < pd.Timestamp(year, 1, 1)
        ):
            raise ValueError(f"Découpage temporel P2 incohérent pour {year}")
        targets, holdout = _targets(fit), _targets(check)
        if any(y.nunique() != 2 for y in targets.values()):
            skipped.append({"year": year, "reason": "SINGLE_CLASS"})
            continue
        models, metrics = {}, {}
        for j, name in enumerate(HEADS):
            progress("p2", i * 3 + j, len(parent["models"]) * 3, f"{year} · {name}")
            model = LGBMClassifier(**ev.OPTIONS).fit(fit[ev.INPUTS], targets[name].astype(int))
            pred = model.predict_proba(check[ev.INPUTS])[:, 1]
            y = holdout[name]
            metrics[name] = {
                "positives": int(targets[name].sum()),
                "auc": float(roc_auc_score(y, pred)) if y.nunique() == 2 else None,
                "observed_rate": float(y.mean()),
                "mean_score": float(pred.mean()),
            }
            models[name] = model.booster_.model_to_string()
        path = root / f"p2/{year}.json"
        atomic_json(
            path,
            {
                "year": year,
                "known": row["fit_available_max"],
                "source": context["training_sha256"],
                "inputs": ev.INPUTS,
                "models": models,
            },
        )
        records.append(
            {
                "year": year,
                "file": f"p2/{year}.json",
                "sha256": digest(path),
                "fit_rows": len(fit),
                "known": row["fit_available_max"],
                "check_rows": len(check),
                "metrics": metrics,
            }
        )
    if not records:
        raise ValueError("P2 brut — les trois cibles nécessitent des exemples des deux classes.")
    atomic_json(marker, {**context, "status": "COMPLETED", "models": records, "skipped": skipped})
    return load_manifest(root)


def load_manifest(root):
    root = Path(root)
    parent, context = _context(root)
    manifest = json.loads((root / "p2/manifest.json").read_bytes())
    if (
        any(manifest.get(k) != v for k, v in context.items())
        or manifest.get("status") != "COMPLETED"
        or not manifest.get("models")
    ):
        raise ValueError("Manifeste P2 incompatible")
    years = {r["year"]: r for r in parent["models"]}
    for row in manifest["models"]:
        year = row["year"]
        ref = years.pop(year, None)
        if (
            not ref
            or row["file"] != f"p2/{year}.json"
            or row["known"] != ref["fit_available_max"]
            or row["fit_rows"] != ref["fit_rows"]
            or row["check_rows"] != ref["check_rows"]
            or set(row["metrics"]) != set(HEADS)
            or digest(root / row["file"]) != row["sha256"]
        ):
            raise ValueError("Poids ou chronologie P2 invalides")
    if sorted(years) != sorted(r["year"] for r in manifest["skipped"]):
        raise ValueError("Années P2 incohérentes")
    return manifest


def published_model(root, year):
    """Validate the publication against its original use scope."""
    root = Path(root)
    report = json.loads((root / "report.json").read_bytes())
    manifest = load_manifest(root)
    if (
        report.get("status") != "completed"
        or report.get("p2_virtual_only") is not manifest["contract"]["virtual_only"]
        or report.get("p2_manifest_sha256") != digest(root / "p2/manifest.json")
    ):
        raise ValueError("Manifeste P2 différent du rapport publié")
    for row in manifest["models"]:
        if row["year"] == year:
            return root / row["file"], row["sha256"]
    raise ValueError(f"Aucun modèle P2 qualifié pour {year} dans ce batch")
