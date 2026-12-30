"""Reversible quarantine of local US PAPER artifacts, never a recursive deletion."""

import json
import os
import re
from uuid import uuid4

from .guard import ACCOUNTS
from .storage import OPS, Blocked


def write_json(path, data):
    tmp = path.with_name(path.name + "." + uuid4().hex + ".tmp")
    with tmp.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.flush()
        os.fsync(out.fileno())
    os.replace(tmp, path)


def checked(root, path):
    relative = path.relative_to(root)
    if not relative.parts or ".." in relative.parts or path.resolve() != root.resolve() / relative:
        raise Blocked("Chemin indirect ou extérieur au répertoire autorisé.")
    for part in (path, *path.parents):
        if part.is_symlink() or part.is_junction():
            raise Blocked("Lien ou jonction interdite pour la réinitialisation.")
        if part == root:
            break
    return relative


def _paper_step(step, record):
    if step in ("batch__us_pipeline", "batch__us_watcher_services"):
        return True
    if record.get("account_id") not in ACCOUNTS:
        return False
    command = record.get("command") or []
    summary = record.get("run_summary") or {}
    if "live" in command or any(
        str(summary.get(k)).lower() == "live" for k in ("broker_mode", "run_mode", "execution_mode")
    ):
        return False
    if step == "pipeline_workflow":
        return "risk_management" in command or "execution" in command
    return step in OPS or (step == "ml_predict" and "service.q051_paper.pipeline" in command)


def plan(root, run_ids, reset_virtual):
    paths = []
    for path in (root / "q051_paper").glob("*"):
        if re.fullmatch(r"q051-[a-f0-9]{32}", path.name) or (
            reset_virtual
            and re.fullmatch(
                r"(e28-pair-v1(?:-\d+c)?|pilot-v1|pilot-p2-p4-v1|virtual-signals-v1|p2-signals-v1|p3b-signals-v1|(?:b-witness|t3-virtual|p1-[ab]-virtual|p[24]-virtual|p1-a-p3b-virtual|p2-p4(?:-mixed)?-virtual|e(?:33|37|42|43|53|55|56|74|80|83|98)-virtual|e42-risk)-v1(?:-\d+c)?)", path.name
            )
        ):
            paths.append(path)
    for name in ("us_pipeline", "us_watcher_services"):
        paths.extend((root / "operations" / name).glob(name + "-*"))
    for path in (root / "options_directional").glob("opt-*"):
        if not re.fullmatch("opt-[a-f0-9]{32}", path.name):
            continue
        report = path / "report.json"
        if report.exists() and json.loads(report.read_bytes()).get("account_id") not in ACCOUNTS:
            continue
        # These immutable PAPER bundles can't be partially reset without reopening a claim.
        if any(
            not any(sub.name.startswith(f"account-{a}-") for a in ACCOUNTS) for sub in (path / "accounts").glob("*")
        ):
            raise Blocked("Analyse options partagée avec un compte extérieur au périmètre.")
        paths.append(path)
    paths.extend(p for p in (root / "protection_states").glob("*.json") if p.stem in run_ids)
    paths.extend(p for p in (root / "daily_reconciliation").glob("reco_*") if p.stem.rsplit("_", 1)[-1] in ACCOUNTS)
    paths.extend(p for p in (root / "risk_decision_audit").glob("*.json") if p.stem[11:] in run_ids)
    runs = root / "ihm_pipeline_runs"
    removed = set()
    for step in (*OPS, "pipeline_workflow", "ml_predict", "batch__us_pipeline", "batch__us_watcher_services"):
        for file in (runs / step).glob("*/record.json"):
            record = json.loads(file.read_bytes())
            if _paper_step(step, record):
                if file.parent.name != record.get("run_id"):
                    raise Blocked("Identité du traitement IHM incohérente.")
                removed.add(file.parent.name)
                paths.append(file.parent)
    return [checked(root, p) for p in paths], removed


class Quarantine:
    def __init__(self, root, dest):
        self.root, self.dest = root, dest
        self.moved = []
        self.index = root / "ihm_pipeline_runs/history_index.json"
        self.entries = {}

    def archive(self, paths, removed):
        write_json(self.dest / "paths.json", [p.as_posix() for p in paths])
        for rel in paths:
            src, dst = self.root / rel, self.dest / "files" / rel
            checked(self.root, src)
            checked(self.dest, dst)
            dst.parent.mkdir(exist_ok=True, parents=True)
            if dst.exists():
                raise Blocked("Conflit de sauvegarde.")
            src.rename(dst)
            self.moved.append((src, dst))
        if self.index.exists():
            checked(self.root, self.index)
            index = json.loads(self.index.read_bytes())
            entries = {k: v for k, v in index.items() if k in removed or _paper_step(v.get("step_key"), v)}
            if entries:
                write_json(self.dest / "history_entries.json", entries)
                self.entries = entries
                write_json(self.index, {k: v for k, v in index.items() if k not in entries})

    def rollback(self):
        for src, dst in reversed(self.moved):
            if src.exists():
                raise Blocked("Restauration manuelle nécessaire, un fichier a été recréé.")
            dst.rename(src)
        if self.entries:
            index = json.loads(self.index.read_bytes())
            write_json(self.index, {**self.entries, **index})
