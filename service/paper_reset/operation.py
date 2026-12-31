"""Run only on explicit operator confirmation. Alpaca interactions are GET-only."""

import hashlib
import hmac
import json
import os
import time
from contextlib import ExitStack, contextmanager, nullcontext
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import text

from common.config_loader import load_config
from database.connection import get_sqlalchemy_engine
from service.alpaca.accounts import AccountRegistry
from service.q051_paper.virtual_reset import exclusive as virtual_exclusive

from . import files, storage
from .guard import ACCOUNTS, EPOCH, MARKER, ROOT
from .storage import Blocked


def config():
    cfg = load_config().get("us_pipeline", {}).get("paper_account_reset", {})
    if not isinstance(cfg, dict) or cfg.get("enabled") is not True:
        raise Blocked("Réinitialisation désactivée dans config.yaml.")
    accounts = cfg.get("account_ids")
    if not isinstance(accounts, list) or sorted(accounts) != list(ACCOUNTS):
        raise Blocked("Les trois identifiants default, test1 et test2 sont requis.")
    if cfg.get("backup_before_reset") is not True:
        raise Blocked("Activez backup_before_reset pour autoriser le nettoyage.")
    if not isinstance(cfg.get("confirmation_code"), str) or not cfg["confirmation_code"].strip():
        raise Blocked("Code de confirmation absent ou invalide dans config.yaml.")
    return cfg


def _registry():
    registry = AccountRegistry()
    cached = AccountRegistry.get()
    for alias in ACCOUNTS:
        if alias not in registry.list_account_ids() or registry.resolve(alias).mode != "paper":
            raise Blocked(f"{alias} doit être configuré en PAPER.")
        if alias not in cached.list_account_ids() or cached.resolve(alias) != registry.resolve(alias):
            raise Blocked(f"{alias} · clés ou mode modifiés. Rechargez les services avant de réessayer.")
    return registry


def preview():
    cfg = config()
    _registry()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    with engine.connect() as conn:
        conn.exec_driver_sql("START TRANSACTION READ ONLY")
        if conn.scalar(text("SELECT DATABASE()")) != "alpha_trade":
            raise Blocked("Base US requise.")
        report = storage.counts(conn)
    return report, cfg.get("reset_virtual_pilot") is True


def broker_state(*, ignore_open_positions_orders=False):
    from common.verified_http import verified_session

    registry = _registry()
    identities = {}
    for alias in ACCOUNTS:
        acct = registry.resolve(alias)
        try:
            with verified_session() as session:
                session.headers.update({"APCA-API-KEY-ID": acct.api_key, "APCA-API-SECRET-KEY": acct.secret_key})

                def read(path, alias=alias):
                    r = session.get("https://paper-api.alpaca.markets/v2/" + path, timeout=10, allow_redirects=False)
                    if r.status_code != 200:
                        raise Blocked(f"{alias} · vérification Alpaca PAPER refusée (HTTP {r.status_code}).")
                    return r.json()

                identity = read("account")["id"]
                if not isinstance(identity, str) or not identity.strip():
                    raise Blocked(f"{alias} · identité Alpaca inconnue.")
                if not ignore_open_positions_orders and (read("positions") != [] or read("orders?status=open&limit=1") != []):
                    raise Blocked(
                        f"{alias} · position ou ordre encore ouvert chez Alpaca. "
                        "Aucune vente ou annulation automatique."
                    )
                history = read("orders?status=all&limit=1")
                if not isinstance(history, list):
                    raise Blocked(f"{alias} · historique Alpaca non vérifiable.")
                identities[alias] = (hashlib.sha256(identity.encode()).hexdigest(), bool(history))
        except Blocked:
            raise
        except Exception:
            raise Blocked(f"{alias} · impossible de contrôler le compte PAPER chez Alpaca.") from None
    if len({x[0] for x in identities.values()}) != len(ACCOUNTS):
        raise Blocked("Les trois comptes PAPER doivent être distincts.")
    return identities


def _idle(engine, *, watchers_allowed):
    import psutil

    from ihm.services.process_registry import list_active_pipeline_runs

    for run in list_active_pipeline_runs():
        step = run.get("step_key", "")
        if watchers_allowed and step == "execution_protection_watch_service_local":
            continue
        if step in (*storage.OPS, "pipeline_workflow", "batch__us_pipeline", "batch__us_watcher_services"):
            raise Blocked(f"Traitement en cours ou planifié · {step}.")
    for proc in psutil.process_iter(["cmdline"]):
        cmd = proc.info["cmdline"] or []
        if (
            "service.forward_pit.batch" in cmd
            and ("us_pipeline" in cmd or "us_watcher_services" in cmd)
            or any(
                x in cmd
                for x in (
                    "service.q051_paper.pipeline",
                    "risk_management",
                    "service.options_directional.pipeline",
                    "service.llm_directional.pipeline",
                )
            )
            or any(arg.lower().endswith("run_execution.py") for arg in cmd)
        ):
            raise Blocked("Processus de pipeline, risque ou exécution en cours.")
    with engine.connect() as conn:
        if conn.scalar(
            text(f"""SELECT 1 FROM pit_collection_runs WHERE {storage.BATCH}
                AND status='RUNNING' AND started_at >= UTC_TIMESTAMP()-INTERVAL 24 HOUR LIMIT 1""")
        ):
            raise Blocked("Un batch US récent est toujours déclaré RUNNING.")
        if conn.scalar(
            text(f"""SELECT 1 FROM execution_locks WHERE {storage.ACCOUNT}
                AND expires_at >= UTC_TIMESTAMP() LIMIT 1""")
        ):
            raise Blocked("Verrou d’exécution actif sur un compte PAPER.")


def _stop_watchers(engine):
    import socket

    import psutil

    from service.forward_pit.watcher_startup import find_running_service

    with engine.connect() as conn:
        rows = list(
            conn.execute(
                text(f"""SELECT hostname,pid,account_id FROM watcher_heartbeats
                  WHERE {storage.QUERIES["watcher_heartbeats"]}""")
            )
        )
    deadline = time.monotonic() + 35
    for host, pid, alias in rows:
        if host.lower() != socket.gethostname().lower():
            raise Blocked(f"{alias} · watcher distant, arrêt local impossible.")
        if not find_running_service(alias) and psutil.pid_exists(int(pid)):
            raise Blocked(f"{alias} · identité du processus watcher à vérifier.")
    while any(find_running_service(a) for a in ACCOUNTS):
        if time.monotonic() >= deadline:
            raise Blocked("Watcher PAPER encore actif après 35 secondes. Réessayez après son arrêt. "
                          "Le bouton de l’étape 12.bis ne contrôle que les services lancés par l’IHM ; "
                          "un watcher démarré par un batch peut ne pas y apparaître.")
        time.sleep(0.5)
    if any(psutil.pid_exists(int(pid)) for _, pid, _ in rows):
        raise Blocked("Un processus associé à un watcher est toujours actif.")
    _idle(engine, watchers_allowed=False)


@contextmanager
def _exclusive(engine, token, progress, *, ignore_open_positions_orders=False):
    from execution_engine.db_io import ExecutionRepository
    from ihm.services.pipeline_lock import acquire_lock, release_lock

    lock = acquire_lock("pipeline", owner="paper_reset", run_id=token)
    try:
        if MARKER.exists():
            raise Blocked("Réinitialisation déjà active ou interrompue. Vérifiez le dernier rapport.")
        _idle(engine, watchers_allowed=True)
        progress("Contrôle des trois comptes chez Alpaca en lecture seule", 0.02)
        identities = broker_state(ignore_open_positions_orders=ignore_open_positions_orders)
        with MARKER.open("x") as out:
            json.dump({"pid": os.getpid(), "operation": token}, out)
        try:
            progress("Arrêt des watchers PAPER entre deux cycles", 0.05)
            _stop_watchers(engine)
            repo = ExecutionRepository(engine)
            with ExitStack() as stack:
                for alias in ACCOUNTS:
                    for key in (alias, "watcher:" + alias):
                        if not repo.acquire_execution_lock(account_id=key, exec_run_id=token, ttl_seconds=7200):
                            raise Blocked(f"Verrou encore actif pour {key}.")
                        stack.callback(repo.release_execution_lock, account_id=key, exec_run_id=token)
                yield identities
        except Uncertain:
            raise
        except BaseException:
            MARKER.unlink()
            raise
        else:
            MARKER.unlink()
    finally:
        release_lock(lock)


class Uncertain(Blocked):
    """Keep the maintenance marker on an indeterminate commit or failed restoration."""


def _transaction(engine, dest, identities, reset_virtual, progress, *, ignore_open_positions_orders=False):
    from ihm.services.process_registry import _REGISTRY_LOCK

    quarantine = files.Quarantine(ROOT, dest)
    epoch = json.loads(EPOCH.read_bytes()) if EPOCH.exists() else {}
    retired = set(epoch.get("retired", []))
    retired.update(uid for uid, traded in identities.values() if traded)
    if epoch:
        files.write_json(dest / "previous_epoch.json", epoch)
    report = {
        "accounts": list(ACCOUNTS),
        "reset_virtual": reset_virtual,
        "ignore_open_positions_orders": ignore_open_positions_orders,
        "backup": str(dest),
        "replace": [a for a, (uid, _) in identities.items() if uid in retired],
    }
    manifest = dest / "manifest.json"
    committing = False
    try:
        with engine.connect() as conn, conn.begin():
            progress("Contrôle des tables US et du périmètre PAPER", 0.09)
            storage.verify_leases(conn, dest.name)
            storage.validate_scope(conn)
            paths, removed = files.plan(ROOT, storage.file_ids(conn), reset_virtual)
            report["counts"] = storage.backup(conn, dest, progress)
            report["files"] = len(paths)
            report["restore_order"] = list(reversed(storage.QUERIES))
            files.write_json(manifest, dict(report, status="BACKED_UP"))
            progress("Mise en quarantaine des anciens traitements", 0.7)
            with _REGISTRY_LOCK:
                quarantine.archive(paths, removed)
            storage.purge(conn, report["counts"], progress)
            progress("Dernière vérification des comptes et des verrous", 0.97)
            if identities != broker_state(ignore_open_positions_orders=ignore_open_positions_orders):
                raise Blocked("Comptes modifiés pendant le nettoyage.")
            storage.verify_leases(conn, dest.name)
            report["cutoff"] = datetime.now(UTC).isoformat()
            files.write_json(manifest, dict(report, status="COMMIT_PENDING"))
            committing = True
        files.write_json(EPOCH, {"cutoff": report["cutoff"], "retired": sorted(retired)})
        files.write_json(manifest, dict(report, status="COMPLETED"))
        AccountRegistry.reset()
        return report
    except BaseException as exc:
        if not committing:
            try:
                with _REGISTRY_LOCK:
                    quarantine.rollback()
                files.write_json(manifest, dict(report, status="ROLLED_BACK"))
            except BaseException:
                raise Uncertain(f"Restauration à vérifier. Lancements bloqués. Dossier {dest}") from None
            if isinstance(exc, Blocked):
                raise
            raise Blocked(f"Opération annulée ({type(exc).__name__}). Rapport dans {dest}") from None
        raise Uncertain(f"Validation SQL ou finalisation à vérifier. Lancements bloqués. Dossier {dest}") from None


def reset(code, *, confirmed, reset_virtual, progress, ignore_open_positions_orders=False):
    cfg = config()
    if (
        confirmed is not True
        or type(reset_virtual) is not bool
        or type(ignore_open_positions_orders) is not bool
        or not isinstance(code, str)
        or not hmac.compare_digest(code.encode(), cfg["confirmation_code"].encode())
    ):
        raise Blocked("Confirmation requise ou code incorrect.")
    _registry()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    token = "reset-" + uuid4().hex[:20]
    with _exclusive(engine, token, progress, ignore_open_positions_orders=ignore_open_positions_orders) as identities:
        dest = ROOT.parent / "backups" / "paper_reset" / token
        files.checked(ROOT.parent, dest)
        dest.mkdir(parents=True, exist_ok=False)
        with virtual_exclusive(ROOT / "q051_paper") if reset_virtual else nullcontext():
            return _transaction(engine, dest, identities, reset_virtual, progress,
                                ignore_open_positions_orders=ignore_open_positions_orders)
