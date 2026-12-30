"""ihm/pages/pipeline.py — Vue séquentielle et pilotage asynchrone du pipeline métier.

**Phase 6.2 (Backlog L10)** : ce fichier a été découpé en sous-modules
``_shared``, ``_workflow``, ``_data_integrity``, ``_execution_center``,
``_alpha_scanner_diagnostics`` et ``_watcher_block``. Les imports historiques
``from ihm.pages.pipeline import X`` continuent de fonctionner via les
ré-exports ci-dessous.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
import json
from pathlib import Path
from typing import Any, cast

import streamlit as st
from dataIntegrityEngine.sync_latest_quotes import estimate_sync_latest_quotes_cost
from common.tradable_universe import load_tradable_universe_for_period
from common.universe_files import (
    list_universe_file_sources,
    is_universe_file_source,
    normalize_universe_file_source,
    universe_file_source_labels,
)
from database.connection import get_sqlalchemy_engine
from database.selector_reference import list_symbols_for_source, normalize_start_symbol
from modelFactory.db_registry import load_symbols_for_source
from modelFactory.oracle.artifact_contract import oracle_horizon_badge
from service.llm_directional.config import load_filter_config
from ihm.services.llm_prediction_review import load_prediction_review
from ihm.services.risk_prediction_review import load_risk_prediction_review

from ihm.components.watcher_documentation import render_watcher_documentation_panel
from ihm.components.prediction_review_table import render_prediction_review_table
from ihm.components.local_symbol_bars_dialog import render_pending_local_symbol_bars_dialog
from ihm.pages import run_page_if_standalone
from ihm.services.cn_research_market import render_cn_research_view, select_market
from ihm.pages._alpha_scanner_diagnostics import (
    _alpha_scanner_dependency_block_reason,
    _collect_alpha_scanner_dependency_threshold_inputs,
    _prime_alpha_scanner_dependency_threshold_state,
    _render_alpha_scanner_dependency_diagnostic,
    _render_alpha_scanner_dependency_threshold_editor,
    _render_dependency_action_feedback,
    _render_dependency_health_inline,
    _set_alpha_scanner_dependency_threshold_state,
    _threshold_widget_key,
)
from ihm.pages._data_integrity import _render_import_news_panel
from ihm.pages._execution_center import (
    CAPITAL_PRESET_KEY,
    DETECTED_CAPITAL_PRESET_ACCOUNT_KEY,
    DETECTED_CAPITAL_PRESET_KEY,
    DETECTED_ACCOUNT_TYPE_KEY,
    _apply_execution_prefills,
    _build_execution_prefill_caption,
    _format_capital_preset_label,
    _get_capital_preset_options,
    _build_launch_options,
)
from ihm.pages._shared import (
    ALPHA_SCANNER_DEPENDENCY_ACTION_RUNS_KEY,
    ALPHA_SCANNER_DEPENDENCY_THRESHOLDS_FLASH_KEY,
    ALPHA_SCANNER_DIAGNOSTIC_THRESHOLDS_CAPTION,
    ALPHA_SCANNER_DIAGNOSTIC_THRESHOLDS_TITLE,
    ALPHA_SCANNER_PARAMS_CAPTION,
    ALPHA_SCANNER_PARAMS_TITLE,
    COMPARE_RUNS_KEY,
    EARNINGS_CUSTOM_WINDOW_KEY,
    EXECUTION_DEFAULTS_ACCOUNT_KEY,
    IMPORT_NEWS_END_DATE_KEY,
    IMPORT_NEWS_START_DATE_KEY,
    LOG_FILTER_KEY,
    ML_PENDING_SELECTED_SYMBOL_KEY,
    NAVIGATION_TARGET_PAGE_KEY,
    PENDING_COMPARE_RUNS_KEY,
    PENDING_SELECTED_RUN_KEY,
    PipelineLaunchOptions,
    SCREENER_PARAMS_CAPTION,
    SCREENER_PARAMS_TITLE,
    SELECTED_RUN_KEY,
    TAIL_LINES,
    _is_workflow_run,
    _launch_pipeline_step,
    _pipeline_step_label,
    _record_dependency_action_run,
    _render_log_block,
    _render_run_summary,
    _rerun_app,
    _render_step_result,
    _sanitize_compare_ids,
    _status_badge,
    _tail_text,
    _to_optional_positive_int,
    _workflow_progress,
    get_pipeline_auxiliary_steps,
    get_pipeline_steps,
)
from ihm.pages._watcher_block import (
    _build_watcher_handoff_rows,
    _render_watcher_handoff_panel,
)
from ihm.pages._workflow import (
    _build_history_rows,
    _latest_run_by_step,
    _merge_runs,
    _prime_runtime_center_state,
    _render_runtime_center,
    _render_workflow_launcher,
)
from ihm.services.db import get_runtime_db_config
from ihm.services.ml_artifacts import list_ml_artifact_symbols
from ihm.services.pipeline_runner import (
    DEFAULT_ML_PREDICT_SYMBOL_SOURCE,
    DEFAULT_ML_TRAIN_SYMBOL_SOURCE,
    build_pipeline_command,
    format_command_for_display,
    resolve_step_display_name,
)
from ihm.services.process_registry import stop_pipeline_run
from ihm.services.queries import get_alpha_scanner_dependency_diagnostic
from ihm.services.queries import get_execution_live_guard


UNIVERSE_FILE_SOURCES = list_universe_file_sources()
DEFAULT_UNIVERSE_FILE_SOURCE = UNIVERSE_FILE_SOURCES[0] if UNIVERSE_FILE_SOURCES else "tradable-universe"
ML_PREDICT_BATCH_SOURCE_SYNC_KEY = "pipeline_ml_predict_source_synced_batch_id"
ML_PREDICT_SOURCE_DEFAULT_VERSION_KEY = "pipeline_ml_predict_source_default_v2"
ML_TRAIN_SOURCE_DEFAULT_VERSION_KEY = "pipeline_ml_train_source_default_v2"
ML_TRAIN_SYMBOL_SOURCE_OPTIONS = (
    "stock-bars-daily",
    "tradable-universe",
    *UNIVERSE_FILE_SOURCES,
)

ML_TRAIN_SYMBOL_SOURCE_LABELS = {
    "stock-bars-daily": "Symboles avec barres daily (stock_bars_daily)",
    "tradable-universe": "Univers tradable PIT canonique",
    **universe_file_source_labels(),
}

ML_TRAIN_SYMBOL_SOURCE_TO_CLI = {
    "stock-bars-daily": "stock-bars-daily",
    "tradable-universe": "tradable-universe",
    **{source: source for source in UNIVERSE_FILE_SOURCES},
}

DATA_INTEGRITY_SYMBOL_SOURCE_OPTIONS = (
    "active_tradable",
    *ML_TRAIN_SYMBOL_SOURCE_OPTIONS,
)

DATA_INTEGRITY_SYMBOL_SOURCE_LABELS = {
    "active_tradable": "Tous les symboles éligibles (stock_metadata)",
    **ML_TRAIN_SYMBOL_SOURCE_LABELS,
}

DATA_INTEGRITY_SYMBOL_SOURCE_TO_CLI = {
    "active_tradable": "active-tradable",
    **ML_TRAIN_SYMBOL_SOURCE_TO_CLI,
}

QUOTE_HISTORY_START_DATE_KEY = "pipeline_sync_latest_quotes_period_start_date"
QUOTE_HISTORY_END_DATE_KEY = "pipeline_sync_latest_quotes_period_end_date"
EARNINGS_HISTORY_START_DATE_KEY = "pipeline_sync_earnings_calendar_period_start_date"
EARNINGS_HISTORY_END_DATE_KEY = "pipeline_sync_earnings_calendar_period_end_date"
QUOTE_HISTORY_SYMBOL_SOURCE_KEY = "pipeline_sync_latest_quotes_symbol_source"
QUOTE_HISTORY_START_SYMBOL_KEY = "pipeline_sync_latest_quotes_start_symbol"
QUOTE_HISTORY_CONFIRM_LARGE_RUN_KEY = "pipeline_sync_latest_quotes_confirm_large_run"
EARNINGS_HISTORY_SYMBOL_SOURCE_KEY = "pipeline_sync_earnings_calendar_symbol_source"
EARNINGS_HISTORY_PROVIDER_KEY = "pipeline_sync_earnings_calendar_provider"
TRADABLE_UNIVERSE_PUBLISH_START_DATE_KEY = "pipeline_publish_tradable_universe_period_start_date"
TRADABLE_UNIVERSE_PUBLISH_END_DATE_KEY = "pipeline_publish_tradable_universe_period_end_date"
TRADABLE_UNIVERSE_PUBLISH_PRESET_KEY = "pipeline_publish_tradable_universe_preset_key"
TRADABLE_UNIVERSE_PUBLISH_MAX_QUOTE_AGE_KEY = "pipeline_publish_tradable_universe_max_quote_age_days"
TRADABLE_UNIVERSE_PUBLISH_IGNORE_QUOTES_KEY = "pipeline_publish_tradable_universe_ignore_quotes"
TRADABLE_UNIVERSE_PUBLISH_MARKET_CAP_POLICY_KEY = "pipeline_publish_tradable_universe_market_cap_policy"


def _coerce_ui_date(value: object, *, fallback: date) -> date:
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return date.fromisoformat(value.strip())
        except ValueError:
            return fallback
    return fallback


def _trade_date_or_today(options: PipelineLaunchOptions) -> date:
    trade_date_raw = str(options.trade_date or "").strip()
    if trade_date_raw:
        try:
            return date.fromisoformat(trade_date_raw)
        except ValueError:
            pass
    return date.today()


@st.cache_data(ttl=60, show_spinner=False)
def _resolve_data_integrity_scope_preview(symbol_source: str, start_symbol: str | None = None) -> dict[str, object]:
    cli_symbol_source = DATA_INTEGRITY_SYMBOL_SOURCE_TO_CLI.get(symbol_source)
    if cli_symbol_source is None:
        if not is_universe_file_source(symbol_source):
            raise ValueError('Univers de synchronisation inconnu ; pas de repli vers active-tradable')
        cli_symbol_source = normalize_universe_file_source(symbol_source)
    normalized_start_symbol = normalize_start_symbol(start_symbol)
    symbols = list_symbols_for_source(cli_symbol_source, start_symbol=normalized_start_symbol)
    return {
        "symbol_count": len(symbols),
        "sample_symbols": symbols[:10],
        "start_symbol": normalized_start_symbol,
    }


def _is_large_quote_history_run(estimate: dict[str, object] | None) -> bool:
    if not isinstance(estimate, dict):
        return False
    return bool(estimate.get("warning_required"))


def _coerce_int_metric(value: object, *, default: int = 0) -> int:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _coerce_float_metric(value: object, *, default: float = 0.0) -> float:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _resolve_latest_selectbox_value(
    widget_key: str,
    widget_value: object,
    *,
    default: str,
    allowed_values: tuple[str, ...],
) -> str:
    session_value = str(st.session_state.get(widget_key, widget_value or default)).strip().lower()
    if session_value in allowed_values:
        return session_value
    candidate = str(widget_value or default).strip().lower()
    if candidate in allowed_values:
        return candidate
    return default


def _render_period_sync_block(
    step_key: str,
    options: PipelineLaunchOptions,
    *,
    workflow_active: bool,
    active_for_step: list[dict[str, object]],
    db_config: dict[str, str | None],
    all_runs: list[dict[str, object]],
) -> None:
    if step_key == "sync_latest_quotes":
        from ihm.services.pipeline_quote_scope import resolve_quote_scope
        options = resolve_quote_scope(options)
        start_key = QUOTE_HISTORY_START_DATE_KEY
        end_key = QUOTE_HISTORY_END_DATE_KEY
        symbol_source_key = QUOTE_HISTORY_SYMBOL_SOURCE_KEY
        start_symbol_key = QUOTE_HISTORY_START_SYMBOL_KEY
        end_default = _trade_date_or_today(options)
        start_default = _coerce_ui_date(
            getattr(options, "data_integrity_quotes_from_date", None),
            fallback=end_default - timedelta(days=30),
        )
        end_default = _coerce_ui_date(
            getattr(options, "data_integrity_quotes_to_date", None),
            fallback=end_default,
        )
        caption = (
            "Alpaca est interrogé sur la période choisie, puis l'IHM conserve **la dernière quote disponible par symbole et par jour de marché** "
            "avant upsert dans `stock_quote_snapshots`."
        )
        button_label = "🗓️ Récupérer l'historique des quotes sur la période"
        launch_label = "4. Sync Latest Quotes — historique"
        override_keys = ("data_integrity_quotes_from_date", "data_integrity_quotes_to_date")
        source_attr = "data_integrity_quotes_symbol_source"
        start_symbol_attr = "data_integrity_quotes_start_symbol"
        provider_key = None
    elif step_key == "sync_earnings_calendar":
        start_key = EARNINGS_HISTORY_START_DATE_KEY
        end_key = EARNINGS_HISTORY_END_DATE_KEY
        symbol_source_key = EARNINGS_HISTORY_SYMBOL_SOURCE_KEY
        start_symbol_key = None
        end_default = _trade_date_or_today(options) + timedelta(days=30)
        start_default = _coerce_ui_date(options.data_integrity_earnings_from_date, fallback=end_default - timedelta(days=37))
        end_default = _coerce_ui_date(options.data_integrity_earnings_to_date, fallback=end_default)
        caption = (
            "Ce lancement applique une fenêtre `from/to` locale au run courant du calendrier earnings, sans modifier le bouton standard. "
            "Le réglage `resume` configuré dans les paramètres Data Integrity reste conservé."
        )
        button_label = "🗓️ Récupérer le calendrier earnings sur la période"
        launch_label = "5. Sync Earnings Calendar — historique"
        override_keys = ("data_integrity_earnings_from_date", "data_integrity_earnings_to_date")
        source_attr = "data_integrity_earnings_symbol_source"
        start_symbol_attr = None
        provider_key = EARNINGS_HISTORY_PROVIDER_KEY
    else:
        return

    disabled = workflow_active or bool(active_for_step)
    st.divider()
    st.markdown("##### Récupération historique sur période")
    st.caption(caption)
    if workflow_active:
        st.caption("Workflow complet en cours : le lancement historique manuel est temporairement désactivé.")
    elif active_for_step:
        st.caption("Un run de cette étape est déjà actif : le lancement historique attend sa fin.")

    current_symbol_source = str(
        st.session_state.get(
            symbol_source_key,
            getattr(options, source_attr, DEFAULT_UNIVERSE_FILE_SOURCE) or DEFAULT_UNIVERSE_FILE_SOURCE,
        )
    ).strip().lower()
    symbol_source_options = DATA_INTEGRITY_SYMBOL_SOURCE_OPTIONS
    if is_universe_file_source(current_symbol_source) and current_symbol_source not in symbol_source_options:
        symbol_source_options = (*symbol_source_options, current_symbol_source)
    if current_symbol_source not in symbol_source_options:
        current_symbol_source = DEFAULT_UNIVERSE_FILE_SOURCE
        st.session_state[symbol_source_key] = current_symbol_source

    selected_symbol_source = str(
        st.selectbox(
            "Univers de symboles à synchroniser",
            options=symbol_source_options,
            index=symbol_source_options.index(current_symbol_source),
            key=symbol_source_key,
            format_func=lambda value: DATA_INTEGRITY_SYMBOL_SOURCE_LABELS.get(str(value), str(value)),
            help=(
                "Choisissez le périmètre ciblé : l'univers éligible courant (`stock_metadata`) ou l'univers tradable PIT canonique."
            ),
        )
    )
    st.caption(
        "`active_tradable` = symboles `stock_metadata` actifs/tradables/éligibles ; `tradable-universe` = snapshot PIT canonique publié."
    )

    selected_provider = None
    if provider_key is not None:
        current_provider = str(st.session_state.get(provider_key, "finnhub") or "finnhub").strip().lower()
        if current_provider not in ("finnhub", "sec"):
            current_provider = "finnhub"
            st.session_state[provider_key] = current_provider
        selected_provider = str(
            st.selectbox(
                "Source des données",
                options=("finnhub", "sec"),
                index=0 if current_provider == "finnhub" else 1,
                key=provider_key,
                format_func=lambda value: {
                    "finnhub": "Finnhub — calendrier earnings (défaut)",
                    "sec": "SEC EDGAR — réalisés historiques PIT (date de dépôt)",
                }[str(value)],
                help=(
                    "Finnhub fournit le calendrier earnings (futur + récent). "
                    "SEC EDGAR fournit gratuitement les réalisés historiques (EPS/revenus à la date de dépôt) pour le backfill PIT "
                    "2019-2025 — la surprise est alors calculée en YoY (pas de consensus analyste sur EDGAR)."
                ),
            )
        )

    normalized_start_symbol = None
    if start_symbol_key is not None and start_symbol_attr is not None:
        raw_start_symbol = st.text_input(
            "Commencer à partir du symbole (optionnel)",
            value=str(st.session_state.get(start_symbol_key, getattr(options, start_symbol_attr, "") or "")),
            key=start_symbol_key,
            help=(
                "Si renseigné, le run commencera au premier symbole alphabétiquement supérieur ou égal à cette valeur. "
                "Exemple : `AAG` saute `AAC`, `AAF`, etc."
            ),
        )
        normalized_start_symbol = normalize_start_symbol(raw_start_symbol)
        if normalized_start_symbol is not None:
            st.caption(f"Filtre de démarrage appliqué : symboles `>= {normalized_start_symbol}`.")

    try:
        scope_preview = _resolve_data_integrity_scope_preview(selected_symbol_source, normalized_start_symbol)
    except Exception as exc:
        st.warning(f"Impossible de prévisualiser l'univers ciblé : {exc}")
        scope_preview = None

    if isinstance(scope_preview, dict):
        symbol_count_raw = scope_preview.get("symbol_count", 0)
        symbol_count = int(symbol_count_raw) if isinstance(symbol_count_raw, (int, float, str)) else 0
        sample_symbols_values = scope_preview.get("sample_symbols", [])
        sample_symbols = [
            str(value)
            for value in (sample_symbols_values if isinstance(sample_symbols_values, (list, tuple)) else [])
            if str(value).strip()
        ]
        metric_col1, metric_col2 = st.columns(2)
        with metric_col1:
            st.metric("Symboles ciblés", symbol_count)
        with metric_col2:
            st.metric("Type d'univers", DATA_INTEGRITY_SYMBOL_SOURCE_LABELS.get(selected_symbol_source, selected_symbol_source))
        if symbol_count == 0:
            st.warning("Aucun symbole ne serait traité avec l'univers sélectionné.")
        elif sample_symbols:
            preview_suffix = " …" if symbol_count > len(sample_symbols) else ""
            st.caption("Extrait des premiers symboles ciblés : `" + ", ".join(sample_symbols) + preview_suffix + "`")

    period_col1, period_col2 = st.columns(2)
    with period_col1:
        start_picker = st.date_input(
            "Date de début",
            value=_coerce_ui_date(st.session_state.get(start_key), fallback=start_default),
            key=start_key,
            format="YYYY-MM-DD",
            min_value=date(2000, 1, 1),
            max_value=date(2100, 12, 31),
        )
    with period_col2:
        end_picker = st.date_input(
            "Date de fin",
            value=_coerce_ui_date(st.session_state.get(end_key), fallback=end_default),
            key=end_key,
            format="YYYY-MM-DD",
            min_value=date(2000, 1, 1),
            max_value=date(2100, 12, 31),
        )

    selected_start = _coerce_ui_date(st.session_state.get(start_key, start_picker), fallback=start_default)
    selected_end = _coerce_ui_date(st.session_state.get(end_key, end_picker), fallback=end_default)
    confirmed_large_run = True
    if selected_start > selected_end:
        st.error("Fenêtre invalide : la date de début doit être antérieure ou égale à la date de fin.")
        period_options = None
    else:
        st.caption(f"Fenêtre demandée : `{selected_start.isoformat()}` → `{selected_end.isoformat()}`.")
        if step_key == "sync_latest_quotes" and isinstance(scope_preview, dict):
            symbol_count = _coerce_int_metric(scope_preview.get("symbol_count", 0))
            quote_history_estimate = estimate_sync_latest_quotes_cost(
                symbol_count=symbol_count,
                batch_size=max(int(getattr(options, "data_integrity_quotes_batch_size", 1) or 1), 1),
                from_date=selected_start,
                to_date=selected_end,
            )
            est_col1, est_col2, est_col3 = st.columns(3)
            with est_col1:
                st.metric("Séances NYSE", _coerce_int_metric(quote_history_estimate.get("trading_days", 0)))
            with est_col2:
                st.metric("Appels API estimés", _coerce_int_metric(quote_history_estimate.get("estimated_api_calls", 0)))
            with est_col3:
                st.metric("Durée estimée", f"{_coerce_float_metric(quote_history_estimate.get('estimated_duration_minutes', 0.0)):.1f} min")
            if _is_large_quote_history_run(quote_history_estimate):
                st.warning(
                    "Run quotes historique volumineux détecté : coût API/durée potentiellement élevés. "
                    "Réduisez la fenêtre, utilisez `start_symbol` / `limit`, ou confirmez explicitement ci-dessous."
                )
                confirmed_large_run = st.checkbox(
                    "Je confirme le lancement d'un run historique quotes volumineux",
                    value=bool(st.session_state.get(QUOTE_HISTORY_CONFIRM_LARGE_RUN_KEY, False)),
                    key=QUOTE_HISTORY_CONFIRM_LARGE_RUN_KEY,
                )
            else:
                confirmed_large_run = True
        else:
            confirmed_large_run = True
        period_options = replace(
            options,
            **{
                source_attr: cast(Any, selected_symbol_source),
                override_keys[0]: cast(Any, selected_start.isoformat()),
                override_keys[1]: cast(Any, selected_end.isoformat()),
                **({'data_integrity_quotes_mode':'historical'} if step_key == 'sync_latest_quotes' else {}),
                **({start_symbol_attr: cast(Any, normalized_start_symbol)} if start_symbol_attr is not None else {}),
                **({"data_integrity_earnings_provider": selected_provider} if selected_provider else {}),
            },
        )
        st.code(format_command_for_display(build_pipeline_command(step_key, period_options)), language="powershell")

    if st.button(
        button_label,
        key=f"{step_key}_historical_period_launch",
        use_container_width=True,
        disabled=disabled or period_options is None or not confirmed_large_run,
    ) and period_options is not None:
        _launch_pipeline_step(
            step_key,
            (
                f"{launch_label} — {DATA_INTEGRITY_SYMBOL_SOURCE_LABELS.get(selected_symbol_source, selected_symbol_source)} "
                f"— {selected_start.isoformat()} → {selected_end.isoformat()}"
                f"{f' — depuis {normalized_start_symbol}' if normalized_start_symbol else ''}"
                f"{f' — {"SEC EDGAR" if selected_provider == "sec" else "Finnhub"}' if selected_provider else ''}"
            ),
            period_options,
            db_config,
            all_runs,
        )


def _render_tradable_universe_publish_block(
    options: PipelineLaunchOptions,
    *,
    workflow_active: bool,
    active_for_step: list[dict[str, object]],
    db_config: dict[str, str | None],
    all_runs: list[dict[str, object]],
) -> None:
    """Bloc de publication historique de l'univers tradable sur une période.

    Permet de publier un snapshot PIT canonique pour chaque jour de bourse
    entre deux dates, afin d'alimenter les tables ``tradable_universe_runs``
    et ``tradable_universe_history`` pour le backtesting.
    """
    from common.market_calendar import nyse_session_dates
    from common.market_cap import load_market_cap_config

    disabled = workflow_active or bool(active_for_step)
    st.divider()
    st.markdown("##### 📅 Publication historique sur période (backtest)")
    st.caption(
        "Publie l'univers tradable PIT canonique pour **chaque jour de bourse NYSE** "
        "entre la date de début et la date de fin. Les snapshots sont stockés dans "
        "`tradable_universe_runs` et `tradable_universe_history` et seront utilisés "
        "par le backtest pour résoudre l'univers as-of chaque date. Un snapshot PIT complet du "
        "**Stock Screener** doit déjà exister pour chaque séance demandée."
    )
    if workflow_active:
        st.caption("Workflow complet en cours : la publication historique est temporairement désactivée.")
    elif active_for_step:
        st.caption("Un run de cette étape est déjà actif : la publication historique attend sa fin.")

    end_default = _trade_date_or_today(options)
    start_default = end_default - timedelta(days=365)

    period_col1, period_col2 = st.columns(2)
    with period_col1:
        start_picker = st.date_input(
            "Date de début",
            value=_coerce_ui_date(
                st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_START_DATE_KEY),
                fallback=start_default,
            ),
            key=TRADABLE_UNIVERSE_PUBLISH_START_DATE_KEY,
            format="YYYY-MM-DD",
            min_value=date(2000, 1, 1),
            max_value=date(2100, 12, 31),
        )
    with period_col2:
        end_picker = st.date_input(
            "Date de fin",
            value=_coerce_ui_date(
                st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_END_DATE_KEY),
                fallback=end_default,
            ),
            key=TRADABLE_UNIVERSE_PUBLISH_END_DATE_KEY,
            format="YYYY-MM-DD",
            min_value=date(2000, 1, 1),
            max_value=date(2100, 12, 31),
        )

    selected_start = _coerce_ui_date(
        st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_START_DATE_KEY, start_picker),
        fallback=start_default,
    )
    selected_end = _coerce_ui_date(
        st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_END_DATE_KEY, end_picker),
        fallback=end_default,
    )

    # ── Preset selector ──
    publish_preset_options = _get_capital_preset_options()
    selected_publish_preset_key = cast(
        str,
        st.selectbox(
            "Preset capital",
            options=publish_preset_options,
            format_func=_format_capital_preset_label,
            index=publish_preset_options.index(
                str(st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_PRESET_KEY, "capital_2001_5000"))
            ) if str(st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_PRESET_KEY, "capital_2001_5000")) in publish_preset_options
            else 0,
            key=TRADABLE_UNIVERSE_PUBLISH_PRESET_KEY,
            help="Preset capital utilisé pour la publication. Détermine les seuils de filtre (spread, market cap, earnings blackout).",
        ),
    )

    configured_market_cap_policy = load_market_cap_config().policy
    market_cap_policy_options = ("liquidity_only", "strict")
    selected_market_cap_policy = cast(
        str,
        st.selectbox(
            "Politique de capitalisation",
            options=market_cap_policy_options,
            index=market_cap_policy_options.index(
                str(
                    st.session_state.get(
                        TRADABLE_UNIVERSE_PUBLISH_MARKET_CAP_POLICY_KEY,
                        configured_market_cap_policy,
                    )
                )
            )
            if str(
                st.session_state.get(
                    TRADABLE_UNIVERSE_PUBLISH_MARKET_CAP_POLICY_KEY,
                    configured_market_cap_policy,
                )
            )
            in market_cap_policy_options
            else 0,
            format_func=lambda value: (
                "Liquidité uniquement (recommandé temporairement)"
                if value == "liquidity_only"
                else "Capitalisation stricte (provider configuré)"
            ),
            key=TRADABLE_UNIVERSE_PUBLISH_MARKET_CAP_POLICY_KEY,
            help=(
                "liquidity_only ignore entièrement la capitalisation et conserve les "
                "filtres PIT du screener, le spread et le blackout earnings. "
                "strict utilise le provider configuré et le plancher du preset."
            ),
        ),
    )

    # ── Tolérance quotes ──
    max_quote_age_days = st.number_input(
        "Tolérance quote (jours)",
        min_value=0,
        max_value=30,
        value=int(st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_MAX_QUOTE_AGE_KEY, 5)),
        step=1,
        key=TRADABLE_UNIVERSE_PUBLISH_MAX_QUOTE_AGE_KEY,
        help=(
            "Nombre de jours de tolérance pour la recherche de spread. "
            "0 = quote exacte du jour uniquement. 5 (défaut) = utilise la quote la plus récente "
            "dans [trade_date - 5, trade_date] si celle du jour est absente."
        ),
    )

    ignore_quotes = st.checkbox(
        "Ignorer les quotes (tous les symboles passent le filtre spread)",
        value=bool(st.session_state.get(TRADABLE_UNIVERSE_PUBLISH_IGNORE_QUOTES_KEY, False)),
        key=TRADABLE_UNIVERSE_PUBLISH_IGNORE_QUOTES_KEY,
        help="Si coché, le contrôle de spread est désactivé. Pratique si les quotes ne sont pas encore disponibles pour la période.",
    )

    if selected_start > selected_end:
        st.error("Fenêtre invalide : la date de début doit être antérieure ou égale à la date de fin.")
        trading_days: list[date] = []
    else:
        trading_days = nyse_session_dates(selected_start, selected_end)
        st.caption(
            f"Fenêtre demandée : `{selected_start.isoformat()}` → `{selected_end.isoformat()}`. "
            f"**{len(trading_days)}** jour(s) de bourse NYSE seront publiés."
        )
        if trading_days:
            st.caption(
                f"Premier jour : `{trading_days[0].isoformat()}` — "
                f"Dernier jour : `{trading_days[-1].isoformat()}`"
            )

    st.caption("Commande du bouton ci-dessous :")
    cmd_preview = [
        "python",
        "-m",
        "common.publish_tradable_universe",
        "--start-date",
        selected_start.isoformat(),
        "--end-date",
        selected_end.isoformat(),
        "--capital-preset-key",
        selected_publish_preset_key,
        "--max-quote-age-days",
        str(max_quote_age_days),
        "--market-cap-policy",
        selected_market_cap_policy,
    ]
    if ignore_quotes:
        cmd_preview.append("--ignore-quotes")
    st.code(
        format_command_for_display(cmd_preview),
        language="powershell",
    )

    launch_label = "6. Publish Tradable Universe — historique"
    if st.button(
        "🗓️ Publier l'univers tradable sur la période",
        key="publish_tradable_universe_historical_period_launch",
        use_container_width=True,
        disabled=disabled or not trading_days,
    ):
        from common.publish_tradable_universe import publish_full_tradable_universe
        from common.capital_presets import require_capital_preset

        preset = require_capital_preset(selected_publish_preset_key)
        engine = get_sqlalchemy_engine()
        success_count = 0
        error_count = 0
        progress_bar = st.progress(0, text="Publication en cours…")
        for idx, session_date in enumerate(trading_days):
            try:
                run_id = publish_full_tradable_universe(
                    engine,
                    snapshot_date=session_date,
                    capital_preset_key=preset.key,
                    max_quote_age_days=int(max_quote_age_days),
                    ignore_quotes=bool(ignore_quotes),
                    market_cap_policy=selected_market_cap_policy,
                )
                success_count += 1
            except Exception:
                error_count += 1
            progress_bar.progress(
                (idx + 1) / len(trading_days),
                text=f"Publication en cours… {idx + 1}/{len(trading_days)} ({session_date.isoformat()})",
            )
        progress_bar.empty()
        if error_count == 0:
            st.success(
                f"✅ **{success_count}** snapshots publiés avec succès "
                f"du `{selected_start.isoformat()}` au `{selected_end.isoformat()}`."
            )
        else:
            st.warning(
                f"⚠️ **{success_count}** snapshots publiés, **{error_count}** erreurs. "
                f"Consultez les logs pour plus de détails."
            )
        _rerun_app()


def _build_execution_mode_banner_payload(
    options: PipelineLaunchOptions,
    *,
    detected_broker_mode: str | None = None,
) -> tuple[str, str]:
    mode = str(options.execution_mode or "simulate").strip().lower() or "simulate"
    account_id = str(options.account_id or "default")
    detected = (detected_broker_mode or "").strip().lower() or None

    if mode == "live":
        severity = "error"
        message = (
            f"🔴 **MODE LIVE ACTIF** — les lancements de l'étape 12 enverront de vrais ordres Alpaca "
            f"sur le compte `{account_id}`."
        )
    elif mode == "paper":
        severity = "success"
        message = (
            f"🟢 **MODE PAPER ACTIF** — les lancements de l'étape 12 enverront des ordres sur le compte "
            f"paper Alpaca `{account_id}`."
        )
    else:
        severity = "warning"
        message = (
            f"🟡 **MODE SIMULATION ACTIF** — aucun ordre ne sera envoyé à Alpaca pour le compte `{account_id}` ; "
            "l'étape 12 reste un dry-run local."
        )

    if detected in {"paper", "live"}:
        message += f" Mode broker détecté pour ce compte : `{detected}`."
        if mode in {"paper", "live"} and mode != detected:
            severity = "error"
            message += (
                " ⚠️ Incohérence : le mode d'exécution choisi ne correspond pas au mode broker configuré pour ce compte. "
                "Basculez le sélecteur `Mode Execution` sur la même valeur pour éviter un run invalide."
            )

    return severity, message


def _build_execution_account_banner_payload(
    options: PipelineLaunchOptions,
    *,
    detected_account_type: str | None = None,
) -> tuple[str, str]:
    account_type = str(options.execution_account_type or "cash").strip().lower() or "cash"

    if account_type == "cash":
        severity = "success"
        message = (
            "🟢 **PARAMÈTRES COMPTE EXÉCUTION — PROFIL SWING CASH** — "
            f"l'étape 12 utilisera `type de compte={account_type}`."
        )
    elif account_type == "margin":
        severity = "warning"
        message = (
            "🟡 **PARAMÈTRES COMPTE EXÉCUTION — PROFIL MARGIN** — "
            f"l'étape 12 utilisera `type de compte={account_type}`."
        )
    else:
        severity = "info"
        message = (
            "ℹ️ **PARAMÈTRES COMPTE EXÉCUTION — CONFIGURATION SPÉCIFIQUE** — "
            f"l'étape 12 utilisera `type de compte={account_type}`."
        )

    detected_parts: list[str] = []
    mismatches: list[str] = []
    normalized_detected_account_type = (detected_account_type or "").strip().lower() or None
    if normalized_detected_account_type in {"margin", "cash"}:
        detected_parts.append(f"type broker détecté : `{normalized_detected_account_type}`")
        if account_type != normalized_detected_account_type:
            mismatches.append("type de compte")

    if detected_parts:
        message += " Préremplissage broker pour ce compte : " + " ; ".join(detected_parts) + "."
    if mismatches:
        severity = "error"
        labels = ", ".join(mismatches)
        message += (
            f" ⚠️ Incohérence critique : le réglage actuellement sélectionné diffère du broker détecté pour {labels}."
        )

    return severity, message


def _build_fractional_trading_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str]:
    enabled = bool(getattr(options, "allow_fractional_shares", True))
    mode = str(getattr(options, "execution_mode", "simulate") or "simulate").strip().lower() or "simulate"
    if enabled:
        severity = "success" if mode in {"paper", "live"} else "info"
        return (
            severity,
            "🧮 **MODE FRACTIONNAIRE** — activé. Les lancements IHM propageront `--allow-fractional-shares` "
            "vers `risk_management` et `run_execution.py` pour ce workflow.",
        )
    return (
        "warning",
        "🧮 **MODE FRACTIONNAIRE** — désactivé. Les étapes risk/execution lancées depuis cette page resteront en quantités entières.",
    )


def _build_capital_preset_banner_payload(
    selected_preset_key: str | None,
    *,
    detected_preset_key: str | None = None,
    detected_equity: float | None = None,
) -> tuple[str, str] | None:
    selected_key = str(selected_preset_key or "").strip() or None
    detected_key = str(detected_preset_key or "").strip() or None
    selected_label = _format_capital_preset_label(selected_key or "custom") if selected_key else None
    detected_label = _format_capital_preset_label(detected_key) if detected_key else None
    equity_suffix = f" (equity détectée ≈ `{detected_equity:,.2f}` $)" if detected_equity is not None else ""

    if selected_key is None and detected_key is None:
        return None
    if selected_key == "custom":
        message = "ℹ️ **PANIER CAPITAL** — mode `Personnalisé` actif"
        if detected_label is not None:
            message += f" ; panier recommandé pour ce compte : `{detected_label}`{equity_suffix}."
        else:
            message += "."
        return "info", message
    if selected_label is None:
        return None
    if detected_key is not None and selected_key == detected_key:
        return "success", f"🧺 **PANIER CAPITAL APPLIQUÉ** — `{selected_label}`{equity_suffix}."
    if detected_label is not None:
        return (
            "warning",
            f"🧺 **PANIER CAPITAL FORCÉ** — `{selected_label}`. Panier recommandé pour ce compte : `{detected_label}`{equity_suffix}.",
        )
    return "info", f"🧺 **PANIER CAPITAL SÉLECTIONNÉ** — `{selected_label}`."


def _build_execution_protection_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str]:
    take_profit_pct = float(getattr(options, "execution_take_profit_pct", 0.08) or 0.08)
    trailing_stop_pct = float(getattr(options, "execution_trailing_stop_pct", 0.05) or 0.05)
    submission_window = str(getattr(options, "execution_submission_window", "both") or "both")
    trailing_trigger = str(getattr(options, "execution_trailing_trigger", "multiple_r") or "multiple_r")
    if trailing_trigger == "profit_pct":
        trigger_label = f"`profit_pct` à +{float(getattr(options, 'execution_trailing_profit_pct', 0.03) or 0.03) * 100:.1f} %"
    else:
        trigger_label = f"`multiple_r` à {float(getattr(options, 'execution_trailing_r_multiple', 1.0) or 1.0):.2f}R"
    return (
        "info",
        "🎯 **PROTECTION POSITION** — "
        f"TP `+{take_profit_pct * 100:.1f} %` ; "
        f"trigger trailing {trigger_label} ; "
        f"trailing stop `-{trailing_stop_pct * 100:.1f} %` ; "
        f"fenêtre de soumission `{submission_window}`. "
        "Le **stop initial** est calculé automatiquement par le step 11 Risk "
        "(`stop_price_initial` / `risk_per_share`, basé sur l'ATR).",
    )


def _build_live_risk_guard_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str]:
    drawdown_pct = float(getattr(options, "risk_max_portfolio_drawdown_pct", 0.15) or 0.15)
    daily_loss_pct = float(getattr(options, "risk_max_daily_loss_pct", 0.05) or 0.05)
    target_annual_vol = float(getattr(options, "risk_target_annual_vol", 0.0) or 0.0)
    min_ml_coverage_ratio = float(getattr(options, "risk_min_ml_coverage_ratio", 0.0) or 0.0)
    vol_lookback_days = int(getattr(options, "risk_vol_target_lookback_days", 60) or 60)
    vol_label = (
        f"cible `{target_annual_vol * 100:.1f} %` / lookback `{vol_lookback_days}j`"
        if target_annual_vol > 0
        else "désactivé"
    )
    ml_label = f"`{min_ml_coverage_ratio * 100:.0f} %` mini" if min_ml_coverage_ratio > 0 else "désactivé"
    severity = "warning" if target_annual_vol <= 0 or min_ml_coverage_ratio <= 0 else "success"
    return (
        severity,
        "🛡️ **GARDE-FOUS RISK LIVE** — "
        f"DD portefeuille `-{drawdown_pct * 100:.1f} %` ; "
        f"perte journalière `-{daily_loss_pct * 100:.1f} %` ; "
        f"vol targeting {vol_label} ; "
        f"gate couverture ML {ml_label}. "
        "Modification : **Pipeline > Paramètres Risk Management > Kelly sizing & options avancées**.",
    )


def _build_long_only_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str] | None:
    """Bandeau long_only du compte actif (config.yaml → alpaca.accounts)."""
    account_id = str(options.account_id or "default")
    long_only = False
    try:
        from service.alpaca.accounts import AccountRegistry
        acct = AccountRegistry.get().resolve(account_id)
        long_only = bool(getattr(acct, "long_only", False))
    except Exception:  # noqa: BLE001
        return None
    if long_only:
        return (
            "warning",
            f"🔒 **MODE LONG-ONLY ACTIF** — le compte `{account_id}` est en `long_only = true` : "
            "aucune nouvelle entrée short (bloqué au niveau risque, `max_short_positions = 0`).",
        )
    return (
        "info",
        f"ℹ️ **MODE LONG+SHORT** — le compte `{account_id}` est en `long_only = false` : "
        "les entrées long **et** short sont autorisées.",
    )


def _build_pipeline_scope_alert_lines() -> tuple[str, str]:
    return (
        "⚠️ Les étapes **3→10** recalculent des données globales partagées entre comptes.",
        "✅ Les étapes **11→12** restent spécifiques au compte sélectionné.",
    )


def _render_execution_mode_banner(options: PipelineLaunchOptions) -> None:
    detected_mode = None
    detected_account = str(st.session_state.get("pipeline_detected_broker_mode_account_id") or "").strip()
    if detected_account == str(options.account_id or "").strip():
        detected_mode = str(st.session_state.get("pipeline_detected_broker_mode") or "").strip() or None
        detected_account_type = str(st.session_state.get(DETECTED_ACCOUNT_TYPE_KEY) or "").strip() or None
        detected_capital_preset = str(st.session_state.get(DETECTED_CAPITAL_PRESET_KEY) or "").strip() or None
        selected_capital_preset = str(st.session_state.get(CAPITAL_PRESET_KEY) or "").strip() or None
        detected_equity = float(options.risk_account_equity) if options.risk_account_equity > 0 else None
    else:
        detected_account_type = None
        detected_capital_preset = None
        selected_capital_preset = None
        detected_equity = None
    severity, message = _build_execution_mode_banner_payload(options, detected_broker_mode=detected_mode)
    getattr(st, severity)(message)
    long_only_banner = _build_long_only_banner_payload(options)
    if long_only_banner is not None:
        lo_severity, lo_message = long_only_banner
        getattr(st, lo_severity)(lo_message)
    capital_preset_banner = _build_capital_preset_banner_payload(
        selected_capital_preset,
        detected_preset_key=detected_capital_preset,
        detected_equity=detected_equity,
    )
    if capital_preset_banner is not None:
        preset_severity, preset_message = capital_preset_banner
        getattr(st, preset_severity)(preset_message)
    fractional_severity, fractional_message = _build_fractional_trading_banner_payload(options)
    getattr(st, fractional_severity)(fractional_message)
    protection_severity, protection_message = _build_execution_protection_banner_payload(options)
    getattr(st, protection_severity)(protection_message)
    risk_severity, risk_message = _build_live_risk_guard_banner_payload(options)
    getattr(st, risk_severity)(risk_message)
    account_severity, account_message = _build_execution_account_banner_payload(
        options,
        detected_account_type=detected_account_type,
    )
    getattr(st, account_severity)(account_message)
    swing_severity, swing_message = _build_swing_only_banner_payload(options)
    if swing_message:
        getattr(st, swing_severity)(swing_message)
    universe_severity, universe_message = _build_universe_banner_payload(options)
    if universe_message:
        getattr(st, universe_severity)(universe_message)


def _build_universe_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str]:
    """Bandeau indiquant la source de l'univers des symboles (étape 3 — Screener).

    - Si un fichier personnalisé est configuré (dans config.yaml ou en option),
      affiche le chemin du fichier.
    - Sinon, indique que l'univers tradable standard (stock_metadata) est utilisé.
    """
    from ihm.services.pipeline_runner import _resolve_screener_custom_universe_file_from_config
    custom_file = options.screener_custom_universe_file or _resolve_screener_custom_universe_file_from_config()
    if custom_file:
        from pathlib import Path
        file_path = Path(custom_file)
        if file_path.is_file():
            try:
                raw = file_path.read_text(encoding="utf-8")
                count = len([s for s in raw.replace("\n", ",").split(",") if s.strip()])
            except Exception:
                count = "?"
            return (
                "info",
                f"📁 **UNIVERS PERSONNALISÉ** — Fichier : `{custom_file}` ({count} symboles). "
                "L'étape 3 (Stock Screener) utilisera ces symboles directement, sans requête stock_metadata.",
            )
        else:
            return (
                "warning",
                f"⚠️ **UNIVERS PERSONNALISÉ INTROUVABLE** — Fichier configuré `{custom_file}` mais absent. "
                "Fallback sur l'univers tradable standard (stock_metadata).",
            )
    return (
        "info",
        "🌐 **UNIVERS TRADABLE STANDARD** — L'étape 3 (Stock Screener) utilisera "
        "la requête `stock_metadata` (status=active, tradable=1, us_equity).",
    )


def _build_swing_only_banner_payload(options: PipelineLaunchOptions) -> tuple[str, str]:
    """Alerte si ``execution_swing_only=True`` (obsolète post-PDT FINRA 2026-06-04).

    Depuis la suppression de la règle PDT par la FINRA, le day trading intraday
    est autorisé sans restriction. Tous les presets de capital utilisent
    ``execution_swing_only=False``. Un opérateur qui active ``swing_only=True``
    se bride inutilement.
    """
    if options.execution_swing_only is True:
        return (
            "warning",
            "⚠️ **SWING ONLY ACTIF** — Ce mode restreint les achats/ventes intraday. "
            "Depuis le 4 juin 2026, la FINRA a **supprimé la règle PDT** : le day trading "
            "est libre pour tous les comptes, sans limite de 3 trades ni seuil de 25 000 $. "
            "Tous les presets de capital utilisent ``swing_only=False``. "
            "**Décochez cette option** sauf si vous voulez explicitement vous restreindre au swing seul.",
        )
    return "info", ""


def _render_ml_inspection_link(step_key: str) -> None:
    if step_key not in {"ml_train", "ml_predict"}:
        return
    symbols = list_ml_artifact_symbols()
    if not symbols:
        st.caption("Aucun artefact ML détecté pour proposer une navigation ciblée vers la page ML.")
        return
    inspect_key = f"pipeline_ml_inspect_symbol_{step_key}"
    selected_symbol = st.selectbox(
        "Inspecter un symbole dans la page ML",
        options=symbols,
        format_func=lambda sym: f"{sym} — modèle global" if sym.startswith("__") else sym,
        key=inspect_key,
    )
    if st.button("🔎 Ouvrir dans la page ML", key=f"pipeline_open_ml_{step_key}", use_container_width=True):
        st.session_state[ML_PENDING_SELECTED_SYMBOL_KEY] = selected_symbol
        st.session_state[NAVIGATION_TARGET_PAGE_KEY] = "ml"
        st.rerun()


@st.cache_data(ttl=60, show_spinner=False)
def _resolve_ml_train_scope_preview(
    symbol_source: str,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict[str, object]:
    engine = get_sqlalchemy_engine()
    cli_symbol_source = ML_TRAIN_SYMBOL_SOURCE_TO_CLI.get(symbol_source, "tradable-universe")
    if cli_symbol_source == "tradable-universe":
        if start_date is None or end_date is None:
            raise ValueError("La fenêtre historique est obligatoire pour la source tradable-universe.")
        resolved_symbols = load_tradable_universe_for_period(engine, start_date, end_date)
    else:
        resolved_symbols = load_symbols_for_source(engine, cli_symbol_source)
    return {
        "symbol_count": len(resolved_symbols),
        "raw_symbol_count": len(resolved_symbols),
        "sample_symbols": resolved_symbols[:10],
    }


def _render_ml_scope_block(
    options: PipelineLaunchOptions,
    *,
    workflow_active: bool,
    active_for_step: list[dict[str, object]],
    db_config: dict[str, str | None],
    all_runs: list[dict[str, object]],
    step_key: str,
    selectbox_key: str,
    button_key: str,
    button_label: str,
    label_prefix: str,
    source_attr: str,
    start_symbol_attr: str | None = None,
    historical_range: bool = False,
    comment_session_key: str | None = None,
) -> None:
    disabled = workflow_active or bool(active_for_step)
    if workflow_active:
        st.caption("Workflow complet en cours : le lancement ML ciblé est temporairement désactivé.")
    elif active_for_step:
        st.caption(f"Un run `{label_prefix}` est déjà actif : le lancement ML ciblé attend la fin de ce run.")

    current_source = str(
        st.session_state.get(
            selectbox_key,
            getattr(options, source_attr, DEFAULT_UNIVERSE_FILE_SOURCE) or DEFAULT_UNIVERSE_FILE_SOURCE,
        )
    ).strip().lower()
    if current_source not in ML_TRAIN_SYMBOL_SOURCE_OPTIONS:
        current_source = DEFAULT_UNIVERSE_FILE_SOURCE
        st.session_state[selectbox_key] = current_source

    selected_symbol_source = str(
        st.selectbox(
            "Univers de symboles",
            options=ML_TRAIN_SYMBOL_SOURCE_OPTIONS,
            index=ML_TRAIN_SYMBOL_SOURCE_OPTIONS.index(current_source),
            key=selectbox_key,
            format_func=lambda value: ML_TRAIN_SYMBOL_SOURCE_LABELS.get(str(value), str(value)),
            help=(
                "`stock-bars-daily` = tous les symboles avec des barres daily (recommandé pour l'entraînement historique). "
                "`tradable-universe` = union des snapshots PIT canoniques publiés sur toute la fenêtre historique."
            ),
        )
    )
    st.caption(
        "`stock-bars-daily` = tous les symboles ayant des données OHLCV ; `tradable-universe` = snapshot PIT canonique filtré."
    )

    # --- Start symbol (ML Train only) ---
    normalized_start_symbol: str | None = None
    start_symbol_session_key = f"{selectbox_key}_start_symbol"
    if start_symbol_attr is not None:
        raw_start_symbol = st.text_input(
            "Commencer à partir du symbole (optionnel)",
            value=str(st.session_state.get(start_symbol_session_key, getattr(options, start_symbol_attr, "") or "")),
            key=start_symbol_session_key,
            help=(
                "Si renseigné, l'entraînement commencera au premier symbole alphabétiquement supérieur ou égal à cette valeur. "
                "Exemple : `HGI` démarre à HGI et ignore les symboles précédents dans l'univers sélectionné."
            ),
        )
        normalized_start_symbol = normalize_start_symbol(raw_start_symbol)
        if normalized_start_symbol is not None:
            st.caption(f"Filtre de démarrage appliqué : symboles `>= {normalized_start_symbol}`.")

    try:
        training_start = _coerce_ui_date(
            getattr(options, "ml_training_start_date", None),
            fallback=date(2020, 1, 1),
        )
        training_end = _coerce_ui_date(
            getattr(options, "ml_training_end_date", None),
            fallback=_trade_date_or_today(options),
        )
        scope_preview = _resolve_ml_train_scope_preview(
            selected_symbol_source,
            start_date=training_start,
            end_date=training_end,
        )
    except Exception as exc:
        st.warning(f"Impossible de prévisualiser l'univers ML : {exc}")
        scope_preview = None

    if isinstance(scope_preview, dict):
        raw_symbol_count_raw = scope_preview.get("raw_symbol_count", 0)
        raw_symbol_count = int(raw_symbol_count_raw) if isinstance(raw_symbol_count_raw, (int, float, str)) else 0
        symbol_count_raw = scope_preview.get("symbol_count", 0)
        symbol_count = int(symbol_count_raw) if isinstance(symbol_count_raw, (int, float, str)) else 0
        sample_symbols_values = scope_preview.get("sample_symbols", [])
        sample_symbols = [
            str(value)
            for value in (sample_symbols_values if isinstance(sample_symbols_values, (list, tuple)) else [])
            if str(value).strip()
        ]
        metric_col1, metric_col2 = st.columns(2)
        with metric_col1:
            st.metric("Symboles résolus", raw_symbol_count)
        with metric_col2:
            st.metric("Symboles entraînés", symbol_count)

        if symbol_count == 0:
            st.warning("Aucun symbole ne serait entraîné avec les paramètres ML actuels.")
        elif sample_symbols:
            preview_suffix = " …" if symbol_count > len(sample_symbols) else ""
            verb = "prédits" if step_key == "ml_predict" else "entraînés"
            st.caption(f"Extrait des premiers symboles {verb} : `" + ", ".join(sample_symbols) + preview_suffix + "`")

    if historical_range:
        start_date = str(getattr(options, "ml_training_start_date", "") or "").strip()
        end_date = str(getattr(options, "ml_training_end_date", "") or "").strip()
        if start_date and end_date:
            st.caption(f"Fenêtre historique appliquée : `{start_date}` → `{end_date}`.")

    # ── Commentaire optionnel (ML Train uniquement) ──
    ml_comment: str | None = None
    if comment_session_key is not None:
        ml_comment = st.text_input(
            "Commentaire (optionnel)",
            value=str(st.session_state.get(comment_session_key, "") or ""),
            key=comment_session_key,
            max_chars=200,
            placeholder="Ex: test nouvelle feature VIX, recalibration post-earnings...",
            help="Ce commentaire sera sauvegardé dans la table model_training_batch pour traçabilité (max 200 caractères).",
        ).strip() or None

    command_preview_overrides: dict[str, object] = {source_attr: cast(Any, selected_symbol_source)}
    if start_symbol_attr is not None:
        command_preview_overrides[start_symbol_attr] = normalized_start_symbol
    if step_key == "ml_predict":
        command_preview_overrides["ml_predict_use_historical_range"] = historical_range
        command_preview_overrides["ml_oracle_shadow"] = bool(
            st.session_state.get("pipeline_ml_oracle_shadow", False)
        )
        _predict_bid = st.session_state.get("pipeline_ml_predict_batch_id", "")
        if _predict_bid:
            command_preview_overrides["ml_predict_batch_id"] = _predict_bid
        _predict_w = st.session_state.get("pipeline_ml_predict_backtest_workers", 4)
        command_preview_overrides["ml_predict_max_date_workers"] = int(_predict_w)
    if ml_comment is not None:
        command_preview_overrides["ml_comment"] = ml_comment
    command_preview_options = replace(options, **command_preview_overrides)
    if step_key == "ml_predict":
        command_preview_options = _ml_prediction_scope_options(command_preview_options)
        if options.llm_filter_enabled and not command_preview_options.llm_filter_enabled:
            st.caption(
                f"Le filtre prospectif {load_filter_config().provider_label} ({load_filter_config().mode_label}) ne s'applique pas à ce bouton historique/Oracle shadow. "
                "Cette prédiction sera lancée sans LLM ; le filtre reste activé pour le parcours PAPER du jour."
            )
    st.caption("Commande du bouton ci-dessous :")
    st.code(
        format_command_for_display(build_pipeline_command(step_key, command_preview_options)),
        language="powershell",
    )

    if st.button(
        button_label,
        key=button_key,
        use_container_width=True,
        disabled=disabled,
    ):
        _launch_pipeline_step(
            step_key,
            f"{label_prefix} — {ML_TRAIN_SYMBOL_SOURCE_LABELS.get(selected_symbol_source, selected_symbol_source)}",
            command_preview_options,
            db_config,
            all_runs,
        )


def _ml_prediction_scope_options(options: PipelineLaunchOptions) -> PipelineLaunchOptions:
    """Historical/shadow research buttons are outside the prospective LLM path.

    Only this local copy is changed; global checkbox and runner guards remain.
    """
    if options.ml_predict_use_historical_range or options.ml_oracle_shadow:
        return replace(options, llm_filter_enabled=False, options_filter_enabled=False)
    return options


def _render_ml_train_scope_block(
    options: PipelineLaunchOptions,
    *,
    workflow_active: bool,
    active_for_step: list[dict[str, object]],
    db_config: dict[str, str | None],
    all_runs: list[dict[str, object]],
) -> None:
    _prime_ml_train_symbol_source()
    _render_ml_scope_block(
        options,
        workflow_active=workflow_active,
        active_for_step=active_for_step,
        db_config=db_config,
        all_runs=all_runs,
        step_key="ml_train",
        selectbox_key="pipeline_ml_train_symbol_source",
        button_key="run_pipeline_step_ml_train_scoped",
        button_label="Entraîner l'univers sélectionné",
        label_prefix="T1. ML Train (Model Factory)",
        source_attr="ml_train_symbol_source",
        start_symbol_attr="ml_train_start_symbol",
        historical_range=True,
        comment_session_key="pipeline_ml_train_comment",
    )


def _prime_ml_train_symbol_source() -> None:
    """Replace the former automatic training default once, preserving manual choices."""
    key = 'pipeline_ml_train_symbol_source'
    from common.universe_files import is_retired_universe_source
    if is_retired_universe_source(st.session_state.get(key)):
        st.session_state[key] = DEFAULT_ML_TRAIN_SYMBOL_SOURCE
    if not st.session_state.get(ML_TRAIN_SOURCE_DEFAULT_VERSION_KEY):
        if st.session_state.get(key) in (None, ''):
            st.session_state[key] = DEFAULT_ML_TRAIN_SYMBOL_SOURCE
        st.session_state[ML_TRAIN_SOURCE_DEFAULT_VERSION_KEY] = True
    st.session_state.setdefault(key, DEFAULT_ML_TRAIN_SYMBOL_SOURCE)


def _prime_ml_predict_symbol_source() -> None:
    """Migrate the former automatic default once; keep subsequent manual choices."""
    key = "pipeline_ml_predict_symbol_source"
    from common.universe_files import is_retired_universe_source
    if is_retired_universe_source(st.session_state.get(key)):
        st.session_state[key] = DEFAULT_ML_PREDICT_SYMBOL_SOURCE
    if not st.session_state.get(ML_PREDICT_SOURCE_DEFAULT_VERSION_KEY):
        if st.session_state.get(key) in (None, ""):
            st.session_state[key] = DEFAULT_ML_PREDICT_SYMBOL_SOURCE
        st.session_state[ML_PREDICT_SOURCE_DEFAULT_VERSION_KEY] = True
    st.session_state.setdefault(key, DEFAULT_ML_PREDICT_SYMBOL_SOURCE)


def _path_prediction_date_options(options: PipelineLaunchOptions, batch_id: str) -> PipelineLaunchOptions | None:
    """Historical path inference has its own dates; never backdate a trained fold."""
    from modelFactory.oracle_path.train import is_path_batch
    root = Path(options.ml_artifacts_dir or 'artifacts/models')
    if not batch_id:
        from modelFactory.cli import _resolve_predict_batch_id
        batch_id = (options.ml_predict_batch_id or options.ml_live_predict_batch_id
                    or _resolve_predict_batch_id(root, historical=True) or '')
    if not batch_id or not is_path_batch(root, batch_id):
        return options
    from modelFactory.oracle_path.predict import load_contract, first_causal_date
    try:
        _, protocol, _, folds = load_contract(root, batch_id)
        minimum = first_causal_date(folds).date()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.error(f'Contrat de prédiction Oracle parcours indisponible : {exc}')
        return None
    requested = _coerce_ui_date(options.ml_training_start_date, fallback=minimum)
    end_default = _coerce_ui_date(options.ml_training_end_date, fallback=_trade_date_or_today(options))
    start_key = f'pipeline_ml_path_predict_start_{batch_id}'
    end_key = f'pipeline_ml_path_predict_end_{batch_id}'
    st.session_state.setdefault(start_key, max(requested, minimum))
    st.session_state.setdefault(end_key, end_default)
    st.caption(f"Oracle parcours H{protocol['horizon']} : début minimal de prédiction compatible `{minimum}`. "
               "Les dates ci-dessous sont indépendantes des dates du training ; les folds antérieurs "
               "nécessaires à l'entraînement et à la validation ne permettent pas de prédire cette période.")
    if requested < minimum:
        st.caption(f"Le début du training `{requested}` n'est pas repris pour ce bouton : "
                   f"le début de prédiction proposé est `{minimum}`.")
    start = st.date_input('Début des prédictions historiques — Oracle parcours',
        min_value=minimum, key=start_key)
    end = st.date_input('Fin des prédictions historiques — Oracle parcours', key=end_key)
    if not isinstance(start, date) or not isinstance(end, date) or start < minimum or end < start:
        st.error(f'Choisir une période de prédiction commençant au plus tôt le {minimum}, avec fin >= début.')
        return None
    return replace(options, ml_predict_batch_id=batch_id,
                   ml_training_start_date=start.isoformat(), ml_training_end_date=end.isoformat())


def _render_ml_predict_scope_block(
    options: PipelineLaunchOptions,
    *,
    workflow_active: bool,
    active_for_step: list[dict[str, object]],
    db_config: dict[str, str | None],
    all_runs: list[dict[str, object]],
) -> None:
    # ── Sélecteur de batch ML ──
    from ihm.services.queries import safe_query

    _prime_ml_predict_symbol_source()

    # Tous les batchs complétés (pas de LIMIT : l'utilisateur veut pouvoir
    # rejouer un backtest avec un batch ancien, ex. B25 ou plus vieux).
    _batches_df = safe_query(
        "SELECT batch_id, comment, symbol_source, started_at FROM alpha_trade.model_training_batch "
        "WHERE status = 'completed' ORDER BY started_at DESC"
    )
    _batch_options: list[tuple[str, str]] = [("", "⚠️ Auto-détection (config.yaml ou dossier artifacts)")]
    _batch_comments: dict[str, str] = {}
    _batch_symbol_sources: dict[str, str] = {}
    if not _batches_df.empty:
        for _, _row in _batches_df.iterrows():
            _bid = str(_row["batch_id"])
            from modelFactory.oracle_path.train import is_path_batch
            _path_badge = f"Parcours {oracle_horizon_badge(_bid)}" if is_path_batch(Path("artifacts/models"), _bid) else ""
            from modelFactory.oracle_barrier.train import is_barrier_batch
            if is_barrier_batch(Path("artifacts/models"), _bid):
                continue  # first-touch research must not become a terminal/live Oracle
            _comment = str(_row.get("comment") or "").strip()
            _started = str(_row.get("started_at") or "")[:16]
            _h_badge = oracle_horizon_badge(_bid)
            if _path_badge:
                _h_badge = _path_badge
            _label = f"{_bid} — {_h_badge + ' — ' if _h_badge else ''}{_started}"
            if _comment:
                _label += f" — {_comment[:60]}"
            _batch_options.append((_bid, _label))
            if _comment:
                _batch_comments[_bid] = _comment
            _source = str(_row.get("symbol_source") or "").strip()
            if _source:
                _batch_symbol_sources[_bid] = _source

    # ── Défaut : backtest_batch_id du config.yaml ──
    _default_batch = ""
    try:
        import yaml as _yaml
        with open("config.yaml", encoding="utf-8") as _fh:
            _raw = _yaml.safe_load(_fh) or {}
        _bid_cfg = str(((_raw.get("batch_diagnostics") or {}).get("backtest_batch_id") or "")).strip()
        if _bid_cfg and _bid_cfg in [b for b, _ in _batch_options]:
            _default_batch = _bid_cfg
    except Exception:
        pass

    # Une promotion remplace une ancienne valeur une seule fois.
    from ihm.components.pipeline_batch_defaults import sync_model_default
    sync_model_default(st.session_state, "pipeline_ml_predict_batch_id", _default_batch)

    _selected_batch = st.selectbox(
        "Batch ML à utiliser pour les prédictions BACKTEST",
        options=[bid for bid, _ in _batch_options],
        format_func=lambda bid: dict(_batch_options).get(bid, bid),
        key="pipeline_ml_predict_batch_id",
        help="Sélectionne le batch dont les modèles entraînés seront utilisés pour générer les prédictions. Laissez vide pour auto-détection (config.yaml ou dossier artifacts).",
    )
    _batch_source = _batch_symbol_sources.get(str(_selected_batch), "")
    _normalized_batch_source = (
        normalize_universe_file_source(_batch_source) if _batch_source else ""
    )
    _dynamic_oracle_batch = False
    if _selected_batch:
        _oracle_profile = (
            Path("artifacts/models/oracle/champions")
            / str(_selected_batch)
            / "feature_profile.json"
        )
        try:
            _profile_payload = json.loads(_oracle_profile.read_text(encoding="utf-8"))
            _dynamic_oracle_batch = (
                _profile_payload.get("oracle_universe_mode") == "pit_dynamic_bars"
            )
        except Exception:
            _dynamic_oracle_batch = False
    _last_synced_batch = str(st.session_state.get(ML_PREDICT_BATCH_SOURCE_SYNC_KEY, ""))
    if _selected_batch and _last_synced_batch != str(_selected_batch):
        # The training registry is informative, not an instruction to replace
        # the requested prediction universe (its file may have changed since training).
        st.session_state["pipeline_ml_oracle_shadow"] = _dynamic_oracle_batch
        st.session_state[ML_PREDICT_BATCH_SOURCE_SYNC_KEY] = str(_selected_batch)

    if _selected_batch and _selected_batch in _batch_comments:
        st.caption(f"📝 Commentaire batch : {_batch_comments[_selected_batch]}")
    elif _selected_batch:
        st.caption(f"📦 Batch : `{_selected_batch}` (pas de commentaire)")
    else:
        st.caption("⚠️ Aucun batch sélectionné — le système tentera l'auto-détection via config.yaml ou le dossier artifacts.")
    _oracle_shadow = st.checkbox(
        "🧪 Oracle dynamique — prédiction shadow uniquement",
        value=bool(st.session_state.get("pipeline_ml_oracle_shadow", _dynamic_oracle_batch)),
        key="pipeline_ml_oracle_shadow",
        help=(
            "Calcule l'univers PIT quotidien et les scores Oracle dans des artefacts isolés. "
            "Aucune ligne n'est écrite dans oracle_extreme_predictions ou model_predictions ; "
            "le backtest et le trading ne peuvent pas les consommer."
        ),
    )
    if _dynamic_oracle_batch:
        if _oracle_shadow:
            st.info(
                "Batch Oracle dynamique détecté : mode shadow actif, sans écriture "
                "dans les tables de trading."
            )
        else:
            st.warning(
                "Ce batch dynamique est non servable : la commande sera refusée tant "
                "que le mode shadow n'est pas activé."
            )
    if _selected_batch and _normalized_batch_source:
        if _normalized_batch_source in ML_TRAIN_SYMBOL_SOURCE_OPTIONS:
            st.caption(
                "🌐 Univers enregistré à l’entraînement (informatif) : "
                f"`{ML_TRAIN_SYMBOL_SOURCE_LABELS.get(_normalized_batch_source, _normalized_batch_source)}`. "
                "Il ne remplace pas l’univers de prédiction sélectionné ci-dessous."
            )
        else:
            st.warning(
                "L’univers d’entraînement enregistré pour ce batch n’est plus disponible : "
                f"`{_batch_source}`. L’univers de prédiction sélectionné ci-dessous est conservé ; "
                "sa compatibilité avec le contrat du modèle reste obligatoire."
            )

    _predict_workers = st.number_input(
        "⚡ Workers parallèles (dates simultanées)",
        min_value=1, max_value=8, value=8, step=1,
        key="pipeline_ml_predict_backtest_workers",
        help="Nombre de dates traitées en parallèle lors du predict historique. 4 = ~4× plus rapide.",
    )

    options = _path_prediction_date_options(options, str(_selected_batch or ''))
    if options is None:
        return
    _render_ml_scope_block(
        options,
        workflow_active=workflow_active,
        active_for_step=active_for_step,
        db_config=db_config,
        all_runs=all_runs,
        step_key="ml_predict",
        selectbox_key="pipeline_ml_predict_symbol_source",
        button_key="run_pipeline_step_ml_predict_scoped",
        button_label="Prédire l'univers sélectionné",
        label_prefix="10. ML Predict",
        source_attr="ml_predict_symbol_source",
        historical_range=True,
    )


@st.cache_data(ttl=5, show_spinner=False)
def _load_prediction_review_cached(**scope):
    return load_prediction_review(get_sqlalchemy_engine(), **scope)


def _render_ml_predict_review(options: PipelineLaunchOptions) -> None:
    """Display archived decisions only; never invoke the LLM or trading path."""
    from common.us_signal_date import resolve_us_signal_date
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo

    st.markdown('#### TOP Oracle — avis GPT / DeepSeek')
    batch = (options.ml_predict_batch_id or options.ml_live_predict_batch_id
             or st.session_state.get('pipeline_ml_live_predict_batch_id_ml_predict'))
    if not batch:
        st.info('Sélectionnez un modèle Oracle pour consulter les réponses enregistrées après l’étape 10.')
        return
    try:
        day = resolve_us_signal_date(options.trade_date or None)
        review = _load_prediction_review_cached(trade_date=day, batch_id=batch,
            symbol_source=options.ml_predict_symbol_source,
            account_id=options.account_id or 'default',
            capital_preset_key=options.capital_preset_key or 'capital_2001_5000')
    except Exception:
        st.warning('Résultats Oracle/LLM indisponibles : impossible de lire les archives pour ce périmètre. '
                   'Aucune ancienne analyse d’un autre périmètre n’est substituée.')
        return
    if review is None:
        st.info(f'Aucune analyse GPT/DeepSeek enregistrée pour la séance {day}, ce modèle, cet univers et ce preset. '
                'Le tableau apparaît après le lancement de l’étape 10 avec le filtre LLM activé.')
        return
    label = review['provider_label']
    st.caption(f"Périmètre archivé : TOP {review.get('oracle_top_n',10)} Oracle ; "
               f"{review['candidate_count']} candidat(s), au plus {review.get('max_selected',5)} retenu(s) après filtrage.")
    stamp = review['completed_at'] or review['started_at']
    if isinstance(stamp, datetime):
        stamp = stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp
        stamp = stamp.astimezone(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S %Z')
    st.caption(f"Dernière analyse archivée de ce périmètre : `{review['run_id']}` · séance {review['trade_date']} · "
               f"modèle Oracle `{review['batch_id']}` · {label} / {review['model']} · "
               f"{review['status']} · {'terminée' if review['completed_at'] else 'démarrée'} le {stamp} (Paris).")
    if review['status'] != 'COMPLETED':
        st.warning('Analyse en cours ou échouée : réponses partielles uniquement, aucune sélection publiée. '
                   'Aucun remplacement par une ancienne analyse réussie.')
    if not review['rows']:
        st.info('Aucun candidat présent dans le snapshot archivé.')
        return
    from ihm.services.llm_prediction_review import display_review_frame
    frame=display_review_frame(review['rows'],label,review.get('scoring_mode','legacy_confidence'))
    render_prediction_review_table(frame,key=f"pipeline_10_table_{review['run_id']}",trade_date=review['trade_date'])
    if review.get('scoring_mode')=='direction_1_10':
        thresholds=review['score_thresholds']
        st.caption(f"Score d’orientation : 1 = fortement baissier, 10 = fortement haussier ; "
            f"seuils archivés LONG > {thresholds['long_score_threshold']}, SHORT < {thresholds['short_score_threshold']}, sinon neutre. "
            'Ce score n’est pas une probabilité ; les preuves doivent toujours être qualifiées.')
    if review.get('separate_trend_evidence'):
        st.caption('Tendance et sélection sont distinctes : 5–6 = informations utilisables mixtes ; '
                   '« Indéterminable » = aucune estimation exploitable, sans score inventé. '
                   'Un avis peut être provisoire avec des preuves partielles ; seules des preuves suffisantes '
                   'selon les contrôles de l’application permettent une sélection. La qualité déclarée par le LLM '
                   'est affichée séparément et ne remplace pas ces contrôles.')
    score_notice=('Le score est une orientation subjective non calibrée, pas une probabilité de gain. '
                  if review.get('scoring_mode')=='direction_1_10' else
                  'La confiance est une note subjective non calibrée, pas une probabilité de gain. ')
    st.caption('Ordre initial décroissant du score Oracle, pas de la note LLM ; tous les candidats sont affichés, '
               'pas seulement les retenus. '+score_notice+'NEUTRE / ABSTENTION n’est pas une erreur technique. '
               'Le dernier prix est la clôture archivée fournie au LLM, pas une cotation temps réel. '
               'Nom de l’entreprise : libellé actuel de stock_metadata. '
               '« Retenu » ne signifie ni approuvé par le risque, ni exécuté. Lecture seule, aucun appel payant.')
    if review['candidate_count'] < review.get('oracle_top_n',10):
        st.caption(f"{review['candidate_count']} candidat(s) dans cette analyse : aucun titre supplémentaire inventé.")


@st.cache_data(ttl=5, show_spinner=False)
def _load_risk_prediction_review_cached(**scope):
    """Risk display restricted to the exact published step-10 selection."""
    return load_risk_prediction_review(get_sqlalchemy_engine(), **scope)


def _render_options_filter_review(options: PipelineLaunchOptions, all_runs) -> None:
    import pandas as pd
    from common.us_signal_date import resolve_us_signal_date
    from ihm.services.options_prediction_review import load_options_prediction_review
    st.markdown('#### TOP Oracle — filtre volume options + OI')
    records = [r for r in all_runs if r.get('step_key') == 'ml_predict'
               and not r.get('history_deleted')]
    source = max(records, key=lambda r: str(r.get('executed_at') or r.get('actual_started_at') or ''), default={})
    run_id = (source.get('run_summary') or {}).get('options_filter_run_id')
    if not run_id:
        st.info('Aucun résultat options lié au dernier lancement de l’étape 10. Aucun ancien run substitué.')
        return
    try:
        from service.options_directional.config import load_options_filter_config
        batch = options.ml_live_predict_batch_id or options.ml_predict_batch_id or load_options_filter_config().default_oracle_batch_id
        report = load_options_prediction_review(run_id, trade_date=resolve_us_signal_date(options.trade_date or None),
                           batch_id=batch, account_id=options.account_id or 'default',
                           symbol_source=options.ml_predict_symbol_source,
                           capital_preset_key=options.capital_preset_key or 'capital_2001_5000',shared_selection=True)
    except (ValueError, KeyError, OSError) as exc:
        st.warning(f'Résultat options non affichable : {exc}. Aucun ancien run substitué.')
        return
    st.caption(f"Run `{run_id}` · séance {report['trade_date']} · cutoff {report['cutoff_utc']} · "
               f"couverts {report['covered']}/{len(report['rows'])} · retenus LONG {len(report['selected'])}.")
    st.caption(f"Sélection commune aux comptes PAPER ; risque et exécution pour `{options.account_id or 'default'}`.")
    reasons = {'MISSING_OR_STALE_OPTIONS': 'Options absentes/périmées',
               'INSUFFICIENT_COVERED_COHORT': 'Trop peu de titres couverts',
               'SCORE_NOT_ABOVE_THRESHOLD': 'Score insuffisant ou neutre',
               'OUTSIDE_UPPER_HALF': 'Hors moitié supérieure', 'SELECTED_LONG': 'Retenu LONG'}
    frame = pd.DataFrame([{'Rang Oracle': r['oracle_rank'], 'Symbole': r['symbol'],
        'Score volume': r.get('volume_score'), 'Score OI': r.get('oi_score'),
        'Moyenne 50/50': r.get('combined_score'), 'Retenu LONG': r['selected'],
        'Motif': reasons.get(r['reason'], r['reason'])} for r in report['rows']])
    st.dataframe(frame, hide_index=True, use_container_width=True)
    st.caption('Scores relatifs, pas des probabilités. Les contrôles de risque peuvent encore refuser une entrée. Aucun SHORT automatique.')


def _render_risk_prediction_review(options: PipelineLaunchOptions, all_runs) -> None:
    from common.us_signal_date import resolve_us_signal_date
    st.markdown('#### Décisions du risque — Oracle / filtres et portefeuille cible')
    from common.winner_pyramiding import load_winner_pyramiding_config
    if load_winner_pyramiding_config().enabled:
        st.caption('Winner actif : actions entières uniquement aux étapes 11 et 12 ; '
                   'l’option de quantités fractionnaires est ignorée pendant son activation.')
    account = options.account_id or 'default'
    llm_id = options.llm_filter_run_id if options.llm_filter_enabled else None
    risk_id = None
    if options.llm_filter_enabled and not llm_id:
        st.info('Aucune analyse LLM exacte liée à cette étape. Terminez l’étape 10 ou renseignez son identifiant pour consulter le risque associé.')
        return
    if not llm_id:
        records = [r for r in all_runs if r.get('step_key') == 'risk_management'
            and (r.get('account_id') or 'default') == account and not r.get('history_deleted')]
        source = max(records, key=lambda r: str(r.get('executed_at') or r.get('actual_started_at') or ''), default=None)
        summary = (source or {}).get('run_summary') or {}
        if not isinstance(summary, dict) or not summary.get('run_id'):
            st.info('Aucun identifiant métier risque disponible sur le dernier lancement de ce compte. Aucun ancien résultat n’est substitué.')
            return
        risk_id, llm_id = summary['run_id'], summary.get('llm_filter_run_id')
    try:
        review = _load_risk_prediction_review_cached(trade_date=resolve_us_signal_date(options.trade_date or None),
            account_id=account, llm_run_id=llm_id, risk_run_id=risk_id)
    except Exception:
        st.warning('Résultats risque indisponibles ou liaison/date/compte incompatibles. Aucun autre run n’est utilisé à leur place.')
        return
    selection_label=(f"filtre options `{review['options_filter_run_id']}`" if review.get('options_filter_run_id')
                     else f"analyse LLM `{review['llm_run_id'] or 'sans filtre'}`")
    st.caption(f"Séance {review['trade_date']} · compte `{review['account_id']}` · risque `{review['run_id'] or 'non encore lié'}` · "
               f"{selection_label} · état {review['status']}.")
    if review['status'] != 'COMPLETED':
        st.warning('Risque non confirmé terminé : résultats partiels ou en attente, aucune cible présentée comme publiée.')
    if not review['rows']:
        st.info('Aucun titre retenu à l’étape 10 pour cette analyse.' if review['llm_run_id'] else
                'Aucune décision ni cible enregistrée pour ce run exact. Cela ne signifie pas qu’un ordre a été exécuté.')
        return
    from ihm.services.llm_prediction_review import display_review_frame
    frame = display_review_frame(review['rows'],review['provider_label'] or 'LLM',
        review.get('scoring_mode','legacy_confidence')).drop(columns=[
        'Retenu par le filtre','Retenu par le filtre LLM','Motif de non-sélection','Motif de non-sélection LLM'],
        errors='ignore')
    render_prediction_review_table(frame,key=f"pipeline_11_table_{review['run_id'] or review['llm_run_id']}",trade_date=review['trade_date'])
    if review.get('separate_trend_evidence'):
        st.caption('Tendance et qualité des preuves relues dans l’analyse exacte de l’étape 10. '
                   'Une tendance estimée n’est pas une autorisation d’ordre ; les contrôles de risque restent distincts.')
    st.caption(('Lecture seule du run exact : tous les titres retenus à l’étape 10, y compris les exclusions avant sizing. '
                if review['llm_run_id'] or review.get('options_filter_run_id') else 'Lecture seule des décisions/cibles du run risque sans filtre LLM. ')
               +
               'Cible publiée = portefeuille cible, pas un ordre exécuté ; montant et prix sont ceux du sizing, pas un prix de fill. '
               +
               ('Scores Oracle/options relatifs, pas des probabilités ; dernier cours J archivé, pas temps réel. '
                if review.get('options_filter_run_id') else
                'Score d’orientation (ou confiance historique) non calibré ; dernier prix LLM archivé, pas temps réel. ')
               +
               'Nom de l’entreprise : libellé actuel de stock_metadata. '
               'Une protection absente reste vide (une sortie à durée fixe n’est pas un TP de prix). Aucun appel LLM, broker ou ordre.')


def _build_pipeline_run_context() -> tuple[
    list[dict[str, object]],
    list[dict[str, object]],
    dict[str, dict[str, object]],
    bool,
    dict[str, list[dict[str, object]]],
]:
    active_runs, all_runs = _merge_runs()
    latest_by_step = _latest_run_by_step(all_runs)
    workflow_active = any(_is_workflow_run(run) for run in active_runs)
    active_by_step: dict[str, list[dict[str, object]]] = {}
    for run in active_runs:
        active_by_step.setdefault(str(run.get("step_key", "")), []).append(run)
    return active_runs, all_runs, latest_by_step, workflow_active, active_by_step


_PIPELINE_SUCCESS_STATUSES = {"completed", "success", "succeeded", "done"}


def _normalize_pipeline_run_status(value: object) -> str:
    return str(value or "").strip().lower()


def _safe_iterable(value: object) -> list[object]:
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return []


def _previous_pipeline_step_key(step_key: str) -> str | None:
    ordered_steps = [step.key for step in get_pipeline_steps()]
    try:
        index = ordered_steps.index(step_key)
    except ValueError:
        return None
    if index <= 0:
        return None
    return ordered_steps[index - 1]


def _pipeline_state_machine_lock_reason(
    step_key: str,
    latest_by_step: dict[str, dict[str, object]],
) -> str | None:
    # Standalone inference can consume existing models/data independently of
    # aggregation (or optional training T1). Concurrency/live guards stay in
    # the launch panel; workflow ordering and runtime validation are unchanged.
    if step_key == "ml_predict":
        return None
    previous_step_key = _previous_pipeline_step_key(step_key)
    if previous_step_key is None:
        return None
    previous_run = latest_by_step.get(previous_step_key)
    if not previous_run:
        return (
            f"Étape verrouillée : l'étape précédente `{previous_step_key}` n'a encore aucun run `SUCCESS` / `COMPLETED`."
        )
    previous_status = _normalize_pipeline_run_status(previous_run.get("status"))
    if previous_status in _PIPELINE_SUCCESS_STATUSES:
        return None
    return (
        f"Étape verrouillée : `{previous_step_key}` est actuellement en statut `{previous_run.get('status', 'UNKNOWN')}`. "
        "Terminez l'étape précédente avec succès avant de lancer la suivante."
    )


def _render_live_execution_freeze_banner(live_guard: dict[str, object]) -> None:
    if not bool(live_guard.get("active", False)):
        return
    run_ids = ", ".join(f"`{value}`" for value in _safe_iterable(live_guard.get("run_ids")) if str(value).strip())
    accounts = ", ".join(f"`{value}`" for value in _safe_iterable(live_guard.get("accounts")) if str(value).strip())
    st.error(
        "🧊 **Gel pipeline actif** — un run d'exécution `live` reste `RUNNING`"
        f" sur {accounts or '`compte inconnu`'} ({run_ids or '`run inconnu`'}). "
        "Les lancements manuels sont temporairement désactivés pour éviter toute collision opérateur."
    )


def _render_launchable_step_panel(
    step: Any,
    options: PipelineLaunchOptions,
    live_confirmed: bool,
    db_config: dict[str, str | None],
    *,
    workflow_active: bool,
    active_by_step: dict[str, list[dict[str, object]]],
    all_runs: list[dict[str, object]],
    latest_by_step: dict[str, dict[str, object]],
    dependency_diagnostic: dict[str, object] | None,
    live_guard: dict[str, object],
) -> None:
    blocked_reason = getattr(step, "blocked_reason", None)
    if blocked_reason:
        with st.expander(f"**⛔ ⚖️ DROITS / PRUDENCE — {step.num}. {resolve_step_display_name(step)}**", expanded=False):
            st.markdown(blocked_reason)
            st.markdown(f"**Tables concernées** : `{step.tables}`")
            st.caption("Aucun lancement ni aperçu de commande exécutable. Le blocage s'applique également côté service.")
            st.button("⛔ Collecte bloquée — droits / prudence", key=f"run_pipeline_step_{step.key}",
                      disabled=True, use_container_width=True)
            _render_step_result(latest_by_step.get(step.key))
        return
    from ihm.services.llm_manual_handoff import bind_manual_handoff
    options, llm_handoff = bind_manual_handoff(step.key, options, all_runs)
    if step.key == 'sync_latest_quotes':
        from ihm.services.pipeline_quote_scope import resolve_quote_scope
        try:
            options = resolve_quote_scope(options)
        except Exception as exc:
            with st.expander(f"**{step.num}. {resolve_step_display_name(step)}**", expanded=True):
                st.error(f'Préparation des quotes impossible : {exc}. Aucun appel temps réel de secours.')
                st.button('Collecte quotes indisponible',key=f'run_pipeline_step_{step.key}',disabled=True)
                _render_step_result(latest_by_step.get(step.key))
            return
    command_preview = format_command_for_display(build_pipeline_command(step.key, options))
    with st.expander(f"**{step.num}. {resolve_step_display_name(step)}**", expanded=False):
        info_col, action_col = st.columns([5, 2])

        with info_col:
            st.markdown(f"**Description** : {step.desc}")
            if step.key == 'sync_latest_quotes':
                if options.data_integrity_quotes_mode == 'historical':
                    st.info(f"Quotes SIP historiques : {options.data_integrity_quotes_from_date} → "
                            f"{options.data_integrity_quotes_to_date}. Univers : "
                            f"{options.data_integrity_quotes_symbol_source}. Aucun appel SIP temps réel.")
                else:
                    st.warning('Mode temps réel SIP explicitement sélectionné : droits Alpaca requis ; un refus 403 bloque sans fallback.')
            st.markdown(f"**Tables impactées** : `{step.tables}`")
            st.markdown(f"**Dépendances** : {step.deps}")
            if step.account_usage == "alpaca":
                st.caption(f"🏦 Cette étape utilise le compte Alpaca sélectionné : `{options.account_id or 'default'}`")
            else:
                st.caption("🌐 Cette étape est globale et n'utilise pas le sélecteur de compte Alpaca.")
            if llm_handoff is not None:
                if llm_handoff.error:
                    st.warning(llm_handoff.error)
                elif llm_handoff.manual:
                    st.caption(f"Analyse LLM explicitement renseignée : `{llm_handoff.run_id}`. "
                               "Les contrôles de date, compte, validité et consommation restent obligatoires.")
                else:
                    st.info(f"Analyse LLM préremplie automatiquement : `{llm_handoff.run_id}` — "
                            f"étape {llm_handoff.source_step} terminée le {llm_handoff.finished_at_paris} (Paris).")
                    st.caption(f"Lancement source : `{llm_handoff.source_run_id}`. "
                               "Ce préremplissage ne valide pas le risque et ne lance aucun ordre.")
            if step.key in {"sync_latest_quotes", "sync_earnings_calendar"}:
                _render_dependency_health_inline(step.key, dependency_diagnostic)
            if step.key == "execution":
                st.caption(
                    "⚖️ Contraintes d'exécution : "
                    f"compte=`{options.execution_account_type}` | swing_only=`{options.execution_swing_only}`"
                )
            if step.key == "alpha_scanner":
                _render_alpha_scanner_dependency_diagnostic(
                    dependency_diagnostic,
                    options,
                    db_config,
                    workflow_active=workflow_active,
                    active_by_step=active_by_step,
                    all_runs=all_runs,
                    latest_by_step=latest_by_step,
                )
            if step.key != "ml_predict":
                st.code(command_preview, language="powershell")

        with action_col:
            # ── Predict LIVE : sélecteur de batch + workers (au-dessus du bouton) ──
            _live_selected: str = ""
            _live_workers: int = 4
            if step.key == "ml_predict":
                _live_default_batch = ""
                try:
                    import yaml as _yaml
                    with open("config.yaml", encoding="utf-8") as _fh:
                        _raw = _yaml.safe_load(_fh) or {}
                    _live_bid_cfg = str(((_raw.get("batch_diagnostics") or {}).get("live_batch_id") or "")).strip()
                    if _live_bid_cfg:
                        _live_default_batch = _live_bid_cfg
                except Exception:
                    pass

                from ihm.services.queries import safe_query as _safe_query
                _live_batches_df = _safe_query(
                    "SELECT batch_id, comment, started_at FROM alpha_trade.model_training_batch "
                    "WHERE status = 'completed' ORDER BY started_at DESC"
                )
                _live_options: list[tuple[str, str]] = [("", "⚠️ Auto-détection")]
                if not _live_batches_df.empty:
                    for _, _row in _live_batches_df.iterrows():
                        _bid = str(_row["batch_id"])
                        from modelFactory.oracle_barrier.train import is_barrier_batch
                        if is_barrier_batch(Path("artifacts/models"), _bid):
                            continue
                        _comment = str(_row.get("comment") or "").strip()
                        _started = str(_row.get("started_at") or "")[:16]
                        _h_badge = oracle_horizon_badge(_bid)
                        _label = f"{_bid} — {_h_badge + ' — ' if _h_badge else ''}{_started}"
                        if _comment:
                            _label += f" — {_comment[:60]}"
                        _live_options.append((_bid, _label))

                if options.llm_filter_enabled:
                    # One explicit selector for both prediction and GPT; never reuse a stale LIVE choice.
                    _live_selected = options.ml_predict_batch_id or ""
                    _filter = load_filter_config()
                    st.caption(f"📦 Batch Oracle du filtre {_filter.provider_label} : `{_live_selected}`")
                    st.caption(f"{_filter.provider_label} : {'LONG / SHORT / ABSTENTION' if _filter.allow_short else 'LONG / ABSTENTION'} — "
                               f"maximum {_filter.max_selected} titres au total, PAPER uniquement. "
                               "SHORT : actions entières, autorisation broker et emprunt ETB obligatoires.")
                if not options.llm_filter_enabled:
                    from ihm.components.pipeline_batch_defaults import sync_model_default
                    sync_model_default(st.session_state, f"pipeline_ml_live_predict_batch_id_{step.key}",
                                       _live_default_batch if _live_default_batch in dict(_live_options) else "")
                    _live_selected = st.selectbox(
                        "📡 Batch LIVE",
                        options=[b for b, _ in _live_options],
                        format_func=lambda b: dict(_live_options).get(b, b),
                        key=f"pipeline_ml_live_predict_batch_id_{step.key}",
                        help="Batch ML pour les prédictions live (lancées en arrière-plan). Défaut = live_batch_id du config.yaml.",
                    )
                if _live_selected:
                    _live_comment = ""
                    try:
                        _live_c_df = _safe_query(
                            "SELECT comment FROM alpha_trade.model_training_batch WHERE batch_id = :bid LIMIT 1",
                            {"bid": _live_selected},
                        )
                        if not _live_c_df.empty:
                            _live_comment = str(_live_c_df["comment"].iloc[0] or "").strip()
                    except Exception:
                        pass
                    if _live_comment:
                        st.caption(f"📝 {_live_comment}")
                    else:
                        st.caption(f"📦 `{_live_selected}`")
                else:
                    st.caption("⚠️ Auto-détection")

                _live_workers = st.number_input(
                    "⚡ Workers",
                    min_value=1, max_value=8, value=4, step=1,
                    key=f"pipeline_ml_live_predict_workers_{step.key}",
                    help="Dates traitées en parallèle (4 = ~4× plus rapide).",
                )

                # Commande avec les options LIVE sélectionnées
                _live_overrides: dict[str, object] = {"ml_predict_max_date_workers": _live_workers}
                if _live_selected:
                    _live_overrides["ml_live_predict_batch_id"] = _live_selected
                _live_opts = replace(options, **_live_overrides)
                _live_command = build_pipeline_command(step.key, _live_opts)
                if options.llm_filter_enabled:
                    _signal_day = _live_command[_live_command.index('--trade-date') + 1]
                    st.caption(f"📅 Séance signal Oracle / {load_filter_config().provider_label} : {_signal_day} — même date pour risque et exécution ; ce n'est pas la date du fill.")
                st.code(
                    format_command_for_display(_live_command),
                    language="powershell",
                )

            execution_locked = step.key == "execution" and options.execution_mode == "live" and not live_confirmed
            state_machine_lock_reason = _pipeline_state_machine_lock_reason(step.key, latest_by_step)
            if llm_handoff is not None and llm_handoff.error:
                state_machine_lock_reason = llm_handoff.error
            if step.key == 'execution' and options.options_filter_enabled:
                from ihm.services.options_prediction_review import execution_publication_block_reason
                state_machine_lock_reason = execution_publication_block_reason(options,all_runs) or state_machine_lock_reason
            live_guard_lock_reason = (
                "Gel IHM actif : un run d'exécution live est encore en cours."
                if bool(live_guard.get("active", False))
                else None
            )
            dependency_locked_reason = (
                _alpha_scanner_dependency_block_reason(dependency_diagnostic) if step.key == "alpha_scanner" else None
            )
            active_for_step = active_by_step.get(step.key, [])
            companion_active_runs = (
                [
                    *active_by_step.get("import_news_pending_loop", []),
                    *active_by_step.get("score_sentiment_only", []),
                    *active_by_step.get("score_history_relevance_backfill_auto", []),
                    *active_by_step.get("sentiment_standard_scoring", []),
                    *active_by_step.get("sentiment_relevance_backfill", []),
                    *active_by_step.get("rebuild_daily_sentiment_features_only", []),
                    *active_by_step.get("sentiment_contextual_scoring", []),
                ]
                if step.key == "sentiment_pipeline"
                else []
            )
            if active_for_step:
                st.info(f"{len(active_for_step)} run(s) actif(s) pour cette étape.")
                for run in active_for_step:
                    run_id = str(run.get("run_id", ""))
                    st.caption(f"Actif : `{run_id}`")
                    if st.button("⏹️ Arrêter ce run", key=f"stop_step_run_{run_id}", use_container_width=True):
                        stop_pipeline_run(run_id)
                        _rerun_app()
                st.caption("Le bouton de lancement est masque tant qu'un run de cette etape est en cours.")
            else:
                run_clicked = st.button(
                    "▶️ Lancer en arrière-plan",
                    key=f"run_pipeline_step_{step.key}",
                    type="primary",
                    use_container_width=True,
                    disabled=(
                        execution_locked
                        or workflow_active
                        or dependency_locked_reason is not None
                        or state_machine_lock_reason is not None
                        or live_guard_lock_reason is not None
                        or bool(companion_active_runs)
                    ),
                    help=dependency_locked_reason,
                )
                if execution_locked:
                    st.warning("Confirmez d'abord le mode LIVE dans les paramètres ci-dessus.")
                if workflow_active:
                    st.warning("Un workflow complet est en cours : le lancement manuel des étapes est temporairement désactivé.")
                if dependency_locked_reason is not None:
                    st.error(dependency_locked_reason)
                if state_machine_lock_reason is not None:
                    st.warning(state_machine_lock_reason)
                if live_guard_lock_reason is not None:
                    st.error(live_guard_lock_reason)
                if companion_active_runs:
                    run_ids = ", ".join(f"`{run.get('run_id', '')}`" for run in companion_active_runs)
                    st.warning(
                        "Le lancement manuel du Sentiment Pipeline est temporairement désactivé : "
                        "un outil manuel/backfill sentiment est déjà actif "
                        f"({run_ids})."
                    )

                if run_clicked:
                    _launch_options = options
                    if step.key == "ml_predict":
                        _live_bid = (options.ml_predict_batch_id if options.llm_filter_enabled else
                            st.session_state.get(f"pipeline_ml_live_predict_batch_id_{step.key}", "")) or None
                        _live_w = st.session_state.get(f"pipeline_ml_live_predict_workers_{step.key}", 4)
                        _overrides: dict[str, object] = {}
                        if _live_bid:
                            _overrides["ml_live_predict_batch_id"] = _live_bid
                        _overrides["ml_predict_max_date_workers"] = int(_live_w)
                        if _overrides:
                            _launch_options = replace(options, **_overrides)
                    _launch_pipeline_step(
                        step.key,
                        f"{step.num}. {resolve_step_display_name(step)}",
                        _launch_options,
                        db_config,
                        all_runs,
                    )

            if step.key == "ml_train":
                st.divider()
                _render_ml_train_scope_block(
                    options,
                    workflow_active=workflow_active,
                    active_for_step=active_for_step,
                    db_config=db_config,
                    all_runs=all_runs,
                )
            if step.key == "ml_predict":
                st.divider()
                _render_ml_predict_scope_block(
                    options,
                    workflow_active=workflow_active,
                    active_for_step=active_for_step,
                    db_config=db_config,
                    all_runs=all_runs,
                )

            if step.key in {"ml_train", "ml_predict"}:
                st.divider()
                _render_ml_inspection_link(step.key)

        if step.key in {"sync_latest_quotes", "sync_earnings_calendar"}:
            _render_period_sync_block(
                step.key,
                options,
                workflow_active=workflow_active,
                active_for_step=active_for_step,
                db_config=db_config,
                all_runs=all_runs,
            )

        if step.key == "publish_tradable_universe":
            _render_tradable_universe_publish_block(
                options,
                workflow_active=workflow_active,
                active_for_step=active_for_step,
                db_config=db_config,
                all_runs=all_runs,
            )

        _render_step_result(latest_by_step.get(step.key))

        if step.key == 'ml_predict':
            st.divider()
            from ihm.components.oracle_path_directional_review import render as render_path_directions
            if render_path_directions(options):
                pass
            elif options.options_filter_enabled:
                _render_options_filter_review(options, all_runs)
            else:
                _render_ml_predict_review(options)
        elif step.key == 'risk_management':
            st.divider()
            _render_risk_prediction_review(options, all_runs)


@st.fragment(run_every="2s")
def _render_step_panels(
    options: PipelineLaunchOptions,
    live_confirmed: bool,
    db_config: dict[str, str | None],
    live_guard: dict[str, object],
) -> None:
    active_runs, all_runs, latest_by_step, workflow_active, active_by_step = _build_pipeline_run_context()
    dependency_diagnostic = get_alpha_scanner_dependency_diagnostic()

    auxiliary_steps = get_pipeline_auxiliary_steps()
    if auxiliary_steps:
        st.subheader("🧱 Bootstrap / maintenance Data Integrity")
        st.caption(
            "Ces entrées correspondent aux scripts supplémentaires du module `dataIntegrityEngine`. "
            "Elles ne font pas partie du workflow quotidien 1 → 14, mais elles sont pilotables depuis l'IHM avec leurs options réelles pour les remises à plat, réinitialisations ou rafraîchissements ciblés."
        )
        for step in auxiliary_steps:
            _render_launchable_step_panel(
                step,
                options,
                live_confirmed,
                db_config,
                workflow_active=workflow_active,
                active_by_step=active_by_step,
                all_runs=all_runs,
                latest_by_step=latest_by_step,
                dependency_diagnostic=dependency_diagnostic,
                live_guard=live_guard,
            )

    st.subheader("🪜 Étapes pilotables — cœur quotidien 1 → 12 + options 13/14")
    st.caption(
        "Les étapes 1 à 12 constituent le workflow quotidien principal. "
        "Les étapes 13 et 14 sont des extensions post-exécution, pilotables séparément et non incluses par défaut dans le lancement workflow."
    )
    for step in get_pipeline_steps():
        _render_launchable_step_panel(
            step,
            options,
            live_confirmed,
            db_config,
            workflow_active=workflow_active,
            active_by_step=active_by_step,
            all_runs=all_runs,
            latest_by_step=latest_by_step,
            dependency_diagnostic=dependency_diagnostic,
            live_guard=live_guard,
        )
        if step.key == "execution":
            _render_watcher_handoff_panel(options)


def render() -> None:
    st.header("🔄 Pipeline Quotidien")
    st.caption("Ordre d'exécution strict — chaque étape dépend de la précédente.")
    market = select_market("pipeline")
    if market == "FR_EQ":
        from ihm.services.fr_research_market import render_fr_research_view
        render_fr_research_view("pipeline")
        return
    if market == "CN_A":
        render_cn_research_view("pipeline")
        return

    from ihm.components.pipeline_batch_defaults import MODE_KEY, render as render_batch_defaults
    use_batch_defaults = st.checkbox(
        'Utiliser la configuration du batch us_pipeline', value=True, key=MODE_KEY,
        help='Valeurs par défaut du batch quotidien, avec filtre GPT manuel facultatif. Décochez pour les autres réglages et étapes personnalisés.')
    if use_batch_defaults:
        active_runs, _ = _merge_runs()
        shared_options = render_batch_defaults(db_config=get_runtime_db_config(), active_runs=active_runs)
        _render_runtime_center()
        if shared_options is not None:
            from ihm.components.pipeline_unlock import render_pipeline_unlock
            _, unlock_records, _, _, _ = _build_pipeline_run_context()
            render_pipeline_unlock(get_sqlalchemy_engine, shared_options, unlock_records)
        render_pending_local_symbol_bars_dialog()
        return

    from common.q051_paper import settings as q051_settings
    active_paper = q051_settings()
    if active_paper['enabled']:
        from common.q051_paper import reference
        strategy = reference(active_paper['profile_id'])
        if strategy.get('pilot'):
            st.caption('Pilote virtuel commun aux comptes PAPER. Reclassement par espérance puis risque T3, '
                       '5 positions maximum et plafond de 20 % par titre avant validation GPT éventuelle.')
            if strategy['pilot']['sizing'] == 'P2-P4':
                st.caption('P2 brut combine à parts égales les rangs T3 et P2 et module les montants P1-A de ±20 % '
                           'dans la limite du poids du pilote.')
            if strategy['pilot']['sizing'] in ('P4', 'P2-P4'):
                st.caption('P4 divise le montant du nouvel achat par deux si le score LONG et le rang Oracle '
                           'se dégradent depuis la dernière sélection B du titre dans les cinq séances précédentes.')
        st.info(f'Batch us_pipeline : {strategy["reference"]} activé en PAPER — '
                f'TOP10 % Oracle H10 → jusqu’à {strategy["selection"]["long_top_n"]} LONG per-symbol, SL5 %, sortie open11. '
                f'Anti-SL : {"activé" if strategy["selection"].get("apply_anti_sl", True) else "désactivé"}. '
                f'Entrées : {active_paper["entry_time_in_force"].upper()} '
                f'({"valables pendant la séance J+1" if active_paper["entry_time_in_force"]=="day" else "enchère d’ouverture uniquement"}). '
                f'Sorties H10 : {active_paper["exit_time_in_force"].upper()}. '
                'Les lancements manuels ci-dessous gardent leurs propres réglages.')

    options, live_confirmed = _build_launch_options()
    from ihm.services.pipeline_runner import path_directional_options
    raw_options=options
    options=path_directional_options(options)
    if options is not raw_options:
        st.info('Bundle parcours sélectionné : TOP Oracle → TOP LONG par titre → risque → Winner. '
                'Les sélections options/GPT sont ignorées pour ce batch ; aucun cumul de filtres.')
    with st.expander(f'🌐 Audit des sélections {load_filter_config().provider_label} — {load_filter_config().mode_label} — PAPER'):
        _llm_audit_id = st.text_input('Identifiant analyse à consulter',
            value=options.llm_filter_run_id or '', key='llm_directional_audit_id')
        if st.button('Consulter la sélection et les motifs', key='llm_directional_audit_load',
                     disabled=not bool(_llm_audit_id.strip())):
            try:
                from service.llm_directional.report import report as _llm_report
                _llm_audit = _llm_report(get_sqlalchemy_engine(), _llm_audit_id.strip())
                st.caption(f"{_llm_audit['status']} · {_llm_audit['trade_date']} · batch {_llm_audit['batch_id']}")
                st.caption(f"Fournisseur archivé : {_llm_audit['provider_label']} / {_llm_audit['analysis_model']} ; "
                           + (f"Web {_llm_audit['web_provider']} / {_llm_audit['web_model']}" if _llm_audit['web_model'] else 'Sans recherche Web'))
                st.warning(_llm_audit['warning'])
                st.dataframe(_llm_audit['candidates'], use_container_width=True)
                st.json(_llm_audit['configuration'])
                if _llm_audit['evaluations']:
                    st.caption('Rendements bruts ajustés : sans portefeuille, frais ou preuve de profitabilité.')
                    st.dataframe(_llm_audit['evaluations'], use_container_width=True)
                if _llm_audit['error']:
                    st.error(_llm_audit['error'])
            except Exception:
                st.error('Analyse indisponible : vérifier le run_id, la migration 0093 et la connexion US.')
    _render_execution_mode_banner(options)
    live_guard = get_execution_live_guard(account_id=str(options.account_id or "").strip() or None)
    _render_live_execution_freeze_banner(live_guard)
    db_config = get_runtime_db_config()

    _render_workflow_launcher(options, live_confirmed, db_config)
    _render_runtime_center()
    from ihm.components.pipeline_unlock import render_pipeline_unlock
    _, unlock_records, _, _, _ = _build_pipeline_run_context()
    render_pipeline_unlock(get_sqlalchemy_engine, options, unlock_records)
    _render_step_panels(options, live_confirmed, db_config, live_guard)
    # Keep the dialog independent from the 2-second polling fragment: its
    # period widgets must remain registered after each pipeline refresh.
    render_pending_local_symbol_bars_dialog()

    _, all_runs, latest_by_step, workflow_active, active_by_step = _build_pipeline_run_context()
    _render_import_news_panel(
        options,
        db_config,
        workflow_active=workflow_active,
        active_by_step=active_by_step,
        all_runs=all_runs,
        latest_by_step=latest_by_step,
    )


run_page_if_standalone(__name__, render)
