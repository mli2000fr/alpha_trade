"""modelFactory/cli.py — CLI pour le module Model Factory."""
from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
import threading
from dataclasses import asdict, replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

from common.utils import configure_root_logging
from common.universe_files import list_universe_file_sources, validate_symbol_source
from core.run_summary import attach_schema_version
from database.connection import get_sqlalchemy_engine
from modelFactory.data_loader import (
    load_available_trading_dates,
    load_historical_prediction_scopes_from_scores_history,
)
from modelFactory.features import get_feature_columns
from modelFactory.config import (
    BaselineConfig,
    CalibrationConfig,
    ChampionSelectionConfig,
    DataConfig,
    DEFAULT_PATIENCE,
    GlobalModelConfig,
    ModelConfig,
    ReproducibilityConfig,
    ThresholdOptimizationConfig,
    TargetOptimizationConfig,
    TrainingConfig,
    WalkForwardConfig,
    load_oracle_barrier_config,
    load_oracle_path_horizon,
    OracleBarrierConfig,
)
from modelFactory.reproducibility import apply_reproducibility
from modelFactory.runtime_status import increment_runtime_counter, reset_runtime_status, snapshot_runtime_status, update_runtime_status
from modelFactory.feature_profiles import (
    DIRECTIONAL_TARGET_DOWN_THRESHOLD,
    DIRECTIONAL_TARGET_HORIZON,
    DIRECTIONAL_TARGET_UP_THRESHOLD,
)


def _safe_print(message: object) -> None:
    """Affiche un message CLI, y compris sur une console Windows non UTF-8."""
    try:
        print(message)
    except UnicodeEncodeError:
        encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(str(message).encode(encoding, errors="replace").decode(encoding))


def enforce_directional_bundle_target_options(opts: argparse.Namespace) -> argparse.Namespace:
    """Impose le contrat H20 aux directions, sans écraser l'horizon Oracle."""
    if not getattr(opts, "directional_feature_profiles", False):
        return opts
    opts.target_mode = "ternary"
    opts.num_classes = 3
    opts.label_method = "fixed_horizon"
    opts.forecast_horizon = DIRECTIONAL_TARGET_HORIZON
    opts.forecast_horizons = None
    opts.target_up_threshold = DIRECTIONAL_TARGET_UP_THRESHOLD
    opts.target_down_threshold = DIRECTIONAL_TARGET_DOWN_THRESHOLD
    opts.target_skip_vol_scaling = False
    opts.target_excess_vs_spy = False
    opts.target_intra_sector_rank = False
    opts.target_ternary_intra_sector = False
    opts.optimize_target = False
    return opts


def _resolve_synth_best_h(opts, batch_id: str | None) -> int:
    """Résout l'horizon de synthèse des probas per-sector (cascade rank).

    Priorité :
      1. Flag CLI explicite (--synth-best-h) si fourni
      2. config.yaml batch_diagnostics.live_horizon (gel production)
      3. best_horizon du batch (metadata, calculé à l'entraînement)
      4. 10 (défaut historique)

    NB : cet horizon détermine la colonne global_rank_{H} qui fige
    `predicted_side` (long/short/flat) dans model_predictions pour le LIVE.
    Pour B25, la config gèle H20 (live_horizon: 20) même si la metadata
    stocke best_horizon=10.
    """
    # 1. Flag CLI explicite
    if opts is not None and getattr(opts, "synth_best_h", None) is not None:
        try:
            return int(opts.synth_best_h)
        except (TypeError, ValueError):
            pass
    # 2. config.yaml batch_diagnostics.live_horizon
    try:
        from common.config_loader import load_config as _load_cfg_sh
        _cfg_sh = _load_cfg_sh() or {}
        _live_h = (_cfg_sh.get("batch_diagnostics") or {}).get("live_horizon")
        if _live_h not in (None, "", 0):
            return int(_live_h)
    except Exception:
        pass
    # 3. best_horizon du batch (metadata)
    if batch_id:
        try:
            from modelFactory.predictor import _load_best_horizon_for_batch as _bhb
            _bh = _bhb(batch_id, engine=None)
            if _bh is not None:
                return int(_bh)
        except Exception:
            pass
    # 4. défaut
    return 10


def _load_live_dip_config() -> dict | None:
    """Config DIP LIVE (clés prod_*) depuis config.yaml → persistent_dip_filter_long.

    Le filtre DIP est appliqué à la PERSISTANCE des prédictions (synthèse Global
    Rank) pour que ``run_execution`` (live) ne voie que les longs passant
    persistance + dip. None si désactivé ou config illisible.
    """
    try:
        from selector.dip_filter import load_dip_filter_config
        cfg = load_dip_filter_config("prod")
        if bool(cfg.get("enabled", False)):
            return cfg
        return None
    except Exception:
        LOGGER.exception("_load_live_dip_config: config indisponible — DIP live désactivé")
        return None


LOGGER = logging.getLogger(__name__)
RUN_SUMMARY_PREFIX = "::alpha_trade_run_summary::"
ML_MODES = ("rebuild-all", "rebuild-missing", "refresh-stale")


class PredictionPersistenceError(RuntimeError):
    """Une prédiction obligatoire a été calculée mais non persistée."""


def _persist_predictions_with_policy(
    engine,
    chunk: pd.DataFrame,
    *,
    insert_fn,
    operation: str,
    prediction_date: date | None = None,
    required: bool = False,
) -> None:
    """Persiste un lot ; un bundle directionnel utilise ``required=True``."""
    if chunk.empty:
        return
    try:
        insert_fn(engine, chunk)
        if prediction_date is not None:
            LOGGER.info(
                "predict persistence persisted date=%s rows=%d operation=%s",
                prediction_date.isoformat(),
                len(chunk),
                operation,
            )
    except Exception as exc:  # noqa: BLE001
        increment_runtime_counter("prediction_db_issue_count", 1)
        update_runtime_status(
            last_db_issue_operation=operation,
            last_db_issue_reason=f"prediction_persist_failed:{type(exc).__name__}",
        )
        if required:
            LOGGER.error(
                "predict REQUIRED persistence failed rows=%d operation=%s error=%s",
                len(chunk), operation, exc,
            )
            raise PredictionPersistenceError(
                f"required_prediction_persistence_failed:{operation}:{type(exc).__name__}:{exc}"
            ) from exc
        LOGGER.warning(
            "predict batch persistence degraded rows=%d operation=%s error=%s",
            len(chunk), operation, exc,
        )


def _directional_bundle_prediction_coverage(
    engine,
    batch_id: str,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
) -> tuple[int, int]:
    """Compte les lignes/dates directionnelles persistées pour un batch."""
    from sqlalchemy import text

    filters = [
        "mtr.batch_id = :batch_id",
        "mp.model_role = 'directional_bundle'",
        "mp.direction_long_run_id IS NOT NULL",
        "mp.direction_short_run_id IS NOT NULL",
    ]
    params: dict[str, object] = {"batch_id": str(batch_id)}
    if start_date is not None:
        filters.append("mp.prediction_date >= :start_date")
        params["start_date"] = start_date
    if end_date is not None:
        filters.append("mp.prediction_date <= :end_date")
        params["end_date"] = end_date
    query = text(
        "SELECT COUNT(*) AS rows_n, COUNT(DISTINCT mp.prediction_date) AS dates_n "
        "FROM model_predictions mp "
        "JOIN model_training_run mtr ON mtr.run_id = mp.direction_long_run_id "
        f"WHERE {' AND '.join(filters)}"
    )
    with engine.connect() as connection:
        row = connection.execute(query, params).one()
    return int(row[0] or 0), int(row[1] or 0)


def _require_directional_bundle_predictions(
    engine,
    batch_id: str,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    expected_dates: int = 1,
) -> tuple[int, int]:
    """Échoue explicitement si un bundle ne possède pas sa sortie LONG/SHORT."""
    rows_n, dates_n = _directional_bundle_prediction_coverage(
        engine,
        batch_id,
        start_date=start_date,
        end_date=end_date,
    )
    if rows_n <= 0 or dates_n < max(1, int(expected_dates)):
        raise PredictionPersistenceError(
            "directional_bundle_predictions_missing:"
            f"batch={batch_id}:rows={rows_n}:dates={dates_n}:"
            f"expected_dates={max(1, int(expected_dates))}"
        )
    LOGGER.info(
        "predict bundle persistence verified batch=%s rows=%d dates=%d",
        batch_id,
        rows_n,
        dates_n,
    )
    return rows_n, dates_n
SYMBOL_SOURCES = (
    "tradable-universe",
    "stock-bars-daily",
    "ticket-recherche",
    *list_universe_file_sources(),
)
_NATIVE_SYMBOL_SOURCES = ("tradable-universe", "stock-bars-daily", "ticket-recherche")


def _parse_symbol_source_arg(value: str) -> str:
    """Accepte les sources natives et les fichiers d'univers (nom ou chemin sous config/)."""
    try:
        return validate_symbol_source(value, _NATIVE_SYMBOL_SOURCES)
    except (ValueError, FileNotFoundError, OSError) as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc

DEFAULT_HEARTBEAT_INTERVAL_SECONDS = 60.0
_REPORT_DIR = Path("artifacts/rapport_ml")


def _generate_and_save_batch_report(engine: Engine, batch_id: str) -> None:
    """Génère et sauvegarde le rapport Markdown du batch dans artifacts/rapport_ml/."""
    from modelFactory.report import generate_batch_report

    try:
        _REPORT_DIR.mkdir(parents=True, exist_ok=True)
        md_content = generate_batch_report(engine, batch_id)
        safe_name = batch_id.replace("/", "_").replace("\\", "_")[:100]
        report_path = _REPORT_DIR / f"{safe_name}.md"
        report_path.write_text(md_content, encoding="utf-8")
        LOGGER.info("Rapport batch sauvegardé : %s", report_path)

        # ── Archivage persistant des logs d'entraînement du batch ──
        # log/model_factory.log est purgé par rotation (maxBytes/backupCount) ;
        # on persiste les lignes du batch dans artifacts/rapport_ml/<batch_id>.log
        # pour garder l'historique indéfiniment.
        try:
            from modelFactory.batch_logs import persist_batch_log
            persist_batch_log(batch_id)
        except Exception as _log_exc:
            LOGGER.warning("Échec archivage logs batch %s : %s", batch_id, _log_exc)
    except Exception as exc:
        LOGGER.warning("Échec génération rapport batch %s : %s", batch_id, exc)


def _resolve_predict_batch_id(artifacts_dir: Path, *, historical: bool = True) -> str | None:
    """Détermine le batch_id pour le mode predict.

    Ordre de priorité :
    1. Dossier explicitement nommé ``model-factory-xxx``
    2. ``config.yaml`` → backtest_batch_id (historique) / live_batch_id (quotidien)
    3. None si indéterminable
    """
    if artifacts_dir.name.startswith("model-factory-"):
        return artifacts_dir.name
    # Auto-détection uniquement dans le contexte demandé.
    try:
        import yaml as _yaml
        with open("config.yaml", encoding="utf-8") as _fh:
            _raw = _yaml.safe_load(_fh) or {}
        _bd = _raw.get("batch_diagnostics") or {}
        _key = "backtest_batch_id" if historical else "live_batch_id"
        _bid = str(_bd.get(_key) or "").strip()
        if _bid:
            return _bid
    except Exception:
        pass

    return None


def _require_live_global_ranks(results: dict[str, int], *, day: str, batch_id: str) -> None:
    """Never synthesize stale historical rows after a failed/empty current prediction."""
    if results.get(day, 0) <= 0:
        raise RuntimeError(
            f"Aucun classement Global Ranking produit pour {day}, batch={batch_id}. "
            "Vérifiez le dossier des artefacts, les modèles et l'univers PIT dans les logs. "
            "Synthèse et étapes risque/exécution non autorisées pour ce run."
        )


def _require_live_synthesis(result: dict, *, day: str, batch_id: str) -> None:
    if result.get("status") != "completed" or int(result.get("inserted") or 0) <= 0:
        raise RuntimeError(f"Synthèse Global Ranking vide/échouée : batch={batch_id}, date={day}, résultat={result}")


def _resolve_last_bar_date(engine) -> date | None:
    """Dernière barre daily disponible selon la préférence commune US."""
    try:
        from sqlalchemy import text
        from common.daily_bar_sources import daily_source_filter
        source_filter, source_params = daily_source_filter()

        with engine.connect() as conn:
            row = conn.execute(
                text("SELECT MAX(`date`) FROM stock_bars_daily WHERE 1=1 "+source_filter), source_params
            ).fetchone()
        return row[0] if row and row[0] else None
    except Exception:
        LOGGER.warning("_resolve_last_bar_date: impossible de lire stock_bars_daily", exc_info=True)
        return None


def _load_synth_frame_for_range(engine, batch_id: str, dates) -> "pd.DataFrame":
    """Charge les lignes du run synthétique d'un batch sur une plage (summary/drift)."""
    import pandas as pd
    from sqlalchemy import text

    if not batch_id or not dates:
        return pd.DataFrame(
            columns=["symbol", "prediction_date", "predicted_proba", "predicted_class", "run_id"]
        )
    run_id = f"{batch_id}_globalrank_synth"
    min_d, max_d = min(dates), max(dates)
    try:
        with engine.connect() as conn:
            return pd.read_sql(
                text(
                    "SELECT symbol, prediction_date, predicted_proba, predicted_class, run_id "
                    "FROM model_predictions WHERE run_id = :rid "
                    "AND prediction_date BETWEEN :s AND :e "
                    "ORDER BY prediction_date, symbol"
                ),
                conn,
                params={"rid": run_id, "s": min_d, "e": max_d},
                parse_dates=["prediction_date"],
            )
    except Exception:
        LOGGER.warning("_load_synth_frame_for_range: lecture impossible pour %s", run_id, exc_info=True)
        return pd.DataFrame(
            columns=["symbol", "prediction_date", "predicted_proba", "predicted_class", "run_id"]
        )


def _build_training_batch_command(raw_args: list[str]) -> tuple[str, str]:
    argv = ["python", "-m", "modelFactory", *raw_args]
    return subprocess.list2cmdline(argv), json.dumps(raw_args, ensure_ascii=False)


def _build_training_batch_metadata(opts: argparse.Namespace, cfg: TrainingConfig) -> str:
    feature_columns = get_feature_columns(
        include_sentiment=cfg.data.include_sentiment_features,
        feature_set=cfg.data.feature_set,
        include_cross_sectional=cfg.data.enable_cross_sectional_features,
        include_screener_scores=cfg.data.include_screener_scores,
        include_short_score=cfg.data.include_short_score_features,
        include_macro_vix=cfg.data.include_macro_vix_features,
        include_macro_vxn=cfg.data.include_macro_vxn_features,
        include_macro_vix3m=cfg.data.include_macro_vix3m_features,
        include_macro_move=cfg.data.include_macro_move_features,
        include_global_stacking=cfg.global_model.stacking_enabled,
        include_fundamentals=cfg.data.include_fundamentals_features,
        include_factors=cfg.data.include_factors_features,
        include_macro_regime=cfg.data.include_macro_regime_features,
        include_score_components=cfg.data.include_score_components,
        include_volume_features=(cfg.data.include_volume_features and cfg.data.feature_whitelist_enabled),
        feature_whitelist_enabled=cfg.data.feature_whitelist_enabled,
        feature_whitelist=cfg.data.feature_whitelist,
    )
    from common.run_market_scope import resolve_run_market_scope

    market_scope = resolve_run_market_scope(opts.market_code)
    return json.dumps(
        {
            "market_context": market_scope.as_manifest(),
            "cli_options": vars(opts),
            "training_config": asdict(cfg),
            "feature_columns": feature_columns,
        },
        default=str,
        ensure_ascii=False,
        sort_keys=True,
    )


def _parse_selector_signal_modes_arg(values: list[str] | None) -> tuple[str, ...]:
    normalized: list[str] = []
    seen: set[str] = set()
    for raw_value in values or []:
        for part in str(raw_value).split(","):
            value = part.strip().lower()
            if not value or value in seen:
                continue
            seen.add(value)
            normalized.append(value)
    return tuple(normalized)


def _parse_iso_date_arg(value: str) -> date:
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Date attendue au format YYYY-MM-DD.") from exc


class _LiveRunSummaryEmitter:
    def __init__(
        self,
        *,
        run_id: str,
        mode: str,
        heartbeat_interval_seconds: float,
        watchdog_timeout_seconds: int,
        debug_train: bool,
    ) -> None:
        self.run_id = run_id
        self.mode = mode
        self.heartbeat_interval_seconds = max(float(heartbeat_interval_seconds), 0.0)
        self.watchdog_timeout_seconds = max(int(watchdog_timeout_seconds), 0)
        self.debug_train = bool(debug_train)
        self.started_at = datetime.now(timezone.utc).replace(tzinfo=None)
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def __enter__(self) -> "_LiveRunSummaryEmitter":
        if self.heartbeat_interval_seconds > 0:
            self.emit_now()  # type: ignore[no-untyped-call]
            self._thread = threading.Thread(target=self._run, daemon=True, name=f"ml-heartbeat-{self.run_id}")
            self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=max(self.heartbeat_interval_seconds, 1.0))

    def _run(self) -> None:
        while not self._stop_event.wait(self.heartbeat_interval_seconds):
            self.emit_now()

    def emit_now(self) -> None:
        heartbeat_count = increment_runtime_counter("heartbeat_count", 1)
        heartbeat_dt = datetime.now(timezone.utc).replace(tzinfo=None)
        runtime_status = update_runtime_status(last_heartbeat_at=heartbeat_dt.isoformat(timespec="seconds"), heartbeat_count=heartbeat_count)
        payload = {
            "run_id": self.run_id,
            "mode": self.mode,
            "started_at": self.started_at.isoformat(timespec="seconds"),
            "heartbeat_interval_seconds": self.heartbeat_interval_seconds,
            "watchdog_timeout_seconds": self.watchdog_timeout_seconds,
            "last_heartbeat_at": heartbeat_dt.isoformat(timespec="seconds"),
            "heartbeat_count": heartbeat_count,
            "debug_train_enabled": self.debug_train,
            "progress_live": True,
            "progress_label": str(runtime_status.get("progress_label") or "🧠 Progression ML Train"),
            "progress_total": int(runtime_status.get("progress_total", runtime_status.get("symbols_total", 0)) or 0),
            "progress_current": int(runtime_status.get("progress_current", 0) or 0),
            "progress_item": runtime_status.get("progress_item"),
            "current_symbol": runtime_status.get("current_symbol"),
            "current_symbol_index": int(runtime_status.get("current_symbol_index", 0) or 0),
            "current_symbol_total": int(runtime_status.get("current_symbol_total", runtime_status.get("symbols_total", 0)) or 0),
            "symbols_total": int(runtime_status.get("symbols_total", 0) or 0),
            "symbols_completed": int(runtime_status.get("symbols_completed", 0) or 0),
            "symbols_skipped": int(runtime_status.get("symbols_skipped", 0) or 0),
            "symbols_failed": int(runtime_status.get("symbols_failed", 0) or 0),
            "current_phase": runtime_status.get("current_phase"),
            "phase_detail": runtime_status.get("phase_detail"),
            "current_epoch": runtime_status.get("current_epoch"),
            "total_epochs": runtime_status.get("total_epochs"),
            "current_split_index": runtime_status.get("current_split_index"),
        }
        _emit_run_summary(payload)


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Model Factory — LSTM per-symbol training & prediction")
    p.add_argument("--mode", choices=["train", "predict"], required=True, help="train ou predict")
    p.add_argument(
        "--market-code",
        choices=["US_EQ", "CN_A", "CN_BJ"],
        default="US_EQ",
        help="Marché canonique du batch et de ses artefacts (défaut: US_EQ).",
    )
    p.add_argument("--symbols", nargs="*", default=None, help="Liste explicite de symboles")
    p.add_argument(
        "--symbol-source",
        type=_parse_symbol_source_arg,
        default="tradable-universe",
        help=(
            "Source nominale quand --symbols n'est pas fourni (source native, ou "
            "fichier d'univers par nom dans config/univers ou par chemin sous config/)."
        ),
    )
    p.add_argument(
        "--universe-date",
        type=_parse_iso_date_arg,
        default=None,
        help="Date PIT de l'univers tradable (défaut: training-end-date ou date du jour)",
    )
    p.add_argument(
        "--start-symbol",
        type=str,
        default=None,
        help=(
            "Si renseigné, l'entraînement commence au premier symbole alphabétiquement supérieur ou égal à cette valeur. "
            "Exemple : HGI démarre à HGI et ignore les symboles précédents."
        ),
    )
    p.add_argument("--max-workers", type=int, default=4)
    p.add_argument("--predict-max-date-workers", type=int, default=4,
                   help="Nombre de dates traitées en parallèle lors du predict historique (défaut: 4)")
    p.add_argument(
        "--oracle-shadow",
        action="store_true",
        help=(
            "P0h : autorise un Oracle à univers PIT dynamique uniquement en shadow. "
            "Écrit des artefacts séparés, jamais oracle_extreme_predictions/model_predictions."
        ),
    )
    p.add_argument("--max-epochs", type=int, default=50)
    p.add_argument("--patience", type=int, default=DEFAULT_PATIENCE,
                   help="Patience pour l'early stopping du LSTM (epochs sans amélioration).")
    p.add_argument("--sequence-length", type=int, default=60)
    p.add_argument("--forecast-horizon", type=int, default=10)
    p.add_argument(
        "--forecast-horizons",
        type=str,
        default=None,
        help="Horizons multiples séparés par des virgules (ex: 3,5,10,15,20). "
             "Si renseigné, --forecast-horizon est ignoré et chaque horizon "
             "produit un modèle indépendant.",
    )
    p.add_argument(
        "--training-start-date",
        type=_parse_iso_date_arg,
        default=date(2020, 1, 1),
        help="Date minimale d'historique utilisée au training (format YYYY-MM-DD)",
    )
    p.add_argument(
        "--training-end-date",
        type=_parse_iso_date_arg,
        default=None,
        help="Date maximale incluse du training / backfill de prédictions historiques (format YYYY-MM-DD)",
    )
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--hidden-size", type=int, default=128)
    p.add_argument("--num-classes", type=int, default=2,
                   help="Nombre de classes : 2=binaire, 3=ternaire long/flat/short")
    p.add_argument("--ternary-weight-short", type=float, default=1.0,
                   help="Poids de la classe short dans la loss ternaire (défaut: 1.0)")
    p.add_argument("--ternary-weight-flat", type=float, default=1.5,
                   help="Poids de la classe flat dans la loss ternaire (défaut: 1.5)")
    p.add_argument("--ternary-weight-long", type=float, default=1.0,
                   help="Poids de la classe long dans la loss ternaire (défaut: 1.0)")
    p.add_argument("--ternary-threshold-short", type=float, default=0.45,
                   help="Seuil minimum de p_short pour autoriser un signal short (défaut: 0.45)")
    p.add_argument("--ternary-threshold-long", type=float, default=0.45,
                   help="Seuil minimum de p_long pour autoriser un signal long (défaut: 0.45)")
    p.add_argument("--ternary-top2-margin", type=float, default=0.05,
                   help="Marge minimale entre la 1ère et 2ème proba pour éviter une décision ambiguë (défaut: 0.05)")
    p.add_argument("--artifacts-dir", type=str, default="artifacts/models")
    p.add_argument(
        "--batch-id",
        type=str,
        default=None,
        help=(
            "Identifiant explicite du batch ML à utiliser en mode predict. "
            "Prioritaire sur batch_diagnostics.backtest_batch_id et sur le nom "
            "du dossier artifacts-dir. Permet le dispatch automatique "
            "per-symbol (predict_batch) vs per-sector (global ranks + synthèse)."
        ),
    )
    p.add_argument(
        "--synth-best-h",
        type=int,
        default=10,
        help="Horizon du rang global utilisé pour synthétiser les probas des batches per-sector (défaut: 10).",
    )
    p.add_argument("--include-sentiment", action="store_true", default=False,
                   help="Inclure les features sentiment (ticker_daily_sentiment_features) dans le modèle")
    p.add_argument("--include-screener-scores",
                   dest="include_screener_scores", action="store_true", default=False,
                   help="Inclure les scores du screener PIT-safe (trend, VCP, final_score, etc.) comme features ML")
    p.add_argument("--include-short-score", action="store_true", default=False,
                   help="Inclure le score baissier composite (short_score) comme feature ML independante")
    p.add_argument("--include-macro-vix", action="store_true", default=False,
                   help="Inclure les features VIX/VIX9D (volatilité implicite S&P 500) dans le modèle")
    p.add_argument("--include-macro-vxn", action="store_true", default=False,
                   help="Inclure les features VXN (volatilité implicite NASDAQ-100) dans le modèle")
    p.add_argument("--include-macro-vix3m", action="store_true", default=False,
                   help="Inclure les features VIX3M + ratio term structure (contango/backwardation) dans le modèle")
    p.add_argument("--include-macro-move", action="store_true", default=False,
                   help="Inclure les features MOVE (volatilité obligataire ICE BofA) dans le modèle")
    p.add_argument("--include-fundamentals", action="store_true", default=False,
                   help="Inclure les features fondamentales EODHD (PE, ROE, marges, croissance) — per-symbol, per-sector et Global Ranking (exclu du Global Model cross-symbol)")
    p.add_argument("--include-score-components", action="store_true", default=True,
                   help="Inclure les composants de score de stock_scores_history (sentiment_net_agg, company_idio_score, macro_regime_score...) comme features. Actif par défaut sur per-sector + global, ignoré sur per-symbol.")
    p.add_argument("--no-include-score-components", dest="include_score_components", action="store_false",
                   help="Désactiver l'inclusion des composants de score.")
    p.add_argument("--include-factors", action="store_true", default=False,
                   help="Inclure les expositions factorielles CAPM (beta, alpha, R² via rolling 252j)")
    p.add_argument("--include-volume-features", action="store_true", default=False,
                   help="P3-5 : inclure le profil volume/liquidité (10 features : dollar volume, Amihud, OBV, skew...)")
    p.add_argument("--include-macro-regime", action="store_true", default=False,
                   help="Inclure les indicateurs de régime macro (SPY_SMA_200_slope + VIX_zscore)")
    p.add_argument("--feature-whitelist-enabled", action="store_true", default=False,
                   help="S7 : activer la feature whitelist per-symbol (seules les features listées par --feature-whitelist sont utilisées comme X). Opt-in, désactivé par défaut (comportement legacy inchangé).")
    p.add_argument("--feature-whitelist", type=str, default="",
                   help="S7 : liste de features séparées par des virgules à utiliser comme X (ex. \"momentum_20,momentum_60,selector_short_score\"). Vide = legacy. Ignoré si --feature-whitelist-enabled absent.")
    p.add_argument("--no-force-v1-lstm", dest="force_v1_lstm", action="store_false", default=True,
                   help="S7 : NE PAS forcer feature_set=v1 pour le LSTM per-symbol (utilise le feature_set demandé, ex. expert). Opt-in ; par défaut le LSTM force v1 (comportement prod inchangé).")
    p.add_argument("--directional-feature-profiles", action="store_true", default=False,
                   help="Entraîne dans un même batch les branches Per-Symbol LONG et SHORT avec deux profils JSON, plus l'Oracle Extreme global.")
    p.add_argument("--oracle-feature-profile", type=str, default="oracle.json",
                   help="Nom du profil JSON présent dans config/features/oracle (défaut: oracle.json).")
    p.add_argument("--standalone-oracle-feature-profile", type=str, default=None,
                   help="Profil JSON Oracle hors bundle. Absent = features dynamiques pilotées par les options include-*.")
    p.add_argument("--oracle-universe-mode", choices=["static_bars", "pit_dynamic_bars"],
                   default="static_bars",
                   help="Univers des labels Oracle: statique legacy ou admission quotidienne PIT bar-only P0b (Oracle-only).")
    p.add_argument("--oracle-horizon", type=int, default=None,
                   help="Horizon propre à l'Oracle Extreme en séances (défaut entraînement: 20; prédiction: lu depuis l'artefact). N'affecte pas les branches Per-Symbol.")
    p.add_argument("--long-feature-profile", type=str, default="long.json",
                   help="Nom du profil JSON présent dans config/features/long (défaut: long.json).")
    p.add_argument("--short-feature-profile", type=str, default="short.json",
                   help="Nom du profil JSON présent dans config/features/short (défaut: short.json).")
    p.add_argument("--target-skip-vol-scaling", action="store_true", default=False,
                   help="T1 experiment: désactiver le vol-scaling dans la target regression (target = future_return brut)")
    p.add_argument("--target-excess-vs-spy", action="store_true", default=False,
                   help="P0-7: target = (future_return - spy_return) / vol20 — centre la distribution pour équilibrer long/short")
    p.add_argument("--target-intra-sector-rank", action="store_true", default=False,
                   help="T2 experiment: target = rang percentile intra-secteur [0,1] (classification de rang au lieu de régression de magnitude)")
    p.add_argument("--target-ternary-intra-sector", action="store_true", default=False,
                   help="T3 experiment: classification ternaire intra-secteur (LONG/FLAT/SHORT avec seuils en quantiles train-only)")
    p.add_argument("--target-ternary-quantile", type=float, default=0.30,
                   help="T3: quantile pour les seuils LONG/SHORT (défaut 0.30 = top 30%% LONG, bottom 30%% SHORT)")
    p.add_argument("--ranking-top-k-features", type=int, default=0,
                   help="Global Ranking : nombre de features à garder par importance (0 = toutes, ex: 30 = top 30)")
    p.add_argument("--global-ranking-max-symbols", type=int, default=0,
                   help="Global Ranking : nombre max de symboles (0 = tous, top N par volume moyen ou stratifié)")
    p.add_argument("--global-ranking-selection-stratified", action="store_true", default=False,
                   help="Global Ranking : sélection stratifiée par déciles de volume (sinon top N par volume)")
    p.add_argument("--ranking-sector-group", type=str, default="all",
                   choices=["all", "cyclical", "defensive"],
                   help="Global Ranking : univers filtré par groupe sectoriel GICS")
    p.add_argument("--ranking-raw-target", action="store_true", default=False,
                   help="P1-3 : Global Ranking target = rang percentile pur (skip smoothing + sector-neutral + factor-neutral)")
    p.add_argument("--per-symbol-max-symbols", type=int, default=0,
                   help="Per-Symbol : nombre max de symboles à entraîner (0 = tous, top N par volume ou stratifié). Pour test rapide.")
    p.add_argument("--per-symbol-selection-stratified", action="store_true", default=False,
                   help="Per-Symbol : sélection stratifiée par déciles de volume (sinon top N par volume)")
    p.add_argument("--exclude-ticket-symbols", action="store_true", default=False,
                   help="Exclure les symboles listés dans config/ticket_exclude.txt (séparés par virgule)")
    p.add_argument("--enable-cross-sectional", action="store_true", default=False,
                   help="Active les features cross-sectionnelles PIT-safe (rangs percentiles + features sectorielles dynamiques)")
    p.add_argument("--include-directional-features", action="store_true", default=False,
                   help="2026-08-23 : injecter uniquement la liste restreinte de features 'direction' (sous-ensemble des features cross-sectionnelles/sectorielles). Chaque feature est vérifiée contre la liste : si elle y est, on la calcule, sinon on l'ignore. Ne calcule PAS les ~49 features cross-sectionnelles complètes.")
    p.add_argument("--cross-sectional-min-universe", type=int, default=20,
                   help="Nombre minimum de symboles disponibles par date pour calculer des ranks cross-sectionnels fiables")
    # ── Filtrage liquidité (Sprint 2026-07-24) ──
    p.add_argument("--enable-liquidity-filter", action="store_true", default=False,
                   help="Active le filtrage des symboles par liquidité (volume, market cap, spread) avant entraînement")
    p.add_argument("--liquidity-min-avg-volume-20d", type=int, default=500_000,
                   help="Volume quotidien moyen minimum sur 20 jours (défaut: 500k)")
    p.add_argument("--liquidity-min-market-cap", type=float, default=500_000_000.0,
                   help="Market cap minimum en dollars (défaut: 500M)")
    p.add_argument("--liquidity-max-market-cap", type=float, default=0.0,
                   help="Market cap maximum en dollars (défaut: 0 = pas de limite, >0 exclut mega caps)")
    p.add_argument("--liquidity-min-daily-dollar-volume", type=float, default=0.0,
                   help="Volume quotidien moyen minimum en dollars (défaut: 0 = pas de filtre)")
    p.add_argument("--liquidity-min-price", type=float, default=0.0,
                   help="Prix minimum du dernier close (défaut: 0 = pas de filtre)")
    p.add_argument("--liquidity-max-avg-high-low-range-pct", type=float, default=5.0,
                   help="Amplitude High-Low quotidienne moyenne max en %% (pas le spread bid-ask). Défaut: 5.0%%")
    p.add_argument("--liquidity-max-spread-bps", type=float, default=40.0,
                   help="Spread bid-ask max en points de base (0 = désactivé). Défaut: 40 bps (0.40%%)")
    p.add_argument("--liquidity-spread-fallback-mode", type=str, default="pass",
                   choices=["pass", "reject", "warn_only"],
                   help="Comportement si spread_bps absent : pass (laisser passer), reject (rejeter), warn_only (passer + alerte). Défaut: pass")
    p.add_argument("--liquidity-spread-max-quote-age-days", type=int, default=5,
                   help="Âge max en jours d'une quote spread pour être considérée valide. Défaut: 5")
    p.add_argument("--feature-set", type=str, default="v1", choices=["v1", "expert"])
    p.add_argument("--benchmark-symbol", type=str, default="SPY")
    p.add_argument("--target-mode", type=str, default="binary", choices=["binary", "swing_cash", "ternary", "regression"])
    p.add_argument("--training-mode", type=str, default="per_symbol", choices=["per_symbol", "per_sector"],
                   help="Mode d'entraînement : per_symbol (1 modèle par symbole) ou per_sector (1 modèle par secteur GICS)")
    p.add_argument(
        "--sector-symbol-feature",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="D1 (ablation symbol) : per-sector, inclure la feature catégorielle 'symbol' (--no-sector-symbol-feature = ablation A0).",
    )
    p.add_argument("--label-method", type=str, default="fixed_horizon", choices=["fixed_horizon", "triple_barrier"])
    p.add_argument("--triple-barrier-stop-atr-mult", type=float, default=2.0)
    p.add_argument("--triple-barrier-tp-atr-mult", type=float, default=3.0)
    p.add_argument("--triple-barrier-max-sessions", type=int, default=20)
    p.add_argument("--target-up-threshold", type=float, default=0.0,
                   help="Seuil de rendement futur pour classer une hausse tradeable")
    p.add_argument("--target-down-threshold", type=float, default=0.0,
                   help="Seuil de rendement futur pour classer une baisse marquée / zone no-trade")
    p.add_argument("--decision-threshold", type=float, default=0.5,
                   help="Seuil de probabilité pour émettre un signal long (sinon no-trade)")
    p.add_argument("--calibration-method", type=str, default="none", choices=["none", "platt"])
    p.add_argument("--calibration-min-samples", type=int, default=64)
    p.add_argument("--calibration-max-iter", type=int, default=100)
    # Phase 4.2.g — walk-forward actif PAR DÉFAUT (BooleanOptionalAction).
    p.add_argument(
        "--walkforward",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Active une évaluation walk-forward avant l'entraînement final (défaut: ON Phase 4.2.g)",
    )
    p.add_argument(
        "--ml-mode",
        type=str,
        default="rebuild-all",
        choices=list(ML_MODES),
        help="Stratégie d'entraînement (Phase 4.2.g) : rebuild-all | rebuild-missing | refresh-stale",
    )
    p.add_argument("--wf-min-train-size", type=int, default=504)
    p.add_argument("--wf-val-size", type=int, default=126)
    p.add_argument("--wf-test-size", type=int, default=126)
    p.add_argument("--wf-step-size", type=int, default=126)
    p.add_argument("--wf-max-splits", type=int, default=11)
    p.add_argument("--compare-lightgbm", action="store_true", default=False,
                   help="Entraîne aussi une baseline LightGBM et compare ses métriques")
    p.add_argument("--enable-catboost", action="store_true", default=False,
                   help="Entraîne aussi une baseline CatBoost et compare ses métriques")
    p.add_argument("--enable-global-model", action="store_true", default=False,
                   help="Entraîne aussi un modèle global multi-symboles en comparaison")
    p.add_argument("--global-model-only", action="store_true", default=False,
                   help="Entraîne UNIQUEMENT le modèle global, sans per-symbol ni per-sector. Active implicitement --enable-global-model.")
    p.add_argument("--exclude-per-symbol-per-sector", action="store_true", default=False,
                   help="Saute l'entraînement per-symbol ET per-sector, mais GARDE le Global Ranking et l'Oracle Extreme (si activés). "
                        "À la différence de --global-model-only qui fait un return tôt et skip aussi l'Oracle, ce flag ne skip que les modèles par ticker/secteur.")
    # Oracle Extreme (O0) — 2026-08-20 : détection d'extrêmes H20 SANS global_rank_20
    p.add_argument("--enable-oracle-model", action="store_true", default=False,
                   help="Entraîne AUSSI le modèle Oracle Extreme (ablation O0, sans global_rank_20) en fin de séquence globale. Le rank B25 étant redondant avec les features PIT (audit 2026-08-20), on entraîne O0 sans global_rank_20.")
    p.add_argument("--oracle-model-only", action="store_true", default=False,
                   help="Entraîne UNIQUEMENT le modèle Oracle Extreme (O0). Skip le Global Model, le per-symbol et le per-sector. Active implicitement --enable-oracle-model.")
    p.add_argument("--oracle-path-model-only", action="store_true", default=False,
                   help="Oracle parcours séparé H10/H15/H20 : TOP20%% du maximum absolu des excursions J+1..J+H. Horizon via --oracle-horizon ; aucun remplacement de l'Oracle terminal.")
    p.add_argument('--oracle-path-backend',choices=['lightgbm','catboost','auto'],default=None,
                   help='Oracle parcours : algorithme unique ou comparaison automatique sur validation. Prioritaire sur les flags challengers legacy.')
    p.add_argument('--oracle-path-directional', action='store_true',
                   help='Ajoute deux modèles annuels par titre LONG/SHORT au même horizon que le parcours H10/H15/H20 ; sélection TOP20 -> TOP5 LONG uniquement.')
    p.add_argument('--oracle-path-directional-features',choices=['compact','compact_volatility','oracle'],default='compact',
                   help='Variables par titre : compact (24, legacy), compact_volatility (29, groupe B), ou profil exact de l’Oracle.')
    p.add_argument('--oracle-path-anti-sl',action='store_true',help='Ajoute au bundle H10/B29 une tête anti-SL première séance ; veto automatique après TOP LONG, sans remplacement.')
    p.add_argument('--oracle-path-expected-value',action='store_true',
                   help='Entraîner le reclassement LONG par espérance nette pour le bundle H10/B29.')
    p.add_argument('--oracle-path-p2',action='store_true',
                   help='Entraîner les trois modèles annuels P2 brut avec le reclassement H10/B29.')
    p.add_argument('--oracle-path-refresh',action='store_true',
                   help='Nouveau batch uniquement : fold Oracle final disponible après la fin des données et dernière tête directionnelle mature, sans basculer le batch quotidien.')
    p.add_argument("--oracle-barrier-model-only", action="store_true", default=False,
                   help="Modèle séparé TP avant SL, LONG/SHORT ; entrée J+1 open. Paramètres oracle_barrier dans config.yaml ; recherche uniquement.")
    p.add_argument("--oracle-barrier-tp-pct", type=float, default=None, help="Fraction TP (0.20 = 20%%). Défaut config.yaml.")
    p.add_argument("--oracle-barrier-sl-pct", type=float, default=None, help="Fraction SL (0.07 = 7%%). Défaut config.yaml.")
    p.add_argument("--oracle-barrier-max-sessions", type=int, default=None, help="Séances de détention, entrée incluse. Défaut config.yaml.")
    p.add_argument("--enable-global-stacking", action="store_true", default=False,
                   help="Utilise la prédiction du Global Model comme feature (Approche 2 — Stacking)")
    p.add_argument("--enable-global-challenger", action="store_true", default=False,
                   help="Inclut le Global Model comme 4ème challenger dans la sélection champion")
    p.add_argument("--global-champion", action="store_true", default=False,
                   help="Entraîne CatBoost ET LightGBM pour le Global Ranking et sélectionne le champion (meilleur IC rank WF)")
    p.add_argument("--global-model-name", type=str, default="catboost", choices=["catboost", "lightgbm", "xgboost"])
    p.add_argument("--ranking-xgboost-iterations", type=int, default=500,
                   help="Global Ranking XGBoost : nombre d'itérations (P3-3 challenger)")
    p.add_argument("--ranking-xgboost-learning-rate", type=float, default=0.03,
                   help="Global Ranking XGBoost : learning rate (P3-3 challenger)")
    p.add_argument("--global-artifact-symbol", type=str, default="__GLOBAL__")
    p.add_argument("--select-champion", action="store_true", default=False,
                   help="Active la sélection automatique du champion parmi les modèles éligibles à l’inférence")
    p.add_argument("--default-champion", type=str, default="lstm_attention",
                   choices=["lstm_attention", "lightgbm", "catboost", "global_model"])
    # Phase 4.2.e — Quarantaine champion.
    p.add_argument("--champion-min-runs", type=int, default=0,
                   help="Nb min de runs walk-forward complétés avant qu'un nouveau champion soit servi")
    p.add_argument("--champion-min-days", type=int, default=0,
                   help="Nb min de jours d'observation avant qu'un nouveau champion soit servi")
    p.add_argument("--lgbm-max-depth", type=int, default=4)
    p.add_argument("--lgbm-n-estimators", type=int, default=200)
    p.add_argument("--lgbm-learning-rate", type=float, default=0.05)
    p.add_argument("--lgbm-reg-alpha", type=float, default=0.0,
                   help="L1 régularisation LightGBM")
    p.add_argument("--lgbm-reg-lambda", type=float, default=0.0,
                   help="L2 régularisation LightGBM")
    p.add_argument("--lgbm-min-child-samples", type=int, default=20,
                   help="LightGBM min_data_in_leaf")
    p.add_argument("--lgbm-subsample", type=float, default=1.0,
                   help="LightGBM bagging_fraction")
    p.add_argument("--lgbm-colsample-bytree", type=float, default=1.0,
                   help="LightGBM feature_fraction")
    p.add_argument("--lgbm-early-stopping-rounds", type=int, default=30,
                   help="LightGBM early stopping rounds (0 = désactivé)")
    p.add_argument("--catboost-depth", type=int, default=6)
    p.add_argument("--catboost-iterations", type=int, default=300)
    p.add_argument("--catboost-learning-rate", type=float, default=0.03)
    p.add_argument("--catboost-l2-leaf-reg", type=float, default=3.0,
                   help="L2 régularisation CatBoost")
    p.add_argument("--catboost-border-count", type=int, default=254,
                   help="CatBoost border_count (max 255)")
    p.add_argument("--catboost-random-strength", type=float, default=1.0,
                   help="CatBoost random_strength")
    p.add_argument("--catboost-bagging-temperature", type=float, default=1.0,
                   help="CatBoost bagging_temperature")
    p.add_argument("--catboost-od-type", type=str, default="IncToDec",
                   choices=["IncToDec", "Iter"],
                   help="CatBoost overfitting detector")
    p.add_argument("--catboost-od-wait", type=int, default=20,
                   help="CatBoost od_wait")
    p.add_argument("--catboost-loss-function", type=str, default="RMSE",
                   choices=["RMSE", "YetiRank", "QueryRMSE", "QuerySoftMax", "PairLogit", "PairLogitPairwise"],
                   help="CatBoost loss_function. YetiRank = ranking natif (dernier levier Global non testé).")
    p.add_argument("--optimize-target", action="store_true", default=False,
                   help="Sélectionne automatiquement le meilleur horizon swing parmi plusieurs candidats")
    p.add_argument("--candidate-horizons", nargs="*", type=int, default=[3, 5, 10, 15])
    p.add_argument("--candidate-up-thresholds", nargs="*", type=float, default=[0.0, 0.01, 0.02])
    p.add_argument("--candidate-down-thresholds", nargs="*", type=float, default=[0.0, -0.005, -0.01])
    p.add_argument("--min-trades-fraction", type=float, default=0.15)
    p.add_argument("--optimize-thresholds", action="store_true", default=False,
                   help="Sélectionne automatiquement le meilleur decision_threshold sur validation")
    p.add_argument("--candidate-decision-thresholds", nargs="*", type=float, default=[0.50, 0.55, 0.60, 0.65, 0.70])
    p.add_argument("--min-action-rate", type=float, default=0.03)
    p.add_argument("--max-action-rate", type=float, default=0.35)
    p.add_argument("--min-precision-long", type=float, default=0.52)
    p.add_argument("--accelerator", type=str, default="auto", choices=["auto", "cpu", "gpu"])
    p.add_argument("--seed", type=int, default=42, help="Seed racine unique pour numpy / torch / modèles tabulaires")
    p.add_argument(
        "--deterministic",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Active les réglages backend déterministes quand possibles (défaut: ON)",
    )
    p.add_argument("--debug-train", action="store_true", default=False,
                   help="Mode debug ML train : logs plus détaillés et exécution plus déterministe côté orchestrateur")
    p.add_argument("--heartbeat-interval-seconds", type=float, default=DEFAULT_HEARTBEAT_INTERVAL_SECONDS,
                   help="Intervalle d'émission des heartbeats structurés consommés par l'IHM")
    p.add_argument("--comment", type=str, default=None,
                   help="Commentaire libre saisi depuis l'IHM, sauvegardé dans model_training_batch")
    p.add_argument("--watchdog-timeout-seconds", type=int, default=0,
                   help="Timeout heartbeat côté IHM (0 = alerte seule, >0 = échec si heartbeat stale trop longtemps)")
    p.add_argument("--log-level", type=str, default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return p


def main(args: list[str] | None = None) -> None:
    parser = build_arg_parser()
    raw_args = list(args) if args is not None else sys.argv[1:]
    opts = parser.parse_args(raw_args)
    from common.config_loader import resolve_market_context
    from common.market_context import MarketCompatibilityError

    try:
        resolve_market_context(opts.market_code, require_enabled=True)
    except MarketCompatibilityError as exc:
        parser.error(str(exc))
    # Le target-mode CLI pilote les modèles génériques, pas l'Oracle O0. Dans
    # un bundle, les deux branches ont un contrat absolu H20 immuable.
    opts = enforce_directional_bundle_target_options(opts)
    if opts.label_method == "triple_barrier" and (opts.target_mode != "ternary" or opts.num_classes != 3):
        parser.error("--label-method triple_barrier requiert --target-mode ternary et --num-classes 3")

    effective_log_level = logging.DEBUG if opts.debug_train else getattr(logging, opts.log_level)

    configure_root_logging(
        level=effective_log_level,
        log_path="./log/model_factory.log",
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
    )

    # P0-6 : --global-model-only active implicitement le Global Model
    if opts.oracle_path_model_only and (opts.mode != "train" or opts.market_code != "US_EQ"):
        parser.error("--oracle-path-model-only est réservé à train / US_EQ")
    if opts.oracle_path_backend is not None and not opts.oracle_path_model_only:
        parser.error('--oracle-path-backend requiert --oracle-path-model-only')
    if opts.oracle_barrier_model_only and (opts.mode != "train" or opts.market_code != "US_EQ"):
        parser.error("--oracle-barrier-model-only est réservé à train / US_EQ")
    barrier_overrides = {name: value for name, value in {
        "take_profit_pct": opts.oracle_barrier_tp_pct, "stop_loss_pct": opts.oracle_barrier_sl_pct,
        "max_sessions": opts.oracle_barrier_max_sessions}.items() if value is not None}
    if barrier_overrides and not opts.oracle_barrier_model_only:
        parser.error("Les paramètres oracle-barrier requièrent --oracle-barrier-model-only")
    barrier_config = (replace(load_oracle_barrier_config(), **barrier_overrides)
                      if opts.oracle_barrier_model_only else OracleBarrierConfig())
    if opts.global_model_only:
        opts.enable_global_model = True

    # Oracle Extreme (O0) : --oracle-model-only active implicitement l'Oracle
    if getattr(opts, "oracle_model_only", False):
        opts.enable_oracle_model = True
    if getattr(opts, "directional_feature_profiles", False):
        opts.enable_oracle_model = True
        opts.oracle_model_only = False
        opts.global_model_only = False
        opts.exclude_per_symbol_per_sector = False
        opts.training_mode = "per_symbol"

    _horizons: tuple[int, ...] = ()
    _forecast_horizon = opts.forecast_horizon
    if opts.forecast_horizons:
        _horizons = tuple(int(h.strip()) for h in opts.forecast_horizons.split(",") if h.strip())
        _forecast_horizon = max(_horizons) if _horizons else opts.forecast_horizon

    cfg = TrainingConfig(
        data=DataConfig(
            sequence_length=opts.sequence_length,
            forecast_horizon=_forecast_horizon,
            forecast_horizons=_horizons,
            training_start_date=opts.training_start_date,
            training_end_date=opts.training_end_date,
            include_sentiment_features=opts.include_sentiment,
            include_screener_scores=opts.include_screener_scores,
            include_short_score_features=opts.include_short_score,
            include_macro_vix_features=opts.include_macro_vix,
            include_macro_vxn_features=opts.include_macro_vxn,
            include_macro_vix3m_features=opts.include_macro_vix3m,
            include_macro_move_features=opts.include_macro_move,
            include_fundamentals_features=opts.include_fundamentals,
            include_factors_features=opts.include_factors,
            include_macro_regime_features=opts.include_macro_regime,
            include_score_components=opts.include_score_components,
            include_volume_features=opts.include_volume_features,
            feature_whitelist_enabled=opts.feature_whitelist_enabled,
            feature_whitelist=tuple(
                f.strip() for f in (opts.feature_whitelist or "").split(",") if f.strip()
            ),
            force_v1_lstm=opts.force_v1_lstm,
            global_model_only=opts.global_model_only,
            exclude_per_symbol_per_sector=opts.exclude_per_symbol_per_sector,
            enable_oracle_model=opts.enable_oracle_model,
            oracle_model_only=opts.oracle_model_only,
            oracle_path_model_only=opts.oracle_path_model_only,
            oracle_barrier_model_only=opts.oracle_barrier_model_only,
            sector_use_symbol_feature=opts.sector_symbol_feature,
            enable_cross_sectional_features=opts.enable_cross_sectional,
            include_directional_features=getattr(opts, "include_directional_features", False),
            cross_sectional_min_universe=opts.cross_sectional_min_universe,
            feature_set=opts.feature_set,
            benchmark_symbol=opts.benchmark_symbol,
            target_mode=opts.target_mode,
            label_method=opts.label_method,
            target_up_threshold=opts.target_up_threshold,
            target_down_threshold=opts.target_down_threshold,
            triple_barrier_stop_atr_mult=opts.triple_barrier_stop_atr_mult,
            triple_barrier_tp_atr_mult=opts.triple_barrier_tp_atr_mult,
            triple_barrier_max_sessions=opts.triple_barrier_max_sessions,
            target_skip_vol_scaling=opts.target_skip_vol_scaling,
            target_excess_vs_spy=opts.target_excess_vs_spy,
            target_intra_sector_rank=opts.target_intra_sector_rank,
            target_ternary_intra_sector=opts.target_ternary_intra_sector,
            target_ternary_quantile=opts.target_ternary_quantile,
            decision_threshold=opts.decision_threshold,
            enable_liquidity_filter=opts.enable_liquidity_filter,
            liquidity_min_avg_volume_20d=opts.liquidity_min_avg_volume_20d,
            liquidity_min_market_cap=opts.liquidity_min_market_cap,
            liquidity_max_market_cap=opts.liquidity_max_market_cap,
            liquidity_min_daily_dollar_volume=opts.liquidity_min_daily_dollar_volume,
            liquidity_min_price=opts.liquidity_min_price,
            liquidity_max_avg_high_low_range_pct=opts.liquidity_max_avg_high_low_range_pct,
            liquidity_max_spread_bps=opts.liquidity_max_spread_bps,
            liquidity_spread_fallback_mode=opts.liquidity_spread_fallback_mode,
            liquidity_spread_max_quote_age_days=opts.liquidity_spread_max_quote_age_days,
            global_ranking_max_symbols=opts.global_ranking_max_symbols,
            global_ranking_selection_stratified=opts.global_ranking_selection_stratified,
            per_symbol_max_symbols=opts.per_symbol_max_symbols,
            per_symbol_selection_stratified=opts.per_symbol_selection_stratified,
            exclude_ticket_symbols=opts.exclude_ticket_symbols,
        ),
        model=ModelConfig(
            batch_size=opts.batch_size,
            hidden_size=opts.hidden_size,
            max_epochs=opts.max_epochs,
            patience=opts.patience,
            num_classes=opts.num_classes,
            ternary_weight_short=opts.ternary_weight_short,
            ternary_weight_flat=opts.ternary_weight_flat,
            ternary_weight_long=opts.ternary_weight_long,
            ternary_threshold_short=opts.ternary_threshold_short,
            ternary_threshold_long=opts.ternary_threshold_long,
            ternary_top2_margin=opts.ternary_top2_margin,
        ),
        calibration=CalibrationConfig(
            method=opts.calibration_method,
            min_samples=opts.calibration_min_samples,
            max_iter=opts.calibration_max_iter,
        ),
        walk_forward=WalkForwardConfig(
            enabled=opts.walkforward,
            min_train_size=opts.wf_min_train_size,
            val_size=opts.wf_val_size,
            test_size=opts.wf_test_size,
            step_size=opts.wf_step_size,
            max_splits=opts.wf_max_splits,
        ),
        baseline=BaselineConfig(
            enabled=opts.compare_lightgbm,
            enable_catboost=opts.enable_catboost,
            model_name="lightgbm",
            max_depth=opts.lgbm_max_depth,
            n_estimators=opts.lgbm_n_estimators,
            learning_rate=opts.lgbm_learning_rate,
            catboost_depth=opts.catboost_depth,
            catboost_iterations=opts.catboost_iterations,
            catboost_learning_rate=opts.catboost_learning_rate,
            random_state=opts.seed,
            lgbm_reg_alpha=opts.lgbm_reg_alpha,
            lgbm_reg_lambda=opts.lgbm_reg_lambda,
            lgbm_min_child_samples=opts.lgbm_min_child_samples,
            lgbm_subsample=opts.lgbm_subsample,
            lgbm_colsample_bytree=opts.lgbm_colsample_bytree,
            lgbm_early_stopping_rounds=opts.lgbm_early_stopping_rounds,
            ranking_top_k_features=opts.ranking_top_k_features,
            catboost_l2_leaf_reg=opts.catboost_l2_leaf_reg,
            catboost_border_count=opts.catboost_border_count,
            catboost_random_strength=opts.catboost_random_strength,
            catboost_bagging_temperature=opts.catboost_bagging_temperature,
            catboost_od_type=opts.catboost_od_type,
            catboost_od_wait=opts.catboost_od_wait,
            catboost_loss_function=opts.catboost_loss_function,
        ),
        global_model=GlobalModelConfig(
            enabled=opts.enable_global_model,
            stacking_enabled=opts.enable_global_stacking,
            challenger_enabled=opts.enable_global_challenger,
            champion_enabled=opts.global_champion,
            model_name=opts.global_model_name,
            artifact_symbol=opts.global_artifact_symbol,
            use_cross_sectional_features=opts.enable_cross_sectional,
            ranking_sector_group=opts.ranking_sector_group,
            ranking_raw_target=opts.ranking_raw_target,
            ranking_xgboost_iterations=opts.ranking_xgboost_iterations,
            ranking_xgboost_learning_rate=opts.ranking_xgboost_learning_rate,
        ),
        champion_selection=ChampionSelectionConfig(
            enabled=opts.select_champion,
            allow_auto_selection=opts.select_champion,
            default_champion=opts.default_champion,
            selection_metric="selection_score",
            min_runs=int(opts.champion_min_runs),
            min_days=int(opts.champion_min_days),
        ),
        target_optimization=TargetOptimizationConfig(
            enabled=opts.optimize_target,
            candidate_horizons=tuple(opts.candidate_horizons),
            candidate_up_thresholds=tuple(opts.candidate_up_thresholds),
            candidate_down_thresholds=tuple(opts.candidate_down_thresholds),
            min_trades_fraction=opts.min_trades_fraction,
        ),
        threshold_optimization=ThresholdOptimizationConfig(
            enabled=opts.optimize_thresholds,
            candidate_decision_thresholds=tuple(opts.candidate_decision_thresholds),
            min_action_rate=opts.min_action_rate,
            max_action_rate=opts.max_action_rate,
            min_precision_long=opts.min_precision_long,
        ),
        reproducibility=ReproducibilityConfig(seed=opts.seed, deterministic=opts.deterministic),
        artifacts_dir=Path(opts.artifacts_dir),
        max_workers=opts.max_workers,
        accelerator=opts.accelerator,
        debug_train=opts.debug_train,
        training_mode=opts.training_mode,
        directional_profiles_enabled=opts.directional_feature_profiles,
        oracle_feature_profile=opts.oracle_feature_profile,
        standalone_oracle_feature_profile=opts.standalone_oracle_feature_profile,
        oracle_universe_mode=opts.oracle_universe_mode,
        oracle_horizon=(opts.oracle_horizon if opts.oracle_horizon is not None else
            (load_oracle_path_horizon() if opts.oracle_path_model_only else 20)),
        oracle_path_backend=opts.oracle_path_backend,
        oracle_path_directional_enabled=opts.oracle_path_directional,
        oracle_path_refresh=opts.oracle_path_refresh,
        oracle_path_directional_feature_mode=opts.oracle_path_directional_features,
        oracle_path_anti_sl_enabled=opts.oracle_path_anti_sl,
        oracle_path_expected_value_enabled=opts.oracle_path_expected_value,
        oracle_path_p2_enabled=opts.oracle_path_p2,
        oracle_barrier=barrier_config,
        long_feature_profile=opts.long_feature_profile,
        short_feature_profile=opts.short_feature_profile,
    )

    reproducibility_state = apply_reproducibility(cfg.reproducibility, context=f"cli:{opts.mode}")

    engine = get_sqlalchemy_engine()
    universe_date = opts.universe_date or cfg.data.training_end_date or date.today()

    started_at = datetime.now(timezone.utc).replace(tzinfo=None)
    run_id = f"model-factory-{started_at.strftime('%Y%m%d%H%M%S')}-{uuid4().hex[:6]}"
    reset_runtime_status(
        {
            "current_phase": "cli_initialized",
            "progress_label": "🧠 Progression ML Train",
            "progress_total": 0,
            "progress_current": 0,
            "symbols_total": 0,
            "symbols_completed": 0,
            "symbols_skipped": 0,
            "symbols_failed": 0,
            "current_symbol_index": 0,
            "current_symbol_total": 0,
            "heartbeat_count": 0,
            "debug_train_enabled": bool(opts.debug_train),
            "reproducibility_seed": int(reproducibility_state.get("seed", cfg.reproducibility.seed) or cfg.reproducibility.seed),
            "reproducibility_deterministic": bool(reproducibility_state.get("deterministic_requested", cfg.reproducibility.deterministic)),
            "reproducibility_deterministic_applied": bool(reproducibility_state.get("deterministic_applied", False)),
        }
    )
    update_runtime_status(
        current_phase="cli_ready",
        phase_detail=(
            f"accelerator={opts.accelerator} max_workers={opts.max_workers} "
            f"log_level={logging.getLevelName(effective_log_level)} seed={cfg.reproducibility.seed} "
            f"deterministic={cfg.reproducibility.deterministic}"
        ),
    )

    if opts.mode == "train":
        from modelFactory.db_registry import insert_training_batch, update_training_batch
        from modelFactory.orchestrator import run_training_batch

        from common.run_market_scope import compute_scope_universe_fingerprint

        command_line, command_argv_json = _build_training_batch_command(raw_args)
        universe_fingerprint = compute_scope_universe_fingerprint(
            market_code=opts.market_code,
            symbol_source=opts.symbol_source,
            universe_date=universe_date,
            symbols=opts.symbols,
        )
        insert_training_batch(
            engine,
            batch_id=run_id,
            command_line=command_line,
            command_argv_json=command_argv_json,
            metadata_json=_build_training_batch_metadata(opts, cfg),
            symbol_source=opts.symbol_source,
            universe_date=universe_date,
            requested_symbol_count=len(opts.symbols) if opts.symbols else None,
            training_start_date=cfg.data.training_start_date,
            training_end_date=cfg.data.training_end_date,
            started_at=started_at,
            comment=opts.comment,
            stacking_enabled=opts.enable_global_stacking,
            symbols=",".join(opts.symbols)[:5000] if opts.symbols else None,
            market_code=opts.market_code,
            universe_id=opts.symbol_source,
            universe_fingerprint=universe_fingerprint,
        )
        update_runtime_status(current_phase="batch_dispatch")
        try:
            with _LiveRunSummaryEmitter(
                run_id=run_id,
                mode="train",
                heartbeat_interval_seconds=opts.heartbeat_interval_seconds,
                watchdog_timeout_seconds=opts.watchdog_timeout_seconds,
                debug_train=opts.debug_train,
            ):
                results = run_training_batch(
                    cfg,
                    engine,
                    symbols=opts.symbols,
                    mode=opts.ml_mode,
                    symbol_source=opts.symbol_source,
                    universe_date=universe_date,
                    start_symbol=opts.start_symbol,
                    batch_id=run_id,
                )
        except Exception as exc:
            update_training_batch(
                engine,
                run_id,
                status="failed",
                finished_at=datetime.now(timezone.utc).replace(tzinfo=None),
                failure_reason=str(exc),
            )
            raise
        completed = sum(1 for r in results if r.status == "completed")
        skipped = sum(1 for r in results if r.status == "skipped")
        failed = sum(1 for r in results if r.status == "failed")
        quarantined = sum(
            1 for r in results
            if isinstance(getattr(r, "metrics", None), dict)
            and r.metrics.get("champion_quarantine") is True
        )
        finished_at = datetime.now(timezone.utc).replace(tzinfo=None)

        # ── Injecter le diagnostic liquidité dans metadata_json ──
        try:
            from modelFactory.orchestrator import get_last_liquidity_diagnostics

            _liq_diag = get_last_liquidity_diagnostics()
            if _liq_diag and _liq_diag.get("filtered_count", 0) > 0:
                # P0-8 fix : lire le metadata_json EXISTANT (qui contient déjà
                # global_ranking du orchestrator), pas le reconstruire à zéro.
                with engine.begin() as _conn:
                    _existing_meta_raw = _conn.execute(
                        text("SELECT metadata_json FROM model_training_batch WHERE batch_id = :bid"),
                        {"bid": run_id},
                    ).scalar()
                _existing_meta: dict[str, Any] = {}
                if _existing_meta_raw:
                    try:
                        _existing_meta = json.loads(str(_existing_meta_raw))
                    except Exception:
                        _existing_meta = json.loads(_build_training_batch_metadata(opts, cfg))
                if not _existing_meta:
                    _existing_meta = json.loads(_build_training_batch_metadata(opts, cfg))
                _existing_meta["liquidity_filter"] = _liq_diag
                _updated_meta_json = json.dumps(_existing_meta, default=str, ensure_ascii=False, sort_keys=True)
                update_training_batch(
                    engine, run_id, metadata_json=_updated_meta_json,
                )
                LOGGER.info(
                    "cli: liquidity_filter injected into metadata_json filtered=%d kept=%d",
                    _liq_diag.get("filtered_count", 0),
                    _liq_diag.get("kept_count", 0),
                )
        except Exception as _liq_exc:
            LOGGER.warning("cli: failed to inject liquidity diagnostics: %s", _liq_exc)

        # P-fix (2026-08-30) : un batch dont TOUTES les unités ont échoué ne doit
        # pas être marqué "completed" (ex: per_sector 11/11 FAILED). On le marque
        # "failed" ; un batch partiellement réussi (completed>0) reste "completed".
        _batch_final_status = (
            "failed" if (completed == 0 and failed > 0) else "completed"
        )
        _batch_failure_reason: str | None = None
        if cfg.directional_profiles_enabled:
            try:
                _bundle_manifest = json.loads(
                    (Path(cfg.artifacts_dir) / run_id / "cascade_manifest.json").read_text(encoding="utf-8")
                )
                if not bool(_bundle_manifest.get("serving_ready")):
                    _batch_final_status = "failed"
                    _oracle_result = (_bundle_manifest.get("oracle") or {}).get("result") or {}
                    _batch_failure_reason = str(
                        _bundle_manifest.get("failure_reason")
                        or _oracle_result.get("reason")
                        or "directional_bundle_not_serving_ready"
                    )
            except (OSError, json.JSONDecodeError):
                _batch_final_status = "failed"
                _batch_failure_reason = "directional_bundle_manifest_unavailable"
        if _batch_final_status == "failed":
            _batch_failure_reason = _batch_failure_reason or "no_completed_training_unit"
            LOGGER.error(
                "cli: batch %s marked FAILED — completed=%d skipped=%d failed=%d reason=%s",
                run_id, completed, skipped, failed,
                _batch_failure_reason,
            )
        update_training_batch(
            engine,
            run_id,
            status=_batch_final_status,
            finished_at=finished_at,
            symbols_completed=completed,
            symbols_skipped=skipped,
            symbols_failed=failed,
            failure_reason=_batch_failure_reason,
        )

        # ── Génération automatique du rapport Markdown ──
        _generate_and_save_batch_report(engine, run_id)

        update_runtime_status(
            current_phase="cli_completed",
            progress_live=False,
            progress_current=completed + skipped + failed,
            progress_total=len(opts.symbols or []) or len(results),
            symbols_total=len(opts.symbols or []) or len(results),
            symbols_completed=completed,
            symbols_skipped=skipped,
            symbols_failed=failed,
            phase_detail="training batch finished",
        )
        _emit_run_summary(_build_run_summary(
            mode="train",
            run_id=run_id,
            opts=opts,
            cfg=cfg,
            started_at=started_at,
            finished_at=finished_at,
            symbols_total=len(opts.symbols or []) or len(results),
            completed=completed,
            skipped=skipped,
            failed=failed,
            quarantined=quarantined,
        ))
        print(f"\n{'=' * 60}")
        print(f"  Model Factory — Training Summary")
        print(f"  Completed: {completed}  Skipped: {skipped}  Failed: {failed}")
        print(f"{'=' * 60}")

    elif opts.mode == "predict":
        from modelFactory.db_registry import (
            detect_batch_training_mode,
            insert_predictions,
            load_symbols_for_source,
        )
        from modelFactory.predictor import (
            DirectionalBundleContractError,
            _batch_has_per_symbol_or_sector,
            _directional_bundle_root,
            predict_batch,
            validate_directional_bundle_for_prediction,
        )
        from modelFactory.drift_monitor import compute_drift
        from modelFactory.drift_policy import (
            apply_kill_switch,
            evaluate_drift_gate,
            persist_kill_switch_event,
            summary_fields as _drift_summary_fields,
        )
        historical_predict_enabled = cfg.data.training_end_date is not None
        persisted_incrementally = False
        _batch_id = (
            (getattr(opts, "batch_id", None) or "").strip()
            or _resolve_predict_batch_id(Path(opts.artifacts_dir), historical=historical_predict_enabled)
        )
        _batch_mode = detect_batch_training_mode(engine, _batch_id) if _batch_id else "per_symbol"
        _is_path_oracle = False
        if _batch_id:
            from modelFactory.oracle_path.train import is_path_batch
            _is_path_oracle = is_path_batch(Path(opts.artifacts_dir), _batch_id)
            if _is_path_oracle and (opts.market_code != "US_EQ" or bool(getattr(opts, "oracle_shadow", False))):
                raise ValueError("Oracle parcours : US uniquement, pas de mode Oracle shadow dynamique.")
            from modelFactory.oracle_barrier.train import is_barrier_batch
            if is_barrier_batch(Path(opts.artifacts_dir), _batch_id):
                raise ValueError("Oracle TP avant SL est un modèle de recherche distinct, non raccordé au predict/live terminal.")
        _per_sector = _batch_mode == "per_sector"
        # Le batch contient-il des modèles per-symbol/per-sector ?
        # Si NON (batch global-only / rank-driven), inutile de tenter le prédit
        # per-symbol : on le saute entièrement (le global rank reste calculé).
        _has_ps_models = _batch_has_per_symbol_or_sector(engine, _batch_id) if _batch_id else True
        if not _has_ps_models and not _per_sector:
            LOGGER.info(
                "predict: batch=%s sans modèles per-symbol/per-sector → per-symbol SKIPPÉ "
                "(flux rank-driven : global_rank → synthèse)",
                _batch_id,
            )
        # ── Oracle Extreme : détection des champions Oracle (POINT 2, 2026-08-29).
        # On détecte les champions INDÉPENDAMMENT du mode : un batch COMBINÉ
        # (Global Ranking + Oracle, ablation O1) garde le flux rank-driven MAIS doit
        # aussi remplir oracle_extreme_predictions via predict_oracle_extreme_history
        # (bloc d'enchaînement ajouté après le dispatch). Le mode _oracle_only
        # (batch sans per-symbol/sector et sans global_rank_history) conserve le flux
        # exclusivement Oracle existant. ──
        _has_oracle_champions = False
        if _batch_id:
            try:
                from modelFactory.oracle.predict_history import has_oracle_champions
                _has_oracle_champions = has_oracle_champions(_batch_id)
            except Exception:  # noqa: BLE001
                _has_oracle_champions = False
        _oracle_only = bool(_batch_id) and (not _has_ps_models) and (not _per_sector)
        if _oracle_only:
            _oracle_only = _has_oracle_champions
            if _oracle_only:
                try:
                    from sqlalchemy import text as _sql_text
                    with engine.connect() as _conn:
                        _gr_count = _conn.execute(
                            _sql_text(
                                "SELECT COUNT(*) FROM alpha_trade.global_rank_history "
                                "WHERE batch_id = :bid"
                            ),
                            {"bid": str(_batch_id)},
                        ).scalar()
                    if _gr_count:
                        _oracle_only = False
                        LOGGER.info(
                            "predict: batch=%s a global_rank_history → flux rank-driven (pas oracle-only)",
                            _batch_id,
                        )
                except Exception:  # noqa: BLE001
                    _oracle_only = False
            if _oracle_only:
                LOGGER.info(
                    "predict: batch=%s Oracle-only détecté (champions, sans global_rank) → %s",
                    _batch_id,
                    (
                        "shadow isolé (aucune écriture en base)"
                        if bool(getattr(opts, "oracle_shadow", False))
                        else "predict standard Oracle (remplit oracle_extreme_predictions)"
                    ),
                )
        if _is_path_oracle:
            _oracle_only = True
        LOGGER.info(
            "predict dispatch: batch=%s training_mode=%s → flux %s",
            _batch_id or "none",
            _batch_mode,
            "rank-driven (global ranks + synthèse)" if _per_sector else "per-symbol (predict_batch)",
        )
        if bool(getattr(opts, "oracle_shadow", False)) and not _oracle_only:
            _safe_print("❌ --oracle-shadow exige un batch Oracle-only avec champions.")
            raise SystemExit(2)

        if _oracle_only and not historical_predict_enabled:
            from common.us_signal_date import resolve_us_signal_date
            universe_date = resolve_us_signal_date(opts.universe_date)
            LOGGER.info("predict Oracle date signal US figée: %s", universe_date)

        def _persist_predictions_chunk(
            chunk: pd.DataFrame,
            *,
            operation: str,
            prediction_date: date | None = None,
            required: bool = False,
        ) -> None:
            _persist_predictions_with_policy(
                engine,
                chunk,
                insert_fn=insert_predictions,
                operation=operation,
                prediction_date=prediction_date,
                required=required,
            )

        symbols = opts.symbols or load_symbols_for_source(
            engine,
            opts.symbol_source,
            trade_date=universe_date,
        )
        _directional_root = _directional_bundle_root(Path(opts.artifacts_dir), _batch_id)
        _is_directional_bundle = _directional_root is not None
        if _directional_root is not None:
            try:
                symbols, _bundle_excluded = validate_directional_bundle_for_prediction(
                    _directional_root,
                    list(symbols),
                    require_oracle=True,
                )
            except DirectionalBundleContractError as exc:
                LOGGER.error("predict bundle preflight FAILED batch=%s reason=%s", _batch_id, exc)
                _safe_print(f"❌ Bundle non servable : {exc}")
                raise SystemExit(2) from exc
            if _bundle_excluded:
                LOGGER.warning(
                    "predict bundle universe filtered batch=%s kept=%d excluded=%d details=%s",
                    _batch_id, len(symbols), len(_bundle_excluded), _bundle_excluded,
                )
            LOGGER.info(
                "predict bundle preflight OK batch=%s paired_symbols=%d excluded=%d",
                _batch_id, len(symbols), len(_bundle_excluded),
            )
        if _oracle_only:
            # Prédiction standard Oracle (champions, sans retrain) → table
            # oracle_extreme_predictions. Période : historique (start/end) ou live (jour).
            _oracle_start = (
                str(cfg.data.training_start_date or "2020-01-01")
                if historical_predict_enabled else str(universe_date)
            )
            _oracle_end = (
                str(cfg.data.training_end_date)
                if historical_predict_enabled else _oracle_start
            )
            from modelFactory.oracle.predict_history import predict_oracle_extreme_history
            if _is_path_oracle:
                from modelFactory.oracle_path.predict import predict_oracle_path_history
                _oracle_out = predict_oracle_path_history(engine, _batch_id, _oracle_start, _oracle_end,
                    artifacts_dir=Path(opts.artifacts_dir), symbols=list(symbols),
                    horizon=getattr(opts, "oracle_horizon", None))
            else:
                _oracle_out = predict_oracle_extreme_history(
                    engine, _batch_id, _oracle_start, _oracle_end,
                    horizon=getattr(opts, "oracle_horizon", None),
                    symbols=list(symbols) if bool(getattr(opts, "oracle_shadow", False)) else None,
                    shadow_mode=bool(getattr(opts, "oracle_shadow", False)),
                )
            LOGGER.info("predict oracle-only batch=%s result=%s", _batch_id, _oracle_out)
            if (
                not _oracle_out
                or _oracle_out.get("status") != "completed"
                or int(_oracle_out.get("n_rows", 0) or 0) <= 0
            ):
                _safe_print(f"❌ Prédiction Oracle échouée : {_oracle_out}")
                raise SystemExit(2)
            if bool(getattr(opts, "oracle_shadow", False)):
                if (
                    not _oracle_out
                    or _oracle_out.get("status") != "completed"
                    or int(_oracle_out.get("n_rows", 0) or 0) <= 0
                ):
                    _safe_print(f"❌ Oracle shadow échoué : {_oracle_out}")
                    raise SystemExit(2)
                _safe_print(
                    "✅ Oracle shadow terminé — "
                    f"{int(_oracle_out['n_rows'])} scores isolés dans "
                    f"{_oracle_out.get('artifact_dir')}"
                )
                finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
                _emit_run_summary(_build_run_summary(
                    mode="predict",
                    run_id=run_id,
                    opts=opts,
                    cfg=cfg,
                    started_at=started_at,
                    finished_at=finished_at,
                    symbols_total=len(symbols),
                    completed=int(_oracle_out["n_rows"]),
                    skipped=0,
                    failed=0,
                    quarantined=0,
                ))
                return
            # ── Synchro Oracle → model_predictions (même logique que le Global Rank
            # synth) : peuple model_predictions pour que la couverture ML du backtest
            # pipeline soit satisfaite et que le signal Oracle soit consommable comme
            # univers per-symbol (--ml-batch-id). Idempotent ; échec non bloquant. ──
            if _oracle_out and _oracle_out.get("status") == "completed" and int(_oracle_out.get("n_rows", 0) or 0) > 0:
                try:
                    from modelFactory.synthesize_oracle_predictions import synthesize as _synth_oracle
                    _synth_res = _synth_oracle(
                        _batch_id,
                        start=_oracle_start,
                        end=_oracle_end,
                        **({"artifacts_dir": Path(opts.artifacts_dir)} if _is_path_oracle else {}),
                    )
                    if _is_path_oracle:
                        _require_live_synthesis(_synth_res, day=_oracle_end, batch_id=_batch_id)
                    LOGGER.info(
                        "predict oracle-only batch=%s sync model_predictions result=%s",
                        _batch_id, _synth_res,
                    )
                except Exception as _synth_exc:  # noqa: BLE001
                    if _is_path_oracle:
                        raise RuntimeError("Publication de la politique Oracle parcours échouée") from _synth_exc
                    LOGGER.warning(
                        "predict oracle-only batch=%s sync model_predictions FAILED (non-bloquant): %s",
                        _batch_id, _synth_exc,
                    )
            from modelFactory.oracle.predictions_store import load_oracle_predictions
            preds = load_oracle_predictions(
                engine, batch_id=_batch_id,
                start_date=_oracle_start, end_date=_oracle_end,
                **({"artifacts_dir": Path(opts.artifacts_dir)} if _is_path_oracle else {}),
            )
            persisted_incrementally = True
            _dates_with_data = 1 if not preds.empty else 0
        elif historical_predict_enabled:
            prediction_dates = load_available_trading_dates(
                engine,
                symbols=symbols,
                start_date=cfg.data.training_start_date,
                end_date=cfg.data.training_end_date,
            )
            LOGGER.info(
                "predict historical_backfill enabled symbols=%d start=%s end=%s dates=%d",
                len(symbols),
                cfg.data.training_start_date,
                cfg.data.training_end_date,
                len(prediction_dates),
            )

            # ── Date-by-date parallel : global rank + per-symbol par date ──
            # Chaque worker traite une date complète : global_rank → predict_batch → persist.
            # Les dates sont indépendantes → parallélisation sans contrainte de séquence.
            from concurrent.futures import ThreadPoolExecutor, as_completed
            from threading import Lock
            from modelFactory.predictor import predict_global_rank_history

            _persist_lock = Lock()
            _prediction_parts: list[pd.DataFrame] = []
            _dates_with_data = 0
            _dates_total = len(prediction_dates)

            def _process_date(pred_date: date) -> tuple[str, int]:
                """Traite une date : global_rank → predict_batch → persist. Thread-safe."""
                _ds = pred_date.isoformat()
                # Étape 1 : global rank
                if _batch_id and not _is_directional_bundle:
                    predict_global_rank_history(
                        start_date=_ds,
                        end_date=_ds,
                        batch_id=_batch_id,
                        artifacts_dir=Path(opts.artifacts_dir),
                        engine=engine,
                        symbols=symbols or None,
                    )
                # Étape 2 : per-symbol — non applicable aux batches per-sector
                # OU aux batches sans modèles per-symbol/per-sector (global-only).
                if _per_sector or not _has_ps_models:
                    return (_ds, 0)
                _syms = symbols if _is_directional_bundle else (
                    opts.symbols or load_symbols_for_source(
                        engine, opts.symbol_source, trade_date=pred_date,
                    )
                )
                _part = predict_batch(
                    _syms,
                    Path(opts.artifacts_dir),
                    engine,
                    prediction_date=pred_date,
                    as_of_date=pred_date,
                    persist=False,
                    batch_id=_batch_id,
                    accelerator=opts.accelerator,
                    max_workers=1,  # déjà parallélisé au niveau date
                )
                _rows = 0
                if not _part.empty:
                    with _persist_lock:
                        _prediction_parts.append(_part)
                    _persist_predictions_chunk(
                        _part,
                        operation="insert_predictions_historical_date",
                        prediction_date=pred_date,
                        required=_is_directional_bundle,
                    )
                    _rows = len(_part)
                elif _is_directional_bundle:
                    raise PredictionPersistenceError(
                        "directional_bundle_empty_prediction_date:"
                        f"batch={_batch_id}:date={_ds}"
                    )
                return (_ds, _rows)

            _max_date_workers = max(1, min(getattr(opts, "predict_max_date_workers", 4) or 4, 8))
            LOGGER.info(
                "predict parallel start: %d dates, %d workers",
                _dates_total, _max_date_workers,
            )
            with ThreadPoolExecutor(max_workers=_max_date_workers) as _exec:
                _futures = {_exec.submit(_process_date, d): d for d in prediction_dates}
                _failed_prediction_dates: list[tuple[date, Exception]] = []
                for _future in as_completed(_futures):
                    try:
                        _ds, _rows = _future.result()
                        if _rows > 0:
                            _dates_with_data += 1
                            LOGGER.info(
                                "predict date=%s per_symbol=%d rows → model_predictions (%d/%d dates done)",
                                _ds, _rows, _dates_with_data, _dates_total,
                            )
                        elif _has_ps_models:
                            LOGGER.warning(
                                "predict date=%s ALL SKIPPED — 0 predictions (%d/%d dates done)",
                                _ds, _dates_with_data, _dates_total,
                            )
                    except Exception as _exc:
                        _failed_date = _futures[_future]
                        _failed_prediction_dates.append((_failed_date, _exc))
                        LOGGER.error(
                            "predict date=%s FAILED: %s", _failed_date.isoformat(), _exc,
                        )
            if _is_directional_bundle and _failed_prediction_dates:
                _first_failed_date, _first_failure = _failed_prediction_dates[0]
                raise PredictionPersistenceError(
                    "directional_bundle_backfill_failed:"
                    f"batch={_batch_id}:failed_dates={len(_failed_prediction_dates)}:"
                    f"first_date={_first_failed_date.isoformat()}:first_error={_first_failure}"
                ) from _first_failure
            persisted_incrementally = True
            if _per_sector:
                from modelFactory.synthesize_global_rank_predictions import synthesize

                _synth_out = synthesize(
                    _batch_id,
                    best_h=_resolve_synth_best_h(opts, _batch_id),
                    dip_config=_load_live_dip_config(),
                )
                LOGGER.info("predict per_sector synthèse batch=%s: %s", _batch_id, _synth_out)
                preds = _load_synth_frame_for_range(engine, _batch_id, prediction_dates)
            else:
                non_empty_parts = [part for part in _prediction_parts if not part.empty]
                preds = (
                    pd.concat(non_empty_parts, ignore_index=True)
                    if non_empty_parts
                    else pd.DataFrame(
                        columns=["symbol", "prediction_date", "predicted_proba", "predicted_class", "run_id"]
                    )
                )
                if _dates_with_data == 0:
                    # Filet de sécurité : un batch rank-driven (modèle GLOBAL, ex. __GLOBAL__ ou
                    # secteurs) peut avoir été détecté per_symbol par erreur (entraînement sans
                    # --training-mode per_sector). Si global_rank_history contient des rangs pour
                    # ce batch, on retombe automatiquement sur la synthèse au lieu de sortir 0 rows.
                    _has_ranks = _batch_id is not None
                    if _has_ranks:
                        from modelFactory.synthesize_global_rank_predictions import synthesize
                        try:
                            _synth_fb = synthesize(
                                _batch_id,
                                best_h=_resolve_synth_best_h(opts, _batch_id),
                                dip_config=_load_live_dip_config(),
                            )
                            _ranks_now = _load_synth_frame_for_range(engine, _batch_id, prediction_dates)
                            if not _ranks_now.empty:
                                LOGGER.warning(
                                    "predict 0 per-symbol rows MAIS rangs globaux présents → "
                                    "fallback synthèse batch=%s (status=%s rows=%d)",
                                    _batch_id, _synth_fb.get("status"), len(_ranks_now),
                                )
                                preds = _ranks_now
                                _dates_with_data = 1
                        except Exception as _fb_exc:  # noqa: BLE001
                            LOGGER.error(
                                "predict fallback synthèse échoué batch=%s: %s", _batch_id, _fb_exc,
                            )
                    if _dates_with_data == 0:
                        LOGGER.error(
                            "predict ALL %d DATES SKIPPED — 0 predictions total. "
                            "model_predictions table will be EMPTY. "
                            "Verify: batch_id=%s artifacts_dir=%s has champions for symbol_source=%s",
                            _dates_total, _batch_id, opts.artifacts_dir, opts.symbol_source,
                        )
                    else:
                        LOGGER.info(
                            "predict historical done (fallback synthèse): %d total rows",
                            len(preds),
                        )
                else:
                    LOGGER.info(
                        "predict historical done: %d/%d dates with predictions, %d total rows",
                        _dates_with_data, _dates_total, len(preds),
                    )
                if _is_directional_bundle:
                    _require_directional_bundle_predictions(
                        engine,
                        _batch_id,
                        start_date=prediction_dates[0] if prediction_dates else None,
                        end_date=prediction_dates[-1] if prediction_dates else None,
                        expected_dates=_dates_total,
                    )
        else:
            if _per_sector:
                from modelFactory.predictor import predict_global_rank_history
                from modelFactory.synthesize_global_rank_predictions import synthesize

                _live_day = _resolve_last_bar_date(engine) or universe_date
                from modelFactory.universe_guard import current_universe_size, enforce_min_universe_breadth

                _breadth = current_universe_size(engine, _live_day)
                try:
                    enforce_min_universe_breadth(_breadth, trade_date=_live_day, batch_id=_batch_id)
                except RuntimeError as exc:
                    _safe_print(f"❌ {exc}")
                    raise SystemExit(1) from exc
                _day_str = _live_day.isoformat()
                _ranks = predict_global_rank_history(
                    _day_str,
                    _day_str,
                    _batch_id,
                    artifacts_dir=Path(opts.artifacts_dir),
                    engine=engine,
                )
                LOGGER.info("predict per_sector live ranks %s: %s", _day_str, _ranks)
                _require_live_global_ranks(_ranks, day=_day_str, batch_id=_batch_id)
                _synth_out = synthesize(
                    _batch_id,
                    best_h=_resolve_synth_best_h(opts, _batch_id),
                    dip_config=_load_live_dip_config(),
                    start=_day_str, end=_day_str,
                )
                LOGGER.info("predict per_sector live synthèse batch=%s: %s", _batch_id, _synth_out)
                _require_live_synthesis(_synth_out, day=_day_str, batch_id=_batch_id)
                persisted_incrementally = True
                preds = _load_synth_frame_for_range(engine, _batch_id, [_live_day])
            else:
                if not _has_ps_models:
                    # Batch global-only (rank-driven) : pas de per-symbol à prédire.
                    # Complément live quotidien : calculer les rangs du jour puis
                    # synthétiser model_predictions. Sans cela, global_rank_history et
                    # model_predictions restent vides ce jour → gate de couverture KO.
                    from modelFactory.predictor import predict_global_rank_history as _pgrh_live
                    from modelFactory.synthesize_global_rank_predictions import synthesize as _synth_live

                    _live_day = _resolve_last_bar_date(engine) or universe_date
                    from modelFactory.universe_guard import current_universe_size, enforce_min_universe_breadth

                    _breadth = current_universe_size(engine, _live_day)
                    try:
                        enforce_min_universe_breadth(_breadth, trade_date=_live_day, batch_id=_batch_id)
                    except RuntimeError as exc:
                        _safe_print(f"❌ {exc}")
                        raise SystemExit(1) from exc
                    _day_str = _live_day.isoformat()
                    _ranks = _pgrh_live(
                        _day_str,
                        _day_str,
                        _batch_id,
                        artifacts_dir=Path(opts.artifacts_dir),
                        engine=engine,
                    )
                    LOGGER.info("predict global-only live ranks %s: %s", _day_str, _ranks)
                    _require_live_global_ranks(_ranks, day=_day_str, batch_id=_batch_id)
                    _synth_out = _synth_live(
                        _batch_id,
                        best_h=_resolve_synth_best_h(opts, _batch_id),
                        dip_config=_load_live_dip_config(),
                        start=_day_str, end=_day_str,
                    )
                    LOGGER.info("predict global-only live synthèse batch=%s: %s", _batch_id, _synth_out)
                    _require_live_synthesis(_synth_out, day=_day_str, batch_id=_batch_id)
                    persisted_incrementally = True
                    preds = _load_synth_frame_for_range(engine, _batch_id, [_live_day])
                else:
                    preds = predict_batch(symbols, Path(opts.artifacts_dir), engine, persist=False, batch_id=_batch_id, accelerator=opts.accelerator)

        # ── POINT 2 (2026-08-29) : batch COMBINÉ (Global Ranking + Oracle) →
        #    enchaîner la prédiction Oracle standard pour remplir
        #    oracle_extreme_predictions même si le flux principal est rank-driven.
        #    Détection indépendante : _has_oracle_champions (le bloc _oracle_only
        #    ci-dessus exclut déjà les batchs oracle-only via global_rank_history).
        #    Idempotent (PK batch strict) ; non-bloquant. ──
        if (not _oracle_only) and _has_oracle_champions and _batch_id:
            _oc_start = (
                str(cfg.data.training_start_date or "2020-01-01")
                if historical_predict_enabled else str(universe_date)
            )
            _oc_end = (
                str(cfg.data.training_end_date)
                if historical_predict_enabled else _oc_start
            )
            try:
                from modelFactory.oracle.predict_history import predict_oracle_extreme_history
                _oc_out = predict_oracle_extreme_history(
                    engine, _batch_id, _oc_start, _oc_end,
                    horizon=getattr(opts, "oracle_horizon", None),
                )
                LOGGER.info(
                    "predict combined batch=%s oracle predict result=%s",
                    _batch_id, _oc_out,
                )
                if _is_directional_bundle and (
                    not _oc_out
                    or _oc_out.get("status") != "completed"
                    or int(_oc_out.get("n_rows", 0) or 0) <= 0
                ):
                    raise RuntimeError(f"oracle_prediction_required_but_failed:{_oc_out}")
                # ── Synchro Oracle → model_predictions (même logique que le flux
                #    rank-driven / oracle-only) : peuple model_predictions avec le
                #    signal Oracle (source=oracle_synth) pour la couverture ML et
                #    l'univers per-symbol. Idempotent ; échec non-bloquant. ──
                if _oc_out and _oc_out.get("status") == "completed" and int(_oc_out.get("n_rows", 0) or 0) > 0:
                    try:
                        from modelFactory.synthesize_oracle_predictions import synthesize as _synth_oc
                        _oc_synth = _synth_oc(
                            _batch_id,
                            start=_oc_start if historical_predict_enabled else None,
                            end=_oc_end if historical_predict_enabled else None,
                        )
                        LOGGER.info(
                            "predict combined batch=%s sync oracle_synth result=%s",
                            _batch_id, _oc_synth,
                        )
                    except Exception as _synth_oc_exc:  # noqa: BLE001
                        LOGGER.warning(
                            "predict combined batch=%s sync oracle_synth FAILED (non-bloquant): %s",
                            _batch_id, _synth_oc_exc,
                        )
            except Exception as _oc_exc:  # noqa: BLE001
                if _is_directional_bundle:
                    LOGGER.error("predict bundle oracle FAILED batch=%s: %s", _batch_id, _oc_exc)
                    raise
                LOGGER.warning(
                    "predict combined batch=%s oracle predict FAILED (non-bloquant): %s",
                    _batch_id, _oc_exc,
                )

        # Sprint S4 (A-021) — drift gate / kill switch ML
        drift_decision = None
        try:
            if (not historical_predict_enabled) and (not preds.empty) and "predicted_proba" in preds.columns:
                today_vals = preds["predicted_proba"].dropna().to_numpy()
                baseline_vals = _load_drift_baseline(engine, days=30)
                if today_vals.size >= 5 and baseline_vals.size >= 30:
                    report = compute_drift(
                        today_vals, baseline_vals,
                        model_id=str(preds.get("model_id", ["batch"]).iloc[0]) if "model_id" in preds.columns else "batch",
                    )
                    drift_decision = evaluate_drift_gate(report)
                    preds = apply_kill_switch(drift_decision, preds)
                    persist_kill_switch_event(drift_decision, engine=engine)
                    update_runtime_status(
                        ml_drift_status=drift_decision.drift_status,
                        ml_kill_switch_active=drift_decision.action == "kill_switch_ml",
                    )
        except Exception as exc:  # pragma: no cover - guarded
            LOGGER.warning("ML drift gate evaluation failed: %s", exc)

        if (
            not preds.empty
            and (drift_decision is None or drift_decision.action != "kill_switch_ml")
            and not persisted_incrementally
        ):
            _persist_predictions_chunk(
                preds,
                operation="insert_predictions_batch",
                required=_is_directional_bundle,
            )
            if _is_directional_bundle:
                _pred_dates = pd.to_datetime(preds["prediction_date"], errors="coerce").dropna()
                _require_directional_bundle_predictions(
                    engine,
                    _batch_id,
                    start_date=_pred_dates.min().date() if not _pred_dates.empty else None,
                    end_date=_pred_dates.max().date() if not _pred_dates.empty else None,
                    expected_dates=int(_pred_dates.dt.date.nunique()) if not _pred_dates.empty else 1,
                )
        elif drift_decision is not None and drift_decision.action == "kill_switch_ml":
            LOGGER.warning(
                "predict batch persistence skipped reason=ml_kill_switch_active rows=%d decision=%s",
                len(preds),
                drift_decision.reason,
            )
        elif _is_directional_bundle and not historical_predict_enabled and preds.empty:
            raise PredictionPersistenceError(
                f"directional_bundle_predictions_missing:batch={_batch_id}:live_frame_empty"
            )

        print(f"\n{'=' * 60}")
        print(f"  Model Factory — Predictions: {len(preds)} rows")
        if drift_decision is not None:
            print(f"  ML drift status: {drift_decision.drift_status}  gate: {drift_decision.gate}")
        print(f"{'=' * 60}")
        if not preds.empty:
            print(preds.to_string(index=False))
        finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
        _emit_run_summary(_build_run_summary(
            mode="predict",
            run_id=run_id,
            opts=opts,
            cfg=cfg,
            started_at=started_at,
            finished_at=finished_at,
            symbols_total=len(symbols),
            completed=int(len(preds)),
            skipped=max(0, len(symbols) - int(len(preds))),
            failed=0,
            quarantined=0,
            drift_decision=drift_decision,
        ))


def _load_drift_baseline(engine, *, days: int = 30):
    """Charge la baseline de prédictions pour le drift monitor (best-effort)."""
    import numpy as np
    from sqlalchemy import text
    baseline_start = (datetime.now(timezone.utc) - timedelta(days=int(days))).date()
    try:
        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT predicted_proba FROM model_predictions
                    WHERE prediction_date >= :baseline_start
                      AND predicted_proba IS NOT NULL
                    """
                ),
                {"baseline_start": baseline_start},
            ).fetchall()
        return np.asarray([r[0] for r in rows if r[0] is not None], dtype=float)
    except Exception:  # pragma: no cover - best effort
        import numpy as np
        return np.asarray([], dtype=float)


# ---------------------------------------------------------------------------
# Phase 4.2.h — run_summary ML standardisé.
# ---------------------------------------------------------------------------

def _emit_run_summary(summary: dict[str, object]) -> None:
    print(
        f"{RUN_SUMMARY_PREFIX}{json.dumps(summary, ensure_ascii=False, sort_keys=True, default=str)}",
        flush=True,
    )


def _build_run_summary(
    *,
    mode: str,
    run_id: str,
    opts: argparse.Namespace,
    cfg: TrainingConfig,
    started_at: datetime,
    finished_at: datetime,
    symbols_total: int,
    completed: int,
    skipped: int,
    failed: int,
    quarantined: int,
    drift_decision: object | None = None,
) -> dict[str, object]:
    from modelFactory.features import fingerprint as compute_feature_fingerprint
    runtime_status = snapshot_runtime_status()
    feature_fp = compute_feature_fingerprint(
        include_sentiment=cfg.data.include_sentiment_features,
        feature_set=cfg.data.feature_set,
        include_cross_sectional=cfg.data.enable_cross_sectional_features,
        include_screener_scores=cfg.data.include_screener_scores,
        include_short_score=cfg.data.include_short_score_features,
        include_fundamentals=cfg.data.include_fundamentals_features,
        include_factors=cfg.data.include_factors_features,
        include_macro_regime=cfg.data.include_macro_regime_features,
    )
    payload: dict[str, object] = {
        "run_id": run_id,
        "mode": mode,
        "started_at": started_at.isoformat(timespec="seconds"),
        "finished_at": finished_at.isoformat(timespec="seconds"),
        "duration_seconds": round((finished_at - started_at).total_seconds(), 2),
        "walkforward_enabled": bool(getattr(opts, "walkforward", False)),
        "ml_mode": str(getattr(opts, "ml_mode", "rebuild-all")),
        "training_start_date": cfg.data.training_start_date.isoformat() if cfg.data.training_start_date is not None else None,
        "training_end_date": cfg.data.training_end_date.isoformat() if cfg.data.training_end_date is not None else None,
        "symbol_source": str(getattr(opts, "symbol_source", "tradable-universe")),
        "historical_prediction_range_enabled": bool(mode == "predict" and cfg.data.training_end_date is not None),
        "oracle_shadow": bool(getattr(opts, "oracle_shadow", False)),
        "universe_date": (getattr(opts, "universe_date", None) or cfg.data.training_end_date or date.today()).isoformat(),
        "debug_train_enabled": bool(getattr(opts, "debug_train", False)),
        "heartbeat_interval_seconds": float(getattr(opts, "heartbeat_interval_seconds", DEFAULT_HEARTBEAT_INTERVAL_SECONDS) or 0.0),
        "watchdog_timeout_seconds": int(getattr(opts, "watchdog_timeout_seconds", 0) or 0),
        "last_heartbeat_at": runtime_status.get("last_heartbeat_at"),
        "heartbeat_count": int(runtime_status.get("heartbeat_count", 0) or 0),
        "progress_live": False,
        "progress_label": str(runtime_status.get("progress_label") or "🧠 Progression ML Train"),
        "progress_total": int(runtime_status.get("progress_total", symbols_total) or symbols_total),
        "progress_current": int(runtime_status.get("progress_current", completed + skipped + failed) or (completed + skipped + failed)),
        "progress_item": runtime_status.get("progress_item"),
        "current_symbol": runtime_status.get("current_symbol"),
        "current_symbol_index": int(runtime_status.get("current_symbol_index", 0) or 0),
        "current_symbol_total": int(runtime_status.get("current_symbol_total", symbols_total) or symbols_total),
        "current_phase": runtime_status.get("current_phase"),
        "phase_detail": runtime_status.get("phase_detail"),
        "current_epoch": runtime_status.get("current_epoch"),
        "total_epochs": runtime_status.get("total_epochs"),
        "current_split_index": runtime_status.get("current_split_index"),
        "feature_fingerprint": feature_fp,
        "feature_columns": list(get_feature_columns(
            include_sentiment=cfg.data.include_sentiment_features,
            feature_set=cfg.data.feature_set,
            include_cross_sectional=cfg.data.enable_cross_sectional_features,
            include_screener_scores=cfg.data.include_screener_scores,
            include_short_score=cfg.data.include_short_score_features,
            include_fundamentals=cfg.data.include_fundamentals_features,
            include_factors=cfg.data.include_factors_features,
            include_macro_regime=cfg.data.include_macro_regime_features,
            include_score_components=cfg.data.include_score_components,
            include_volume_features=(cfg.data.include_volume_features and cfg.data.feature_whitelist_enabled),
            feature_whitelist_enabled=cfg.data.feature_whitelist_enabled,
            feature_whitelist=cfg.data.feature_whitelist,
        )),
        "champion_min_runs": int(getattr(opts, "champion_min_runs", 0)),
        "champion_min_days": int(getattr(opts, "champion_min_days", 0)),
        "reproducibility_seed": int(cfg.reproducibility.seed),
        "reproducibility_deterministic": bool(cfg.reproducibility.deterministic),
        "reproducibility_deterministic_applied": bool(runtime_status.get("reproducibility_deterministic_applied", False)),
        "symbols_total": int(symbols_total),
        "symbols_completed": int(completed),
        "symbols_skipped": int(skipped),
        "symbols_failed": int(failed),
        "symbols_quarantined": int(quarantined),
        "prediction_artifact_issue_count": int(runtime_status.get("prediction_artifact_issue_count", 0) or 0),
        "prediction_fallback_count": int(runtime_status.get("prediction_fallback_count", 0) or 0),
        "prediction_calibration_fallback_count": int(runtime_status.get("prediction_calibration_fallback_count", 0) or 0),
        "prediction_db_issue_count": int(runtime_status.get("prediction_db_issue_count", 0) or 0),
        "last_artifact_issue_reason": runtime_status.get("last_artifact_issue_reason"),
        "last_artifact_issue_path": runtime_status.get("last_artifact_issue_path"),
        "last_db_issue_operation": runtime_status.get("last_db_issue_operation"),
        "last_db_issue_reason": runtime_status.get("last_db_issue_reason"),
        "last_fallback_reason": runtime_status.get("last_fallback_reason"),
        "last_requested_model": runtime_status.get("last_requested_model"),
        "last_served_model": runtime_status.get("last_served_model"),
        "last_decision_threshold": runtime_status.get("last_decision_threshold"),
        "last_calibration_method": runtime_status.get("last_calibration_method"),
        "last_prediction_symbol": runtime_status.get("last_prediction_symbol"),
        "last_prediction_date": runtime_status.get("last_prediction_date"),
        "resolved_accelerator": runtime_status.get("resolved_accelerator"),
        "resolved_device_name": runtime_status.get("resolved_device_name"),
    }
    # Sprint S4 (A-021) — exposition policy gate ML drift
    from modelFactory.drift_policy import summary_fields as _drift_summary_fields
    payload.update(_drift_summary_fields(drift_decision))  # type: ignore[arg-type]
    payload["drift_status"] = payload.get("ml_drift_status")
    payload["gate_status"] = "disabled" if bool(payload.get("ml_kill_switch_active")) else "enabled"
    payload["fallback_reason"] = payload.get("last_fallback_reason") or payload.get("last_artifact_issue_reason")
    payload["selected_model"] = payload.get("last_served_model")
    payload["decision_threshold"] = payload.get("last_decision_threshold")
    payload["calibration_method"] = payload.get("last_calibration_method")
    return attach_schema_version(payload, version=1)
