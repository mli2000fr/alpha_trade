"""US PAPER scope shared by preview, streaming SQL backup, deletion and verification."""

import gzip
import os

from sqlalchemy import text

from .guard import ACCOUNTS

# Only literals from this static allowlist ever enter SQL.
IDS = "('default','test1','test2')"
ACCOUNT = "account_id IN " + IDS
PAPER = ACCOUNT + " AND broker_mode='paper'"
OPS = (
    "execution",
    "risk_management",
    "execution_protection_watch_service_local",
    "execution_protection_watch",
    "execution_protection_watch_service",
    "corporate_actions_apply",
)
SUMMARY = ACCOUNT + " AND step_key IN " + str(OPS)
BATCH = "batch_name IN ('us_pipeline','us_watcher_services')"
MODE_TABLES = (
    "execution_runs",
    "execution_positions",
    "execution_kill_switch_runs",
    "execution_winner_campaigns",
    "execution_winner_account_guards",
    "broker_account_snapshots",
    "broker_positions_snapshots",
)
# The event table has no account_id. Watcher adoptions are linked by broker orders.
EVENTS = f"""exec_run_id IN (SELECT exec_run_id FROM execution_runs WHERE {PAPER}
    UNION SELECT exec_run_id FROM execution_broker_orders WHERE {ACCOUNT}
    UNION SELECT exec_run_id FROM execution_broker_fills WHERE {ACCOUNT}
    UNION SELECT exec_run_id FROM execution_order_requests WHERE {ACCOUNT})"""
QUERIES = {
    "execution_events": EVENTS,
    **dict.fromkeys(
        (
            "execution_reconciliation_results",
            "execution_targets_snapshot",
            "execution_position_lots",
            "execution_broker_fills",
            "execution_broker_orders",
            "execution_order_requests",
            "broker_statements",
            "account_risk_snapshots",
            "portfolio_cash_ledger",
            "portfolio_targets",
            "risk_decisions",
            "corporate_actions_applications",
        ),
        ACCOUNT,
    ),
    **dict.fromkeys(MODE_TABLES[1:], PAPER),
    "execution_runs": PAPER,
    "corporate_actions_audit_runs": ACCOUNT + " AND run_kind='apply'",
    "watcher_heartbeats": ACCOUNT + " AND watcher_name='execution_protection_watcher'",
    "run_business_summaries": SUMMARY,
    "run_summaries": SUMMARY,
    "pit_collection_runs": BATCH,
}


class Blocked(RuntimeError):
    """User-safe refusal, never include credentials or raw SQL."""


def validate_scope(conn):
    if conn.scalar(text("SELECT DATABASE()")) != "alpha_trade":
        raise Blocked("La réinitialisation est réservée à la base US alpha_trade.")
    tables = set(QUERIES) | {"execution_locks"}
    transactional = set(
        conn.scalars(
            text("SELECT table_name FROM information_schema.tables WHERE table_schema=DATABASE() AND engine='InnoDB'")
        )
    )
    if not tables <= transactional:
        raise Blocked("Tables absentes ou non transactionnelles · " + ", ".join(sorted(tables - transactional)))
    for table in MODE_TABLES:
        if conn.scalar(
            text(f"SELECT 1 FROM {table} WHERE {ACCOUNT} AND (broker_mode IS NULL OR broker_mode <> 'paper') LIMIT 1")
        ):
            raise Blocked(f"Historique LIVE ou ambigu dans {table}. Aucun nettoyage autorisé.")
    for table in ("run_summaries", "run_business_summaries"):
        if conn.scalar(
            text(f"""SELECT 1 FROM {table} WHERE {SUMMARY} AND
                (LOWER(JSON_UNQUOTE(JSON_EXTRACT(summary_json,'$.broker_mode')))='live'
                OR LOWER(JSON_UNQUOTE(JSON_EXTRACT(summary_json,'$.run_mode')))='live') LIMIT 1""")
        ):
            raise Blocked("Historique LIVE partagé avec un compte ciblé.")
    if conn.scalar(
        text(
            f"SELECT 1 FROM execution_runs WHERE {ACCOUNT} AND market_code IS NOT NULL "
            "AND market_code <> 'US_EQ' LIMIT 1"
        )
    ):
        raise Blocked("Historique partagé avec un autre marché.")


def verify_leases(conn, token):
    locks = set(
        conn.scalars(
            text("""SELECT account_id FROM execution_locks
        WHERE locked_by_run_id=:token AND expires_at>UTC_TIMESTAMP() FOR UPDATE"""),
            {"token": token},
        )
    )
    if locks != set(ACCOUNTS) | {f"watcher:{a}" for a in ACCOUNTS}:
        raise Blocked("Réservation des comptes perdue. Transaction annulée.")


def counts(conn):
    result = {t: conn.scalar(text(f"SELECT COUNT(*) FROM {t} WHERE {where}")) for t, where in QUERIES.items()}
    result["open_positions"] = conn.scalar(
        text(f"SELECT COUNT(*) FROM execution_positions WHERE {PAPER} AND net_qty <> 0")
    )
    return result


def file_ids(conn):
    ids = set()
    for table, field in [
        ("execution_runs", "exec_run_id"),
        ("execution_broker_orders", "exec_run_id"),
        ("risk_decisions", "run_id"),
        ("portfolio_targets", "run_id"),
        ("run_summaries", "entity_run_id"),
        ("run_summaries", "source_run_id"),
    ]:
        where = QUERIES[table]
        if table == "run_summaries":
            where += " AND step_key IN ('risk_management','execution')"
        ids.update(conn.scalars(text(f"SELECT DISTINCT {field} FROM {table} WHERE {where}")))
    return ids - {None, ""}


def backup(conn, dest, progress):
    """Stream MySQL inserts, without DDL, into one gzip per table. Do not fetch all snapshots."""
    saved = {}
    raw = conn.connection.driver_connection
    if "NO_BACKSLASH_ESCAPES" in str(conn.scalar(text("SELECT @@session.sql_mode"))):
        raise Blocked("Mode SQL incompatible avec la sauvegarde.")
    for i, (table, where) in enumerate(QUERIES.items()):
        progress(f"Sauvegarde · {table}", 0.12 + 0.57 * i / len(QUERIES))
        count = 0
        path = dest / (table + ".sql.gz")
        with path.open("xb") as file, raw.cursor() as fmt:
            with gzip.GzipFile(fileobj=file, mode="wb", compresslevel=1) as stream:
                stream.write(b"SET NAMES utf8mb4;\nSET SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO';\n")
                with conn.execute(
                    text(f"SELECT * FROM {table} WHERE {where} FOR UPDATE").execution_options(stream_results=True)
                ) as rows:
                    keys = tuple(rows.keys())
                    columns = ",".join(f"`{k}`" for k in keys)
                    stmt = f"INSERT INTO `{table}` ({columns}) VALUES (" + ",".join(["%s"] * len(keys)) + ");\n"
                    for row in rows:
                        stream.write(fmt.mogrify(stmt, tuple(row)).encode("utf-8"))
                        count += 1
                        if count % 25000 == 0:
                            progress(f"Sauvegarde · {table} · {count:,} lignes", 0.12 + 0.57 * i / len(QUERIES))
            file.flush()
            os.fsync(file.fileno())
        # Read through the gzip footer to verify its CRC before any DELETE.
        with gzip.open(path, "rb") as check:
            while check.read(1024 * 1024):
                pass
        saved[table] = count
    return saved


def purge(conn, saved, progress):
    for i, (table, where) in enumerate(QUERIES.items()):
        progress(f"Nettoyage · {table}", 0.73 + 0.22 * i / len(QUERIES))
        n = conn.execute(text(f"DELETE FROM {table} WHERE {where}")).rowcount
        if n != saved[table]:
            raise Blocked(f"Données modifiées pendant le nettoyage de {table}.")
    if any(counts(conn).values()):
        raise Blocked("Contrôle final non conforme. Nettoyage annulé.")
