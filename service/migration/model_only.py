"""Encrypted, additive transfer of a single US Oracle serving bundle."""

import hashlib
import json
import os
import re
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path

import yaml

from . import engine, inventory, model_metadata
from .profiles import MODEL_ONLY, model_info, serving_file
from .storage import atomic_json, canonical, checked_directory, safe_path, seal_manifest, sha_file
from .tracking import emit

LIMIT = 2 * 1024**3


def _prefix(batch):
    if not isinstance(batch, str) or not re.fullmatch(r"model-factory-[A-Za-z0-9_-]+", batch):
        raise ValueError("Identifiant de modèle invalide.")
    return f"artifacts/models/{batch}/oracle_path"


def _files(root, batch, cancel=None, on_progress=None):
    prefix = Path(_prefix(batch))

    def include(path):
        return path in prefix.parents or (path.is_relative_to(prefix) and serving_file(path))

    entries = inventory.scan(root, include=include, cancel=cancel, on_progress=on_progress)
    inventory.validate_portable_names(entries, cancel=cancel)
    return entries["modeles"]


def _capabilities(root, batch):
    info = model_info(root, batch)
    protocol = json.loads((root / _prefix(batch) / "protocol.json").read_bytes())
    return {
        **{k: info[k] for k in ("horizon", "directional", "feature_mode", "anti_sl")},
        "expected_value": bool(protocol.get("expected_value_contract")),
        "p2_profile": (protocol.get("p2_contract") or {}).get("paper_profile"),
    }


def _check(root, batch):
    folder = safe_path(root, _prefix(batch))
    capabilities = _capabilities(root, batch)
    report = json.loads((folder / "report.json").read_bytes())
    protocol = json.loads((folder / "protocol.json").read_bytes())
    features = json.loads((folder / "feature_profile.json").read_bytes())
    checkpoints = list((folder / "folds").glob("*/done.json"))
    if (
        report.get("batch_id") != batch
        or not checkpoints
        or len(checkpoints) != report.get("n_folds")
        or not features.get("serving_ready")
        or not features.get("feature_columns")
        or features.get("generator_options") != protocol.get("generator_options")
    ):
        raise ValueError("Modèle incomplet ou profil de prédiction incompatible.")
    for role in ("directional", "anti_sl", "expected_value", "p2"):
        expected = report.get(f"{role}_manifest_sha256")
        if (
            expected
            or protocol.get(f"{role}_contract")
            or protocol["training_config"].get(f"oracle_path_{role}_enabled")
        ):
            path = folder / role / "manifest.json"
            if not path.is_file() or sha_file(path) != expected:
                raise ValueError(f"Manifeste {role} absent ou différent du rapport.")
    engine.model_checks(root, selected_model=batch)
    return capabilities


def verify(folder, password, *, cancel=None, on_progress=None, pending=False):
    payload = engine.verify(
        folder, password, cancel=cancel, on_progress=on_progress, _in_progress=pending, _model_only=True
    )
    prefix = _prefix(payload["batch"]) + "/"
    packages = payload["packages"]
    if [p["kind"] for p in packages] != ["files", "json"] or packages[1].get("role") != "model_training_batch":
        raise ValueError("Contenu du package de modèle inattendu.")
    files = packages[0]["files"]
    if not files or any(not f["path"].startswith(prefix) or not serving_file(Path(f["path"])) for f in files):
        raise ValueError("Fichier hors du modèle sélectionné.")
    return payload


@contextmanager
def _new_output(output):
    output.mkdir(parents=True, exist_ok=False)
    atomic_json(output / "progress.json", {"status": "RUNNING"})
    try:
        yield
    except BaseException as exc:
        status = "CANCELED" if isinstance(exc, InterruptedError) else "FAILED"
        atomic_json(output / "progress.json", {"status": status, "finished_at": engine.utc()})
        if (output / "manifest.json").exists():
            os.replace(output / "manifest.json", output / "manifest.incomplete.json")
        raise


def export(root, output, password, db, batch, *, cancel=None, on_progress=None):
    root, output = checked_directory(root), checked_directory(output)
    if output.is_relative_to(root) and not output.is_relative_to(root / "backups"):
        raise ValueError("Créer le package en dehors du projet ou dans backups.")
    if output.exists():
        raise ValueError("Dossier d’export déjà présent. Choisir un nouveau répertoire.")
    emit(on_progress, "INVENTORY_SCAN")
    with engine.maintenance(root, None, allow_ui=True, on_progress=on_progress), _new_output(output):
        files = _files(root, batch, cancel, on_progress)
        capabilities = _check(root, batch)
        emit(on_progress, "DATABASE_EXPORT", database="alpha_trade")
        metadata = model_metadata.capture(db, batch)
        metadata["capabilities"] = capabilities
        emit(on_progress, "FILES_EXPORT", total_bytes=sum(f["size"] for f in files))
        model = engine.pack_files(
            root, output / "model", "model.tar.gz", files, password, LIMIT, cancel, on_progress=on_progress
        )
        data = engine.write_private_json(output / "metadata", "training.json", metadata, password, LIMIT)
        payload = {
            "protocol": engine.PROTOCOL,
            "id": uuid.uuid4().hex,
            "created_at": engine.utc(),
            "status": "COMPLETE",
            "backup_profile": MODEL_ONLY,
            "batch": batch,
            "databases": {},
            "packages": [dict(model, folder="model"), dict(data, folder="metadata", role="model_training_batch")],
        }
        atomic_json(output / "manifest.json", seal_manifest(payload, password))
        verify(output, password, cancel=cancel, on_progress=on_progress, pending=True)
        engine.check_cancel(cancel)
        atomic_json(output / "progress.json", {"status": "COMPLETE", "finished_at": engine.utc(), "batch": batch})
        emit(on_progress, "COMPLETE")
        return {
            "status": "COMPLETE",
            "backup_profile": MODEL_ONLY,
            "folder": str(output),
            "batch": batch,
            "file_count": len(files),
            "metadata_rows": 1,
        }


def _configuration(root, batch, info):
    """Update only the active US strategy's scalar, preserving comments and inactive profiles."""
    raw = safe_path(root, "config.yaml").read_bytes()
    text = raw.decode("utf-8")
    pipeline = yaml.safe_load(text)["us_pipeline"]
    active = [k for k, v in pipeline.items() if isinstance(v, dict) and v.get("enabled") and v.get("model_batch_id")]
    if len(active) != 1:
        raise ValueError("L’activation exige un seul profil US actif avec model_batch_id.")
    name = active[0]
    profile = pipeline[name]
    if Path(profile.get("artifacts_dir", "artifacts/models")) != Path("artifacts/models"):
        raise ValueError("L’activation exige le répertoire standard artifacts/models.")
    if (
        info["horizon"] != 10
        or not info["directional"]
        or (name != "q051_vol20_regime" and info["feature_mode"] != "compact_volatility")
        or (name == "b_anti_sl_reference" and profile.get("apply_anti_sl", True) and not info["anti_sl"])
    ):
        raise ValueError("Le modèle ne convient pas au profil US actif. Importer sans activer.")
    if name in ("t3", "p1_a", "p1_b", "p4", "p2_p4") and not info["expected_value"]:
        raise ValueError("Le pilote actif exige les poids de reclassement.")
    if name == "p2_p4" and info["p2_profile"] != "q051_p2_p4_v1":
        raise ValueError("Modèle P2-P4 PAPER incompatible. Importer sans activer.")
    node = yaml.compose(text)
    for key in ("us_pipeline", name, "model_batch_id"):
        matches = [v for k, v in node.value if k.value == key]
        if len(matches) != 1:
            raise ValueError("Champ de configuration ambigu.")
        node = matches[0]
    changed = text[: node.start_mark.index] + batch + text[node.end_mark.index :]
    profile["model_batch_id"] = batch
    expected = yaml.safe_load(text)
    expected["us_pipeline"] = pipeline
    if yaml.safe_load(changed) != expected:
        raise ValueError("Modification isolée du lot US impossible.")
    return raw, changed.encode("utf-8")


def _fingerprint(plan):
    return hashlib.sha256(canonical(plan)).hexdigest()


def _evaluate(root, payload, cursor, metadata, activate, *, lock=False):
    batch = payload["batch"]
    destination = safe_path(root, _prefix(batch)).parent
    files = payload["packages"][0]["files"]
    if destination.exists():
        local = _files(root, batch)
        if {r["path"] for r in local} != {r["path"] for r in files} or any(
            sha_file(safe_path(root, r["path"])) != r["sha256"] for r in files
        ):
            raise ValueError("Un modèle différent porte déjà cet identifiant. Aucun remplacement.")
    row, insert = model_metadata.target_row(cursor, batch, metadata, lock=lock)
    config = _configuration(root, batch, metadata["capabilities"]) if activate else None
    plan = {
        "batch": batch,
        "target": str(root),
        "backup_id": payload["id"],
        "manifest": _fingerprint(payload),
        "file_count": len(files),
        "install": not destination.exists(),
        "insert": insert,
        "activate": activate,
        "benchmark": row.get("benchmark_instrument_id"),
        "config_sha256": hashlib.sha256(config[0]).hexdigest() if config else None,
    }
    return dict(plan, fingerprint=_fingerprint(plan)), row, config


def _write_config(path, original, changed):
    if path.read_bytes() != original:
        raise ValueError("Configuration modifiée pendant l’import.")
    tmp = path.with_name(f".config-{uuid.uuid4().hex}.tmp")
    try:
        tmp.write_bytes(changed)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def transfer(root, folder, password, db, *, activate=False, approved_plan=None, cancel=None, on_progress=None):
    """Preview or install on the PC running T5.6. Never run a SQL script from the archive."""
    root, folder = checked_directory(root), checked_directory(folder)
    if not (root / "config.yaml").is_file() or type(activate) is not bool:
        raise ValueError("Ouvrir T5.6 depuis le projet cible installé.")
    payload = verify(folder, password, cancel=cancel, on_progress=on_progress)
    metadata = engine.private_json(folder, payload, "model_training_batch", password)
    if approved_plan is None:
        emit(on_progress, "RESTORE_PREFLIGHT")
        with db.connect("alpha_trade") as conn, conn.cursor() as cur:
            # Preview uses only the target DB and the authenticated package.
            plan, _, _ = _evaluate(root, payload, cur, metadata, activate)
            return plan
    with engine.maintenance(root, inventory.quiescent if activate else None, allow_ui=True, on_progress=on_progress):
        dest = safe_path(root, _prefix(payload["batch"])).parent
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".import-") as tmp:
            stage = Path(tmp)
            emit(on_progress, "STAGING")
            engine.extract_files(folder, payload, stage, password, cancel, on_progress)
            if _check(stage, payload["batch"]) != metadata["capabilities"]:
                raise ValueError("Caractéristiques du modèle différentes de la fiche du package.")
            prepared = (stage / _prefix(payload["batch"])).parent
            with db.connect("alpha_trade") as conn, conn.cursor() as cur:
                conn.begin()
                installed = False
                try:
                    plan, row, config = _evaluate(root, payload, cur, metadata, activate, lock=True)
                    if approved_plan != plan["fingerprint"]:
                        raise ValueError("Le projet ou le package a changé. Refaire la prévisualisation.")
                    engine.check_cancel(cancel)
                    emit(on_progress, "DATABASE_VALIDATION", database="alpha_trade")
                    if plan["insert"]:
                        model_metadata.insert(cur, row)
                    if plan["install"]:
                        emit(on_progress, "FILE_REPLACEMENT")
                        if dest.exists():
                            raise ValueError("Dossier apparu pendant l’import.")
                        prepared.rename(dest)
                        installed = True
                    conn.commit()
                except BaseException:
                    conn.rollback()
                    if installed:
                        dest.rename(prepared)
                    raise
                if config and config[0] != config[1]:
                    try:
                        _write_config(root / "config.yaml", *config)
                    except (OSError, ValueError) as exc:
                        raise ValueError(
                            "Modèle et fiche importés. Activation non effectuée, vérifier config.yaml."
                        ) from exc
    return dict(plan, status="IMPORTED", backup_profile=MODEL_ONLY)
