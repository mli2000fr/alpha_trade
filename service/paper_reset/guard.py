"""Shared by the US scheduler, execution and watcher processes."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "artifacts"
MARKER = ROOT / ".us-paper-reset.json"
EPOCH = ROOT / ".us-paper-epoch.json"
ACCOUNTS = ("default", "test1", "test2")


def stopping(account=None):
    return (account or "default") in ACCOUNTS and MARKER.exists()


def check_available(account=None):
    if stopping(account):
        raise RuntimeError("Réinitialisation PAPER en cours ou à vérifier. Lancement suspendu.")


def check_selection(account, completed):
    check_available(account)
    if account in ACCOUNTS and EPOCH.exists():
        cutoff = datetime.fromisoformat(json.loads(EPOCH.read_bytes())["cutoff"])
        if completed.tzinfo is None:
            completed = completed.replace(tzinfo=UTC)
        if completed <= cutoff:
            raise ValueError("Analyse LLM antérieure à la réinitialisation PAPER.")


def check_identity(account, read_account):
    if (account or "default") not in ACCOUNTS or not EPOCH.exists():
        return
    retired = json.loads(EPOCH.read_bytes())["retired"]
    if retired:
        uid = read_account()["id"]
        if not uid or hashlib.sha256(uid.encode()).hexdigest() in retired:
            raise ValueError(
                "Ancien compte PAPER archivé. Configurez les clés du nouveau compte puis rechargez les services."
            )
