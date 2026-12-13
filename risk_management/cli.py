"""CLI standalone pour le module risk_management."""
from __future__ import annotations

import argparse
import json
import logging
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timezone
from enum import StrEnum
from pathlib import Path

import pandas as pd

from common.quantity_utils import format_share_quantity, normalize_share_quantity
from common.capital_presets import (
    build_risk_config_kwargs_from_preset,
    resolve_capital_preset_for_equity,
)
from common.config_loader import load_config
from common.utils import configure_root_logging
from core.run_summary import attach_live_progress, attach_schema_version
from database.macro_indicators import persist_market_macro_snapshot_daily
from database.run_business_summaries import emit_run_summary, persist_run_business_summary
from modelFactory.oracle.artifact_contract import resolve_oracle_artifact_horizon
from risk_management.audit import (
    build_run_id,
    persist_decision_audit_log,
    persist_decisions,
    persist_portfolio_targets,
)
from risk_management.batch_diagnostics import (
    apply_batch_diagnostics_to_entries,
    boost_candidate_scores,
)
from risk_management.circuit_breaker import CircuitBreaker, PnLSnapshot
from risk_management.config import RiskConfig
from risk_management.db_io import RiskRepository
from risk_management.live_pipeline_guards import (
    MlCoverageGateDecision,
    VolTargetDecision,
    apply_vol_target_to_risk_config,
    evaluate_ml_coverage_gate,
    evaluate_vol_target,
)
from risk_management.models import SelectionScore, PortfolioEntry
from risk_management.portfolio_builder import PortfolioBuilder

LOGGER = logging.getLogger(__name__)

_VOL_TARGET_BENCHMARK_SYMBOL = "SPY"


class RiskRunMode(StrEnum):
    """Mode d'exécution du calcul de risque avant remise à l'executor."""

    SHADOW = "shadow"
    PAPER = "paper"
    LIVE = "live"


def _emit_live_progress(
    summary: dict[str, object],
    *,
    current: int,
    total: int,
    label: str,
    phase: str,
    item: str | None = None,
    unit: str = "étapes",
) -> None:
    emit_run_summary(
        attach_live_progress(
            summary,
            current=current,
            total=total,
            label=label,
            phase=phase,
            unit=unit,
            item=item,
        )
    )


def _load_tradable_universe_for_risk(
    repo, *, trade_date, effective_equity, llm_filter_run_id=None, account_id='default',
    options_filter_report=None,
):
    if llm_filter_run_id and options_filter_report is not None:
        raise ValueError('Un seul filtre après Oracle : LLM ou options')
    if llm_filter_run_id:
        from service.llm_directional.risk_adapter import archived_universe_preset
        preset = archived_universe_preset(repo.engine, llm_filter_run_id, trade_date, account_id)
        source = 'llm_archived_input'
        LOGGER.info('Univers risque LLM : preset archivé=%s run=%s ; equity sizing réelle=%.2f (inchangée)',
                    preset.key, llm_filter_run_id, effective_equity)
    elif options_filter_report is not None:
        from service.options_directional.risk_adapter import archived_universe_preset
        preset = archived_universe_preset(options_filter_report, trade_date, account_id,shared_selection=True)
        source = 'options_archived_input'
        LOGGER.info('Univers risque options : preset archivé=%s run=%s ; equity sizing réelle=%.2f (inchangée)',
                    preset.key, options_filter_report['run_id'], effective_equity)
    else:
        preset = resolve_capital_preset_for_equity(effective_equity)
        if preset is None:
            raise SystemExit("Aucun preset capital ne permet de résoudre l'univers tradable live.")
        source = 'account_equity'
    # No fallback to another preset, file or incomplete publication.
    universe = repo.load_tradable_universe_asof(trade_date, preset.key)
    return universe, preset.key, source


def _resolve_market_regime_snapshot(
    trade_date: date,
    effective_equity: float,
    repo: RiskRepository,
) -> object | None:
    """Construit le snapshot de régime live si la couche est activée."""
    try:
        from service.market import (
            DbSentimentScoreProvider,
            build_default_macro_provider,
            build_snapshot,
            load_regime_state,
            parse_market_regimes,
            save_regime_state,
        )
    except Exception:
        LOGGER.warning("Couche service.market indisponible pour risk_management.", exc_info=True)
        return None

    try:
        yaml_cfg = load_config()
        market_regimes_cfg = parse_market_regimes((yaml_cfg or {}).get("market_regimes"))
        if not market_regimes_cfg.enabled:
            return None
        macro_provider = build_default_macro_provider(yaml_cfg)
        sentiment_provider = DbSentimentScoreProvider(trade_date, engine=getattr(repo, "engine", None))
        previous_state = load_regime_state()
        snapshot = build_snapshot(
            trade_date,
            config=market_regimes_cfg,
            equity=float(effective_equity),
            execution_context="live",
            macro_provider=macro_provider,
            sentiment_score_provider=sentiment_provider,
            previous_state=previous_state,
        )
        save_regime_state(getattr(snapshot, "next_state", None))
        return snapshot
    except Exception:
        LOGGER.warning("Construction du snapshot de régime impossible côté risk_management.", exc_info=True)
        return None


def _serialize_market_regime_snapshot(snapshot: object | None) -> dict[str, object] | None:
    """Sérialise un snapshot de régime pour le run_summary."""
    if snapshot is None:
        return None
    payload: object | None = None
    if hasattr(snapshot, "to_summary_dict"):
        payload = snapshot.to_summary_dict()
    elif hasattr(snapshot, "to_dict"):
        payload = snapshot.to_dict()
    elif isinstance(snapshot, dict):
        payload = snapshot
    return dict(payload) if isinstance(payload, dict) else None


def _evaluate_regime_transition(snapshot: object | None) -> object | None:
    """Évalue la policy risque à partir du snapshot de régime déjà PIT."""
    if snapshot is None:
        return None
    try:
        from risk_management.regime_state_machine import RegimeState, RegimeStateMachine

        previous_mode = str(
            getattr(snapshot, "previous_mode", None)
            or getattr(snapshot, "mode", "normal")
            or "normal"
        )
        previous_state = RegimeState.from_regime_mode(previous_mode)
        return RegimeStateMachine().evaluate_from_snapshot(previous_state, snapshot)
    except Exception:
        LOGGER.warning("Évaluation de transition régime impossible côté risk_management.", exc_info=True)
        return None


def _load_live_spread_snapshots(
    symbols: list[str],
    *,
    account_id: str,
) -> dict[str, object]:
    """Charge les quotes consolidées du fournisseur configuré pour le risque."""
    from risk_management.liquidity import SpreadSnapshot
    from service.market.live_quotes import fetch_latest_quotes, validate_live_quote

    try:
        raw_quotes = fetch_latest_quotes(symbols, account_id=account_id)
    except Exception:
        LOGGER.warning("Quotes live indisponibles: les entrées seront bloquées par le gate de liquidité.", exc_info=True)
        return {}

    snapshots: dict[str, SpreadSnapshot] = {}
    for symbol, quote in raw_quotes.items():
        if not isinstance(quote, dict):
            continue
        try:
            validate_live_quote(quote)
        except (ValueError, TypeError, KeyError, OverflowError):
            LOGGER.warning('Quote live non qualifiée pour %s ; entrée bloquée', symbol)
            continue
        quote_time = _parse_quote_time(quote.get("t"))
        snapshots[str(symbol).strip().upper()] = SpreadSnapshot(
            symbol=str(symbol).strip().upper(),
            bid=_optional_quote_float(quote.get("bp")),
            ask=_optional_quote_float(quote.get("ap")),
            quote_time=quote_time,
            source=quote['source'],
        )
    return snapshots


# ── Section 17 Point 9 : provider borrow PIT ────────────────────────────────

def _load_risk_liquidity_inputs(config, symbols, *, account_id, trade_date):
    """Step-11 spread switch never disables ADV, borrow or execution gates."""
    from risk_management.liquidity import LiquidityGate
    enabled = config.quote_spread_check_enabled
    gate = LiquidityGate(quote_spread_check_enabled=enabled, require_fresh_quote=enabled)
    if enabled:
        spreads = _load_live_spread_snapshots(symbols, account_id=account_id)
    else:
        spreads = {}
        LOGGER.info(
            'Étape 11 : contrôle quote/spread désactivé '
            '(risk_management.quote_spread_check_enabled=false) ; aucun appel SIP latest quotes / Tradier'
        )
    borrow = _load_live_borrow_snapshots(symbols, account_id=account_id, trade_date=trade_date)
    return gate, spreads, borrow


def _load_live_borrow_snapshots(
    symbols: list[str],
    *,
    account_id: str,
    trade_date: date,
) -> dict[str, object]:
    """Charge les statuts de borrow (ETB/HTB/NOT_SHORTABLE) pour le gate de liquidité.

    Point 9 — Interroge l'API Alpaca ``GET /v2/assets/{symbol}`` pour les champs
    ``shortable`` et ``borrow_status`` (avec fallback ``easy_to_borrow``), puis
    les mappe vers les statuts
    ``BorrowStatus`` (ETB/HTB/NOT_SHORTABLE). En cas d'indisponibilité de l'API,
    le symbole est ``NOT_SHORTABLE`` : aucune disponibilité favorable n'est inventée.
    """
    from datetime import datetime as _dt, timezone as _tz

    from risk_management.liquidity import BorrowSnapshot, BorrowStatus, alpaca_borrow_status

    as_of = _dt.now(_tz.utc)
    snapshots: dict[str, BorrowSnapshot] = {}

    # ── Essayer l'API Alpaca asset par symbole ──────────────────────
    try:
        from service.alpaca.clientAlpaca import fetch_asset_by_symbol

        for symbol in symbols:
            sym = str(symbol).strip().upper()
            if not sym:
                continue
            try:
                asset = fetch_asset_by_symbol(sym, account_id=account_id)
            except Exception:
                LOGGER.warning(
                    "fetch_asset_by_symbol échoué pour %s, short bloqué.", sym,
                    exc_info=True,
                )
                snapshots[sym] = BorrowSnapshot(
                    symbol=sym,
                    status=BorrowStatus.NOT_SHORTABLE,
                    fee_annual=float("inf"),
                    quantity_available=0,
                    locate_required=False,
                    as_of=as_of,
                    source="alpaca_asset_unavailable",
                )
                continue

            status = alpaca_borrow_status(asset)

            if status == BorrowStatus.NOT_SHORTABLE:
                fee = float("inf")
                locate_required = False
            elif status == BorrowStatus.HARD_TO_BORROW:
                fee = 0.05   # 5%/an — frais HTB standards
                locate_required = True
            else:
                fee = 0.003  # 0.3%/an — frais ETB standards
                locate_required = False

            snapshots[sym] = BorrowSnapshot(
                symbol=sym,
                status=status,
                fee_annual=fee,
                quantity_available=None,
                locate_required=locate_required,
                as_of=as_of,
                source="alpaca_asset_api",
            )

        if snapshots:
            etb_count = sum(
                1 for s in snapshots.values()
                if s.status == BorrowStatus.EASY_TO_BORROW
            )
            htb_count = sum(
                1 for s in snapshots.values()
                if s.status == BorrowStatus.HARD_TO_BORROW
            )
            not_shortable_count = sum(
                1 for s in snapshots.values()
                if s.status == BorrowStatus.NOT_SHORTABLE
            )
            LOGGER.info(
                "Borrow snapshots chargés via API Alpaca: %d symboles "
                "(%d ETB, %d HTB, %d NOT_SHORTABLE)",
                len(snapshots), etb_count, htb_count, not_shortable_count,
            )
            return snapshots
    except Exception:
        LOGGER.warning(
            "API Alpaca borrow globalement indisponible, shorts bloqués.",
            exc_info=True,
        )

    # ── Fail-closed global : aucune disponibilité favorable inventée ──
    for symbol in symbols:
        sym = str(symbol).strip().upper()
        if not sym:
            continue
        snapshots[sym] = BorrowSnapshot(
            symbol=sym,
            status=BorrowStatus.NOT_SHORTABLE,
            fee_annual=float("inf"),
            quantity_available=0,
            locate_required=False,
            as_of=as_of,
            source="borrow_provider_unavailable",
        )
    LOGGER.warning(
        "Borrow indisponible pour %d symboles : shorts bloqués.",
        len(snapshots),
    )
    return snapshots


def _parse_quote_time(value: object) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed


# ── Section 17 Point 9 : covariance PIT ─────────────────────────────────────

def _wire_covariance_to_optimizer(
    builder: object,
    *,
    factor_cov_live: object | None,
    operational_snapshot: object | None,
    directional_win_rates: dict[str | tuple[str, str], object],
    config: object,
    selection_policy: str = 'directional',
) -> None:
    """Transmet la covariance PIT au ``PortfolioOptimizer`` (Point 9).

    La covariance est versionnée (``estimation_date``) et datée. Elle est
    transmise au ``PortfolioBuilder`` via ``set_portfolio_optimization()``
    avec les holdings du snapshot opérationnel et les edges directionnels.

    Si la covariance ou les données nécessaires sont absentes, l'optimiseur
    reste inactif et le contrôleur incrémental continue de fonctionner
    (fallback nominal).
    """
    if selection_policy not in {'directional', 'oracle_pure_long', 'oracle_web_llm_directional'}:
        raise ValueError(f'Politique de risque inconnue : {selection_policy}')
    if selection_policy != 'directional':
        LOGGER.info('Optimiseur edge non appliqué : policy=%s sans edge directionnel calibré ; '
                    'contrôles factoriels/corrélation/sizing conservés', selection_policy)
        return
    if factor_cov_live is None:
        return
    set_opt = getattr(builder, "set_portfolio_optimization", None)
    if not callable(set_opt):
        return

    try:
        import numpy as np
        from risk_management.portfolio_optimizer import PortfolioOptimizer

        # Extraire la matrice de covariance factorielle
        factor_cov_matrix: np.ndarray | None = None
        if hasattr(factor_cov_live, "factor_cov"):
            factor_cov_matrix = getattr(factor_cov_live, "factor_cov")
            if isinstance(factor_cov_matrix, np.ndarray) and factor_cov_matrix.ndim == 2:
                pass
            else:
                factor_cov_matrix = None

        # Holdings depuis le snapshot opérationnel
        holdings: tuple = ()
        if operational_snapshot is not None and hasattr(operational_snapshot, "holdings"):
            holdings = tuple(getattr(operational_snapshot, "holdings", ()))

        # Edges par symbole depuis les statistiques directionnelles
        edge_by_symbol: dict[str, float] = {}
        for key, dwr in directional_win_rates.items():
            sym = key[0] if isinstance(key, tuple) else key
            hit_rate = float(getattr(dwr, "hit_rate", 0) or 0)
            payoff = float(getattr(dwr, "payoff", 0) or 0)
            if hit_rate > 0 and payoff > 0:
                edge_by_symbol[str(sym)] = hit_rate * payoff - (1.0 - hit_rate)

        # Construire l'optimiseur
        max_positions = int(getattr(config, "effective_max_positions", 20) or 20)
        optimizer = PortfolioOptimizer(
            max_positions=max_positions,
            max_gross_exposure=float(getattr(config, "max_gross_exposure", 1.0) or 1.0),
            max_net_exposure=float(getattr(config, "max_net_exposure", 0.30) or 0.30),
            max_position_weight=float(getattr(config, "max_position_weight", 0.10) or 0.10),
            max_long_exposure=getattr(config, "max_long_exposure", None),
            max_short_exposure=getattr(config, "max_short_exposure", None),
        )

        set_opt(
            optimizer,
            holdings=holdings,
            covariance=factor_cov_matrix,
            edge_by_symbol=edge_by_symbol,
        )
        LOGGER.info(
            "Covariance PIT transmise à l'optimiseur | factors=%d holdings=%d edges=%d",
            factor_cov_matrix.shape[0] if factor_cov_matrix is not None else 0,
            len(holdings),
            len(edge_by_symbol),
        )
    except Exception:
        LOGGER.debug("Transmission covariance à l'optimiseur ignorée.", exc_info=True)


# ── Point 12 : vérification de compatibilité modèle ─────────────────────────

def _check_model_compatibility(
    predictions: dict[str, object],
    *,
    model_registry_path: str = "artifacts/model_registry.json",
) -> dict[str, object]:
    """Vérifie la compatibilité modèle/calibrateur/policy — FAIL-CLOSED (Blocker 4.1).

    Contrat de publication (cf. go_live.md §4.1) :
    - identité et statut du champion
    - modèle et hash du modèle
    - calibrateur attendu, présent et signé (vérifié par fingerprint)
    - version et fingerprint de la policy ternaire (via registry)
    - feature schema et ordre des colonnes (budgétisé, pas encore dans le registre)
    - scaler et feature fingerprint (budgétisé)
    - fingerprint ou lineage des données d'entraînement (budgétisé)
    - absence de statut DEGRADED ou RETIRED
    - cohérence entre model_run_id de la prédiction et champion publié

    COMPORTEMENT FAIL-CLOSED :
    - Registre absent, illisible ou vide → compatible=False (bloque nouvelles entrées)
    - Aucun champion publié → compatible=False
    - Champion DEGRADED ou RETIRED → compatible=False
    - model_run_id incohérent (prédiction ≠ champion) → compatible=False
    - Champion sain avec cohérence vérifiée → compatible=True

    Les positions déjà ouvertes continuent d'être protégées et peuvent être
    clôturées (cf. appelant qui met entries=[] et entry_gate_allows_new_entries=False).

    Returns un dict avec :
    - compatible: bool
    - issues: list[str]
    - champion_count: int
    - model_versions: dict[symbol → version]
    """
    from risk_management.model_registry import ModelRegistry, ModelStatus

    issues: list[str] = []
    model_run_ids: set[str] = set()

    for sym, pred in predictions.items():
        model_run_id = getattr(pred, "model_run_id", None)
        if model_run_id:
            model_run_ids.add(str(model_run_id))

    # ── Étape 1 : charger le registre (fail-closed) ──
    import os as _os
    registry_path_abs = model_registry_path
    if not _os.path.isabs(registry_path_abs):
        registry_path_abs = str(Path(__file__).resolve().parent.parent / model_registry_path)

    if not _os.path.exists(registry_path_abs):
        return {
            "compatible": False,
            "issues": ["model_registry_missing — NO-GO, registre introuvable"],
            "champion_count": 0,
            "model_versions": {},
        }

    try:
        registry = ModelRegistry.load_from_json(registry_path_abs)
    except Exception as exc:
        return {
            "compatible": False,
            "issues": [f"model_registry_corrupted — {exc}"],
            "champion_count": 0,
            "model_versions": {},
        }

    if registry is None:
        return {
            "compatible": False,
            "issues": ["model_registry_empty — NO-GO, aucun modèle enregistré"],
            "champion_count": 0,
            "model_versions": {},
        }

    # ── Étape 2 : au moins un champion publié ──
    champion_count = registry.count_by_status().get("champion", 0)
    if champion_count == 0:
        return {
            "compatible": False,
            "issues": ["no_champion_published — aucun modèle au statut CHAMPION"],
            "champion_count": 0,
            "model_versions": {},
        }

    # ── Étape 3 : chaque prédiction doit correspondre à un champion sain ──
    model_versions: dict[str, int] = {}
    for sym, pred in predictions.items():
        champion = registry.get_champion(str(sym)) if hasattr(registry, "get_champion") else None
        if champion is None:
            # Pas de champion pour ce symbole → incompatible
            issues.append(f"NO_CHAMPION_FOR_SYMBOL: {sym}")
            model_versions[str(sym)] = 0
            continue
        model_versions[str(sym)] = champion.version

        # Vérifier le statut du champion
        if champion.status == ModelStatus.RETIRED:
            issues.append(f"CHAMPION_RETIRED: {sym} model_id={champion.model_id}")
        elif champion.status == ModelStatus.DEGRADED:
            issues.append(f"CHAMPION_DEGRADED: {sym} model_id={champion.model_id}")

        # Vérifier la cohérence model_run_id
        pred_run_id = str(getattr(pred, "model_run_id", ""))
        if pred_run_id and pred_run_id != champion.model_id:
            issues.append(
                f"MODEL_RUN_ID_MISMATCH: {sym} prediction={pred_run_id} champion={champion.model_id}"
            )

        # Vérifier que le champion a un fingerprint (artefact signé)
        if not champion.fingerprint:
            issues.append(f"CHAMPION_UNSIGNED: {sym} model_id={champion.model_id} — fingerprint absent")

    # ── Étape 4 : tout model_run_id utilisé doit être un champion actif ──
    for mid in model_run_ids:
        entry = registry._entries.get(mid) if hasattr(registry, "_entries") else None
        if entry is None:
            issues.append(f"MODEL_NOT_IN_REGISTRY: {mid}")
        elif entry.status == ModelStatus.RETIRED:
            issues.append(f"MODEL_RETIRED: {mid}")
        elif entry.status == ModelStatus.DEGRADED:
            issues.append(f"MODEL_DEGRADED: {mid}")

    # ── Décision finale : toute issue bloque (fail-closed) ──
    return {
        "compatible": len(issues) == 0,
        "issues": issues,
        "champion_count": champion_count,
        "model_versions": model_versions,
    }


def _optional_quote_float(value: object) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _build_reconciliation_summary(
    *,
    trade_date: date,
    operational_snapshot: object | None,
    target_entries: list[object],
) -> dict[str, object]:
    """Construit un résumé de réconciliation entre snapshot opérationnel et cibles.

    Point 15 — La réconciliation complète (ordres, fills, PnL, cash) est
    exécutée par ``execution_engine.reconcile_statement`` après l'exécution.
    Cette fonction fournit une pré-réconciliation basée sur les positions
    attendues vs. existantes.
    """
    if operational_snapshot is None:
        return {"status": "skipped", "reason": "no_operational_snapshot"}

    try:
        from risk_management.daily_reconciliation import DailyReconciliation, ReconStatus

        existing_positions = getattr(operational_snapshot, "positions", ())
        existing_symbols = {p.symbol for p in existing_positions}
        target_symbols = {str(getattr(e, "symbol", "")) for e in target_entries}

        # Positions chevauchantes : le builder devrait en tenir compte
        overlapping = existing_symbols & target_symbols
        new_only = target_symbols - existing_symbols
        closed_only = existing_symbols - target_symbols

        recon = DailyReconciliation()
        target_positions_raw: list[dict[str, object]] = [
            {
                "symbol": str(getattr(e, "symbol", "")),
                "side": str(getattr(e, "side", "")),
                "quantity": float(getattr(e, "approved_shares", 0) or 0),
                "entry_price": float(getattr(e, "entry_price", 0) or 0),
            }
            for e in target_entries
        ]
        actual_positions_raw: list[dict[str, object]] = [
            {
                "symbol": p.symbol,
                "side": p.side,
                "quantity": float(getattr(p, "quantity", 0) or 0),
                "avg_entry_price": float(getattr(p, "avg_entry_price", 0) or 0),
            }
            for p in existing_positions
        ]

        report = recon.reconcile(
            trade_date=trade_date,
            target_positions=target_positions_raw,
            actual_positions=actual_positions_raw,
        )

        return {
            "status": report.overall_status.value,
            "is_clean": report.is_clean,
            "match_rate": round(report.match_rate, 4),
            "total_items": report.total_items,
            "matched_items": report.matched_items,
            "mismatched_items": report.mismatched_items,
            "overlapping_positions": len(overlapping),
            "new_positions": len(new_only),
            "closed_positions": len(closed_only),
            "requires_operator_action": report.requires_operator_action,
            "summary": report.summary,
        }
    except Exception:
        LOGGER.debug("Pré-réconciliation ignorée.", exc_info=True)
        return {"status": "error", "reason": "reconciliation_failed"}


# ── Point 10 : persistance du plan de transition ─────────────────────────────

def _persist_transition_plan_artifact(
    transition_plan: object,
    *,
    trade_date: date,
    risk_run_id: str,
) -> str | None:
    """Persiste le ``PositionTransitionPlan`` en JSON pour l'executor.

    L'executor doit exécuter les annulations/liquidations AVANT les nouvelles entrées.
    """
    import json as _json
    from pathlib import Path as _Path

    try:
        target_dir = _Path("artifacts/transition_plans")
        target_dir.mkdir(parents=True, exist_ok=True)
        filepath = target_dir / f"{trade_date.isoformat()}_{risk_run_id}.json"
        payload = transition_plan.to_dict() if hasattr(transition_plan, "to_dict") else {}
        payload["_meta"] = {
            "trade_date": trade_date.isoformat(),
            "risk_run_id": risk_run_id,
            "persisted_at": datetime.now(timezone.utc).isoformat(),
        }
        filepath.write_text(
            _json.dumps(payload, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        LOGGER.info("Plan de transition persisté → %s", filepath)
        return str(filepath)
    except Exception:
        LOGGER.warning("Persistance du plan de transition échouée.", exc_info=True)
        return None


def _build_preflight_data_quality(
    *,
    trade_date: date,
    account_snapshot: object | None,
    effective_equity: float,
    requested_equity: float,
    equity_breakdown: dict[str, object],
    selections: list[object],
    prices: dict[str, object] | None,
    return_matrix: object | None,
    regime_allow_new_entries: bool,
) -> dict[str, object]:
    checks: dict[str, dict[str, object]] = {}
    warnings: list[str] = []

    snapshot_trade_date = getattr(account_snapshot, "trade_date", None)
    snapshot_source = str(getattr(account_snapshot, "source", "") or "").strip() or None
    snapshot_freshness_days = (
        max((trade_date - snapshot_trade_date).days, 0)
        if snapshot_trade_date is not None
        else None
    )
    captured_at = getattr(account_snapshot,'captured_at',None)
    if captured_at is not None:
        snapshot_freshness_days=max((datetime.now(captured_at.tzinfo)-captured_at).days,0)
    equity_source = snapshot_source or "cli_account_equity_fallback"
    equity_fallback_used = account_snapshot is None
    equity_status = "ok"
    if equity_fallback_used:
        equity_status = "fallback"
        warnings.append("Equity broker indisponible : fallback sur --account-equity.")
    elif snapshot_freshness_days and snapshot_freshness_days > 0:
        equity_status = "stale"
        warnings.append(f"Snapshot equity daté de J-{snapshot_freshness_days}.")
    checks["equity_snapshot"] = {
        "status": equity_status,
        "source": equity_source,
        "fallback_used": equity_fallback_used,
        "snapshot_trade_date": snapshot_trade_date.isoformat() if snapshot_trade_date is not None else None,
        "captured_at": captured_at.isoformat() if captured_at is not None else None,
        "freshness_days": snapshot_freshness_days,
        "effective_equity": round(float(effective_equity), 2),
        "requested_equity": round(float(requested_equity), 2),
        "breakdown_source": equity_breakdown.get("source"),
    }

    selection_dates = sorted(
        {
            snapshot_date
            for selection in selections
            if (snapshot_date := getattr(selection, "snapshot_date", None)) is not None
        }
    )
    selection_snapshot_date = selection_dates[-1] if selection_dates else None
    selection_freshness_days = (
        max((trade_date - selection_snapshot_date).days, 0)
        if selection_snapshot_date is not None
        else None
    )
    selection_status = "ok"
    if not selections:
        selection_status = "empty"
    elif selection_snapshot_date is None:
        selection_status = "missing"
        warnings.append("Fraîcheur PIT des sélections indisponible.")
    elif selection_freshness_days and selection_freshness_days > 0:
        selection_status = "stale"
        warnings.append(f"Snapshot sélections daté de J-{selection_freshness_days}.")
    checks["selection_snapshot"] = {
        "status": selection_status,
        "loaded_selections": len(selections),
        "snapshot_date": selection_snapshot_date.isoformat() if selection_snapshot_date is not None else None,
        "freshness_days": selection_freshness_days,
        "distinct_snapshot_dates": [item.isoformat() for item in selection_dates],
    }

    if not regime_allow_new_entries:
        atr_status = "skipped_by_regime"
        atr_available = 0
        atr_coverage_pct = None
    else:
        resolved_prices = prices or {}
        atr_available = sum(
            1
            for price_info in resolved_prices.values()
            if getattr(price_info, "atr_20", None) is not None and float(getattr(price_info, "atr_20", 0) or 0) > 0
        )
        atr_coverage_pct = (atr_available / len(selections)) if selections else None
        atr_status = "ok"
        if not selections:
            atr_status = "empty"
        elif atr_coverage_pct == 0:
            atr_status = "missing"
            warnings.append("Couverture ATR nulle sur les candidats chargés.")
        elif atr_coverage_pct is not None and atr_coverage_pct < 0.8:
            atr_status = "partial"
            warnings.append(f"Couverture ATR partielle ({atr_coverage_pct:.0%}).")
    checks["atr_coverage"] = {
        "status": atr_status,
        "available_symbols": atr_available,
        "coverage_pct": round(float(atr_coverage_pct), 4) if atr_coverage_pct is not None else None,
    }

    if not regime_allow_new_entries:
        corr_status = "skipped_by_regime"
        corr_rows = 0
        corr_columns = 0
        corr_coverage_pct = None
        matched_symbols = 0
    else:
        matrix = return_matrix
        matrix_empty = bool(getattr(matrix, "empty", True))
        matrix_columns = set(getattr(matrix, "columns", [])) if not matrix_empty else set()
        candidate_symbols = [str(getattr(candidate, "symbol", "")).strip().upper() for candidate in selections]
        matched_symbols = sum(1 for symbol in candidate_symbols if symbol in matrix_columns)
        corr_rows = int(getattr(matrix, "shape", (0, 0))[0]) if not matrix_empty else 0
        corr_columns = int(getattr(matrix, "shape", (0, 0))[1]) if not matrix_empty else 0
        corr_coverage_pct = (matched_symbols / len(candidate_symbols)) if candidate_symbols else None
        corr_status = "ok"
        if len(candidate_symbols) <= 1:
            corr_status = "not_applicable"
        elif matrix_empty:
            corr_status = "missing"
            warnings.append("Matrice de corrélation vide.")
        elif corr_coverage_pct is not None and corr_coverage_pct < 0.8:
            corr_status = "partial"
            warnings.append(f"Couverture symboles matrice de corrélation partielle ({corr_coverage_pct:.0%}).")
    checks["correlation_matrix"] = {
        "status": corr_status,
        "rows": corr_rows,
        "columns": corr_columns,
        "matched_symbols": matched_symbols,
        "coverage_pct": round(float(corr_coverage_pct), 4) if corr_coverage_pct is not None else None,
    }

    overall_status = "warning" if any(check["status"] in {"fallback", "stale", "missing", "partial"} for check in checks.values()) else "ok"
    return {
        "status": overall_status,
        "checks": checks,
        "warnings": warnings,
    }


def _entries_to_shadow_compare_frame(entries: list[PortfolioEntry]) -> pd.DataFrame:
    rows = [
        {
            "symbol": entry.symbol,
            "qty": float(entry.approved_shares),
            "price": float(entry.entry_price),
            "conviction": float(entry.conviction_score or 0.0),
        }
        for entry in entries
        if float(entry.approved_shares or 0.0) > 0.0
    ]
    return pd.DataFrame(rows, columns=["symbol", "qty", "price", "conviction"])


def _risk_decisions_to_shadow_compare_frame(decisions: pd.DataFrame) -> pd.DataFrame:
    if decisions is None or decisions.empty:
        return pd.DataFrame(columns=["symbol", "qty", "price", "conviction"])
    work = decisions.copy()
    approved = pd.to_numeric(work.get("approved_shares"), errors="coerce").fillna(0)
    work = work.loc[approved > 0].copy()
    if work.empty:
        return pd.DataFrame(columns=["symbol", "qty", "price", "conviction"])
    return pd.DataFrame(
        {
            "symbol": work["symbol"].astype(str).str.strip().str.upper(),
            "qty": pd.to_numeric(work.get("approved_shares"), errors="coerce").fillna(0.0).astype(float),
            "price": pd.to_numeric(work.get("entry_price"), errors="coerce").fillna(0.0).astype(float),
            "conviction": pd.to_numeric(work.get("conviction_score"), errors="coerce").fillna(0.0).astype(float),
        }
    )


def _build_conviction_weights_calibration(
    candidates: list[object],
    retained_entries: list[PortfolioEntry],
    empirical_risk_calibration: dict[str, object] | None = None,
) -> dict[str, object]:
    calibration_rows = [
        (
            str(getattr(item, "symbol", "") or "").strip().upper(),
            str(getattr(item, "calibration_source", "") or "").strip(),
            str(getattr(item, "calibration_run_id", "") or "").strip(),
        )
        for item in [*retained_entries, *candidates]
        if str(getattr(item, "calibration_source", "") or "").strip()
        or str(getattr(item, "calibration_run_id", "") or "").strip()
    ]
    calibrated_symbols = {symbol for symbol, _, _ in calibration_rows if symbol}
    sources = sorted({source for _, source, _ in calibration_rows if source})
    run_ids = sorted({run_id for _, _, run_id in calibration_rows if run_id})
    if not calibration_rows:
        payload = {
            "source": "default",
            "calibration_run_id": None,
            "distinct_sources": [],
            "distinct_calibration_run_ids": [],
            "applied_candidates": 0,
            "retained_candidates": 0,
        }
        if empirical_risk_calibration:
            payload.update(
                {
                    "source": str(empirical_risk_calibration.get("source") or "weights_calibration_runs"),
                    "calibration_run_id": empirical_risk_calibration.get("run_id"),
                    "runtime_applied": empirical_risk_calibration.get("status") == "selected",
                    "runtime_status": empirical_risk_calibration.get("status"),
                    "runtime_metric_name": empirical_risk_calibration.get("metric_name"),
                    "runtime_metric_value": empirical_risk_calibration.get("metric_value"),
                    "runtime_window_start": (
                        empirical_risk_calibration["window_start"].isoformat()
                        if empirical_risk_calibration.get("window_start") is not None
                        else None
                    ),
                    "runtime_window_end": (
                        empirical_risk_calibration["window_end"].isoformat()
                        if empirical_risk_calibration.get("window_end") is not None
                        else None
                    ),
                    "runtime_best_weights": empirical_risk_calibration.get("best_weights") or {},
                    "runtime_segment_key": empirical_risk_calibration.get("segment_key"),
                    "runtime_requested_segment_key": empirical_risk_calibration.get("requested_segment_key"),
                    "runtime_horizon_days": empirical_risk_calibration.get("horizon_days"),
                    "runtime_lookback_months": empirical_risk_calibration.get("lookback_months"),
                    "runtime_requested_horizon_days": empirical_risk_calibration.get("requested_horizon_days"),
                    "runtime_requested_lookback_months": empirical_risk_calibration.get("requested_lookback_months"),
                    "runtime_market_regime_mode": empirical_risk_calibration.get("market_regime_mode"),
                    "runtime_requested_market_regime_mode": empirical_risk_calibration.get("requested_market_regime_mode"),
                    "runtime_market_regime_fallback_used": bool(
                        empirical_risk_calibration.get("market_regime_fallback_used")
                    ),
                    "runtime_fallback_level": empirical_risk_calibration.get("fallback_level"),
                    "runtime_fallback_reason": empirical_risk_calibration.get("fallback_reason"),
                    "runtime_fallback_journal": empirical_risk_calibration.get("fallback_journal") or [],
                    "runtime_fallback_policy_source": empirical_risk_calibration.get("fallback_policy_source"),
                    "runtime_eligible_for_live": empirical_risk_calibration.get("eligible_for_live"),
                    "runtime_eligibility_reason": empirical_risk_calibration.get("eligibility_reason"),
                }
            )
        return payload
    source = "default"
    if sources:
        source = sources[0] if len(sources) == 1 else "mixed"
    elif run_ids:
        source = "run_id_only"
    payload = {
        "source": source,
        "calibration_run_id": run_ids[0] if len(run_ids) == 1 else None,
        "distinct_sources": sources,
        "distinct_calibration_run_ids": run_ids,
        "applied_candidates": len(calibrated_symbols),
        "retained_candidates": sum(
            1
            for entry in retained_entries
            if str(entry.calibration_source or "").strip() or str(entry.calibration_run_id or "").strip()
        ),
    }
    if empirical_risk_calibration:
        payload.update(
            {
                "runtime_applied": empirical_risk_calibration.get("status") == "selected",
                "runtime_status": empirical_risk_calibration.get("status"),
                "runtime_source": empirical_risk_calibration.get("source"),
                "runtime_calibration_run_id": empirical_risk_calibration.get("run_id"),
                "runtime_metric_name": empirical_risk_calibration.get("metric_name"),
                "runtime_metric_value": empirical_risk_calibration.get("metric_value"),
                "runtime_window_start": (
                    empirical_risk_calibration["window_start"].isoformat()
                    if empirical_risk_calibration.get("window_start") is not None
                    else None
                ),
                "runtime_window_end": (
                    empirical_risk_calibration["window_end"].isoformat()
                    if empirical_risk_calibration.get("window_end") is not None
                    else None
                ),
                "runtime_best_weights": empirical_risk_calibration.get("best_weights") or {},
                "runtime_segment_key": empirical_risk_calibration.get("segment_key"),
                "runtime_requested_segment_key": empirical_risk_calibration.get("requested_segment_key"),
                "runtime_horizon_days": empirical_risk_calibration.get("horizon_days"),
                "runtime_lookback_months": empirical_risk_calibration.get("lookback_months"),
                "runtime_requested_horizon_days": empirical_risk_calibration.get("requested_horizon_days"),
                "runtime_requested_lookback_months": empirical_risk_calibration.get("requested_lookback_months"),
                "runtime_market_regime_mode": empirical_risk_calibration.get("market_regime_mode"),
                "runtime_requested_market_regime_mode": empirical_risk_calibration.get("requested_market_regime_mode"),
                "runtime_market_regime_fallback_used": bool(
                    empirical_risk_calibration.get("market_regime_fallback_used")
                ),
                "runtime_fallback_level": empirical_risk_calibration.get("fallback_level"),
                "runtime_fallback_reason": empirical_risk_calibration.get("fallback_reason"),
                "runtime_fallback_journal": empirical_risk_calibration.get("fallback_journal") or [],
                "runtime_fallback_policy_source": empirical_risk_calibration.get("fallback_policy_source"),
                "runtime_eligible_for_live": empirical_risk_calibration.get("eligible_for_live"),
                "runtime_eligibility_reason": empirical_risk_calibration.get("eligibility_reason"),
            }
        )
    return payload


def _load_empirical_risk_calibration(
    repo: RiskRepository,
    *,
    trade_date: date,
    run_id: str | None,
    market_regime_mode: str | None,
    horizon_days: int | None,
    lookback_months: int | None,
    disabled: bool,
) -> dict[str, object] | None:
    if disabled:
        return None
    loader = getattr(repo, "load_latest_empirical_risk_calibration", None)
    if not callable(loader):
        return None
    try:
        payload = loader(
            trade_date,
            run_id=run_id,
            market_regime_mode=market_regime_mode,
            horizon_days=horizon_days,
            lookback_months=lookback_months,
        )
    except Exception:
        LOGGER.warning("Calibration empirique risk indisponible pour trade_date=%s", trade_date, exc_info=True)
        return None
    return payload if isinstance(payload, dict) else None


def _apply_empirical_risk_calibration(
    config: RiskConfig,
    calibration: dict[str, object] | None,
) -> RiskConfig:
    if not calibration:
        return config
    if calibration.get("status") not in {None, "selected"}:
        LOGGER.info(
            "Calibration empirique risk non appliquée | status=%s fallback=%s reason=%s",
            calibration.get("status"),
            calibration.get("fallback_level"),
            calibration.get("eligibility_reason"),
        )
        return config
    if calibration.get("eligible_for_live") is False:
        LOGGER.info(
            "Calibration empirique risk bloquée par gouvernance | reason=%s segment=%s",
            calibration.get("eligibility_reason"),
            calibration.get("segment_key"),
        )
        return config
    best_weights = calibration.get("best_weights")
    if not isinstance(best_weights, dict):
        return config
    overrides: dict[str, float] = {}
    if {"score_weight", "prediction_weight"} <= set(best_weights):
        score_weight = float(best_weights["score_weight"])
        prediction_weight = float(best_weights["prediction_weight"])
        if abs((score_weight + prediction_weight) - 1.0) <= 1e-6:
            overrides["score_weight"] = score_weight
            overrides["prediction_weight"] = prediction_weight
    for field_name in ("kelly_fraction_multiplier", "min_effective_probability", "assumed_payoff_ratio"):
        if field_name in best_weights:
            overrides[field_name] = float(best_weights[field_name])
    if not overrides:
        return config
    LOGGER.info(
        "Calibration empirique risk appliquée | run_id=%s metric=%s value=%s overrides=%s",
        calibration.get("run_id"),
        calibration.get("metric_name"),
        calibration.get("metric_value"),
        overrides,
    )
    return replace(config, **overrides)


def _top_count_items(counts: dict[str, int], *, limit: int = 5) -> list[dict[str, object]]:
    return [
        {"code": code, "count": int(count)}
        for code, count in sorted(counts.items(), key=lambda item: (-int(item[1]), item[0]))[:limit]
        if int(count) > 0
    ]


def _build_postmortem_artifacts(
    *,
    candidates: list[object],
    entries: list[PortfolioEntry],
    retained_entries: list[PortfolioEntry],
    rejection_reason_code_counts: dict[str, int],
    reduction_reason_code_counts: dict[str, int],
    prices: dict[str, object],
    predictions: dict[str, object],
    win_rates: dict[str, object],
    return_matrix: pd.DataFrame,
    regime_snapshot_payload: dict[str, object] | None,
    config: RiskConfig,
    regime_allow_new_entries: bool,
) -> dict[str, object]:
    sector_rollup: dict[str, dict[str, object]] = {}
    for candidate in candidates:
        sector = str(getattr(candidate, "sector", "UNKNOWN") or "UNKNOWN")
        bucket = sector_rollup.setdefault(
            sector,
            {"sector": sector, "selections": 0, "retained": 0, "rejected": 0, "target_notional": 0.0, "target_weight": 0.0},
        )
        bucket["selections"] = int(bucket["selections"]) + 1
    for entry in entries:
        sector = str(entry.sector or "UNKNOWN")
        bucket = sector_rollup.setdefault(
            sector,
            {"sector": sector, "selections": 0, "retained": 0, "rejected": 0, "target_notional": 0.0, "target_weight": 0.0},
        )
        if float(entry.approved_shares or 0.0) > 0.0:
            bucket["retained"] = int(bucket["retained"]) + 1
            bucket["target_notional"] = round(float(bucket["target_notional"]) + float(entry.target_notional or 0.0), 2)
            bucket["target_weight"] = round(float(bucket["target_weight"]) + float(entry.target_weight or 0.0), 4)
        else:
            bucket["rejected"] = int(bucket["rejected"]) + 1
    sector_breakdown = sorted(
        sector_rollup.values(),
        key=lambda item: (-float(item["target_weight"]), -int(item["retained"]), str(item["sector"])),
    )
    matrix_empty = bool(getattr(return_matrix, "empty", True))
    return {
        "top_rejection_reason_codes": _top_count_items(rejection_reason_code_counts),
        "top_reduction_reason_codes": _top_count_items(reduction_reason_code_counts),
        "sector_breakdown": sector_breakdown,
        "external_source_coverage": {
            "selection_count": len(candidates),
            "price_symbols": len(prices),
            "prediction_symbols": len(predictions),
            "win_rate_symbols": len(win_rates),
            "correlation_matrix_rows": int(return_matrix.shape[0]) if not matrix_empty else 0,
            "correlation_matrix_columns": int(return_matrix.shape[1]) if not matrix_empty else 0,
            "retained_symbols": len(retained_entries),
        },
        "regime_summary": {
            "applied": regime_snapshot_payload is not None,
            "mode": regime_snapshot_payload.get("mode") if regime_snapshot_payload else None,
            "allow_new_entries": regime_allow_new_entries,
            "reasons": list(regime_snapshot_payload.get("reasons") or []) if regime_snapshot_payload else [],
            "risk_multiplier": float(config.risk_multiplier),
            "effective_max_positions": int(config.effective_max_positions),
            "effective_min_notional": float(config.effective_min_notional),
            "max_tickers_per_sector": int(config.max_tickers_per_sector) if config.max_tickers_per_sector is not None else None,
        },
    }


def _run_shadow_compare(
    *,
    enabled: bool,
    reference_run_id: str | None,
    trade_date: date,
    run_id: str,
    account_id: str | None,
    entries: list[PortfolioEntry],
    repo: RiskRepository,
    dry_run: bool,
) -> dict[str, object]:
    if not enabled:
        return {"enabled": False, "status": "disabled", "reference_run_id": None, "report": None}

    try:
        from risk_management.shadow_compare import compare_runs, persist_shadow_run

        reference_source = "explicit_run_id" if reference_run_id else "latest_trade_date"
        if reference_run_id:
            reference_decisions = repo.load_risk_decisions_for_run_id(reference_run_id, account_id=account_id)
        else:
            reference_decisions = repo.load_risk_decisions_for_date(trade_date, account_id=account_id)
            if not reference_decisions.empty and "run_id" in reference_decisions.columns:
                resolved_run_id = str(reference_decisions.iloc[0].get("run_id") or "").strip()
                reference_run_id = resolved_run_id or None

        if reference_decisions.empty or reference_run_id is None:
            return {
                "enabled": True,
                "status": "missing_reference",
                "reference_source": reference_source,
                "reference_run_id": reference_run_id,
                "report": None,
            }

        live_orders = _entries_to_shadow_compare_frame(entries)
        reference_orders = _risk_decisions_to_shadow_compare_frame(reference_decisions)
        report = compare_runs(
            live_orders,
            reference_orders,
            live_run_id=run_id,
            simulated_run_id=reference_run_id,
        )
        report_payload = report.to_payload()
        persisted_report_id = None
        persist_error = None
        if not dry_run:
            try:
                persisted_report_id = persist_shadow_run(report, engine=repo.engine)
            except Exception as exc:  # pragma: no cover - best effort persistance
                persist_error = str(exc)
                LOGGER.warning("Shadow compare non persisté pour run_id=%s", run_id, exc_info=True)
        return {
            "enabled": True,
            "status": "compared",
            "reference_source": reference_source,
            "reference_run_id": reference_run_id,
            "persisted_report_id": persisted_report_id,
            "persist_error": persist_error,
            "symbols_only_in_live_count": len(report.symbols_only_in_live),
            "symbols_only_in_reference_count": len(report.symbols_only_in_sim),
            "avg_qty_drift_pct": report.avg_qty_drift_pct,
            "avg_price_drift_pct": report.avg_price_drift_pct,
            "avg_conviction_drift": report.avg_conviction_drift,
            "report": report_payload,
        }
    except Exception as exc:  # pragma: no cover - best effort shadow compare
        LOGGER.warning("Shadow compare indisponible pour run_id=%s", run_id, exc_info=True)
        return {
            "enabled": True,
            "status": "unavailable",
            "reference_source": "explicit_run_id" if reference_run_id else "latest_trade_date",
            "reference_run_id": reference_run_id,
            "error": str(exc),
            "report": None,
        }


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Module de gestion de risque Alpha Trade")
    p.add_argument("--account-equity", type=float, default=100_000.0)
    p.add_argument("--risk-per-trade-pct", type=float, default=0.01)
    p.add_argument(
        "--risk-budget-dollars",
        type=float,
        default=None,
        help="Budget de risque absolu par position ; remplace --risk-per-trade-pct après résolution de l'equity.",
    )
    p.add_argument("--max-positions", type=int, default=20)
    p.add_argument("--max-position-weight", type=float, default=0.10)
    p.add_argument("--max-sector-weight", type=float, default=0.30)
    p.add_argument("--min-position-notional", type=float, default=500.0)
    p.add_argument("--trade-date", type=str, default=None, help="YYYY-MM-DD (défaut: aujourd'hui)")
    p.add_argument("--summary-path", type=str, default=None, help="Chemin de sortie atomique du résumé JSON du run.")
    p.add_argument('--llm-filter-run-id', help='Analyse Oracle/Web directionnelle exacte, PAPER uniquement')
    p.add_argument('--options-filter-run-id', help='Run exact du filtre volume/OI Oracle, PAPER uniquement')
    p.add_argument('--options-risk-attempt-id', help=argparse.SUPPRESS)
    p.add_argument("--dry-run", action="store_true", default=False)
    p.add_argument(
        "--run-mode",
        choices=[mode.value for mode in RiskRunMode],
        default=RiskRunMode.LIVE.value,
        help="Mode typé risk: shadow force dry-run et shadow compare; paper/live publient les targets selon --dry-run.",
    )
    p.add_argument("--log-level", type=str, default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    # --- V2 arguments ---
    p.add_argument("--correlation-threshold", type=float, default=0.80)
    p.add_argument("--correlation-lookback-days", type=int, default=60)
    p.add_argument("--correlation-min-overlap", type=int, default=40)
    p.add_argument("--enable-kelly-sizing", action="store_true", default=False)
    p.add_argument("--oracle-artifacts-dir", default="artifacts/models",
        help="Racine des artefacts du batch Oracle explicitement sélectionné")
    # P2 (2026-06-27) — exclure les candidats sans modèle ML entraîné
    p.add_argument("--filter-no-ml", action="store_true", default=False, help="Exclure les sélections sans modèle ML entraîné (absence dans model_predictions).")
    p.add_argument("--allow-fractional-shares", action="store_true", default=False)
    p.add_argument("--assumed-payoff-ratio", type=float, default=1.5)
    p.add_argument("--kelly-fraction-multiplier", type=float, default=0.25)
    p.add_argument("--score-weight", type=float, default=0.40)
    p.add_argument("--prediction-weight", type=float, default=0.60)
    # P2-1 (2026-08-13) — allocation des poids live (rank_weighted + secteurs)
    p.add_argument(
        "--sizing-mode",
        type=str,
        default=None,
        choices=["atr", "equal_weight", "conviction_weighted", "rank_weighted"],
        help="P2-1 : mode d'allocation des poids live (atr = legacy). Défaut : config.yaml.",
    )
    p.add_argument(
        "--sector-multipliers-path",
        type=str,
        default=None,
        help="P2-1 : chemin JSON {secteur: facteur} des multiplicateurs sectoriels.",
    )
    p.add_argument("--account", type=str, default=None, help="ID du compte Alpaca multi-comptes")
    # Sprint S3 / A-011 — overrides des seuils circuit breaker par préset.
    p.add_argument(
        "--max-portfolio-drawdown-pct",
        type=float,
        default=None,
        help="Override du seuil drawdown circuit breaker (ex: 0.08 = 8%%). Défaut config.yaml.",
    )
    p.add_argument(
        "--max-daily-loss-pct",
        type=float,
        default=None,
        help="Override du seuil perte journalière circuit breaker (ex: 0.03 = 3%%). Défaut config.yaml.",
    )
    p.add_argument(
        "--target-annual-vol",
        type=float,
        default=None,
        help="Cible de volatilité annualisée live (proxy benchmark). Désactivé si absent.",
    )
    p.add_argument(
        "--vol-target-lookback-days",
        type=int,
        default=60,
        help="Fenêtre de vol réalisée utilisée par le vol targeting live (défaut : 60 séances).",
    )
    p.add_argument(
        "--min-ml-coverage-ratio",
        type=float,
        default=None,
        help="Seuil minimal de couverture ML requis avant de publier de nouvelles cibles risk (ex: 0.80).",
    )
    p.add_argument(
        "--oracle-tradable-policy",
        choices=["off", "filter_then_top20", "top20_then_filter"],
        default=None,
        help="Gate Oracle live. None lit cascade.live_oracle_tradable_policy ; off conserve le flux actuel.",
    )
    p.add_argument(
        "--oracle-batch-id",
        type=str,
        default=None,
        help="Batch Oracle live ; défaut = batch ML serving.",
    )
    p.add_argument(
        "--oracle-pool-pct",
        type=float,
        default=None,
        help="Part supérieure Oracle conservée après résolution tradable (défaut 0.20).",
    )
    p.add_argument(
        "--enable-shadow-compare",
        action="store_true",
        default=False,
        help="Compare le run courant avec le dernier run risk persiste du même jour ou avec --shadow-compare-run-id.",
    )
    p.add_argument(
        "--shadow-compare-run-id",
        type=str,
        default=None,
        help="Run de référence explicite pour le shadow compare (sinon dernier run du trade_date).",
    )
    p.add_argument(
        "--disable-empirical-calibration",
        action="store_true",
        default=False,
        help="Désactive l'application best-effort du dernier run weights_calibration_runs de scope risk.",
    )
    p.add_argument(
        "--empirical-calibration-run-id",
        type=str,
        default=None,
        help="Run de calibration risk explicite à appliquer (sinon dernier window_end <= trade_date).",
    )
    p.add_argument(
        "--empirical-calibration-horizon-days",
        type=int,
        default=5,
        help="Horizon de calibration risk attendu pour le runtime live (défaut : 5 jours).",
    )
    p.add_argument(
        "--empirical-calibration-lookback-months",
        type=int,
        default=12,
        help="Fenêtre de calibration risk attendue pour le runtime live (défaut : 12 mois).",
    )
    p.add_argument(
        "--best-horizon",
        type=int,
        default=None,
        help="Horizon optimal du batch ML (H3/H5/H10/H15/H20) pour sizing stop/TP multi-horizon. "
             "Si absent, utilise 10 (défaut conservateur).",
    )
    return p


def _print_summary(entries: list[PortfolioEntry], run_id: str, trade_date: date) -> None:
    accepted = [e for e in entries if e.approved_shares > 0]
    rejected = [e for e in entries if e.approved_shares == 0]
    total_notional = sum(e.target_notional for e in accepted)
    print(f"\n{'=' * 70}")
    print(f"  Risk Management — run_id={run_id}  trade_date={trade_date}")
    print(f"  Candidats evalues : {len(entries)}")
    print(f"  Positions retenues: {len(accepted)}  |  Rejetees: {len(rejected)}")
    print(f"  Notional total    : ${total_notional:,.2f}")
    print(f"{'=' * 70}")
    for e in accepted:
        print(f"  {e.symbol:<8} {e.decision:<10} shares={format_share_quantity(e.approved_shares):>6}  "
              f"price={e.entry_price:>8.2f}  weight={e.target_weight:>6.2%}  "
              f"score={e.score_used:.4f} ({e.score_source})  "
              f"conviction={e.conviction_score:.4f}  sizing={e.sizing_method}")
    if rejected:
        print("  --- rejetes ---")
        for e in rejected:
            print(f"  {e.symbol:<8} {e.decision:<10} raison={e.decision_reason}")
    print()


def main(args: list[str] | None = None) -> None:
    args = build_arg_parser().parse_args(args)
    run_mode = RiskRunMode(args.run_mode)
    if args.run_mode == 'paper':
        from service.paper_reset.guard import check_available
        check_available(getattr(args, 'account', None))
    if run_mode is RiskRunMode.SHADOW:
        args.dry_run = True
    configure_root_logging(
        level=getattr(logging, args.log_level),
        log_path="./log/risk_management.log",
        fmt="%(asctime)s %(levelname)s %(message)s",
    )

    started_at = datetime.now()

    trade_date = datetime.strptime(args.trade_date, "%Y-%m-%d").date() if args.trade_date else date.today()
    raw_account_id = (args.account or "").strip() or None
    args.llm_filter_run_id = getattr(args, 'llm_filter_run_id', None)
    args.options_filter_run_id = getattr(args, 'options_filter_run_id', None)
    options_filter_report = None
    if args.options_filter_run_id:
        from service.options_directional.accounts import shared_qualified,require_paper_account,consumer_directory
        require_paper_account(raw_account_id or 'default')
        if args.run_mode != 'paper' or args.llm_filter_run_id or args.enable_kelly_sizing:
            raise ValueError('Filtre options : PAPER seul, sans LLM ni Kelly')
        if not args.oracle_batch_id:
            raise ValueError('Filtre options : batch Oracle explicite requis')
        options_filter_report = shared_qualified(args.options_filter_run_id, trade_date=trade_date,
            batch_id=args.oracle_batch_id, account_id=raw_account_id or 'default')
        attempt=getattr(args,'options_risk_attempt_id',None)
        if attempt:
            folder=consumer_directory(args.options_filter_run_id,raw_account_id or 'default')
            claim=json.loads((folder/'risk.claim.json').read_text(encoding='utf-8'))
            from service.options_directional.store import digest
            if (not args.summary_path or Path(args.summary_path).resolve()!=(folder/'risk_summary.json').resolve()
                    or claim.get('attempt_id')!=attempt or claim.get('run_id')!=args.options_filter_run_id
                    or claim.get('account_id','default')!=(raw_account_id or 'default')
                    or claim.get('report_sha256')!=digest(options_filter_report)):
                raise ValueError('Tentative risque options hors compte ou altérée')
    if args.llm_filter_run_id:
        from service.llm_directional.runner import assert_paper_account
        assert_paper_account(raw_account_id or 'default')
        if args.run_mode != 'paper' or args.enable_kelly_sizing:
            raise ValueError('Filtre LLM : --run-mode paper obligatoire, sizing Kelly interdit')
    requested_equity = float(args.account_equity)
    # ── Initialisation des variables de résumé ───────────────────────
    daily_quality_report_path: str | None = None
    spread_snapshots: dict[str, object] = {}
    borrow_snapshots: dict[str, object] = {}
    liquidity_gate: object | None = None
    transition_plan: object | None = None
    operational_snapshot: object | None = None
    retained_entries: list[object] = []
    preflight_data_quality: dict[str, object] = {}
    decision_audit_path: str | None = None
    conviction_weights_calibration: dict[str, object] = {}
    empirical_risk_calibration: dict[str, object] = {}
    shadow_compare_summary: dict[str, object] | None = None
    postmortem_artifacts: list[object] = []
    model_compatibility: dict[str, object] = {}
    broker_risk = args.run_mode in ('paper','live')
    resolved_account_scope = raw_account_id or "default"
    # PAPER/LIVE always address the selected account explicitly, including default.
    requested_account_id = (resolved_account_scope if broker_risk else
        None if raw_account_id is None or raw_account_id.lower() == "default" else raw_account_id)
    broker_capture = None
    if broker_risk:
        if args.llm_filter_run_id:
            from service.llm_directional.risk_adapter import capture_paper_snapshot
            broker_capture = capture_paper_snapshot()
        else:
            from risk_management.broker_account import capture_current_account
            broker_capture = capture_current_account(resolved_account_scope,args.run_mode)

    # ── long_only par compte (config.yaml → alpaca.accounts) ──────────
    # Si le compte est en long-only, on force max_short_positions=0 : le blocage
    # se fait au niveau risque (constraints.py rejette toute entrée short).
    account_long_only = False
    try:
        from service.alpaca.accounts import AccountRegistry
        _broker_account = AccountRegistry.get().resolve(requested_account_id or "default")
        account_long_only = bool(getattr(_broker_account, "long_only", False))
    except Exception:  # noqa: BLE001
        account_long_only = False
    if account_long_only:
        LOGGER.info(
            "Compte %s : long_only=TRUE → max_short_positions=0 (aucune nouvelle entrée short au niveau risque).",
            requested_account_id or "default",
        )

    repo = RiskRepository()
    # Mapping symbole → secteur GICS (fix : candidats ML-first sector="Unknown"
    # → max_tickers_per_sector s'appliquait sur un bucket unique et rejetait ~63%
    # des candidats à tort). Chargé une fois, réutilisé pour les builders.
    _sector_map_for_builder: dict[str, str] = {}
    try:
        from modelFactory.cross_sectional import load_sector_groups as _load_gics_builder
        for _gics_b, _members_b in _load_gics_builder(repo.engine).items():
            for _sym_b in _members_b:
                _sector_map_for_builder[str(_sym_b)] = _gics_b
    except Exception:
        _sector_map_for_builder = {}
    account_snapshot = repo.load_account_risk_snapshot(requested_account_id, trade_date)
    if broker_capture is not None:
        from risk_management.broker_account import risk_snapshot
        account_snapshot = risk_snapshot(*broker_capture,previous=account_snapshot)
    effective_account_id = account_snapshot.account_id if account_snapshot is not None else requested_account_id
    equity_breakdown = (dict(source=account_snapshot.source,cash=account_snapshot.cash,
        buying_power=account_snapshot.buying_power,equity=account_snapshot.equity)
        if broker_capture is not None else repo.load_account_equity_breakdown(effective_account_id, trade_date))
    if account_snapshot is None:
        if broker_risk:
            raise ValueError('Compte broker réel requis pour PAPER/LIVE ; aucun fallback de capital')
        # Simulations only may use the capital configured by the caller.
        effective_equity = requested_equity
        pnl_snapshot = PnLSnapshot(
            portfolio_high_watermark=effective_equity,
            portfolio_current_value=effective_equity,
            daily_pnl=0.0,
        )
        LOGGER.warning(
            "Simulation sans account_risk_snapshot pour account=%s date=%s ; capital configuré --account-equity=%.2f.",
            raw_account_id or "default",
            trade_date,
            effective_equity,
        )
    else:
        effective_equity = float(account_snapshot.equity)
        if not broker_risk and account_snapshot.trade_date < trade_date and requested_equity > 0:
            capped_equity = min(effective_equity, requested_equity)
            if capped_equity < effective_equity:
                LOGGER.warning(
                    "Snapshot equity stale pour account=%s (snapshot=%s, trade_date=%s) ; "
                    "cap conservateur applique: snapshot=%.2f -> requested=%.2f.",
                    account_snapshot.account_id,
                    account_snapshot.trade_date,
                    trade_date,
                    effective_equity,
                    capped_equity,
                )
                effective_equity = capped_equity

        if args.risk_budget_dollars is not None:
            budget_dollars = float(args.risk_budget_dollars)
            if budget_dollars <= 0.0:
                raise ValueError("--risk-budget-dollars doit être strictement positif")
            if effective_equity <= 0.0 or budget_dollars >= effective_equity:
                raise ValueError("--risk-budget-dollars doit être inférieur à l'equity effective")
            args.risk_per_trade_pct = budget_dollars / effective_equity
        daily_pnl = account_snapshot.daily_total_pnl
        if daily_pnl is None:
            realized = account_snapshot.daily_realized_pnl or 0.0
            unrealized = account_snapshot.daily_unrealized_pnl or 0.0
            daily_pnl = realized + unrealized
        pnl_snapshot = PnLSnapshot(
            portfolio_high_watermark=account_snapshot.high_watermark,
            portfolio_current_value=account_snapshot.equity,
            daily_pnl=daily_pnl,
        )
        LOGGER.info(
            "Account snapshot charge | account=%s snapshot_trade_date=%s equity=%.2f buying_power=%.2f",
            account_snapshot.account_id,
            account_snapshot.trade_date,
            account_snapshot.equity,
            account_snapshot.buying_power,
        )

    # A broker capture includes actual cash, buying power, positions and open orders.
    if broker_capture is not None:
        operational_snapshot = broker_capture[0]
    else:
        # ── Section 17 Point 8 : snapshot opérationnel réel ─────────────────
        operational_snapshot = None
        try:
            from datetime import datetime as _dt, timezone as _tz

            from risk_management.operational_data import OperationalDataSnapshot
            from risk_management.transition_handler import OpenOrder, OpenPosition

            # Construire le snapshot opérationnel à partir des données disponibles
            account_as_of = (
                _dt.combine(account_snapshot.trade_date, _dt.min.time(), tzinfo=_tz.utc)
                if account_snapshot is not None
                else _dt.now(_tz.utc)
            )
            account_data: dict[str, object] = {
                "equity": effective_equity,
                "cash": float(getattr(account_snapshot, "cash", 0.0) or 0.0) if account_snapshot is not None else 0.0,
                "settled_cash": float(getattr(account_snapshot, "cash", 0.0) or 0.0) if account_snapshot is not None else 0.0,
                "buying_power": float(getattr(account_snapshot, "buying_power", effective_equity * 2.0) or effective_equity * 2.0)
                if account_snapshot is not None
                else effective_equity * 2.0,
            }

            # Charger les positions existantes depuis les décisions de risque précédentes
            existing_positions: list[OpenPosition] = []
            if account_snapshot is not None and hasattr(repo, "load_risk_decisions_for_date"):
                try:
                    prev_decisions = repo.load_risk_decisions_for_date(
                        trade_date, account_id=effective_account_id or resolved_account_scope
                    )
                    if not prev_decisions.empty:
                        for _, row in prev_decisions.iterrows():
                            sym = str(row.get("symbol") or "").strip().upper()
                            side_raw = str(row.get("side") or "").strip().lower()
                            if not sym or side_raw not in ("buy", "sell"):
                                continue
                            qty = float(row.get("approved_shares", 0) or 0)
                            if qty <= 0:
                                continue
                            existing_positions.append(
                                OpenPosition(
                                    symbol=sym,
                                    side="short" if side_raw == "sell" else "long",
                                    quantity=qty,
                                    avg_entry_price=float(row.get("entry_price", 0) or 0),
                                )
                            )
                except Exception:
                    LOGGER.debug("Impossible de charger les positions existantes pour le snapshot opérationnel.", exc_info=True)

            operational_snapshot = OperationalDataSnapshot.from_raw(
                account_id=effective_account_id or resolved_account_scope,
                account=account_data,
                positions=[
                    {"symbol": p.symbol, "side": p.side, "qty": p.quantity,
                     "avg_entry_price": p.avg_entry_price, "current_price": p.avg_entry_price}
                    for p in existing_positions
                ],
                orders=[],  # les ordres ouverts sont gérés par l'executor
                source="risk_cli_account_snapshot",
                as_of=account_as_of,
            )
            LOGGER.info(
                "Snapshot opérationnel construit | account=%s equity=%.2f positions=%d",
                operational_snapshot.account.account_id,
                operational_snapshot.account.equity,
                len(operational_snapshot.positions),
            )
        except Exception:
            LOGGER.warning("Construction du snapshot opérationnel échouée — le pipeline continue sans.", exc_info=True)
            operational_snapshot = None

    progress_total_steps = 8
    progress_context: dict[str, object] = {
        "trade_date": trade_date.isoformat(),
        "dry_run": bool(args.dry_run),
        "run_mode": run_mode.value,
        "effective_equity": round(float(effective_equity), 2),
        "account_id": effective_account_id or resolved_account_scope,
    }
    _emit_live_progress(
        dict(progress_context),
        current=1,
        total=progress_total_steps,
        label="🛡️ Progression risk management — résolution du compte",
        phase="resolve_account",
    )

    # ── Section 17 Point 6.1-6.2 : loader unifié ────────────────────
    # Priorité : defaults < config.yaml < capital_preset < CLI args
    from risk_management.config import load_risk_config

    config = load_risk_config(
        equity=effective_equity,
        cli_overrides={
            "account_equity": effective_equity,
            "risk_per_trade_pct": args.risk_per_trade_pct,
            "max_positions": args.max_positions,
            "max_position_weight": args.max_position_weight,
            "max_sector_weight": args.max_sector_weight,
            "min_position_notional": args.min_position_notional,
            "dry_run": args.dry_run,
            "correlation_threshold": args.correlation_threshold,
            "correlation_lookback_days": args.correlation_lookback_days,
            "correlation_min_overlap": args.correlation_min_overlap,
            "enable_kelly_sizing": args.enable_kelly_sizing,
            "filter_unmodeled_selections": args.filter_no_ml,
            "allow_fractional_shares": args.allow_fractional_shares,
            "assumed_payoff_ratio": args.assumed_payoff_ratio,
            "kelly_fraction_multiplier": args.kelly_fraction_multiplier,
            "score_weight": args.score_weight,
            "prediction_weight": args.prediction_weight,
            **(
                {"sizing_mode": args.sizing_mode}
                if getattr(args, "sizing_mode", None)
                else {}
            ),
            **(
                {"sector_multipliers_path": args.sector_multipliers_path}
                if getattr(args, "sector_multipliers_path", None)
                else {}
            ),
            **({
                "target_annual_vol": float(args.target_annual_vol),
            } if args.target_annual_vol is not None and float(args.target_annual_vol) > 0 else {}),
            "vol_target_lookback_days": int(args.vol_target_lookback_days),
            **({"best_horizon": int(args.best_horizon)} if args.best_horizon is not None else {}),
            **(
                {"max_short_positions": 0, "short_selling_enabled": False}
                if account_long_only
                else {}
            ),
        },
    )

    # Appliquer les overrides drawdown spécifiques depuis le preset
    # (déjà intégrés par load_risk_config, mais les CLI args prennent le dessus)
    if args.max_portfolio_drawdown_pct is not None:
        config = config.with_overrides(
            max_portfolio_drawdown_pct=float(args.max_portfolio_drawdown_pct),
        )
    if args.max_daily_loss_pct is not None:
        config = config.with_overrides(
            max_daily_loss_pct=float(args.max_daily_loss_pct),
        )

    market_regimes_cfg = None
    try:
        from service.market import parse_market_regimes

        market_regimes_cfg = parse_market_regimes((load_config() or {}).get("market_regimes"))
    except Exception:
        LOGGER.warning("Chargement de la configuration market_regimes impossible côté risk_management.", exc_info=True)

    from risk_management.regime_apply import (
        apply_account_cp_policy,
        apply_snapshot,
        apply_structural_market_guards,
        apply_transition,
    )

    config = apply_structural_market_guards(
        config,
        market_regimes_config=market_regimes_cfg,
        equity=effective_equity,
    )
    if args.llm_filter_run_id:
        from service.llm_directional.repository import Repository as LLMRepository
        from service.llm_directional.protections import archived_profile
        llm_run, _ = LLMRepository(repo.engine).get(args.llm_filter_run_id)
        protection = archived_profile(llm_run['config_json'])
        from service.llm_directional.config import FilterConfig
        llm_config = FilterConfig(**json.loads(llm_run['config_json']))
        if llm_config.allow_short or protection is not None:
            # Sizing and the broker SL share the same risk distance. Whole shares
            # are required for GTC stops/trailing and market-on-open orders.
            config = config.with_overrides(allow_fractional_shares=False)
        if protection is not None:
            config = config.with_overrides(fixed_stop_pct=protection.stop_loss_pct,
                disable_price_take_profit=True)
        from common.winner_pyramiding import load_winner_pyramiding_config
        winner_policy = load_winner_pyramiding_config()
        if winner_policy.enabled:
            config = config.with_overrides(fixed_stop_pct=winner_policy.stop_loss_pct,
                allow_fractional_shares=False, disable_price_take_profit=True)
    # Ré-assert long_only APRÈS les guards structurels : aucun chemin ne doit
    # réactiver les shorts pour un compte configuré long-only.
    if account_long_only:
        config = config.with_overrides(max_short_positions=0, short_selling_enabled=False)
    regime_snapshot = _resolve_market_regime_snapshot(trade_date, effective_equity, repo)
    if args.llm_filter_run_id:
        # No synthetic midnight timestamp or fabricated calibrator for this non-probabilistic policy.
        if regime_snapshot is None or regime_snapshot.trade_date != trade_date:
            raise ValueError('LLM PAPER : régime du jour non qualifié')
        _regime_age = (datetime.now(timezone.utc) - regime_snapshot.as_of).total_seconds()
        if not 0 <= _regime_age <= 300:
            raise ValueError('LLM PAPER : snapshot régime périmé ou futur')
    regime_snapshot_payload = _serialize_market_regime_snapshot(regime_snapshot)
    regime_transition = _evaluate_regime_transition(regime_snapshot)
    if regime_snapshot is not None:
        persist_market_macro_snapshot_daily(
            trade_date=trade_date,
            macro_payload=getattr(regime_snapshot, "macro", None),
            engine=getattr(repo, "engine", None),
        )

        config = apply_snapshot(config, regime_snapshot)
    config = apply_transition(config, regime_transition)
    # Politique CP par type de compte (variante B, E42) : un compte long-only
    # n'a pas de sleeve short → on retire les budgets par side CP-V2 (cap LONG /
    # réserve SHORT), on garde la release J+6 + gross 0.65. Comptes short-capables
    # inchangés (CP-V2 complet).
    config = apply_account_cp_policy(config, account_long_only=account_long_only)
    # ── Section 17 Point 8 : construire le plan de transition si destructif ──
    transition_plan = None
    if (
        regime_transition is not None
        and getattr(regime_transition, "action", None) is not None
        and getattr(regime_transition.action, "is_destructive", False)
        and operational_snapshot is not None
    ):
        try:
            from risk_management.transition_handler import TransitionHandler

            handler = TransitionHandler()
            positions_list = list(operational_snapshot.positions)
            orders_list = list(operational_snapshot.open_orders)
            transition_plan = handler.build_plan(regime_transition, positions_list, orders_list)
            LOGGER.warning(
                "Plan de transition régime construit | action=%s steps=%d reason=%s",
                regime_transition.action.value,
                len(transition_plan.steps),
                regime_transition.reason,
            )
        except Exception:
            LOGGER.warning("Construction du plan de transition échouée.", exc_info=True)
            transition_plan = None
    # ── Point 10 : persister le plan de transition pour l'executor ──
    if transition_plan is not None and transition_plan.has_actions:
        _persist_transition_plan_artifact(
            transition_plan,
            trade_date=trade_date,
            risk_run_id=run_id,
        )
    requested_calibration_market_regime_mode = (
        str(getattr(regime_snapshot, "mode", "") or "").strip().lower() or "all"
    )
    empirical_risk_calibration = _load_empirical_risk_calibration(
        repo,
        trade_date=trade_date,
        run_id=str(args.empirical_calibration_run_id or "").strip() or None,
        market_regime_mode=requested_calibration_market_regime_mode,
        horizon_days=int(args.empirical_calibration_horizon_days),
        lookback_months=int(args.empirical_calibration_lookback_months),
        disabled=bool(args.disable_empirical_calibration),
    )
    config = _apply_empirical_risk_calibration(config, empirical_risk_calibration)
    vol_target_state = VolTargetDecision(enabled=False, applied=False, reason="disabled")
    if config.target_annual_vol is not None and config.target_annual_vol > 0:
        benchmark_returns = repo.load_return_matrix_asof(
            [_VOL_TARGET_BENCHMARK_SYMBOL],
            trade_date,
            config.vol_target_lookback_days,
        )
        benchmark_series = (
            benchmark_returns[_VOL_TARGET_BENCHMARK_SYMBOL]
            if not benchmark_returns.empty and _VOL_TARGET_BENCHMARK_SYMBOL in benchmark_returns.columns
            else pd.Series(dtype=float)
        )
        vol_target_state = evaluate_vol_target(
            benchmark_series,
            target_annual_vol=config.target_annual_vol,
            lookback_days=config.vol_target_lookback_days,
            benchmark_symbol=_VOL_TARGET_BENCHMARK_SYMBOL,
        )
        config = apply_vol_target_to_risk_config(config, vol_target_state)
        LOGGER.info(
            "Vol targeting live | enabled=%s applied=%s reason=%s target=%.4f realized=%s scaler=%.4f benchmark=%s",
            vol_target_state.enabled,
            vol_target_state.applied,
            vol_target_state.reason,
            float(vol_target_state.target_annual_vol or 0.0),
            (
                f"{float(vol_target_state.realized_annual_vol):.4f}"
                if vol_target_state.realized_annual_vol is not None
                else "n/a"
            ),
            float(vol_target_state.scaler),
            vol_target_state.benchmark_symbol,
        )
    regime_allow_new_entries = bool(
        getattr(regime_transition, "allow_new_entries", True)
        if regime_transition is not None
        else getattr(regime_snapshot, "allow_new_entries", True) if regime_snapshot is not None else True
    )
    regime_entries_blocked = 0
    snapshot_source = str(getattr(account_snapshot, "source", "") or "").strip()
    breakdown_source = str(equity_breakdown.get("source") or "").strip()
    equity_source = snapshot_source or (breakdown_source if account_snapshot is not None else "cli_account_equity_fallback")
    equity_fallback_used = account_snapshot is None
    snapshot_freshness_days = (
        max((trade_date - account_snapshot.trade_date).days, 0)
        if account_snapshot is not None
        else None
    )
    if getattr(account_snapshot,'captured_at',None) is not None:
        stamp=account_snapshot.captured_at
        snapshot_freshness_days=max((datetime.now(stamp.tzinfo)-stamp).days,0)

    circuit_breaker = CircuitBreaker(config, pnl_snapshot)
    circuit_breaker.notify_if_active()

    # ── Rotation factor : tracker de performance momentum (live) ─────
    from selector.regime_scoring import MomentumRotationState

    rotation_state = MomentumRotationState(lookback_weeks=4, threshold=-0.03)
    equity_history = repo.load_equity_history(
        effective_account_id, trade_date, lookback_days=25
    )
    if len(equity_history) >= 2:
        prev_equity: float | None = None
        for _eq_date, eq_val in equity_history:
            if prev_equity is not None and prev_equity > 0:
                daily_ret = (eq_val / prev_equity) - 1.0
                rotation_state.record(daily_ret)
            prev_equity = eq_val
        # Ajouter le retour du jour en cours (si PnL dispo)
        if pnl_snapshot is not None and prev_equity is not None and prev_equity > 0:
            current_equity = float(pnl_snapshot.portfolio_current_value)
            if current_equity > 0 and current_equity != prev_equity:
                daily_ret = (current_equity / prev_equity) - 1.0
                rotation_state.record(daily_ret)
        rot_triggered = rotation_state.should_rotate()
        rot_cum = rotation_state.cumulative_return()
        LOGGER.info(
            "Rotation factor live | ready=%s triggered=%s cum_return=%.4f data_points=%d",
            rotation_state.is_ready(),
            rot_triggered,
            rot_cum if rot_cum is not None else float('nan'),
            len(equity_history),
        )
    else:
        LOGGER.info(
            "Rotation factor live | insuffisant equity_history=%d (besoin ≥ 2 points)",
            len(equity_history),
        )

    # ── Breakout confirmation tracker (Quick Win 1) ──────────────────
    from risk_management.concentration import BreakoutConfirmationTracker

    _breakout_state_path = Path("artifacts/ihm_preferences/breakout_tracker.json")
    breakout_tracker: BreakoutConfirmationTracker
    if _breakout_state_path.exists():
        try:
            breakout_tracker = BreakoutConfirmationTracker.from_dict(
                json.loads(_breakout_state_path.read_text(encoding="utf-8"))
            )
            LOGGER.info("Breakout tracker chargé: %s", breakout_tracker.to_summary())
        except Exception:
            LOGGER.warning("Breakout tracker load failed, creating new.", exc_info=True)
            breakout_tracker = BreakoutConfirmationTracker(min_breakout_days=config.min_breakout_days)
    else:
        breakout_tracker = BreakoutConfirmationTracker(min_breakout_days=config.min_breakout_days)

    try:
        universe, universe_capital_preset_key, universe_preset_source = _load_tradable_universe_for_risk(
            repo, trade_date=trade_date, effective_equity=effective_equity,
            llm_filter_run_id=args.llm_filter_run_id,
            account_id=effective_account_id or resolved_account_scope or 'default',
            options_filter_report=options_filter_report,
        )
    except (Exception, SystemExit) as exc:
        # This narrow checkpoint precedes creation/publication of risk decisions
        # and portfolio targets. Later failures must NEVER grant automatic retry.
        attempt_id = getattr(args, 'options_risk_attempt_id', None)
        if options_filter_report is not None and attempt_id and args.summary_path:
            from service.options_directional.risk_attempts import record_universe_lookup_failure
            try:
                record_universe_lookup_failure(Path(args.summary_path).parent, attempt_id,
                                               options_filter_report, exc,account_id=effective_account_id or resolved_account_scope or 'default')
            except Exception:
                LOGGER.exception('Impossible de sceller la preuve de reprise risque ; verrou conservé')
        raise
    if universe.data_quality_grade.strip().lower() != "full":
        raise SystemExit(
            "L'univers tradable live doit être de qualité full; "
            f"grade reçu: {universe.data_quality_grade!r}."
        )
    universe_run_id = universe.universe_run_id
    universe_symbols = list(universe.symbols)
    universe_symbol_count = len(universe_symbols)
    LOGGER.info("Univers tradable ML-first chargé: run=%s symbols=%d", universe_run_id, universe_symbol_count)
    _emit_live_progress(
        dict(progress_context, targeted_symbols=universe_symbol_count,
             universe_capital_preset_key=universe_capital_preset_key,
             universe_preset_source=universe_preset_source),
        current=2,
        total=progress_total_steps,
        label="🛡️ Progression risk management — chargement des candidats",
        phase="load_candidates",
        unit="étapes",
    )

    from risk_management.ml_gate import apply_ml_gate_to_risk_config, resolve_ml_gate_state

    ml_gate_state = resolve_ml_gate_state(getattr(repo, "engine", None))
    config = apply_ml_gate_to_risk_config(config, ml_gate_state)
    mlops_allows_new_entries = bool(ml_gate_state.enabled)
    entry_gate_allows_new_entries = regime_allow_new_entries and mlops_allows_new_entries
    mlops_entries_blocked = 0
    LOGGER.info(
        "ML gate | enabled=%s reason=%s decision_id=%s drift_status=%s action=%s",
        ml_gate_state.enabled,
        ml_gate_state.reason,
        ml_gate_state.decision_id,
        ml_gate_state.drift_status,
        ml_gate_state.action,
    )
    if not mlops_allows_new_entries:
        LOGGER.warning(
            "Gate MLOps bloquant: aucune nouvelle entrée ne sera publiée | reason=%s decision_id=%s",
            ml_gate_state.reason,
            ml_gate_state.decision_id,
        )

    # ── Point 5 : Construire MLRankedCandidate plutôt que SelectionScore ──
    from risk_management.selection_contract import (
        MLRankedCandidate,
        build_candidate_from_prediction,
        build_rankings as _ml_rank,
    )

    candidates: list[MLRankedCandidate] = []
    _path_amplitude_policy = False
    _path_long_bundle = False
    _oracle_live_batch = ''
    spread_snapshots: dict[str, object] = {}
    borrow_snapshots: dict[str, object] = {}
    liquidity_gate: object | None = None
    ml_coverage_gate = MlCoverageGateDecision(enabled=False, allowed=True, reason="disabled")
    if entry_gate_allows_new_entries:
        predictions = {}
        if args.llm_filter_run_id:
            from service.llm_directional.risk_adapter import load_candidates
            candidates = load_candidates(repo.engine, args.llm_filter_run_id, trade_date,
                raw_account_id or 'default', universe_run_id, universe_symbols)
        else:
            LOGGER.info("Chargement des predictions ML…")
            try:
                from common.config_loader import load_config as _load_oracle_gate_config
                _root_live_config = _load_oracle_gate_config() or {}
            except Exception:
                _root_live_config = {}
            _cascade_live_config = _root_live_config.get("cascade") or {}
            _oracle_live_policy = str(
                args.oracle_tradable_policy
                or _cascade_live_config.get("live_oracle_tradable_policy")
                or "off"
            ).strip().lower()
            _oracle_live_batch = str(
                args.oracle_batch_id
                or _cascade_live_config.get("live_oracle_batch_id")
                or ""
            ).strip()
            if _oracle_live_policy != "off" and not _oracle_live_batch:
                from modelFactory.db_registry import get_serving_batch
                _oracle_live_batch = str(get_serving_batch(getattr(repo, "engine", None)) or "").strip()
            _oracle_live_pool = float(
                args.oracle_pool_pct
                if args.oracle_pool_pct is not None
                else _cascade_live_config.get("live_oracle_pool_pct", 0.20)
            )
            _prediction_symbols = list(universe_symbols)
            from modelFactory.oracle_path.train import is_path_batch
            _path_amplitude_policy = bool(_oracle_live_batch) and is_path_batch(args.oracle_artifacts_dir, _oracle_live_batch)
            if _path_amplitude_policy:
                from modelFactory.oracle_path.predict import load_contract
                from modelFactory.oracle_path.directional import enabled
                _path_root,_path_protocol,_,_=load_contract(args.oracle_artifacts_dir,_oracle_live_batch)
                _path_long_bundle=enabled(_path_protocol)
            if _path_amplitude_policy and _oracle_live_policy == "off":
                raise SystemExit("Oracle parcours live exige une politique Oracle/tradable explicite, pas off.")
            if _path_amplitude_policy and args.enable_kelly_sizing:
                raise SystemExit("Kelly interdit sur un rang d'amplitude Oracle parcours non directionnel.")
            if _oracle_live_policy != "off":
                if not 0.0 < _oracle_live_pool <= 1.0:
                    raise SystemExit("oracle_pool_pct live doit appartenir à ]0, 1].")
                if not _oracle_live_batch:
                    raise SystemExit("Aucun batch Oracle/serving disponible pour le gate live.")
                _oracle_live_horizon = resolve_oracle_artifact_horizon(_oracle_live_batch, args.oracle_artifacts_dir)
                if _oracle_live_horizon is None:
                    raise SystemExit(
                        "Contrat Oracle live introuvable : "
                        f"batch={_oracle_live_batch}. Impossible de déterminer l'horizon."
                    )
                LOGGER.info(
                    "Contrat Oracle live validé batch=%s horizon=H%d policy=%s pool_pct=%.4f",
                    _oracle_live_batch,
                    _oracle_live_horizon,
                    _oracle_live_policy,
                    _oracle_live_pool,
                )
                print(
                    f"  Oracle live : batch={_oracle_live_batch} | "
                    f"horizon=H{_oracle_live_horizon} | policy={_oracle_live_policy}"
                )
                from modelFactory.predictor import prepare_oracle_tradable_percentiles
                _oracle_scores = repo.load_oracle_scores_asof(
                    trade_date,
                    batch_id=_oracle_live_batch,
                    symbols=(None if _oracle_live_policy == "top20_then_filter" or _path_long_bundle else universe_symbols),
                    **({"artifacts_dir": args.oracle_artifacts_dir} if _path_amplitude_policy else {}),
                )
                if not _oracle_scores:
                    raise SystemExit(
                        "Aucun score Oracle exact pour le gate live : "
                        f"batch={_oracle_live_batch} date={trade_date}. Aucun fallback n'est autorisé."
                    )
                _oracle_percentiles, _oracle_gate_diag = prepare_oracle_tradable_percentiles(
                    _oracle_scores,
                    tradable_symbols=set(universe_symbols),
                    policy=_oracle_live_policy,
                )
                from common.oracle_atr import resolve_oracle_atr_enabled, load_oracle_atr_by_date, filter_oracle_atr_percentiles
                if not _path_long_bundle and resolve_oracle_atr_enabled(_cascade_live_config.get("oracle_atr_enabled", True)):
                    _live_atr_values = load_oracle_atr_by_date(
                        getattr(repo, "engine", None), list(_oracle_percentiles), [str(trade_date)],
                    ).get(str(trade_date), {})
                    _oracle_percentiles, _live_atr_diag = filter_oracle_atr_percentiles(
                        _oracle_percentiles, _live_atr_values,
                        oracle_pool_pct=_oracle_live_pool, trade_date=str(trade_date),
                    )
                _oracle_cutoff = 1.0 - _oracle_live_pool
                _prediction_symbols = sorted(
                    symbol for symbol, percentile in _oracle_percentiles.items()
                    if float(percentile) >= _oracle_cutoff
                )
                if _path_long_bundle:
                    import pandas as _pd
                    from modelFactory.oracle_path.directional import read_predictions
                    _ranked=read_predictions(repo.engine,_path_root,
                        _pd.DataFrame([dict(date=trade_date,symbol=s,proba_extreme=p)
                            for s,p in _oracle_scores.items()]),_oracle_live_batch)
                    _prediction_symbols=[r.symbol for r in _ranked.loc[_ranked.selected].sort_values('long_rank').itertuples()
                                         if r.symbol in set(universe_symbols)]
                    LOGGER.info('Parcours bundle : TOP%d Oracle -> TOP%d LONG, %d tradables, aucun remplacement ; SHORT non exécuté',
                        _path_protocol['directional_contract']['oracle_top_n'],
                        _path_protocol['directional_contract']['selected_n'],len(_prediction_symbols))
                LOGGER.info(
                    "Oracle/tradable live policy=%s batch=%s oracle=%d tradable=%d ranked=%d top=%d",
                    _oracle_live_policy,
                    _oracle_live_batch,
                    _oracle_gate_diag["oracle_symbols"],
                    len(universe_symbols),
                    _oracle_gate_diag["ranked_symbols"],
                    len(_prediction_symbols),
                )
            predictions = (
                repo.load_predictions_asof(
                    _prediction_symbols,
                    trade_date,
                    batch_id=(_oracle_live_batch or None),
                    sources=(["oracle_path_long"] if _path_long_bundle else (["oracle_path_policy"] if _path_amplitude_policy else
                             (["per_symbol"] if _oracle_live_policy != "off" else None))),
                )
                if ml_gate_state.enabled else {}
            )
            if _path_amplitude_policy:
                _path_direction_policy = 'long_only' if _path_long_bundle else str((_root_live_config.get("oracle_path") or {}).get("direction_policy", "abstain"))
                if _path_direction_policy not in ("long_only", "abstain"):
                    raise SystemExit("Politique Oracle parcours inconnue.")
                # No stale fallback or another batch/source may create an entry.
                predictions = {s: p for s, p in predictions.items() if p.prediction_date == trade_date
                    and p.predicted_side in ("long", "flat") and _path_direction_policy == "long_only"}
                if _path_long_bundle:
                    predictions={s:predictions[s] for s in _prediction_symbols if s in predictions}
            LOGGER.info("Predictions chargees pour %d symboles.", len(predictions))

            ml_coverage_gate = evaluate_ml_coverage_gate(
                selection_count=len(_prediction_symbols),
                prediction_count=len(predictions),
                min_coverage_ratio=args.min_ml_coverage_ratio,
                regime_allows_new_entries=entry_gate_allows_new_entries,
                ml_gate_enabled=ml_gate_state.enabled,
            )
            if ml_coverage_gate.enabled and not ml_coverage_gate.allowed:
                LOGGER.error(
                    "ML coverage gate bloquant | coverage=%.4f threshold=%.4f candidates=%d predictions=%d reason=%s",
                    float(ml_coverage_gate.coverage_ratio or 0.0),
                    float(ml_coverage_gate.required_ratio or 0.0),
                    int(ml_coverage_gate.selection_count),
                    int(ml_coverage_gate.prediction_count),
                    ml_coverage_gate.reason,
                )
                raise SystemExit(
                    "Couverture ML insuffisante pour publier de nouvelles cibles live : "
                    f"{float(ml_coverage_gate.coverage_ratio or 0.0):.2%} < {float(ml_coverage_gate.required_ratio or 0.0):.2%}."
                )

            # Construire les MLRankedCandidate depuis les prédictions (après coverage gate)
            for symbol, pred in predictions.items():
                try:
                    candidate = build_candidate_from_prediction(
                        symbol=symbol,
                        trade_date=trade_date,
                        predicted_side=pred.predicted_side,
                        proba_long=float(_oracle_percentiles[symbol]) if _path_amplitude_policy and not _path_long_bundle and pred.predicted_side == "long" else pred.proba_long,
                        proba_flat=pred.proba_flat,
                        proba_short=pred.proba_short,
                        proba=float(_oracle_percentiles[symbol]) if _path_amplitude_policy and not _path_long_bundle and pred.predicted_side == "long" else pred.predicted_proba,
                        model_run_id=pred.run_id,
                        universe_run_id=universe_run_id,
                        research_only=pred.research_only,
                    )
                except (TypeError, ValueError) as exc:
                    LOGGER.warning("MLRankedCandidate construction failed for %s: %s", symbol, exc)
                    continue
                if candidate.is_actionable():
                    if _path_amplitude_policy:
                        candidate = replace(candidate, lineage={**candidate.lineage,
                            "score_semantics": "per_symbol_long_net_profit_probability" if _path_long_bundle else "amplitude_rank_not_directional_probability",
                            "direction_policy": "long_only", "oracle_batch_id": _oracle_live_batch})
                    candidates.append(candidate)
            # Apply ML rankings (longs then shorts, each by p_side descending)
            longs, shorts = _ml_rank(candidates)

            # ── GO production 2026-08-15 : filtre momentum côté SHORT (dossier
            #    logs/analyse_oos.txt sections 19-25, arbitrage GPT) — parité live ──
            try:
                from common.config_loader import load_config as _load_live_cfg
                _live_cascade = (_load_live_cfg() or {}).get("cascade") or {}
            except Exception:
                _live_cascade = {}
            _live_sm_filter = str(_live_cascade.get("short_momentum_filter") or "none").strip().lower()
            if _live_sm_filter != "none" and shorts:
                _live_sm_max = _live_cascade.get("short_momentum_max_pct")
                try:
                    from modelFactory.predictor import _load_momentum_for_symbols
                    _live_engine = getattr(repo, "engine", None)
                    _mom_map = _load_momentum_for_symbols(
                        str(trade_date), [c.symbol for c in shorts], engine=_live_engine,
                    ) or {}
                    _threshold = (
                        float(_live_sm_max) / 100.0
                        if _live_sm_max is not None
                        else (0.02 if _live_sm_filter == "loose" else 0.0)
                    )
                    _kept_shorts: list[MLRankedCandidate] = []
                    for _c in shorts:
                        _m = _mom_map.get(_c.symbol)
                        if _m is None:
                            continue  # pas de barres momentum → short rejeté (parité backtest)
                        _m20, _m60 = _m
                        if _live_sm_filter == "strict":
                            _keep = _m20 is not None and _m20 < _threshold
                        elif _live_sm_filter == "confirm":
                            _keep = _m20 is not None and _m60 is not None and _m20 < 0 and _m60 < 0
                        elif _live_sm_filter == "inverted":
                            _keep = _m20 is not None and _m20 > _threshold
                        else:  # loose
                            _keep = _m20 is not None and _m20 < _threshold
                        if _keep:
                            _kept_shorts.append(_c)
                    LOGGER.info(
                        "Filtre momentum short (mode=%s seuil=%.2f): %d/%d shorts retenus",
                        _live_sm_filter, _threshold, len(_kept_shorts), len(shorts),
                    )
                    shorts = _kept_shorts
                except Exception:
                    LOGGER.exception("Filtre momentum short live: erreur — filtrage désactivé pour cette séance")

            candidates = [*longs, *shorts]
            LOGGER.info("MLRankedCandidate construits: %d longs + %d shorts", len(longs), len(shorts))

        if options_filter_report is not None:
            from service.options_directional.risk_adapter import filter_candidates
            before_options = len(candidates)
            candidates = filter_candidates(candidates, options_filter_report)
            LOGGER.info('OPTIONS_FILTER risque=%s candidats_avant=%d candidats_LONG_après=%d',
                        args.options_filter_run_id, before_options, len(candidates))
        # Symbols list for loading prices/win_rates/returns
        if run_mode in (RiskRunMode.PAPER, RiskRunMode.LIVE):
            from service.market.new_entry_data_guard import check_new_entry_data
            rejected_data = check_new_entry_data(getattr(repo, 'engine', None), [c.symbol for c in candidates], trade_date,
                required_sessions=max(config.atr_window+1, config.correlation_lookback_days+1))
            for symbol, reason in rejected_data.items():
                LOGGER.error('NEW_ENTRY_DATA_REJECTED %s: %s', symbol, reason)
            candidates = [c for c in candidates if c.symbol not in rejected_data]
            progress_context['new_entry_data_rejections'] = rejected_data
        symbols = [c.symbol for c in candidates]

        LOGGER.info("Chargement des prix et ATR…")
        prices = repo.load_prices_asof(symbols, trade_date, atr_window=config.atr_window)
        if run_mode in (RiskRunMode.PAPER, RiskRunMode.LIVE):
            from service.market.new_entry_data_guard import validate_entry_prices
            rejected_prices = validate_entry_prices(prices, symbols, trade_date)
            for symbol, reason in rejected_prices.items():
                LOGGER.error('NEW_ENTRY_DATA_REJECTED %s: %s', symbol, reason)
            candidates = [c for c in candidates if c.symbol not in rejected_prices]
            symbols = [c.symbol for c in candidates]
            prices = {symbol: value for symbol, value in prices.items() if symbol in symbols}
            progress_context['new_entry_data_rejections'].update(rejected_prices)
        LOGGER.info("Prix charges pour %d symboles.", len(prices))
        _emit_live_progress(
            dict(progress_context, targeted_symbols=len(candidates), price_symbols=len(prices)),
            current=3,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement prix & ATR",
            phase="load_prices",
        )

        _emit_live_progress(
            dict(progress_context, targeted_symbols=len(candidates), prediction_symbols=len(predictions)),
            current=4,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement des prédictions ML",
            phase="load_predictions",
        )

        LOGGER.info("Chargement des win rates…")
        win_rates = repo.load_win_rates_asof(symbols, trade_date)
        LOGGER.info("Win rates charges pour %d symboles.", len(win_rates))
        directional_loader = getattr(repo, "load_directional_win_rates_asof", None)
        directional_win_rates = directional_loader(symbols, trade_date) if callable(directional_loader) else {}
        LOGGER.info("Métriques OOS directionnelles chargées pour %d symboles/sides.", len(directional_win_rates))
        _emit_live_progress(
            dict(progress_context, targeted_symbols=len(candidates), win_rate_symbols=len(win_rates)),
            current=5,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement des win rates",
            phase="load_win_rates",
        )

        LOGGER.info("Chargement de la matrice de rendements…")
        return_matrix = repo.load_return_matrix_asof(symbols, trade_date, config.correlation_lookback_days)
        LOGGER.info("Matrice de rendements : %s", return_matrix.shape if not return_matrix.empty else "vide")
        _emit_live_progress(
            dict(
                progress_context,
                targeted_symbols=len(candidates),
                return_matrix_rows=int(return_matrix.shape[0]) if not return_matrix.empty else 0,
                return_matrix_columns=int(return_matrix.shape[1]) if not return_matrix.empty else 0,
            ),
            current=6,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement de la matrice de rendements",
            phase="load_return_matrix",
        )

        # ── Section 17 Point 2.4 : rapport quotidien de qualité des données ──
        daily_quality_report_path: str | None = None
        try:
            from common.data_availability import (
                DataAvailabilityInfo,
                make_availability_from_bar_date,
            )
            from common.daily_quality_report import build_and_persist_daily_report
            from datetime import timezone as _tz

            # Construire la map de disponibilité par symbole depuis les prix chargés
            availability_map: dict[str, object] = {}
            decision_cutoff = datetime(trade_date.year, trade_date.month, trade_date.day, 21, 0, 0, tzinfo=_tz.utc)
            for sym in symbols:
                price_info = prices.get(sym)
                if price_info is not None and price_info.price_asof_date is not None:
                    avail = make_availability_from_bar_date(
                        bar_date=price_info.price_asof_date,
                        source="repository",
                        decision_cutoff=decision_cutoff,
                    )
                else:
                    # Symbole sans prix → MISSING_NO_SOURCE
                    from common.data_availability import QualityState
                    avail = DataAvailabilityInfo(
                        event_time=decision_cutoff,
                        available_at=decision_cutoff,
                        source="repository",
                        quality=QualityState.MISSING_NO_SOURCE,
                    )
                availability_map[sym] = avail

            combined = build_and_persist_daily_report(
                trade_date=trade_date,
                symbols=list(symbols),
                availability_map=availability_map,
                decision_cutoff=decision_cutoff,
            )
            daily_quality_report_path = combined.report_path
            if combined.quality.alerts:
                LOGGER.warning(
                    "Rapport qualité quotidien : %d alertes — couverture=%.1f%%",
                    len(combined.quality.alerts),
                    combined.quality.coverage_ratio * 100,
                )
                for alert in combined.quality.alerts[:5]:
                    LOGGER.warning("  ⚠️  %s", alert)
            else:
                LOGGER.info(
                    "Rapport qualité quotidien OK : couverture=%.1f%% (%d/%d symboles)",
                    combined.quality.coverage_ratio * 100,
                    combined.quality.symbols_with_data,
                    combined.quality.total_symbols,
                )
        except Exception:
            LOGGER.debug("Rapport qualité quotidien indisponible.", exc_info=True)

        liquidity_gate = None
        if not config.dry_run:
            liquidity_gate, spread_snapshots, borrow_snapshots = _load_risk_liquidity_inputs(
                config, symbols,
                account_id=effective_account_id or resolved_account_scope,
                trade_date=trade_date,
            )

        builder = PortfolioBuilder(
            config,
            pnl=pnl_snapshot,
            circuit_breaker=circuit_breaker,
            regime_snapshot=regime_snapshot,
            regime_transition=regime_transition,
            rotation_state=rotation_state,
            breakout_tracker=breakout_tracker,
            sector_map=_sector_map_for_builder,
        )
        # ── Section 17 Point 8 : injecter le snapshot opérationnel ──────
        # Enrichir avec les données PIT borrow/spread/quote si disponibles
        if operational_snapshot is not None and (spread_snapshots or borrow_snapshots):
            try:
                # Enrichir le snapshot avec les métadonnées de spread et borrow
                spread_summary = {
                    "symbols_loaded": len(spread_snapshots),
                    "sources": list({getattr(s, "source", "unknown") for s in spread_snapshots.values() if hasattr(s, "source")}),
                }
                borrow_summary = {
                    "symbols_loaded": len(borrow_snapshots),
                    "etb_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("easy")),
                    "htb_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("hard")),
                    "not_shortable_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("not")),
                }
                LOGGER.info(
                    "Snapshot opérationnel enrichi PIT | spreads=%d borrow=%d (ETB=%d HTB=%d)",
                    spread_summary["symbols_loaded"],
                    borrow_summary["symbols_loaded"],
                    borrow_summary["etb_count"],
                    borrow_summary["htb_count"],
                )
            except Exception:
                LOGGER.debug("Enrichissement PIT spread/borrow ignoré.", exc_info=True)

        if operational_snapshot is not None and hasattr(builder, "set_operational_snapshot"):
            builder.set_operational_snapshot(operational_snapshot)
        # ── Factor risk model (Priorité 3) : construire les exposures ──
        if config.enable_factor_model and candidates:
            from risk_management.live_factor_context import load_live_factor_context
            factor_symbols = {c.symbol for c in candidates}
            if operational_snapshot is not None:
                factor_symbols.update(p.symbol for p in operational_snapshot.positions)
                factor_symbols.update(o.symbol for o in operational_snapshot.open_orders)
            try:
                factor_context = load_live_factor_context(repo.engine, sorted(factor_symbols),
                    trade_date, datetime.now(timezone.utc), config)
            except Exception as exc:
                # No risk run/decision/target has been created at this checkpoint.
                attempt_id=getattr(args,'options_risk_attempt_id',None)
                if options_filter_report is not None and attempt_id and args.summary_path:
                    from service.options_directional.risk_attempts import record_factor_lookup_failure
                    try:
                        record_factor_lookup_failure(Path(args.summary_path).parent,attempt_id,
                            options_filter_report,exc,account_id=effective_account_id or resolved_account_scope or 'default')
                    except Exception:
                        LOGGER.exception('Impossible de sceller la preuve de reprise factorielle ; verrou conservé')
                raise
            factor_cov_live = factor_context['covariance']
            builder = PortfolioBuilder(config, pnl=pnl_snapshot, circuit_breaker=circuit_breaker,
                regime_snapshot=regime_snapshot, regime_transition=regime_transition,
                rotation_state=rotation_state, breakout_tracker=breakout_tracker,
                factor_exposures=factor_context['exposures'], factor_covariance=factor_cov_live,
                sector_map=_sector_map_for_builder)
            if operational_snapshot is not None and hasattr(builder, 'set_operational_snapshot'):
                builder.set_operational_snapshot(operational_snapshot)
            LOGGER.info('Factor context qualified: cross_section=%s factors=%s snapshot=%s',
                factor_context['universe_count'], factor_context['factor_names'], factor_context['snapshot_hash'])
        set_directional_win_rates = getattr(builder, "set_directional_win_rates", None)
        if callable(set_directional_win_rates):
            set_directional_win_rates(directional_win_rates)
        set_liquidity_data = getattr(builder, "set_liquidity_data", None)
        if liquidity_gate is not None and callable(set_liquidity_data):
            set_liquidity_data(
                liquidity_gate,
                spread_snapshots=spread_snapshots,
                borrow_snapshots=borrow_snapshots,
            )
        # ── Section 17 Point 9 : covariance PIT → PortfolioOptimizer ────
        _wire_covariance_to_optimizer(
            builder,
            factor_cov_live=(
                builder._factor_covariance
                if hasattr(builder, "_factor_covariance")
                else None
            ),
            operational_snapshot=operational_snapshot,
            directional_win_rates=directional_win_rates,
            config=config,
            selection_policy=('oracle_web_llm_directional' if args.llm_filter_run_id else
                              'oracle_pure_long' if _path_amplitude_policy else 'directional'),
        )
        builder.progress_callback = emit_run_summary

        # ── Point 12 : vérification compatibilité modèle ────────────
        # LLM uses its audited Oracle/Web contract, not a synthetic per-symbol probability.
        if args.llm_filter_run_id:
            _compat = {'compatible': True, 'issues': [], 'champion_count': 0, 'model_versions': {}}
        elif _path_amplitude_policy:
            from risk_management.oracle_path_contract import check_compatibility
            _compat = check_compatibility(repo.engine, predictions, batch_id=_oracle_live_batch,
                trade_date=trade_date, artifacts_dir=args.oracle_artifacts_dir)
        else:
            _compat = _check_model_compatibility(predictions)
        if not _compat["compatible"]:
            LOGGER.error(
                "MODEL_INCOMPATIBLE issues=%s — blocage des entrées",
                _compat["issues"],
            )
            entries = []
            entry_gate_allows_new_entries = False
            model_compatibility = _compat
            _emit_live_progress(
                dict(progress_context, targeted_symbols=0, built_entries=0),
                current=8,
                total=progress_total_steps,
                label="🛡️ Progression risk management — portefeuille bloqué (modèle incompatible)",
                phase="portfolio_blocked_model",
                unit="positions",
            )
        else:
            model_compatibility = _compat
            if _compat["issues"]:
                for issue in _compat["issues"]:
                    LOGGER.warning("Model compatibility issue: %s", issue)

        # ── Section 17 Point 6.4 : gate de fraîcheur avant entrées ───────
        freshness_blocked = False
        freshness_result = None
        if (not config.dry_run and _compat["compatible"] and not args.llm_filter_run_id
                and not _path_amplitude_policy):
            # Oracle parcours already enforces closed J, publication delay,
            # UTC creation cutoffs and next-open expiry in its signed contract.
            try:
                from risk_management.freshness_gate import FreshnessConfig, FreshnessGate

                # Collecter les timestamps de fraîcheur disponibles
                now = datetime.now(timezone.utc)
                # Prix : utiliser la date de trade comme proxy (données EOD jour J)
                price_data_at = datetime.combine(trade_date, datetime.min.time(), tzinfo=timezone.utc) if trade_date else None
                # Modèle ML : dernière prédiction la plus récente
                ml_timestamps = [
                    p.prediction_date for p in predictions.values()
                    if p.prediction_date is not None
                ]
                ml_model_at = max(ml_timestamps) if ml_timestamps else None
                if ml_model_at and not isinstance(ml_model_at, datetime):
                    ml_model_at = None
                # ── Point 12 : enrichissement calibration timestamp ──
                calibration_at = None  # type: ignore[assignment]
                for p in predictions.values():
                    cal_date = getattr(p, "calibration_date", None)
                    if cal_date is not None:
                        if isinstance(cal_date, datetime):
                            if calibration_at is None or cal_date > calibration_at:
                                calibration_at = cal_date
                # Régime : snapshot du jour
                regime_at = datetime.combine(trade_date, datetime.min.time(), tzinfo=timezone.utc) if trade_date else None

                fg = FreshnessGate(FreshnessConfig())
                freshness_result = fg.evaluate(
                    price_data_at=price_data_at,
                    volume_adv_at=price_data_at,  # même source que les prix
                    earnings_at=None,  # pas encore de source PIT pour earnings
                    corporate_actions_at=None,
                    ml_model_at=ml_model_at,
                    calibration_at=calibration_at or ml_model_at,  # Point 12: calibration distincte
                    market_regime_at=regime_at,
                    borrow_at=None,  # pas encore de source PIT pour borrow
                    reference_time=now,
                )
                if freshness_result.must_block:
                    freshness_blocked = True
                    LOGGER.warning(
                        "FRESHNESS_GATE_BLOCK blocked_dimensions=%s",
                        list(freshness_result.blocked_dimensions),
                    )
            except Exception:
                LOGGER.warning("FreshnessGate evaluation failed", exc_info=True)

        if freshness_blocked or not _compat["compatible"]:
            entries = []
            if freshness_blocked:
                LOGGER.warning(
                    "PORTFOLIO_SKIPPED_FRESHNESS_GATE reason=%s",
                    "critical_data_stale",
                )
            if not _compat["compatible"]:
                LOGGER.error(
                    "PORTFOLIO_SKIPPED_MODEL_INCOMPATIBLE issues=%s",
                    _compat["issues"],
                )
        else:
            # ── Boost batch diagnostics : score prefer AVANT sizing ──
            _bt_boosted = 0
            _bt_batch_id: str | None = None
            if candidates and not args.llm_filter_run_id and not _path_amplitude_policy:
                try:
                    _bt_boosted, _bt_batch_id = boost_candidate_scores(
                        candidates, getattr(repo, "engine", None),
                    )
                except Exception as _bt_exc:
                    LOGGER.warning(
                        "risk batch_diagnostics score boost skipped: %s", _bt_exc,
                    )

            if broker_capture is not None and not args.llm_filter_run_id:
                from risk_management.operational_data import validate_current_broker_snapshot
                validate_current_broker_snapshot(operational_snapshot,trade_date)
            if args.llm_filter_run_id:
                from service.llm_directional.risk_adapter import build_entries
                entries = build_entries(builder, candidates, prices, _sector_map_for_builder,
                                        trade_date, return_matrix)
            elif _path_amplitude_policy:
                from risk_management.oracle_path_contract import build_entries
                entries = build_entries(builder, candidates, prices, _sector_map_for_builder,
                                        trade_date, return_matrix)
            else:
                entries = builder.build_from_ml_candidates(
                    candidates, prices,
                    win_rates=win_rates,
                    directional_win_rates=directional_win_rates,
                    return_matrix=return_matrix,
                    trade_date=trade_date,
                )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=len(candidates), built_entries=len(entries)),
            current=7,
            total=progress_total_steps,
            label="🛡️ Progression risk management — portefeuille construit",
            phase="build_portfolio",
        )
    else:
        regime_entries_blocked = universe_symbol_count if not regime_allow_new_entries else 0
        mlops_entries_blocked = universe_symbol_count if not mlops_allows_new_entries else 0
        candidates = []
        prices = {}
        predictions = {}
        win_rates = {}
        return_matrix = pd.DataFrame()
        entries = []
        ml_coverage_gate = evaluate_ml_coverage_gate(
            selection_count=universe_symbol_count,
            prediction_count=0,
            min_coverage_ratio=args.min_ml_coverage_ratio,
            regime_allows_new_entries=entry_gate_allows_new_entries,
            ml_gate_enabled=ml_gate_state.enabled,
        )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=universe_symbol_count, price_symbols=0),
            current=3,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement prix & ATR",
            phase="load_prices",
        )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=universe_symbol_count, prediction_symbols=0),
            current=4,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement des prédictions ML",
            phase="load_predictions",
        )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=universe_symbol_count, win_rate_symbols=0),
            current=5,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement des win rates",
            phase="load_win_rates",
        )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=universe_symbol_count, return_matrix_rows=0, return_matrix_columns=0),
            current=6,
            total=progress_total_steps,
            label="🛡️ Progression risk management — chargement de la matrice de rendements",
            phase="load_return_matrix",
        )
        LOGGER.warning(
            "Les gates d'entrée bloquent les nouvelles cibles | regime_allowed=%s mlops_allowed=%s candidats_bloques=%d",
            regime_allow_new_entries,
            mlops_allows_new_entries,
            universe_symbol_count,
        )
        _emit_live_progress(
            dict(progress_context, targeted_symbols=universe_symbol_count, built_entries=0, entries_blocked_by_regime=regime_entries_blocked),
            current=7,
            total=progress_total_steps,
            label="🛡️ Progression risk management — portefeuille construit",
            phase="build_portfolio",
        )

    preflight_data_quality = _build_preflight_data_quality(
        trade_date=trade_date,
        account_snapshot=account_snapshot,
        effective_equity=effective_equity,
        requested_equity=requested_equity,
        equity_breakdown=equity_breakdown,
        selections=candidates,
        prices=prices,
        return_matrix=return_matrix,
        regime_allow_new_entries=regime_allow_new_entries,
    )

    run_id = build_run_id()
    shadow_compare_summary = _run_shadow_compare(
        enabled=bool(args.enable_shadow_compare or run_mode is RiskRunMode.SHADOW),
        reference_run_id=str(args.shadow_compare_run_id or "").strip() or None,
        trade_date=trade_date,
        run_id=run_id,
        account_id=effective_account_id or resolved_account_scope,
        entries=entries,
        repo=repo,
        dry_run=bool(config.dry_run),
    )
    model_run_ids = sorted({str(prediction.run_id) for prediction in predictions.values() if prediction.run_id})
    decision_audit_path = persist_decision_audit_log(
        entries,
        run_id=run_id,
        trade_date=trade_date,
        config_fingerprint=config.fingerprint,
        model_run_id="|".join(model_run_ids),
        regime_mode=str(getattr(regime_snapshot, "mode", "normal") or "normal"),
    )
    _print_summary(entries, run_id, trade_date)

    # ── Filtre batch diagnostics (ML quality gate) ──
    # Exclusion uniquement : le boost score a déjà été appliqué
    # AVANT le PortfolioBuilder (voir boost_candidate_scores plus haut).
    _bt_excluded = 0
    _bt_batch_id_excl: str | None = None
    if entries:
        try:
            entries, _bt_excluded, _bt_batch_id_excl = (
                apply_batch_diagnostics_to_entries(
                    entries, getattr(repo, "engine", None),
                )
            )
        except Exception as _bt_exc:
            LOGGER.warning(
                "risk batch_diagnostics exclusion skipped (non-blocking): %s",
                _bt_exc,
            )

    n_dec = 0
    n_tgt = 0
    if config.dry_run:
        LOGGER.info("Mode dry-run — aucune ecriture métier en DB (hors caches/télémétrie best-effort).")
    else:
        n_dec = persist_decisions(repo, entries, run_id, trade_date, account_id=effective_account_id or resolved_account_scope)
        n_tgt = persist_portfolio_targets(repo, entries, run_id, trade_date, account_id=effective_account_id or resolved_account_scope)
        LOGGER.info("Ecrit %d decisions et %d cibles en DB.", n_dec, n_tgt)

    _emit_live_progress(
        dict(
            progress_context,
            targeted_symbols=len(entries),
            persisted_decisions=0 if config.dry_run else int(n_dec),
            persisted_targets=0 if config.dry_run else int(n_tgt),
        ),
        current=8,
        total=progress_total_steps,
        label="🛡️ Progression risk management — finalisation",
        phase="persist_results",
    )

    accepted_entries = [entry for entry in entries if entry.approved_shares > 0 and str(entry.decision).upper() == "ACCEPTED"]
    reduced_entries = [entry for entry in entries if entry.approved_shares > 0 and str(entry.decision).upper() == "REDUCED"]
    rejected_entries = [entry for entry in entries if entry.approved_shares == 0]
    retained_entries = [entry for entry in entries if entry.approved_shares > 0]
    conviction_weights_calibration = _build_conviction_weights_calibration(
        candidates,
        retained_entries,
        empirical_risk_calibration=empirical_risk_calibration,
    )
    total_target_notional = sum(entry.target_notional for entry in retained_entries)
    gross_exposure_pct = (total_target_notional / effective_equity) if effective_equity > 0 else 0.0
    max_target_weight = max((entry.target_weight for entry in retained_entries), default=0.0)
    sector_weights: dict[str, float] = {}
    for entry in retained_entries:
        sector_weights[entry.sector] = sector_weights.get(entry.sector, 0.0) + entry.target_weight
    max_sector_weight_realized = max(sector_weights.values(), default=0.0)
    total_initial_risk_dollars = sum(float(entry.initial_risk_dollars or 0.0) for entry in retained_entries)
    total_risk_budget_dollars = sum(float(entry.risk_budget_dollars or 0.0) for entry in retained_entries)
    atr_available_symbols = sum(1 for entry in entries if entry.atr_20 is not None and entry.atr_20 > 0)
    prediction_available_symbols = sum(1 for entry in entries if entry.predicted_proba is not None)
    atr_coverage_pct = (atr_available_symbols / len(entries)) if entries else 0.0
    prediction_coverage_pct = (prediction_available_symbols / len(entries)) if entries else 0.0
    rejection_reason_counts = dict(Counter(str(entry.decision_reason or "").strip() or "UNKNOWN" for entry in rejected_entries))
    rejection_reason_code_counts = dict(
        Counter(str(entry.decision_reason_code or "").strip() or "unknown" for entry in rejected_entries)
    )
    reduction_reason_code_counts = dict(
        Counter(str(entry.decision_reason_code or "").strip() or "unknown" for entry in reduced_entries)
    )
    # Sprint S3 / A-010 — télémétrie sizing : on agrège par ``sizing_method``
    # (tagué dans ``risk_management.position_sizer``) pour exposer combien de
    # candidats ont été rejetés faute d'ATR ou faute de notional minimum.
    sizing_method_counts: dict[str, int] = dict(
        Counter(str(getattr(entry, "sizing_method", "") or "").strip() or "unknown" for entry in entries)
    )
    selector_signal_mode_counts = dict(
        Counter(
            str(getattr(candidate, "selector_signal_mode", "") or "").strip() or "unknown"
            for candidate in candidates
        )
    )
    retained_selector_signal_mode_counts = dict(
        Counter(
            str(getattr(entry, "selector_signal_mode", "") or "").strip() or "unknown"
            for entry in retained_entries
        )
    )
    selection_rank_available = sum(1 for candidate in candidates if getattr(candidate, "selection_rank", None) is not None)
    selection_earnings_blackout_count = sum(
        1
        for candidate in candidates
        if int(getattr(candidate, "selector_earnings_blackout", 0) or 0) > 0
    )
    rejected_for_atr_missing = int(sizing_method_counts.get("rejected_atr_missing", 0))
    rejected_for_notional_below_enforced = int(sizing_method_counts.get("rejected_notional_below_enforced", 0))
    rejected_for_notional = int(sizing_method_counts.get("rejected_notional", 0)) + rejected_for_notional_below_enforced
    rejected_for_zero_shares = int(sizing_method_counts.get("rejected_zero_shares", 0))
    rejected_for_invalid_price = int(sizing_method_counts.get("rejected_invalid_price", 0))
    postmortem_artifacts = _build_postmortem_artifacts(
        candidates=candidates,
        entries=entries,
        retained_entries=retained_entries,
        rejection_reason_code_counts=rejection_reason_code_counts,
        reduction_reason_code_counts=reduction_reason_code_counts,
        prices=prices,
        predictions=predictions,
        win_rates=win_rates,
        return_matrix=return_matrix,
        regime_snapshot_payload=regime_snapshot_payload,
        config=config,
        regime_allow_new_entries=regime_allow_new_entries,
    )
    finished_at = datetime.now()
    summary = {
        "run_id": run_id,
        "account_id": effective_account_id or resolved_account_scope,
        "trade_date": trade_date.isoformat(),
        "started_at": started_at.isoformat(timespec="seconds"),
        "finished_at": finished_at.isoformat(timespec="seconds"),
        "duration_seconds": round((finished_at - started_at).total_seconds(), 2),
        "loaded_candidates": len(candidates),
        "universe_run_id": universe_run_id,
        "universe_capital_preset_key": universe_capital_preset_key,
        "universe_preset_source": universe_preset_source,
        "llm_filter_run_id": args.llm_filter_run_id,
        "options_filter_run_id": args.options_filter_run_id,
        "portfolio_selection_policy": ('oracle_web_llm_directional' if args.llm_filter_run_id else
            'oracle_pure_long' if _path_amplitude_policy else 'directional'),
        "edge_optimizer_applicable": not bool(args.llm_filter_run_id or _path_amplitude_policy),
        "allow_fractional_shares": bool(config.allow_fractional_shares),
        "quantity_policy": 'fractional' if config.allow_fractional_shares else 'whole_shares',
        "factor_diversification_policy": {
            "enabled": config.factor_diversification_check_enabled,
            "effective_minimum": config.effective_min_factor_diversification,
            "normal_minimum": config.min_factor_diversification,
            "small_account_equity_threshold": config.factor_diversification_small_account_threshold,
            "small_account_minimum": config.factor_diversification_small_account_min,
            "account_equity": config.account_equity,
        },
        "targeted_symbols": len(entries),
        "accepted_symbols": len(accepted_entries),
        "reduced_symbols": len(reduced_entries),
        "rejected_symbols": len(rejected_entries),
        "entries_blocked_by_regime": regime_entries_blocked,
        "entries_blocked_by_mlops": mlops_entries_blocked,
        "target_positions": len(retained_entries),
        "total_target_shares": normalize_share_quantity(sum(entry.approved_shares for entry in retained_entries)),
        "total_target_notional": round(total_target_notional, 2),
        "gross_exposure_pct": round(gross_exposure_pct, 4),
        "max_target_weight": round(max_target_weight, 4),
        "max_sector_weight_realized": round(max_sector_weight_realized, 4),
        "total_initial_risk_dollars": round(total_initial_risk_dollars, 2),
        "sizing_stop_basis": "fixed_pct" if config.fixed_stop_pct is not None else "atr",
        "sizing_fixed_stop_pct": config.fixed_stop_pct,
        "total_risk_budget_dollars": round(total_risk_budget_dollars, 2),
        "atr_available_symbols": atr_available_symbols,
        "prediction_available_symbols": prediction_available_symbols,
        "atr_coverage_pct": round(atr_coverage_pct, 4),
        "prediction_coverage_pct": round(prediction_coverage_pct, 4),
        "rejection_reason_counts": rejection_reason_counts,
        "rejection_reason_code_counts": rejection_reason_code_counts,
        "reduction_reason_code_counts": reduction_reason_code_counts,
        # Sprint S3 / A-010 — télémétrie sizing dédiée (visible IHM/CI).
        "rejected_for_atr_missing": rejected_for_atr_missing,
        "rejected_for_notional": rejected_for_notional,
        "rejected_for_notional_below_enforced": rejected_for_notional_below_enforced,
        "rejected_for_zero_shares": rejected_for_zero_shares,
        "rejected_for_invalid_price": rejected_for_invalid_price,
        "sizing_method_counts": sizing_method_counts,
        "selector_signal_mode_counts": selector_signal_mode_counts,
        "retained_selector_signal_mode_counts": retained_selector_signal_mode_counts,
        "selection_rank_available": selection_rank_available,
        "selection_rank_coverage_pct": round((selection_rank_available / len(candidates)), 4) if candidates else 0.0,
        "selection_earnings_blackout_count": selection_earnings_blackout_count,
        # Sprint S3 / A-011 — visibilité des seuils circuit breaker effectifs.
        "circuit_breaker_thresholds": {
            "max_portfolio_drawdown_pct": float(config.max_portfolio_drawdown_pct),
            "max_daily_loss_pct": float(config.max_daily_loss_pct),
            "rolling_peak_window_days": int(config.rolling_peak_window_days),
            "degraded_entry_allocation_pct": float(config.degraded_entry_allocation_pct),
        },
        "vol_targeting": vol_target_state.to_summary(),
        "ml_coverage_gate": ml_coverage_gate.to_summary(),
        "risk_controls_effective": {
            "correlation_check_enabled": config.correlation_check_enabled,
            "sector_ticker_limit_enabled": config.sector_ticker_limit_enabled,
            "sector_weight_limit_enabled": config.sector_weight_limit_enabled,
            "market_factor_concentration_check_enabled": config.market_factor_concentration_check_enabled,
            "risk_multiplier": float(config.risk_multiplier),
            "effective_max_positions": int(config.effective_max_positions),
            "effective_min_notional": float(config.effective_min_notional),
            "max_gross_exposure": float(config.max_gross_exposure),
            "max_tickers_per_sector": int(config.max_tickers_per_sector) if config.max_tickers_per_sector is not None else None,
        },
        "dry_run": bool(config.dry_run),
        "run_mode": run_mode.value,
        "effective_equity": round(float(effective_equity), 2),
        "account_equity": round(float(effective_equity), 2),
        "requested_account_equity": round(float(requested_equity), 2),
        "risk_budget_dollars": round(float(args.risk_budget_dollars), 2) if args.risk_budget_dollars is not None else None,
        "equity_source": equity_source,
        "equity_captured_at": (getattr(account_snapshot,'captured_at',None).isoformat()
            if getattr(account_snapshot,'captured_at',None) is not None else None),
        "equity_fallback_used": equity_fallback_used,
        "snapshot_freshness_days": snapshot_freshness_days,
        "account_snapshot_trade_date": account_snapshot.trade_date.isoformat() if account_snapshot is not None else None,
        "circuit_breaker_active": circuit_breaker.is_active(),
        # Rotation factor (Priorité 5)
        "rotation_factor": {
            "enabled": True,
            "ready": rotation_state.is_ready(),
            "triggered": rotation_state.should_rotate(),
            "cumulative_return": rotation_state.cumulative_return(),
            "data_points": len(rotation_state._daily_returns),
            "lookback_weeks": rotation_state.lookback_weeks,
            "threshold": rotation_state.threshold,
        },
        "breakout_factor": breakout_tracker.to_summary(),
        "regime_snapshot_applied": regime_snapshot is not None,
        "regime_mode": regime_snapshot_payload.get("mode") if regime_snapshot_payload else None,
        "regime_allow_new_entries": regime_allow_new_entries,
        "mlops_allows_new_entries": mlops_allows_new_entries,
        "entry_gate_allows_new_entries": entry_gate_allows_new_entries,
        "regime_reasons": list(regime_snapshot_payload.get("reasons") or []) if regime_snapshot_payload else [],
        "regime_snapshot": regime_snapshot_payload,
        "regime_transition": regime_transition.to_dict() if regime_transition is not None else None,
        # ── Section 17 Point 8 : snapshot opérationnel et plan de transition ──
        "operational_snapshot": {
            "available": operational_snapshot is not None,
            "account_id": operational_snapshot.account.account_id if operational_snapshot is not None else None,
            "equity": round(float(operational_snapshot.account.equity), 2) if operational_snapshot is not None else None,
            "buying_power": round(float(operational_snapshot.account.buying_power), 2) if operational_snapshot is not None else None,
            "positions_count": len(operational_snapshot.positions) if operational_snapshot is not None else 0,
            "open_orders_count": len(operational_snapshot.open_orders) if operational_snapshot is not None else 0,
            "source": operational_snapshot.account.source if operational_snapshot is not None else None,
            "as_of": operational_snapshot.account.as_of.isoformat() if operational_snapshot is not None and operational_snapshot.account.as_of is not None else None,
        },
        # ── Section 17 Point 9 : liquidité et borrow ────────────────────
        "liquidity_market_data": {
            "quote_spread_check_enabled": config.quote_spread_check_enabled,
            "quote_spread_checked": liquidity_gate is not None and config.quote_spread_check_enabled,
            "spread_symbols_loaded": len(spread_snapshots),
            "borrow_symbols_loaded": len(borrow_snapshots),
            "borrow_etb_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("easy")),
            "borrow_htb_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("hard")),
            "borrow_not_shortable_count": sum(1 for b in borrow_snapshots.values() if hasattr(b, "status") and str(getattr(b, "status", "")).startswith("not")),
            "liquidity_gate_active": liquidity_gate is not None,
        },
        "transition_plan": transition_plan.to_dict() if transition_plan is not None and hasattr(transition_plan, "to_dict") else None,
        # ── Section 17 Point 8 / Point 15 : réconciliation quotidienne ──
        "daily_reconciliation": _build_reconciliation_summary(
            trade_date=trade_date,
            operational_snapshot=operational_snapshot,
            target_entries=retained_entries,
        ),
        # ── Section 17 Point 2.4 : rapport qualité quotidien ────────────
        "daily_quality_report_path": daily_quality_report_path,
        "preflight_data_quality": preflight_data_quality,
        "new_entry_data_rejections": progress_context.get('new_entry_data_rejections', {}),
        # Phase 5.1.a — décomposition equity (cash + positions + dividendes ledger)
        "account_equity_breakdown": equity_breakdown,
        # Phase 5.1.b — pondérations conviction unifiées via core.conviction
        "conviction_weights": {
            "score_weight": float(config.score_weight),
            "prediction_weight": float(config.prediction_weight),
            "source": "core.conviction",
            "effective_policy": "quant_only" if not ml_gate_state.enabled else "score_plus_ml",
        },
        # Phase 5.1.c / P3 — traçabilité calibration upstream effectivement transportée.
        "conviction_weights_calibration": conviction_weights_calibration,
        "empirical_risk_calibration": empirical_risk_calibration,
        "shadow_compare": shadow_compare_summary,
        "decision_audit_log_path": str(decision_audit_path),
        "postmortem_artifacts": postmortem_artifacts,
        "model_compatibility": model_compatibility,
        **ml_gate_state.to_summary(),
    }
    summary = attach_schema_version(summary, version=1)

    # Persister l'état du breakout tracker pour le prochain run live
    try:
        _breakout_state_path.parent.mkdir(parents=True, exist_ok=True)
        _breakout_state_path.write_text(
            json.dumps(breakout_tracker.to_dict(), indent=2, default=str),
            encoding="utf-8",
        )
        LOGGER.info("Breakout tracker saved: %s", breakout_tracker.to_summary())
    except Exception:
        LOGGER.warning("Breakout tracker save failed.", exc_info=True)

    persist_run_business_summary(
        summary=summary,
        step_key="risk_management",
        run_kind="step",
        status="completed",
        summary_run_id=run_id,
        entity_run_id=run_id,
        account_id=effective_account_id or resolved_account_scope,
        trade_date=trade_date,
        started_at=started_at,
        finished_at=finished_at,
    )
    if args.summary_path:
        summary_path = Path(args.summary_path)
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = summary_path.with_suffix(summary_path.suffix + ".tmp")
        temporary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        temporary_path.replace(summary_path)
    emit_run_summary(summary)

    from service.pipeline_telegram import notify_risk
    notify_risk(getattr(repo, 'engine', None), summary, effective_account_id or resolved_account_scope or 'default')


if __name__ == "__main__":
    raise SystemExit(main())

