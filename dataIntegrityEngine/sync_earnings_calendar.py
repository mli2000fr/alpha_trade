from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

import requests

from common.utils import configure_root_logging
from common.verified_http import verified_session
from database.cleaning_audits import record_earnings_audit_run
from database.selector_reference import list_symbols_for_source, normalize_symbol_source, upsert_earnings_calendar
from service._http_retry import CircuitOpenError
from service.finnhub.clientFinnhub import FinnhubPermissionError, MIN_REQUEST_INTERVAL_SECONDS, fetch_earnings_calendar
from service.sec.clientEdgar import fetch_company_facts, ticker_to_cik

LOGGER = logging.getLogger(__name__)
RUN_SUMMARY_PREFIX = "::alpha_trade_run_summary::"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIN_BATCH_SIZE = 25
MAX_BATCH_SIZE = 100
DEFAULT_BATCH_SIZE = 50
DEFAULT_RESUME = True
MAX_CIRCUIT_WAIT_SECONDS = 65.0
DEFAULT_BOOKMARK_PATH = PROJECT_ROOT / "artifacts" / "finnhub_cache" / "sync_earnings_calendar_bookmark.json"


class SyncEarningsCalendarError(RuntimeError):
    def __init__(self, message: str, *, summary: dict[str, object]) -> None:
        super().__init__(message)
        self.summary = dict(summary)


def _fetch_finnhub_with_cooldown(symbol, start, end, session):
    """Retry this same symbol once after the host's bounded cooldown."""
    kwargs = dict(from_date=start.isoformat(), to_date=end.isoformat(), session=session)
    try:
        return fetch_earnings_calendar(symbol, **kwargs)
    except CircuitOpenError as exc:
        remaining = exc.retry_after_seconds
        if remaining is None or not 0 <= remaining < MAX_CIRCUIT_WAIT_SECONDS - 1:
            raise
        delay = remaining + 1
        LOGGER.warning('Finnhub earnings: circuit ouvert, attente %.1fs puis reprise %s', delay, symbol)
        time.sleep(delay)
        return fetch_earnings_calendar(symbol, **kwargs)


def _utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _build_run_id(prefix: str) -> str:
    return f"{prefix}-{_utc_now_naive().strftime('%Y%m%d%H%M%S')}-{uuid4().hex[:6]}"


def _emit_run_summary(summary: dict[str, object]) -> None:
    print(
        f"{RUN_SUMMARY_PREFIX}{json.dumps(summary, ensure_ascii=False, sort_keys=True, default=str)}",
        flush=True,
    )


def _coerce_bookmark_path(path: str | Path | None) -> Path:
    return Path(path) if path is not None else DEFAULT_BOOKMARK_PATH


def _default_bookmark_state(*, context: dict[str, object]) -> dict[str, Any]:
    return {
        "completed_symbols": [],
        "started_at": None,
        "last_updated_at": None,
        "context": context,
    }


def load_bookmark(path: str | Path | None = None) -> dict[str, Any]:
    resolved = _coerce_bookmark_path(path)
    if not resolved.exists():
        return _default_bookmark_state(context={})
    try:
        payload = json.loads(resolved.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - bookmark best-effort.
        LOGGER.warning("Sync earnings calendar | bookmark illisible (%s) -> reset", exc)
        return _default_bookmark_state(context={})
    if not isinstance(payload, dict):
        LOGGER.warning("Sync earnings calendar | bookmark invalide (payload non-dict) -> reset")
        return _default_bookmark_state(context={})
    payload.setdefault("completed_symbols", [])
    payload.setdefault("started_at", None)
    payload.setdefault("last_updated_at", None)
    payload.setdefault("context", {})
    return payload


def save_bookmark(path: str | Path | None, state: dict[str, Any]) -> None:
    resolved = _coerce_bookmark_path(path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(json.dumps(state, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def clear_bookmark(path: str | Path | None = None) -> None:
    resolved = _coerce_bookmark_path(path)
    if resolved.exists():
        resolved.unlink()


def _normalize_bookmark_symbols(values: object) -> list[str]:
    if not isinstance(values, list):
        return []
    return sorted({str(symbol).strip().upper() for symbol in values if str(symbol).strip()})


def _build_bookmark_context(*, start: date, end: date, limit: int | None, symbol_source: str | None, provider: str) -> dict[str, object]:
    return {
        "from_date": start.isoformat(),
        "to_date": end.isoformat(),
        "limit": limit,
        "symbol_source": normalize_symbol_source(symbol_source),
        "provider": provider,
    }


def _resolve_bookmark_state(
    path: Path,
    *,
    resume: bool,
    context: dict[str, object],
) -> tuple[dict[str, Any], set[str]]:
    if not resume:
        if path.exists():
            LOGGER.info("Sync earnings calendar | bookmark ignore car --no-resume actif | path=%s", path)
        return _default_bookmark_state(context=context), set()

    state = load_bookmark(path)
    previous_context = state.get("context")
    if previous_context != context:
        if _normalize_bookmark_symbols(state.get("completed_symbols")):
            LOGGER.info(
                "Sync earnings calendar | bookmark reset (contexte différent) | path=%s previous=%s current=%s",
                path,
                previous_context,
                context,
            )
        return _default_bookmark_state(context=context), set()

    completed_symbols = set(_normalize_bookmark_symbols(state.get("completed_symbols")))
    state["completed_symbols"] = sorted(completed_symbols)
    state["context"] = context
    return state, completed_symbols


def _normalize_rows(rows: list[dict[str, Any]]) -> list[dict[str, object]]:
    normalized_rows: list[dict[str, object]] = []
    for row in rows:
        earnings_date = row.get("date") or row.get("earningsDate")
        if not earnings_date:
            continue
        normalized_rows.append(
            {
                "symbol": str(row.get("symbol") or "").strip().upper(),
                "earnings_date": earnings_date,
                "eps_estimate": row.get("epsEstimate"),
                "eps_actual": row.get("epsActual"),
                "revenue_estimate": row.get("revenueEstimate"),
                "revenue_actual": row.get("revenueActual"),
                "fiscal_period": row.get("quarter") or row.get("fiscalPeriod"),
                "_calendar_evidence": {
                    "provider": "finnhub", "fiscal_year": row.get("year"),
                    "observed_at": datetime.now(timezone.utc).isoformat(),
                },
            }
        )
    return normalized_rows


def _validate_batch_size(batch_size: int) -> None:
    if batch_size < MIN_BATCH_SIZE or batch_size > MAX_BATCH_SIZE:
        raise ValueError(
            f"batch_size doit être compris entre {MIN_BATCH_SIZE} et {MAX_BATCH_SIZE} symboles."
        )


# ── Provider SEC EDGAR (backfill historique PIT, réalisés uniquement) ──

_EPS_TAGS = (
    "EarningsPerShareDiluted",
    "EarningsPerShareBasic",
    "EarningsPerShareBasicAndDiluted",
    "NetIncomeLossPerOutstandingLimitedPartnershipUnit",
    "NetIncomeLossPerOutstandingLimitedPartnershipUnitBasic",
    "NetIncomeLossPerOutstandingLimitedPartnershipUnitDiluted",
    "NetIncomeLossNetOfTaxPerOutstandingLimitedPartnershipUnitDiluted",
    "NetIncomeLossPerOutstandingLimitedPartnershipUnitBasicNetOfTax",
)
_REV_TAGS = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
)
# 10-Q/10-K = domestiques ; 20-F(/A) = émetteurs privés étrangers (annuel FY uniquement).
_ACCEPTED_FORMS = ("10-Q", "10-K", "20-F", "20-F/A")


def _pick_quarterly_facts(
    us_gaap: dict[str, Any], tags: tuple[str, ...]
) -> dict[tuple[int, str], dict[str, object]]:
    """Dernière valeur déposée par (année fiscale, période) pour les tags donnés.

    Priorité : dépôt le plus récent ; puis ``end`` le plus tardif (le fait du
    trimestre courant bat les comparatives des années précédentes) ; à ``end``
    égal, durée la plus courte (le trimestre bat le cumul YTD) ; puis tag.
    Les conventions ``frame`` varient selon les émetteurs (Apple : trimestre
    sans frame ; Alcoa : trimestre avec frame) — elles ne sont donc PAS utilisées.
    """
    best: dict[tuple[int, str], dict[str, object]] = {}
    for tag_rank, tag in enumerate(tags):
        block = us_gaap.get(tag)
        if not isinstance(block, dict):
            continue
        units = block.get("units") or {}
        for unit_key, entries in units.items():
            if not isinstance(entries, list) or not str(unit_key).lower().startswith("usd"):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                if entry.get("form") not in _ACCEPTED_FORMS:
                    continue
                fp = str(entry.get("fp") or "")
                if fp not in ("Q1", "Q2", "Q3", "Q4", "FY"):
                    continue
                try:
                    fy = int(entry["fy"])
                    val = float(entry["val"])
                    filed = str(entry.get("filed") or "")[:10]
                except (KeyError, TypeError, ValueError):
                    continue
                if not filed:
                    continue
                end_raw = str(entry.get("end") or "")[:10]
                start_raw = str(entry.get("start") or "")[:10]
                try:
                    duration_days = (date.fromisoformat(end_raw) - date.fromisoformat(start_raw)).days
                except ValueError:
                    duration_days = 100000
                rank = (filed, end_raw, -duration_days, -tag_rank)
                key = (fy, fp)
                current = best.get(key)
                if current is None or rank > tuple(current["rank"]):  # type: ignore[index]
                    best[key] = {
                        "val": val,
                        "filed": filed,
                        "end": end_raw,
                        "tag_rank": tag_rank,
                        "fy": fy,
                        "fp": fp,
                        "rank": rank,
                    }
    return best


def _fetch_sec_earnings(symbol: str, *, from_date: date, to_date: date) -> list[dict[str, object]]:
    """Réalisés SEC EDGAR pour un symbole, PIT-safe (earnings_date = date de dépôt).

    ``eps_estimate`` / ``revenue_estimate`` = même période de l'exercice précédent
    (baseline YoY : EDGAR ne fournit pas de consensus analyste).
    """
    cik = ticker_to_cik(symbol)
    data = fetch_company_facts(cik)
    us_gaap = (data.get("facts") or {}).get("us-gaap") or {}
    eps_map = _pick_quarterly_facts(us_gaap, _EPS_TAGS)
    rev_map = _pick_quarterly_facts(us_gaap, _REV_TAGS)
    rows: list[dict[str, object]] = []
    window_lo = from_date.isoformat()
    window_hi = to_date.isoformat()
    for (fy, fp), eps_e in sorted(eps_map.items()):
        filed = str(eps_e["filed"])
        if filed < window_lo or filed > window_hi:
            continue
        prev = eps_map.get((fy - 1, fp))
        rev_e = rev_map.get((fy, fp))
        rev_prev = rev_map.get((fy - 1, fp))
        rows.append({
            "symbol": str(symbol).strip().upper(),
            "earnings_date": filed,
            "eps_estimate": prev["val"] if prev else None,
            "eps_actual": eps_e["val"],
            "revenue_estimate": rev_prev["val"] if rev_prev else None,
            "revenue_actual": rev_e["val"] if rev_e else None,
            "fiscal_period": f"{fy}{fp}",
        })
    return rows

def _resolve_universe(
    *,
    symbol_source: str | None,
    symbols_file: str | Path | None,
    limit: int | None,
) -> tuple[list[str], str]:
    """Résout la liste de symboles du run.

    ``symbols_file`` (fichier d'univers texte, même format que
    ``analyst_snapshot_collection.symbols_file``) est PRIORITAIRE : il permet
    au batch earnings d'utiliser exactement le même univers que le batch
    ``analyst_snapshot_collect``. Si ce fichier est absent/inaccessible → repli
    ``active-tradable`` (log warning). Sinon on retombe sur ``symbol_source``
    (``active-tradable`` par défaut).
    """
    if symbols_file:
        if limit is not None and limit < 1:
            raise ValueError("limit doit être supérieur ou égal à 1.")
        from analyst_research.universe import read_symbols_file

        try:
            symbols = read_symbols_file(symbols_file)
        except OSError as exc:  # fichier absent/inaccessible → repli active-tradable.
            LOGGER.warning(
                "sync_earnings_calendar — symbols_file introuvable/inaccessible "
                "(%s : %s) => repli univers active-tradable (~13 600)",
                symbols_file,
                exc,
            )
            symbols = None
        if symbols is not None:
            label = f"universe-file:{Path(symbols_file).name}"
            return symbols[:limit] if limit is not None else symbols, label
    resolved = normalize_symbol_source(symbol_source)
    return list_symbols_for_source(resolved, limit=limit), resolved


def sync_earnings_calendar(
    *,
    from_date: date | None = None,
    to_date: date | None = None,
    limit: int | None = None,
    symbol_source: str | None = None,
    symbols_file: str | Path | None = None,
    sleep_seconds: float = MIN_REQUEST_INTERVAL_SECONDS,
    log_every: int = 25,
    batch_size: int = DEFAULT_BATCH_SIZE,
    resume: bool = DEFAULT_RESUME,
    bookmark_path: str | Path | None = None,
    provider: str = "finnhub",
) -> dict[str, object]:
    if sleep_seconds < 0:
        raise ValueError("sleep_seconds doit être supérieur ou égal à 0.")
    if provider not in ("finnhub", "sec"):
        raise ValueError("provider doit être 'finnhub' ou 'sec'.")
    _validate_batch_size(batch_size)

    start = from_date or date.today() - timedelta(days=7)
    end = to_date or date.today() + timedelta(days=30)
    symbols, resolved_symbol_source = _resolve_universe(
        symbol_source=symbol_source,
        symbols_file=symbols_file,
        limit=limit,
    )
    resolved_bookmark_path = _coerce_bookmark_path(bookmark_path)
    bookmark_context = _build_bookmark_context(start=start, end=end, limit=limit, symbol_source=resolved_symbol_source, provider=provider)
    bookmark_state, completed_symbols = _resolve_bookmark_state(
        resolved_bookmark_path,
        resume=resume,
        context=bookmark_context,
    )
    pending_symbols = [symbol for symbol in symbols if symbol not in completed_symbols]
    summary: dict[str, object] = {
        "symbols": len(symbols),
        "symbols_pending": len(pending_symbols),
        "symbols_skipped_resume": len(symbols) - len(pending_symbols),
        "completed_symbols": 0,
        "failed_symbols": 0,
        "symbols_remaining": len(pending_symbols),
        "rows_upserted": 0,
        "batches_processed": 0,
        "batch_size": batch_size,
        "resume_enabled": bool(resume),
        "bookmark_path": str(resolved_bookmark_path),
        "provider": provider,
    }
    LOGGER.info(
        "Sync earnings calendar start | provider=%s symbol_source=%s symbols=%s pending=%s skipped_resume=%s from=%s to=%s limit=%s sleep_seconds=%s log_every=%s batch_size=%s resume=%s bookmark=%s",
        provider,
        resolved_symbol_source,
        len(symbols),
        len(pending_symbols),
        len(symbols) - len(pending_symbols),
        start,
        end,
        limit,
        sleep_seconds,
        log_every,
        batch_size,
        resume,
        resolved_bookmark_path,
    )
    if not symbols:
        LOGGER.warning("Sync earnings calendar skipped | aucun symbole résolu trouvé pour symbol_source=%s.", resolved_symbol_source)
        return summary
    if not pending_symbols:
        LOGGER.info("Sync earnings calendar skipped | aucun symbole restant après reprise | bookmark=%s", resolved_bookmark_path)
        clear_bookmark(resolved_bookmark_path)
        summary["symbols_remaining"] = 0
        return summary

    session = verified_session()
    try:
        total_pending = len(pending_symbols)
        total_batches = (total_pending + batch_size - 1) // batch_size
        stop_reason = None
        for batch_index, batch_start in enumerate(range(0, total_pending, batch_size), start=1):
            batch_symbols = pending_symbols[batch_start:batch_start + batch_size]
            batch_rows: list[dict[str, object]] = []
            batch_successful_symbols: list[str] = []
            batch_failed_symbols: list[str] = []
            batch_raw_rows = 0

            for symbol_offset, symbol in enumerate(batch_symbols, start=1):
                global_index = batch_start + symbol_offset
                try:
                    if provider == "sec":
                        fetched_rows = _fetch_sec_earnings(symbol, from_date=start, to_date=end)
                    else:
                        fetched_rows = _normalize_rows(
                            _fetch_finnhub_with_cooldown(symbol, start, end, session)
                        )
                    batch_raw_rows += len(fetched_rows)
                    batch_rows.extend(fetched_rows)
                    batch_successful_symbols.append(symbol)
                except (CircuitOpenError, FinnhubPermissionError) as exc:
                    batch_failed_symbols.append(symbol)
                    stop_reason = type(exc).__name__
                    LOGGER.warning('Earnings interrompu à %s (%s), reprise sur signet après rétablissement',
                                   symbol, stop_reason)
                    break
                except Exception:
                    batch_failed_symbols.append(symbol)
                    LOGGER.exception(
                        "Erreur %s earnings calendar | symbol=%s progress=%s/%s batch=%s/%s",
                        provider,
                        symbol,
                        global_index,
                        total_pending,
                        batch_index,
                        total_batches,
                    )
                if log_every > 0 and (global_index == 1 or global_index % log_every == 0 or global_index == total_pending):
                    LOGGER.info(
                        "%s earnings calendar progress | processed=%s/%s records=%s completed=%s failed=%s latest_symbol=%s",
                        provider,
                        global_index,
                        total_pending,
                        batch_raw_rows + int(summary["rows_upserted"]),
                        int(summary["completed_symbols"]) + len(batch_successful_symbols),
                        int(summary["failed_symbols"]) + len(batch_failed_symbols),
                        symbol,
                    )
                if global_index < total_pending:
                    time.sleep(sleep_seconds)

            LOGGER.info(
                "Sync earnings calendar fetched | batch=%s/%s symbols=%s raw_rows=%s failed_symbols=%s",
                batch_index,
                total_batches,
                len(batch_symbols),
                batch_raw_rows,
                len(batch_failed_symbols),
            )
            LOGGER.info(
                "Sync earnings calendar normalized | batch=%s/%s normalized_rows=%s",
                batch_index,
                total_batches,
                len(batch_rows),
            )
            batch_upserted = upsert_earnings_calendar(batch_rows)
            summary["rows_upserted"] = int(summary["rows_upserted"]) + batch_upserted
            summary["completed_symbols"] = int(summary["completed_symbols"]) + len(batch_successful_symbols)
            summary["failed_symbols"] = int(summary["failed_symbols"]) + len(batch_failed_symbols)
            summary["batches_processed"] = int(summary["batches_processed"]) + 1
            summary["symbols_remaining"] = total_pending - int(summary["completed_symbols"])

            if batch_successful_symbols:
                completed_symbols.update(batch_successful_symbols)
                bookmark_state["completed_symbols"] = sorted(completed_symbols)
                bookmark_state["started_at"] = bookmark_state.get("started_at") or _utc_now_naive().isoformat(timespec="seconds")
                bookmark_state["last_updated_at"] = _utc_now_naive().isoformat(timespec="seconds")
                bookmark_state["context"] = bookmark_context
                save_bookmark(resolved_bookmark_path, bookmark_state)

            LOGGER.info(
                "Sync earnings calendar batch committed | batch=%s/%s successful_symbols=%s failed_symbols=%s rows_upserted=%s total_rows_upserted=%s bookmark=%s",
                batch_index,
                total_batches,
                len(batch_successful_symbols),
                len(batch_failed_symbols),
                batch_upserted,
                summary["rows_upserted"],
                resolved_bookmark_path,
            )
            if stop_reason:
                summary['stop_reason'] = stop_reason
                summary['deferred_symbols'] = max(0, int(summary['symbols_remaining'])-int(summary['failed_symbols']))
                break
    except Exception as exc:
        raise SyncEarningsCalendarError(repr(exc), summary=summary) from exc
    finally:
        session.close()

    if int(summary["failed_symbols"]) == 0:
        clear_bookmark(resolved_bookmark_path)
        summary["symbols_remaining"] = 0
        LOGGER.info("Sync earnings calendar completed | bookmark cleared | path=%s", resolved_bookmark_path)
    else:
        LOGGER.warning(
            "Sync earnings calendar partial | failed_symbols=%s remaining=%s bookmark_retained=%s",
            summary["failed_symbols"],
            summary["symbols_remaining"],
            resolved_bookmark_path,
        )

    LOGGER.info(
        "Sync earnings calendar | symbol_source=%s symbols=%s pending=%s completed=%s failed=%s rows_upserted=%s batches_processed=%s from=%s to=%s",
        resolved_symbol_source,
        len(symbols),
        len(pending_symbols),
        summary["completed_symbols"],
        summary["failed_symbols"],
        summary["rows_upserted"],
        summary["batches_processed"],
        start,
        end,
    )
    return summary


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Synchronise le calendrier earnings (Finnhub ou SEC EDGAR) dans stock_earnings_calendar")
    parser.add_argument(
        "--provider",
        type=str,
        choices=["finnhub", "sec"],
        default="finnhub",
        help="Source : 'finnhub' (calendrier futur, défaut) ou 'sec' (SEC EDGAR, réalisés historiques PIT par date de dépôt, surprise YoY).",
    )
    parser.add_argument("--from-date", type=str, default=None, help="Date de début ISO (YYYY-MM-DD)")
    parser.add_argument("--to-date", type=str, default=None, help="Date de fin ISO (YYYY-MM-DD)")
    parser.add_argument("--symbol-source", type=str, default=None, help="Univers de symboles (`active-tradable`, `stock-scores`, `stock-scores-history`, `stock-scores-all`, `stock-bars-daily`)")
    parser.add_argument("--symbols-file", type=str, default=None, help="Chemin d'un fichier d'univers texte (même format que analyst_snapshot_collection.symbols_file). Prioritaire sur --symbol-source ; absent → repli sur la source.")
    parser.add_argument("--limit", type=int, default=None, help="Nombre maximum de symboles")
    parser.add_argument("--sleep-seconds", type=float, default=MIN_REQUEST_INTERVAL_SECONDS, help="Pause entre deux appels Finnhub")
    parser.add_argument("--log-every", type=int, default=25, help="Journalise la progression tous les N symboles (0 pour désactiver)")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help=f"Nombre de symboles traités puis commités par batch ({MIN_BATCH_SIZE}-{MAX_BATCH_SIZE}).",
    )
    parser.add_argument(
        "--resume",
        action=argparse.BooleanOptionalAction,
        default=DEFAULT_RESUME,
        help="Reprend depuis le bookmark local des symboles déjà traités (`--no-resume` pour forcer un rerun complet).",
    )
    return parser


def main() -> None:
    configure_root_logging(
        level=logging.INFO,
        log_path="./log/sync_earnings_calendar.log",
        fmt="%(asctime)s %(levelname)s %(message)s",
    )
    args = _build_arg_parser().parse_args()
    started_at = _utc_now_naive()
    run_id = _build_run_id("sync-earnings")
    status: str = "success"
    error_message: str | None = None
    summary: dict[str, object] = {
        "symbols": 0,
        "rows_upserted": 0,
        "failed_symbols": 0,
        "batches_processed": 0,
        "batch_size": args.batch_size,
        "resume_enabled": bool(args.resume),
    }
    # A forced termination bypasses every Python exception/finally handler.
    # Persist a distinguishable unfinished audit row before the first request.
    record_earnings_audit_run(
        run_id=run_id,
        started_at=started_at,
        finished_at=None,
        symbols_requested=0,
        rows_upserted=0,
        status="partial",
        error_message="RUNNING_UNCONFIRMED",
    )
    try:
        summary = sync_earnings_calendar(
            from_date=date.fromisoformat(args.from_date) if args.from_date else None,
            to_date=date.fromisoformat(args.to_date) if args.to_date else None,
            limit=args.limit,
            symbol_source=args.symbol_source,
            symbols_file=args.symbols_file,
            sleep_seconds=args.sleep_seconds,
            log_every=args.log_every,
            batch_size=args.batch_size,
            resume=bool(args.resume),
            provider=args.provider,
        )
    except SyncEarningsCalendarError as exc:
        status = "failed"
        error_message = repr(exc.__cause__ or exc)
        summary = dict(exc.summary)
    except Exception as exc:  # noqa: BLE001
        status = "failed"
        error_message = repr(exc)
        finished_at = _utc_now_naive()
        # Phase 3.1.d — audit dédié earnings.
        record_earnings_audit_run(
            run_id=run_id,
            started_at=started_at,
            finished_at=finished_at,
            symbols_requested=int(summary.get("symbols", 0)),
            rows_upserted=int(summary.get("rows_upserted", 0)),
            status="failed",
            error_message=error_message,
        )
        raise
    if status == "success" and int(summary.get("failed_symbols", 0) or 0) > 0:
        status = "partial"
    finished_at = _utc_now_naive()
    # Phase 3.1.d — audit dédié earnings (best-effort).
    record_earnings_audit_run(
        run_id=run_id,
        started_at=started_at,
        finished_at=finished_at,
        symbols_requested=int(summary.get("symbols", 0)),
        rows_upserted=int(summary.get("rows_upserted", 0)),
        status=status,
        error_message=error_message,
    )
    _emit_run_summary(
        {
            "run_id": run_id,
            "started_at": started_at.isoformat(timespec="seconds"),
            "finished_at": finished_at.isoformat(timespec="seconds"),
            "duration_seconds": round((finished_at - started_at).total_seconds(), 2),
            "from_date": args.from_date,
            "to_date": args.to_date,
            "symbol_source": (
                f"universe-file:{Path(args.symbols_file).name}"
                if args.symbols_file
                else normalize_symbol_source(args.symbol_source)
            ),
            "requested_limit": args.limit,
            "sleep_seconds": args.sleep_seconds,
            "log_every": args.log_every,
            "batch_size": args.batch_size,
            "resume": bool(args.resume),
            "audit_status": status,
            **summary,
        }
    )
    if status != "success":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

