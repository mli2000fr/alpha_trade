"""Services d'orchestration légère des pipelines depuis l'IHM Streamlit."""
from __future__ import annotations

import os
import json
import queue
import re
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
from pathlib import Path
from typing import Literal

from core.ml_selection_contract import MLFirstSelectionContract, SelectionCapacity
from common.capital_presets import get_capital_preset_by_key, resolve_capital_preset_for_equity
from common.universe_files import (
    default_universe_file_source_or,
    is_universe_file_source,
    normalize_universe_file_source,
)

from database.selector_reference import normalize_symbol_source
from event_sentiment.config import EventSentimentConfig
from event_sentiment.signal_aggregator import SentimentBoostConfig
from screener.models import ScreenerConfig
from selector.strict_filter_profiles import STRICT_SWING_CASH_FILTERS  # alias → core.filter_profiles (Sprint S14)
from modelFactory.feature_profiles import (
    DIRECTIONAL_TARGET_DOWN_THRESHOLD,
    DIRECTIONAL_TARGET_HORIZON,
    DIRECTIONAL_TARGET_UP_THRESHOLD,
)
from ihm.services.pipeline_ml_defaults import (
    DEFAULT_ML_CATBOOST_LOSS_FUNCTION,  # Sprint S12 — constantes ML extraites
    DEFAULT_ML_ARTIFACTS_DIR,
    DEFAULT_ML_BATCH_SIZE,
    DEFAULT_ML_BENCHMARK_SYMBOL,
    DEFAULT_ML_CALIBRATION_MAX_ITER,
    DEFAULT_ML_CALIBRATION_METHOD,
    DEFAULT_ML_CALIBRATION_MIN_SAMPLES,
    DEFAULT_ML_CANDIDATE_DECISION_THRESHOLDS,
    DEFAULT_ML_CANDIDATE_DOWN_THRESHOLDS,
    DEFAULT_ML_CANDIDATE_HORIZONS,
    DEFAULT_ML_CANDIDATE_UP_THRESHOLDS,
    DEFAULT_ML_CATBOOST_DEPTH,
    DEFAULT_ML_CATBOOST_ITERATIONS,
    DEFAULT_ML_CATBOOST_LEARNING_RATE,
    # LightGBM tuning
    DEFAULT_ML_LGBM_TUNING_ENABLED,
    DEFAULT_ML_LGBM_REG_ALPHA,
    DEFAULT_ML_LGBM_REG_LAMBDA,
    DEFAULT_ML_LGBM_MIN_CHILD_SAMPLES,
    DEFAULT_ML_LGBM_SUBSAMPLE,
    DEFAULT_ML_LGBM_COLSAMPLE_BYTREE,
    # CatBoost tuning
    DEFAULT_ML_CATBOOST_TUNING_ENABLED,
    DEFAULT_ML_CATBOOST_L2_LEAF_REG,
    DEFAULT_ML_CATBOOST_BORDER_COUNT,
    DEFAULT_ML_CATBOOST_RANDOM_STRENGTH,
    DEFAULT_ML_CATBOOST_BAGGING_TEMPERATURE,
    DEFAULT_ML_CATBOOST_OD_TYPE,
    DEFAULT_ML_CATBOOST_OD_WAIT,
    # Filtrage liquidité
    DEFAULT_ML_ENABLE_LIQUIDITY_FILTER,
    DEFAULT_ML_LIQUIDITY_MIN_AVG_VOLUME_20D,
    DEFAULT_ML_LIQUIDITY_MIN_MARKET_CAP,
    DEFAULT_ML_LIQUIDITY_MAX_MARKET_CAP,
    DEFAULT_ML_LIQUIDITY_MAX_AVG_HIGH_LOW_RANGE_PCT,
    DEFAULT_ML_LIQUIDITY_MIN_DAILY_DOLLAR_VOLUME,
    DEFAULT_ML_LIQUIDITY_MIN_PRICE,
    DEFAULT_ML_LIQUIDITY_MAX_SPREAD_BPS,
    DEFAULT_ML_LIQUIDITY_SPREAD_FALLBACK_MODE,
    DEFAULT_ML_LIQUIDITY_SPREAD_MAX_QUOTE_AGE_DAYS,
    DEFAULT_ML_CROSS_SECTIONAL_MIN_UNIVERSE,
    DEFAULT_ML_DEBUG_TRAIN,
    DEFAULT_ML_DECISION_THRESHOLD,
    DEFAULT_ML_DEFAULT_CHAMPION,
    DEFAULT_ML_FEATURE_SET,
    DEFAULT_ML_FORECAST_HORIZON,
    DEFAULT_ML_HEARTBEAT_INTERVAL_SECONDS,
    DEFAULT_ML_HIDDEN_SIZE,
    DEFAULT_ML_INCLUDE_SCREENER_SCORES,
    DEFAULT_ML_INCLUDE_SENTIMENT,
    DEFAULT_ML_INCLUDE_SHORT_SCORE,
    DEFAULT_ML_INCLUDE_MACRO_VIX,
    DEFAULT_ML_INCLUDE_MACRO_VIX3M,
    DEFAULT_ML_INCLUDE_MACRO_VXN,
    DEFAULT_ML_INCLUDE_MACRO_MOVE,
    DEFAULT_ML_INCLUDE_FUNDAMENTALS,
    DEFAULT_ML_INCLUDE_FACTORS,
    DEFAULT_ML_INCLUDE_VOLUME_FEATURES,
    DEFAULT_ML_INCLUDE_MACRO_REGIME,
    DEFAULT_ML_INCLUDE_SCORE_COMPONENTS,
    DEFAULT_ML_GLOBAL_MODEL_ONLY,
    DEFAULT_ML_EXCLUDE_PER_SYMBOL_PER_SECTOR,
    DEFAULT_ML_ENABLE_ORACLE_MODEL,
    DEFAULT_ML_ORACLE_MODEL_ONLY,
    DEFAULT_ML_RANKING_TOP_K_FEATURES,
    DEFAULT_ML_GLOBAL_RANKING_MAX_SYMBOLS,
    DEFAULT_ML_PER_SYMBOL_MAX_SYMBOLS,
    DEFAULT_ML_ENABLE_LIGHTGBM,
    DEFAULT_ML_ENABLE_CATBOOST,
    DEFAULT_ML_ENABLE_GLOBAL_MODEL,
    DEFAULT_ML_ENABLE_GLOBAL_STACKING,
    DEFAULT_ML_ENABLE_GLOBAL_CHALLENGER,
    DEFAULT_ML_GLOBAL_CHAMPION,
    DEFAULT_ML_GLOBAL_MODEL_NAME,
    DEFAULT_ML_ENABLE_CROSS_SECTIONAL,
    DEFAULT_ML_INCLUDE_DIRECTIONAL_FEATURES,
    DEFAULT_ML_SELECT_CHAMPION,
    DEFAULT_ML_OPTIMIZE_THRESHOLDS,
    DEFAULT_ML_OPTIMIZE_TARGET,
    DEFAULT_ML_LGBM_LEARNING_RATE,
    DEFAULT_ML_LGBM_MAX_DEPTH,
    DEFAULT_ML_LGBM_N_ESTIMATORS,
    DEFAULT_ML_LOG_LEVEL,
    DEFAULT_ML_MAX_ACTION_RATE,
    DEFAULT_ML_MAX_EPOCHS,
    DEFAULT_ML_PATIENCE,
    DEFAULT_ML_MAX_WORKERS,
    DEFAULT_ML_MIN_ACTION_RATE,
    DEFAULT_ML_MIN_PRECISION_LONG,
    DEFAULT_ML_MIN_TRADES_FRACTION,
    DEFAULT_ML_MODE,
    DEFAULT_ML_SEQUENCE_LENGTH,
    DEFAULT_ML_TARGET_DOWN_THRESHOLD,
    DEFAULT_ML_TARGET_MODE,
    DEFAULT_ML_TARGET_SKIP_VOL_SCALING,
    DEFAULT_ML_TARGET_EXCESS_VS_SPY,
    DEFAULT_ML_TARGET_INTRA_SECTOR_RANK,
    DEFAULT_ML_TARGET_THRESHOLD_TERNARY_INTRA_SECTOR,
    DEFAULT_ML_TARGET_THRESHOLD_TERNARY_QUANTILE,
    DEFAULT_ML_PREDICT_MAX_DATE_WORKERS,
    DEFAULT_ML_TARGET_UP_THRESHOLD,
    DEFAULT_ML_TERNARY_WEIGHT_SHORT,
    DEFAULT_ML_TERNARY_WEIGHT_FLAT,
    DEFAULT_ML_TERNARY_WEIGHT_LONG,
    DEFAULT_ML_TERNARY_THRESHOLD_SHORT,
    DEFAULT_ML_TERNARY_THRESHOLD_LONG,
    DEFAULT_ML_TERNARY_TOP2_MARGIN,
    default_ml_training_dates,
    DEFAULT_ML_WALKFORWARD,
    DEFAULT_ML_WATCHDOG_TIMEOUT_SECONDS,
    DEFAULT_ML_WF_MAX_SPLITS,
    DEFAULT_ML_WF_MIN_TRAIN_SIZE,
    DEFAULT_ML_WF_STEP_SIZE,
    DEFAULT_ML_WF_TEST_SIZE,
    DEFAULT_ML_WF_VAL_SIZE,
    RECOMMENDED_ML_DEBUG_GPU_ACCELERATOR,
    RECOMMENDED_ML_DEBUG_GPU_DEBUG_TRAIN,
    RECOMMENDED_ML_DEBUG_GPU_HEARTBEAT_INTERVAL_SECONDS,
    RECOMMENDED_ML_DEBUG_GPU_LOG_LEVEL,
    RECOMMENDED_ML_DEBUG_GPU_MAX_EPOCHS,
    RECOMMENDED_ML_DEBUG_GPU_MAX_WORKERS,
    RECOMMENDED_ML_DEBUG_GPU_WALKFORWARD,
    RECOMMENDED_ML_DEBUG_GPU_WATCHDOG_TIMEOUT_SECONDS,
    RECOMMENDED_ML_DEBUG_RAPIDE_ACCELERATOR,
    RECOMMENDED_ML_DEBUG_TRAIN_DEBUG_TRAIN,
    RECOMMENDED_ML_DEBUG_TRAIN_HEARTBEAT_INTERVAL_SECONDS,
    RECOMMENDED_ML_DEBUG_TRAIN_LOG_LEVEL,
    RECOMMENDED_ML_DEBUG_TRAIN_MAX_EPOCHS,
    RECOMMENDED_ML_DEBUG_TRAIN_MAX_WORKERS,
    RECOMMENDED_ML_DEBUG_TRAIN_WALKFORWARD,
    RECOMMENDED_ML_DEBUG_TRAIN_WATCHDOG_TIMEOUT_SECONDS,
    RECOMMENDED_ML_PROD_SWING_ACCELERATOR,
    RECOMMENDED_ML_PROD_SWING_DEBUG_TRAIN,
    RECOMMENDED_ML_PROD_SWING_HEARTBEAT_INTERVAL_SECONDS,
    RECOMMENDED_ML_PROD_SWING_LOG_LEVEL,
    RECOMMENDED_ML_PROD_SWING_MAX_EPOCHS,
    RECOMMENDED_ML_PROD_SWING_MAX_WORKERS,
    RECOMMENDED_ML_PROD_SWING_WALKFORWARD,
    RECOMMENDED_ML_PROD_SWING_WATCHDOG_TIMEOUT_SECONDS,
    is_catboost_available,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ML_TRAIN_SYMBOL_SOURCE = "universe-file:univers_filtred_tradable.txt"
DEFAULT_ML_PREDICT_SYMBOL_SOURCE = "universe-file:univers_filtred_tradable.txt"
DEFAULT_SCREENER_CONFIG = ScreenerConfig.strict_swing_cash()


def _resolve_bars_provider_for_ihm() -> str:
    """Lit ``market_data.bars_provider`` (Phase 6 plan_eodhd.md §5.6).

    Retourne ``'alpaca'`` (défaut) ou ``'eodhd'``. Échec config -> ``'alpaca'``
    pour préserver le comportement historique de l'IHM.
    """
    try:
        from common.config_loader import load_config
        cfg = load_config() or {}
    except Exception:
        return "alpaca"
    return str((cfg.get("market_data") or {}).get("bars_provider", "alpaca")).lower()


def _resolve_screener_custom_universe_file_from_config() -> str | None:
    """Lit ``screener.custom_universe_file`` depuis ``config.yaml``.

    Retourne le chemin si présent et non vide, sinon None.
    """
    try:
        from common.config_loader import load_config
        cfg = load_config() or {}
    except Exception:
        return None
    raw = str((cfg.get("screener") or {}).get("custom_universe_file", "")).strip()
    return raw or None


DEFAULT_SCREENER_CHUNK_SIZE = DEFAULT_SCREENER_CONFIG.chunk_size
DEFAULT_SCREENER_BENCHMARK_SYMBOL = DEFAULT_SCREENER_CONFIG.benchmark_symbol
DEFAULT_SCREENER_LIQUIDITY_THRESHOLD_USD = DEFAULT_SCREENER_CONFIG.liquidity_threshold_usd
DEFAULT_SCREENER_MIN_RELATIVE_STRENGTH_INDEX = DEFAULT_SCREENER_CONFIG.min_relative_strength_index
DEFAULT_SCREENER_HISTORICAL_RANGE_LOOKBACK_DAYS = DEFAULT_SCREENER_CONFIG.historical_range_lookback_days
DEFAULT_SCREENER_MIN_HISTORICAL_RANGE_SCORE = DEFAULT_SCREENER_CONFIG.min_historical_range_score
DEFAULT_SCREENER_FIRST_PASS_WINDOW_DAYS = DEFAULT_SCREENER_CONFIG.first_pass_window_days
DEFAULT_SCREENER_ENABLE_TWO_PASS_LOADING = DEFAULT_SCREENER_CONFIG.enable_two_pass_loading
DEFAULT_SELECTOR_CHUNK_SIZE = 500
DEFAULT_SELECTOR_SELECTION_SIZE = 50
DEFAULT_SELECTOR_SHORT_SELECTION_SIZE = 20  # Plan v2 Sprint 5 — candidats short
DEFAULT_SELECTOR_MAX_ANOMALY_COUNT = 20
DEFAULT_SELECTOR_SECTOR_CAP_RATIO = 0.30
DEFAULT_SELECTOR_LOG_LEVEL = "INFO"
DEFAULT_SELECTOR_LIQUIDITY_THRESHOLD = STRICT_SWING_CASH_FILTERS.min_avg_dollar_volume_20d
DEFAULT_SELECTOR_MIN_CLOSE = STRICT_SWING_CASH_FILTERS.min_close
DEFAULT_SELECTOR_MAX_VOLATILITY_RATIO = STRICT_SWING_CASH_FILTERS.max_volatility_ratio
DEFAULT_SELECTOR_MIN_RELATIVE_STRENGTH_INDEX = STRICT_SWING_CASH_FILTERS.min_relative_strength_index
DEFAULT_SELECTOR_MIN_HIGH_52W_PROXIMITY = STRICT_SWING_CASH_FILTERS.min_high_52w_proximity
DEFAULT_SELECTOR_MIN_WEEKLY_TREND_SCORE = STRICT_SWING_CASH_FILTERS.min_weekly_trend_score
DEFAULT_SELECTOR_MIN_ATR_PCT_20 = STRICT_SWING_CASH_FILTERS.min_atr_pct_20
DEFAULT_SELECTOR_MAX_ATR_PCT_20 = STRICT_SWING_CASH_FILTERS.max_atr_pct_20
DEFAULT_SELECTOR_MIN_MARKET_CAP = STRICT_SWING_CASH_FILTERS.min_market_cap
DEFAULT_SELECTOR_MIN_BETA_126 = STRICT_SWING_CASH_FILTERS.min_beta_126
DEFAULT_SELECTOR_MAX_SPREAD_BPS = STRICT_SWING_CASH_FILTERS.max_spread_bps
DEFAULT_SELECTOR_EARNINGS_BLACKOUT_DAYS = STRICT_SWING_CASH_FILTERS.earnings_blackout_days
DEFAULT_EVENT_SENTIMENT_CONFIG = EventSentimentConfig()
DEFAULT_EVENT_SENTIMENT_PENDING_LIMIT = DEFAULT_EVENT_SENTIMENT_CONFIG.sentiment_pending_limit
DEFAULT_EVENT_SENTIMENT_PENDING_MAX_BATCHES_PER_RUN = (
    DEFAULT_EVENT_SENTIMENT_CONFIG.sentiment_pending_max_batches_per_run
)
DEFAULT_EVENT_SENTIMENT_FINBERT_BATCH_SIZE = DEFAULT_EVENT_SENTIMENT_CONFIG.finbert_batch_size
DEFAULT_EVENT_SENTIMENT_FEATURE_FLUSH_EVERY_N_BATCHES = (
    DEFAULT_EVENT_SENTIMENT_CONFIG.feature_flush_every_n_pending_batches
)
RECOMMENDED_EVENT_SENTIMENT_PENDING_LIMIT = 20000
RECOMMENDED_EVENT_SENTIMENT_PENDING_MAX_BATCHES_PER_RUN = 30
RECOMMENDED_EVENT_SENTIMENT_FINBERT_BATCH_SIZE = 64
DEFAULT_SIGNAL_AGGREGATOR_CONFIG = SentimentBoostConfig()
DEFAULT_SIGNAL_AGGREGATOR_SENTIMENT_WEIGHT = DEFAULT_SIGNAL_AGGREGATOR_CONFIG.sentiment_weight
DEFAULT_SIGNAL_AGGREGATOR_MACRO_WEIGHT = DEFAULT_SIGNAL_AGGREGATOR_CONFIG.macro_sector_weight
DEFAULT_SIGNAL_AGGREGATOR_LOOKBACK_DAYS = DEFAULT_SIGNAL_AGGREGATOR_CONFIG.lookback_days
DEFAULT_SIGNAL_AGGREGATOR_MIN_NEWS_COUNT = DEFAULT_SIGNAL_AGGREGATOR_CONFIG.min_news_count
DEFAULT_SIGNAL_AGGREGATOR_TIME_DECAY_HALF_LIFE_DAYS = DEFAULT_SIGNAL_AGGREGATOR_CONFIG.time_decay_half_life_days
DEFAULT_SIGNAL_AGGREGATOR_LOG_LEVEL = "INFO"
DEFAULT_DATA_INTEGRITY_QUOTES_BATCH_SIZE = 200
DEFAULT_DATA_INTEGRITY_PROVIDER_SLEEP_SECONDS = 1.1
DEFAULT_DATA_INTEGRITY_EARNINGS_LOG_EVERY = 25
DEFAULT_DATA_INTEGRITY_EARNINGS_BATCH_SIZE = 50
DEFAULT_DATA_INTEGRITY_EARNINGS_RESUME = True
DEFAULT_DATA_INTEGRITY_FUNDAMENTALS_LOG_EVERY = 50
DEFAULT_EODHD_WRITE_COMMIT_EVERY_SYMBOLS = 100
DEFAULT_EODHD_ENABLE_STOOQ_CROSS_CHECK = False

# --- Défauts swing trade (cf. prompt/refactor/audit_ihm_pipeline_options.md) ---
# Risk management — sizing prudent compte cash 100k$
DEFAULT_RISK_PER_TRADE_PCT = 0.01            # 1 % du capital risqué par trade
DEFAULT_RISK_MAX_POSITIONS = 15              # 15 positions max (vs 20 backend)
DEFAULT_RISK_MAX_POSITION_WEIGHT = 0.08      # 8 % max par ligne
DEFAULT_RISK_MAX_SECTOR_WEIGHT = 0.30        # 30 % max par secteur
DEFAULT_RISK_MIN_POSITION_NOTIONAL = 500.0   # ticket minimum en dollars
DEFAULT_RISK_SCORE_WEIGHT = 0.55             # biais plus prudent vers le signal quantitatif
DEFAULT_RISK_PREDICTION_WEIGHT = 0.45        # ML conservé mais moins dominant par défaut
DEFAULT_RISK_CORRELATION_THRESHOLD = 0.80
DEFAULT_RISK_CORRELATION_LOOKBACK_DAYS = 60
DEFAULT_RISK_CORRELATION_MIN_OVERLAP = 40
DEFAULT_RISK_ENABLE_KELLY = False
DEFAULT_RISK_PAYOFF_RATIO = 1.5
DEFAULT_RISK_KELLY_FRACTION_MULTIPLIER = 0.25
DEFAULT_RISK_MAX_PORTFOLIO_DRAWDOWN_PCT = 0.15
DEFAULT_RISK_MAX_DAILY_LOSS_PCT = 0.05
DEFAULT_RISK_TARGET_ANNUAL_VOL = 0.0
DEFAULT_RISK_VOL_TARGET_LOOKBACK_DAYS = 60
DEFAULT_RISK_MIN_ML_COVERAGE_RATIO = 0.95    # en-dessous: mieux vaut repasser quant-only / durcir la validation
DEFAULT_RISK_LOG_LEVEL = "INFO"
# P2-1 (2026-08-13) — allocation des poids live
DEFAULT_RISK_SIZING_MODE = "atr"             # atr = legacy ; sinon equal_weight | conviction_weighted | rank_weighted
DEFAULT_RISK_SECTOR_MULTIPLIERS_PATH = "config/p21_sector_multipliers.json"
# Execution — swing cash batch
DEFAULT_EXEC_SUBMISSION_WINDOW = "both"      # post_close + pre_open (batch quotidien)
DEFAULT_EXEC_TAKE_PROFIT_PCT = 0.08
DEFAULT_EXEC_TRAILING_STOP_PCT = 0.05
DEFAULT_EXEC_MAX_ENTRY_GAP_PCT = 0.0
# Sprint 2026-05 — SL dédié aux achats manuels orphelins adoptés par le watcher.
DEFAULT_EXEC_MANUAL_BUY_SL_PCT = 0.05
DEFAULT_EXEC_TRAILING_TRIGGER = "multiple_r"
DEFAULT_EXEC_TRAILING_R_MULTIPLE = 1.0
DEFAULT_EXEC_TRAILING_PROFIT_PCT = 0.03
# Execution — protection transition (timeout/poll trigger trailing)
DEFAULT_EXEC_PROTECTION_TRANSITION_TIMEOUT_SECONDS = 120
DEFAULT_EXEC_PROTECTION_TRANSITION_POLL_INTERVAL_SECONDS = 5.0
DEFAULT_EXEC_DEBUG = False
# Selector — alpha scanner stage 2
DEFAULT_SELECTOR_REQUIRE_ABOVE_MA200 = True

# Product defaults shared with the fresh Pipeline page (not its transient session).
DEFAULT_PIPELINE_CAPITAL_PRESET_KEY = "capital_2001_5000"
PAGE_SENTIMENT_DEFAULTS = {
    "sentiment_scoring_mode": "standard_and_contextual",
    "sentiment_enable_contextual_scoring": True,
    "sentiment_min_relevance_score": 0.0,
    "sentiment_pending_limit": RECOMMENDED_EVENT_SENTIMENT_PENDING_LIMIT,
    "sentiment_pending_max_batches_per_run": 0,
    "sentiment_finbert_batch_size": RECOMMENDED_EVENT_SENTIMENT_FINBERT_BATCH_SIZE,
    "sentiment_feature_flush_every_n_batches": DEFAULT_EVENT_SENTIMENT_FEATURE_FLUSH_EVERY_N_BATCHES,
    "sentiment_contextual_min_relevance": 0.3,
    "sentiment_contextual_max_pairs": 50000,
}
# Corporate actions sync — fenêtre custom + batching (cf. audit_ihm_pipeline_options)
DEFAULT_CA_SKIP_EXISTING = False
DEFAULT_CA_USE_CUSTOM_WINDOW = False
DEFAULT_CA_WINDOW_LOOKBACK_DAYS = 7  # J-7 → trade_date par défaut quand custom-window activé
DEFAULT_CA_BATCH_SIZE = 25

AccountUsage = Literal["none", "alpaca"]
MLAccelerator = Literal["auto", "cpu", "gpu"]
MLGlobalModelName = Literal["catboost", "lightgbm", "xgboost"]
MLTargetMode = Literal["binary", "swing_cash", "ternary", "regression"]
MLFeatureSet = Literal["v1", "expert"]
MLCalibrationMethod = Literal["none", "platt"]
MLDefaultChampion = Literal["lstm_attention", "lightgbm", "catboost"]
MLMode = Literal["rebuild-all", "rebuild-missing", "refresh-stale"]
MLTrainSymbolSource = str
DataIntegritySymbolSource = Literal[
    "active_tradable",
    "stock_scores",
    "stock_scores_history",
    "stock_scores_all",
    "stock_bars_daily",
]
NewsImportSymbolSource = str
ExecutionSubmissionWindow = Literal["post_close", "pre_open", "both"]
ExecutionTrailingTrigger = Literal["multiple_r", "profit_pct"]
PipelineExecutionStatus = Literal["starting", "running", "completed", "failed", "timeout"]
WorkflowStartStep = Literal["1", "3"]
SentimentScoringMode = Literal["standard_only", "contextual_only", "standard_and_contextual"]
FundamentalsProvider = Literal["eodhd", "finnhub"]


@dataclass(frozen=True, slots=True)
class PipelineLaunchOptions:
    """Options saisies dans l'IHM pour lancer une étape du pipeline."""

    account_id: str | None = None
    llm_filter_enabled: bool = False
    llm_filter_run_id: str | None = None
    llm_specific_protections: bool | None = None  # None = default from config.yaml.
    options_filter_enabled: bool = False
    options_filter_run_id: str | None = None
    trade_date: str | None = None
    capital_preset_key: str | None = None
    # Si True, écrase ``trade_date`` au lancement par le snapshot_date le plus
    # récent <= trade_date présent dans ``stock_scores_history`` (avec
    # sélection classée). Permet de continuer un workflow démarré la veille même
    # après réouverture de la session Streamlit (qui ré-initialise trade_date à
    # date.today()). Décochez pour forcer la date du jour.
    force_trade_date_to_latest_snapshot: bool = True
    risk_account_equity: float = 100_000.0
    execution_mode: Literal["simulate", "paper", "live"] = "simulate"
    execution_run_id: str | None = None
    execution_live_approval_token: str | None = None
    execution_run_plan_file: str | None = None
    q051_paper_enabled: bool = False  # Explicit scheduled strategy, not a global risk override.
    q051_run_id: str | None = None
    q051_profile_id: str = 'q051_vol20_regime_v1'  # Frozen with10/11/12, independent of later config edits.
    allow_fractional_shares: bool = True
    allow_outside_rth: bool = False
    auto_rebalance: bool = False
    # Défauts swing cash : compte cash + swing only désactivé (post-PDT FINRA 2026-06-04)
    # Le day trading intraday est autorisé sans restriction depuis la suppression de la règle PDT.
    execution_account_type: Literal["margin", "cash"] = "cash"
    execution_swing_only: bool = False
    # Stratégie de protection (sortie) — P1
    execution_submission_window: ExecutionSubmissionWindow = "both"
    execution_take_profit_pct: float = DEFAULT_EXEC_TAKE_PROFIT_PCT
    execution_trailing_stop_pct: float = DEFAULT_EXEC_TRAILING_STOP_PCT
    execution_max_entry_gap_pct: float = DEFAULT_EXEC_MAX_ENTRY_GAP_PCT
    # SL dédié aux achats manuels orphelins (cf. watcher) — propagé uniquement
    # à ``execution_engine/protection_watcher.py`` via ``build_watcher_command``.
    execution_manual_buy_stop_loss_pct: float = DEFAULT_EXEC_MANUAL_BUY_SL_PCT
    execution_trailing_trigger: ExecutionTrailingTrigger = "multiple_r"
    execution_trailing_r_multiple: float = DEFAULT_EXEC_TRAILING_R_MULTIPLE
    execution_trailing_profit_pct: float = DEFAULT_EXEC_TRAILING_PROFIT_PCT
    # Execution — transition trigger trailing (avancé) + debug
    execution_protection_transition_timeout_seconds: int = DEFAULT_EXEC_PROTECTION_TRANSITION_TIMEOUT_SECONDS
    execution_protection_transition_poll_interval_seconds: float = DEFAULT_EXEC_PROTECTION_TRANSITION_POLL_INTERVAL_SECONDS
    execution_debug: bool = DEFAULT_EXEC_DEBUG
    ml_accelerator: MLAccelerator = "auto"
    ml_include_sentiment: bool = DEFAULT_ML_INCLUDE_SENTIMENT
    ml_include_screener_scores: bool = DEFAULT_ML_INCLUDE_SCREENER_SCORES
    ml_include_short_score: bool = DEFAULT_ML_INCLUDE_SHORT_SCORE
    ml_include_macro_vix: bool = DEFAULT_ML_INCLUDE_MACRO_VIX
    ml_include_macro_vxn: bool = DEFAULT_ML_INCLUDE_MACRO_VXN
    ml_include_macro_vix3m: bool = DEFAULT_ML_INCLUDE_MACRO_VIX3M
    ml_include_macro_move: bool = DEFAULT_ML_INCLUDE_MACRO_MOVE
    ml_include_fundamentals: bool = DEFAULT_ML_INCLUDE_FUNDAMENTALS
    ml_include_factors: bool = DEFAULT_ML_INCLUDE_FACTORS
    ml_include_volume_features: bool = DEFAULT_ML_INCLUDE_VOLUME_FEATURES  # P3-5
    ml_include_macro_regime: bool = DEFAULT_ML_INCLUDE_MACRO_REGIME
    ml_include_score_components: bool = DEFAULT_ML_INCLUDE_SCORE_COMPONENTS  # P0-6
    ml_global_model_only: bool = DEFAULT_ML_GLOBAL_MODEL_ONLY  # P0-6
    ml_exclude_per_symbol_per_sector: bool = DEFAULT_ML_EXCLUDE_PER_SYMBOL_PER_SECTOR  # 2026-08-28
    ml_enable_oracle_model: bool = DEFAULT_ML_ENABLE_ORACLE_MODEL  # 2026-08-20 : Oracle Extreme (O0)
    ml_oracle_model_only: bool = DEFAULT_ML_ORACLE_MODEL_ONLY      # 2026-08-20 : Oracle ONLY
    ml_oracle_path_model_only: bool = False  # modèle parcours H10/H15/H20 distinct ; défaut IHM True
    ml_oracle_path_directional_enabled: bool = False
    ml_oracle_path_directional_feature_mode: str = 'compact'
    ml_oracle_path_anti_sl_enabled: bool = False
    ml_oracle_path_expected_value_enabled: bool = False
    ml_oracle_path_p2_enabled: bool = False
    ml_oracle_path_backend: str | None = None  # explicite IHM ; None conserve les anciens flags.
    ml_oracle_barrier_model_only: bool = False  # modèle TP avant SL, recherche
    ml_oracle_barrier_tp_pct: float | None = None  # None = config.yaml
    ml_oracle_barrier_sl_pct: float | None = None
    ml_oracle_barrier_max_sessions: int | None = None
    ml_directional_profiles_enabled: bool = False
    ml_oracle_horizon: int = 20
    ml_oracle_feature_profile: str = "oracle.json"
    ml_standalone_oracle_feature_profile: str = "dynamic"
    ml_oracle_universe_mode: str = "static_bars"
    ml_long_feature_profile: str = "long.json"
    ml_short_feature_profile: str = "short.json"
    ml_target_skip_vol_scaling: bool = DEFAULT_ML_TARGET_SKIP_VOL_SCALING
    ml_target_excess_vs_spy: bool = DEFAULT_ML_TARGET_EXCESS_VS_SPY  # P0-7
    ml_target_intra_sector_rank: bool = DEFAULT_ML_TARGET_INTRA_SECTOR_RANK
    ml_target_ternary_intra_sector: bool = DEFAULT_ML_TARGET_THRESHOLD_TERNARY_INTRA_SECTOR
    ml_target_ternary_quantile: float = DEFAULT_ML_TARGET_THRESHOLD_TERNARY_QUANTILE
    ml_ranking_top_k_features: int = DEFAULT_ML_RANKING_TOP_K_FEATURES
    ml_global_ranking_max_symbols: int = DEFAULT_ML_GLOBAL_RANKING_MAX_SYMBOLS
    ml_global_ranking_selection_mode: str = "stratified"
    ml_ranking_sector_group: str = "all"  # all | cyclical | defensive
    ml_ranking_raw_target: bool = False  # P1-3 : target = rang percentile pur
    ml_per_symbol_max_symbols: int = DEFAULT_ML_PER_SYMBOL_MAX_SYMBOLS
    ml_per_symbol_selection_mode: str = "stratified"  # "top_volume" | "stratified"
    ml_exclude_ticket_symbols: bool = False
    ml_enable_lightgbm: bool = DEFAULT_ML_ENABLE_LIGHTGBM
    ml_enable_catboost: bool = DEFAULT_ML_ENABLE_CATBOOST
    ml_enable_global_model: bool = DEFAULT_ML_ENABLE_GLOBAL_MODEL
    ml_enable_global_stacking: bool = DEFAULT_ML_ENABLE_GLOBAL_STACKING
    ml_global_champion: bool = DEFAULT_ML_GLOBAL_CHAMPION  # FLAG D : champion CatBoost vs LightGBM
    ml_global_model_name: MLGlobalModelName = DEFAULT_ML_GLOBAL_MODEL_NAME  # type: ignore[assignment]
    ml_enable_cross_sectional: bool = DEFAULT_ML_ENABLE_CROSS_SECTIONAL
    ml_include_directional_features: bool = DEFAULT_ML_INCLUDE_DIRECTIONAL_FEATURES  # 2026-08-23 : liste restreinte 'direction'
    ml_select_champion: bool = DEFAULT_ML_SELECT_CHAMPION
    ml_optimize_thresholds: bool = DEFAULT_ML_OPTIMIZE_THRESHOLDS
    ml_optimize_target: bool = DEFAULT_ML_OPTIMIZE_TARGET
    # ML — cible swing cash + horizon + walk-forward (P1)
    ml_target_mode: MLTargetMode = DEFAULT_ML_TARGET_MODE  # type: ignore[assignment]
    ml_training_mode: str = "per_sector"  # per_symbol (legacy) | per_sector
    ml_forecast_horizon: int = DEFAULT_ML_FORECAST_HORIZON
    ml_target_up_threshold: float = DEFAULT_ML_TARGET_UP_THRESHOLD
    ml_target_down_threshold: float = DEFAULT_ML_TARGET_DOWN_THRESHOLD
    ml_ternary_weight_short: float = DEFAULT_ML_TERNARY_WEIGHT_SHORT
    ml_ternary_weight_flat: float = DEFAULT_ML_TERNARY_WEIGHT_FLAT
    ml_ternary_weight_long: float = DEFAULT_ML_TERNARY_WEIGHT_LONG
    ml_ternary_threshold_short: float = DEFAULT_ML_TERNARY_THRESHOLD_SHORT
    ml_ternary_threshold_long: float = DEFAULT_ML_TERNARY_THRESHOLD_LONG
    ml_ternary_top2_margin: float = DEFAULT_ML_TERNARY_TOP2_MARGIN
    ml_decision_threshold: float = DEFAULT_ML_DECISION_THRESHOLD
    ml_calibration_method: MLCalibrationMethod = DEFAULT_ML_CALIBRATION_METHOD  # type: ignore[assignment]
    ml_feature_set: MLFeatureSet = DEFAULT_ML_FEATURE_SET  # type: ignore[assignment]
    ml_max_workers: int = DEFAULT_ML_MAX_WORKERS
    ml_max_epochs: int = DEFAULT_ML_MAX_EPOCHS
    ml_patience: int = DEFAULT_ML_PATIENCE
    ml_walkforward: bool = DEFAULT_ML_WALKFORWARD
    ml_wf_min_train_size: int = DEFAULT_ML_WF_MIN_TRAIN_SIZE
    ml_wf_val_size: int = DEFAULT_ML_WF_VAL_SIZE
    ml_wf_test_size: int = DEFAULT_ML_WF_TEST_SIZE
    ml_wf_step_size: int = DEFAULT_ML_WF_STEP_SIZE
    ml_wf_max_splits: int = DEFAULT_ML_WF_MAX_SPLITS
    ml_log_level: str = DEFAULT_ML_LOG_LEVEL
    ml_debug_train: bool = DEFAULT_ML_DEBUG_TRAIN
    ml_heartbeat_interval_seconds: float = DEFAULT_ML_HEARTBEAT_INTERVAL_SECONDS
    ml_watchdog_timeout_seconds: int = DEFAULT_ML_WATCHDOG_TIMEOUT_SECONDS
    ml_min_action_rate: float = DEFAULT_ML_MIN_ACTION_RATE
    ml_max_action_rate: float = DEFAULT_ML_MAX_ACTION_RATE
    ml_min_precision_long: float = DEFAULT_ML_MIN_PRECISION_LONG
    # ML — hyperparams avancés (architecture, boosters, grilles candidate)
    ml_sequence_length: int = DEFAULT_ML_SEQUENCE_LENGTH
    ml_batch_size: int = DEFAULT_ML_BATCH_SIZE
    ml_hidden_size: int = DEFAULT_ML_HIDDEN_SIZE
    ml_mode: MLMode = DEFAULT_ML_MODE
    ml_training_start_date: str = field(default_factory=lambda: default_ml_training_dates()[0].isoformat())
    ml_training_end_date: str = field(default_factory=lambda: default_ml_training_dates()[1].isoformat())
    ml_train_symbol_source: MLTrainSymbolSource = DEFAULT_ML_TRAIN_SYMBOL_SOURCE
    ml_train_start_symbol: str | None = None
    ml_comment: str | None = None
    ml_predict_symbol_source: MLTrainSymbolSource = DEFAULT_ML_PREDICT_SYMBOL_SOURCE
    ml_predict_use_historical_range: bool = False
    ml_predict_batch_id: str | None = None
    ml_live_predict_batch_id: str | None = None
    ml_predict_max_date_workers: int = DEFAULT_ML_PREDICT_MAX_DATE_WORKERS
    ml_oracle_shadow: bool = False
    ml_artifacts_dir: str = DEFAULT_ML_ARTIFACTS_DIR
    ml_benchmark_symbol: str = DEFAULT_ML_BENCHMARK_SYMBOL
    ml_default_champion: MLDefaultChampion = DEFAULT_ML_DEFAULT_CHAMPION  # type: ignore[assignment]
    ml_cross_sectional_min_universe: int = DEFAULT_ML_CROSS_SECTIONAL_MIN_UNIVERSE
    ml_calibration_min_samples: int = DEFAULT_ML_CALIBRATION_MIN_SAMPLES
    ml_calibration_max_iter: int = DEFAULT_ML_CALIBRATION_MAX_ITER
    ml_lgbm_max_depth: int = DEFAULT_ML_LGBM_MAX_DEPTH
    ml_lgbm_n_estimators: int = DEFAULT_ML_LGBM_N_ESTIMATORS
    ml_lgbm_learning_rate: float = DEFAULT_ML_LGBM_LEARNING_RATE
    ml_catboost_depth: int = DEFAULT_ML_CATBOOST_DEPTH
    ml_catboost_iterations: int = DEFAULT_ML_CATBOOST_ITERATIONS
    ml_catboost_learning_rate: float = DEFAULT_ML_CATBOOST_LEARNING_RATE
    # LightGBM tuning (optionnel)
    ml_lgbm_tuning_enabled: bool = DEFAULT_ML_LGBM_TUNING_ENABLED
    ml_lgbm_reg_alpha: float = DEFAULT_ML_LGBM_REG_ALPHA
    ml_lgbm_reg_lambda: float = DEFAULT_ML_LGBM_REG_LAMBDA
    ml_lgbm_min_child_samples: int = DEFAULT_ML_LGBM_MIN_CHILD_SAMPLES
    ml_lgbm_subsample: float = DEFAULT_ML_LGBM_SUBSAMPLE
    ml_lgbm_colsample_bytree: float = DEFAULT_ML_LGBM_COLSAMPLE_BYTREE
    # CatBoost tuning (optionnel)
    ml_catboost_tuning_enabled: bool = DEFAULT_ML_CATBOOST_TUNING_ENABLED
    ml_catboost_l2_leaf_reg: float = DEFAULT_ML_CATBOOST_L2_LEAF_REG
    ml_catboost_border_count: int = DEFAULT_ML_CATBOOST_BORDER_COUNT
    ml_catboost_random_strength: float = DEFAULT_ML_CATBOOST_RANDOM_STRENGTH
    ml_catboost_bagging_temperature: float = DEFAULT_ML_CATBOOST_BAGGING_TEMPERATURE
    ml_catboost_od_type: str = DEFAULT_ML_CATBOOST_OD_TYPE
    ml_catboost_od_wait: int = DEFAULT_ML_CATBOOST_OD_WAIT
    ml_catboost_loss_function: str = DEFAULT_ML_CATBOOST_LOSS_FUNCTION
    # Filtrage liquidité
    ml_enable_liquidity_filter: bool = DEFAULT_ML_ENABLE_LIQUIDITY_FILTER
    ml_liquidity_min_avg_volume_20d: int = DEFAULT_ML_LIQUIDITY_MIN_AVG_VOLUME_20D
    ml_liquidity_min_market_cap: float = DEFAULT_ML_LIQUIDITY_MIN_MARKET_CAP
    ml_liquidity_max_market_cap: float = DEFAULT_ML_LIQUIDITY_MAX_MARKET_CAP
    ml_liquidity_min_daily_dollar_volume: float = DEFAULT_ML_LIQUIDITY_MIN_DAILY_DOLLAR_VOLUME
    ml_liquidity_min_price: float = DEFAULT_ML_LIQUIDITY_MIN_PRICE
    ml_liquidity_max_avg_high_low_range_pct: float = DEFAULT_ML_LIQUIDITY_MAX_AVG_HIGH_LOW_RANGE_PCT
    ml_liquidity_max_spread_bps: float = DEFAULT_ML_LIQUIDITY_MAX_SPREAD_BPS
    ml_liquidity_spread_fallback_mode: str = DEFAULT_ML_LIQUIDITY_SPREAD_FALLBACK_MODE
    ml_liquidity_spread_max_quote_age_days: int = DEFAULT_ML_LIQUIDITY_SPREAD_MAX_QUOTE_AGE_DAYS
    ml_candidate_horizons: tuple[int, ...] = DEFAULT_ML_CANDIDATE_HORIZONS
    ml_candidate_up_thresholds: tuple[float, ...] = DEFAULT_ML_CANDIDATE_UP_THRESHOLDS
    ml_candidate_down_thresholds: tuple[float, ...] = DEFAULT_ML_CANDIDATE_DOWN_THRESHOLDS
    ml_candidate_decision_thresholds: tuple[float, ...] = DEFAULT_ML_CANDIDATE_DECISION_THRESHOLDS
    ml_min_trades_fraction: float = DEFAULT_ML_MIN_TRADES_FRACTION
    # Risk management — P1 sizing + P2 conviction/correlation/kelly
    risk_per_trade_pct: float = DEFAULT_RISK_PER_TRADE_PCT
    risk_max_positions: int = DEFAULT_RISK_MAX_POSITIONS

    @property
    def ml_first_selection_contract(self) -> MLFirstSelectionContract:
        """Contrat cible partagé, sans activer le cutover dans ce sprint."""
        return MLFirstSelectionContract(
            capacity=SelectionCapacity(
                max_positions=self.risk_max_positions,
                max_long_positions=self.risk_max_positions,
                max_short_positions=min(2, self.risk_max_positions),
            )
        )
    risk_max_position_weight: float = DEFAULT_RISK_MAX_POSITION_WEIGHT
    risk_max_sector_weight: float = DEFAULT_RISK_MAX_SECTOR_WEIGHT
    risk_min_position_notional: float = DEFAULT_RISK_MIN_POSITION_NOTIONAL
    risk_score_weight: float = DEFAULT_RISK_SCORE_WEIGHT
    risk_prediction_weight: float = DEFAULT_RISK_PREDICTION_WEIGHT
    risk_correlation_threshold: float = DEFAULT_RISK_CORRELATION_THRESHOLD
    risk_correlation_lookback_days: int = DEFAULT_RISK_CORRELATION_LOOKBACK_DAYS
    risk_correlation_min_overlap: int = DEFAULT_RISK_CORRELATION_MIN_OVERLAP
    risk_enable_kelly: bool = DEFAULT_RISK_ENABLE_KELLY
    risk_payoff_ratio: float = DEFAULT_RISK_PAYOFF_RATIO
    risk_kelly_fraction_multiplier: float = DEFAULT_RISK_KELLY_FRACTION_MULTIPLIER
    risk_max_portfolio_drawdown_pct: float = DEFAULT_RISK_MAX_PORTFOLIO_DRAWDOWN_PCT
    risk_max_daily_loss_pct: float = DEFAULT_RISK_MAX_DAILY_LOSS_PCT
    risk_target_annual_vol: float = DEFAULT_RISK_TARGET_ANNUAL_VOL
    risk_vol_target_lookback_days: int = DEFAULT_RISK_VOL_TARGET_LOOKBACK_DAYS
    risk_min_ml_coverage_ratio: float = DEFAULT_RISK_MIN_ML_COVERAGE_RATIO
    risk_enable_shadow_compare: bool = False
    risk_shadow_compare_run_id: str | None = None
    # P2-1 (2026-08-13) — allocation des poids live
    risk_sizing_mode: str = DEFAULT_RISK_SIZING_MODE
    risk_sector_multipliers_path: str | None = None
    risk_dry_run: bool = False
    risk_log_level: str = DEFAULT_RISK_LOG_LEVEL
    news_import_start_date: str | None = None
    news_import_end_date: str | None = None
    news_import_symbols: str | None = None
    news_import_symbol_source: NewsImportSymbolSource = "stock_scores_all"
    news_import_max_symbols: int | None = None
    news_import_resume_from_checkpoint: bool = True
    sentiment_start_utc: str | None = None
    sentiment_end_utc: str | None = None
    sentiment_symbols: str | None = None
    # Optional batch-wide override. None preserves the interactive mixed scope.
    sentiment_pipeline_symbol_source: str | None = None
    sentiment_news_provider: Literal["alpaca", "finnhub", "eodhd"] = "eodhd"
    sentiment_ticker_relevance_mode: Literal["provider_default", "strict", "scored"] = "provider_default"
    sentiment_min_relevance_score: float | None = None
    sentiment_scoring_mode: SentimentScoringMode = "standard_only"
    sentiment_enable_contextual_scoring: bool = False
    sentiment_contextual_min_relevance: float | None = None
    sentiment_contextual_max_pairs: int | None = None
    sentiment_pending_limit: int | None = None
    sentiment_pending_max_batches_per_run: int | None = None
    sentiment_feature_flush_every_n_batches: int | None = None
    sentiment_finbert_batch_size: int | None = None
    # === Relevance backfill (step 7bis) ==================================
    backfill_relevance_dry_run: bool = False
    backfill_relevance_rescore_all: bool = False
    backfill_relevance_purge_below: float | None = None
    backfill_relevance_batch_size: int = 500
    backfill_relevance_contextual_min_relevance: float = 0.0
    backfill_relevance_contextual_max_pairs: int | None = None
    screener_chunk_size: int = DEFAULT_SCREENER_CHUNK_SIZE
    screener_max_workers: int | None = None
    screener_benchmark_symbol: str = DEFAULT_SCREENER_BENCHMARK_SYMBOL
    screener_liquidity_threshold_usd: float = DEFAULT_SCREENER_LIQUIDITY_THRESHOLD_USD
    screener_min_relative_strength_index: float = DEFAULT_SCREENER_MIN_RELATIVE_STRENGTH_INDEX
    screener_historical_range_lookback_days: int = DEFAULT_SCREENER_HISTORICAL_RANGE_LOOKBACK_DAYS
    screener_min_historical_range_score: float = DEFAULT_SCREENER_MIN_HISTORICAL_RANGE_SCORE
    screener_first_pass_window_days: int = DEFAULT_SCREENER_FIRST_PASS_WINDOW_DAYS
    screener_enable_two_pass_loading: bool = DEFAULT_SCREENER_ENABLE_TWO_PASS_LOADING
    # Univers personnalisé : chemin vers un fichier texte (symboles séparés par ',')
    # pour remplacer la requête stock_metadata. None = comportement normal.
    screener_custom_universe_file: str | None = None
    selector_chunk_size: int = DEFAULT_SELECTOR_CHUNK_SIZE
    selector_selection_size: int = DEFAULT_SELECTOR_SELECTION_SIZE
    selector_short_selection_size: int = DEFAULT_SELECTOR_SHORT_SELECTION_SIZE
    selector_max_workers: int | None = None
    selector_liquidity_threshold: float = float(DEFAULT_SELECTOR_LIQUIDITY_THRESHOLD)
    selector_min_close: float = float(DEFAULT_SELECTOR_MIN_CLOSE)
    selector_max_volatility_ratio: float = float(DEFAULT_SELECTOR_MAX_VOLATILITY_RATIO)
    selector_min_relative_strength_index: float = float(DEFAULT_SELECTOR_MIN_RELATIVE_STRENGTH_INDEX or 100.0)
    selector_min_high_52w_proximity: float = float(DEFAULT_SELECTOR_MIN_HIGH_52W_PROXIMITY or 0.75)
    selector_min_weekly_trend_score: float = float(DEFAULT_SELECTOR_MIN_WEEKLY_TREND_SCORE or 1.0)
    selector_min_atr_pct_20: float = float(DEFAULT_SELECTOR_MIN_ATR_PCT_20 or 0.015)
    selector_max_atr_pct_20: float = float(DEFAULT_SELECTOR_MAX_ATR_PCT_20 or 0.06)
    selector_min_market_cap: float = float(DEFAULT_SELECTOR_MIN_MARKET_CAP or 2_000_000_000.0)
    selector_min_beta_126: float = float(DEFAULT_SELECTOR_MIN_BETA_126 or 1.0)
    selector_max_spread_bps: float = float(DEFAULT_SELECTOR_MAX_SPREAD_BPS or 25.0)
    selector_earnings_blackout_days: int = int(DEFAULT_SELECTOR_EARNINGS_BLACKOUT_DAYS or 3)
    selector_max_anomaly_count: int = DEFAULT_SELECTOR_MAX_ANOMALY_COUNT
    selector_sector_cap_ratio: float = DEFAULT_SELECTOR_SECTOR_CAP_RATIO
    selector_log_level: str = DEFAULT_SELECTOR_LOG_LEVEL
    selector_require_above_ma200: bool = DEFAULT_SELECTOR_REQUIRE_ABOVE_MA200
    signal_aggregator_all_symbols: bool = False
    signal_aggregator_sentiment_weight: float = DEFAULT_SIGNAL_AGGREGATOR_SENTIMENT_WEIGHT
    signal_aggregator_macro_weight: float = DEFAULT_SIGNAL_AGGREGATOR_MACRO_WEIGHT
    signal_aggregator_lookback_days: int = DEFAULT_SIGNAL_AGGREGATOR_LOOKBACK_DAYS
    signal_aggregator_min_news_count: int = DEFAULT_SIGNAL_AGGREGATOR_MIN_NEWS_COUNT
    signal_aggregator_time_decay_half_life_days: float = DEFAULT_SIGNAL_AGGREGATOR_TIME_DECAY_HALF_LIFE_DAYS
    signal_aggregator_log_level: str = DEFAULT_SIGNAL_AGGREGATOR_LOG_LEVEL
    data_integrity_quotes_symbol_source: DataIntegritySymbolSource | None = None
    data_integrity_quotes_mode: Literal['historical', 'latest'] | None = None
    data_integrity_quotes_from_date: str | None = None
    data_integrity_quotes_to_date: str | None = None
    data_integrity_quotes_start_symbol: str | None = None
    data_integrity_quotes_limit: int | None = None
    data_integrity_quotes_batch_size: int = DEFAULT_DATA_INTEGRITY_QUOTES_BATCH_SIZE
    data_integrity_earnings_symbol_source: DataIntegritySymbolSource | None = None
    data_integrity_earnings_from_date: str | None = None
    data_integrity_earnings_to_date: str | None = None
    data_integrity_earnings_provider: str | None = None
    data_integrity_earnings_limit: int | None = None
    data_integrity_earnings_sleep_seconds: float = DEFAULT_DATA_INTEGRITY_PROVIDER_SLEEP_SECONDS
    data_integrity_earnings_log_every: int = DEFAULT_DATA_INTEGRITY_EARNINGS_LOG_EVERY
    data_integrity_earnings_batch_size: int = DEFAULT_DATA_INTEGRITY_EARNINGS_BATCH_SIZE
    data_integrity_earnings_resume: bool = DEFAULT_DATA_INTEGRITY_EARNINGS_RESUME
    data_integrity_fundamentals_limit: int | None = None
    data_integrity_fundamentals_provider: FundamentalsProvider = "finnhub"
    data_integrity_fundamentals_overwrite_existing: bool = False
    data_integrity_fundamentals_sleep_seconds: float = DEFAULT_DATA_INTEGRITY_PROVIDER_SLEEP_SECONDS
    data_integrity_fundamentals_log_every: int = DEFAULT_DATA_INTEGRITY_FUNDAMENTALS_LOG_EVERY
    eodhd_write_commit_every_symbols: int = DEFAULT_EODHD_WRITE_COMMIT_EVERY_SYMBOLS
    eodhd_enable_stooq_cross_check: bool = DEFAULT_EODHD_ENABLE_STOOQ_CROSS_CHECK
    eodhd_import_target_date: str | None = None
    eodhd_import_symbol_source: str | None = None
    eodhd_import_require_target_coverage: bool = False
    eodhd_import_min_target_coverage: float = 0.95
    eodhd_import_benchmark_symbol: str = 'SPY'
    eodhd_import_wait_for_publication: bool = False
    corporate_actions_skip_existing: bool = DEFAULT_CA_SKIP_EXISTING
    # Corporate actions sync — fenêtre custom + batching
    corporate_actions_use_custom_window: bool = DEFAULT_CA_USE_CUSTOM_WINDOW
    corporate_actions_start_date: str | None = None
    corporate_actions_end_date: str | None = None
    corporate_actions_batch_size: int = DEFAULT_CA_BATCH_SIZE
    # EODHD backfill historique (Phase 5 plan_eodhd.md §6) — étape auxiliaire B3
    eodhd_backfill_years: int = 30
    eodhd_backfill_symbols: str | None = None
    eodhd_backfill_resume: bool = True
    eodhd_backfill_write: bool = True
    # Collecte prospective Yahoo analyst (RESEARCH ONLY, todo3.txt) — étape auxiliaire B4
    analyst_snapshot_write_db: bool = True
    analyst_snapshot_resume: bool = False
    analyst_snapshot_symbols: str | None = None

    def __post_init__(self) -> None:
        """Validation post-initialisation : cohérence avec les presets et la réglementation.

        Émet un avertissement si ``execution_swing_only=True`` (obsolète depuis
        la suppression de la règle PDT par la FINRA le 2026-06-04) ou si les
        paramètres divergent du preset de capital actif.
        """
        import logging
        _logger = logging.getLogger(__name__)

        if self.execution_swing_only is True:
            _logger.warning(
                "execution_swing_only=True est obsolète depuis la suppression de la règle PDT "
                "par la FINRA (2026-06-04). Le day trading intraday est autorisé sans restriction. "
                "Utilisez execution_swing_only=False."
            )

        # Vérification de cohérence minimale avec les presets
        if self.execution_account_type == "cash" and self.execution_swing_only is True:
            _logger.warning(
                "Compte cash avec swing_only=True : cette combinaison était pertinente avant la "
                "suppression de la PDT. Post-PDT, swing_only=False est recommandé pour tous les comptes."
            )


@dataclass(frozen=True, slots=True)
class PipelineStepDefinition:
    """Description d'une étape affichée dans la page Pipeline."""

    key: str
    num: str
    name: str
    desc: str
    tables: str
    deps: str
    account_usage: AccountUsage = "none"
    blocked_reason: str | None = None


def parse_pipeline_step_number(step_num: str) -> int | None:
    """Extrait la composante numérique principale d'un identifiant d'étape.

    Exemples : ``"7" -> 7``, ``"7bis" -> 7``, ``"B1" -> None``.
    """

    normalized = str(step_num).strip()
    match = re.match(r"^(\d+)", normalized)
    if match is None:
        return None
    return int(match.group(1))


def is_canonical_pipeline_step_number(step_num: str, *, min_step: int = 1, max_step: int = 12) -> bool:
    """Retourne ``True`` pour les étapes coeur strictement numériques du workflow."""

    normalized = str(step_num).strip()
    if not normalized.isdigit():
        return False
    value = int(normalized)
    return min_step <= value <= max_step


def is_workflow_core_step_number(step_num: str, *, min_step: int = 1, max_step: int = 12) -> bool:
    """Retourne ``True`` pour les étapes coeur strictement numériques du workflow quotidien."""

    normalized = str(step_num).strip().lower()
    return is_canonical_pipeline_step_number(normalized, min_step=min_step, max_step=max_step)


@dataclass(frozen=True, slots=True)
class PipelineRunResult:
    """Résultat d'exécution d'une étape lancée depuis l'IHM."""

    step_key: str
    command: list[str]
    command_display: str
    returncode: int
    stdout: str
    stderr: str
    duration_seconds: float
    executed_at: str
    account_id: str | None = None

    def to_state(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PipelineLiveSnapshot:
    """État live d'un sous-processus exécuté depuis l'IHM."""

    step_key: str
    command_display: str
    status: PipelineExecutionStatus
    stdout: str
    stderr: str
    duration_seconds: float
    executed_at: str
    account_id: str | None = None
    returncode: int | None = None
    stdout_lines: int = 0
    stderr_lines: int = 0


PIPELINE_STEPS: tuple[PipelineStepDefinition, ...] = (
    PipelineStepDefinition(
        key="import_alpaca_bar",
        num="1",
        name="Import Bars + rattrapage auto (Alpaca / EODHD)",
        desc="Ingestion OHLCV daily incrémentale avec rattrapage automatique des jours manquants "
             "depuis la dernière barre connue par symbole jusqu'à la date de marché courante. "
             "Provider sélectionné automatiquement via `market_data.bars_provider` (alpaca | eodhd). "
             "En mode EODHD, route vers `dataIntegrityEngine.import_eodhd_bar --write` et "
             "`import_alpaca_bar` devient un no-op contrôlé ; en mode Alpaca, le flux EODHD est no-op.",
        tables="stock_bars, stock_bars_daily",
        deps="—",
    ),
    PipelineStepDefinition(
        key="data_sanitizer_daily",
        num="2",
        name="Data Sanitizer Daily",
        desc="Nettoyage, alignement calendrier, détection d'anomalies sur les barres brutes.",
        tables="stock_bars_daily, cleaning_audit_latest, cleaning_audit_runs",
        deps="import_alpaca_bar",
    ),
    PipelineStepDefinition(
        key="stock_screener",
        num="3",
        name="Stock Screener",
        desc="Scores de base : liquidité 30j, force relative 6m vs SPY, range 10 ans.",
        tables="stock_scores",
        deps="data_sanitizer_daily",
    ),
    PipelineStepDefinition(
        key="sync_latest_quotes",
        num="4",
        name="Sync Latest Quotes",
        desc="Quotes historiques SIP de clôture par défaut, sur l'univers configuré, pour `stock_quote_snapshots` et le filtre de spread. Le temps réel reste un choix explicite exigeant les droits SIP.",
        tables="stock_quote_snapshots",
        deps="stock_screener",
    ),
    PipelineStepDefinition(
        key="sync_earnings_calendar",
        num="5",
        name="Sync Earnings Calendar",
        desc="Synchronisation du calendrier earnings Finnhub pour alimenter `stock_earnings_calendar` et le blackout résultats.",
        tables="stock_earnings_calendar",
        deps="sync_latest_quotes",
    ),
    PipelineStepDefinition(
        key="publish_tradable_universe",
        num="6",
        name="Publish Tradable Universe",
        desc="Publication atomique du snapshot PIT full après contrôles barres, ADV, quotes/spread, market cap et blackout earnings.",
        tables="tradable_universe_runs, tradable_universe_history",
        deps="sync_earnings_calendar",
    ),
    PipelineStepDefinition(
        key="alpha_scanner",
        num="7",
        name="Alpha Scanner",
        desc="Scoring avancé Minervini/VCP + neutralisation sectorielle + sélection Top N.",
        tables="stock_scores (update)",
        deps="publish_tradable_universe",
    ),
    PipelineStepDefinition(
        key="sentiment_pipeline",
        num="8",
        name="Sentiment Pipeline",
        desc=(
            "Import news brut sur `stock_scores_all` → scoring FinBERT standard + `relevance_score` + "
            "scoring contextuel sur l'univers tradable (ou override CSV) → reconstruction des features journalières "
            "avec `ticker_daily_sentiment_features` et `sector_daily_sentiment_features` sur le scope importé."
        ),
        tables=(
            "news_raw, news_ticker_map, news_sentiment, news_ticker_sentiment, "
            "macro_event_audit, ticker_daily_sentiment_features, sector_daily_sentiment_features, "
            "news_ingestion_checkpoint"
        ),
        deps="publish_tradable_universe",
    ),
    PipelineStepDefinition(
        key="signal_aggregator",
        num="9",
        name="Signal Aggregator",
        desc="Fusion quant (75%) + sentiment ticker (15%) + macro sectoriel (10%) → final_score_sentiment.",
        tables="stock_scores (update final_score_sentiment)",
        deps="sentiment_pipeline",
    ),
    PipelineStepDefinition(
        key="ml_train",
        num="T1",
        name="ML Train (hors pipeline quotidien)",
        desc="Entraînement optionnel `modelFactory` sur l'univers tradable PIT. Exclu du workflow quotidien par défaut; publie le champion utilisé par les inférences suivantes.",
        tables="model_registry, model_training_run, model_metrics, model_governance",
        deps="signal_aggregator",
    ),
    PipelineStepDefinition(
        key="ml_predict",
        num="10",
        name="ML Predict",
        desc="Inférence `modelFactory` sur le champion sélectionné par symbole (LSTM, LightGBM, CatBoost ou global_model selon les artefacts disponibles). Quotidien, alimente le score de conviction du risk.",
        tables="model_predictions",
        deps="Modèle ML déjà entraîné et données disponibles ; étape 9 non obligatoire pour un lancement manuel",
    ),
    PipelineStepDefinition(
        key="risk_management",
        num="11",
        name="Risk Management",
        desc="Sizing ATR/Kelly, contraintes portefeuille et circuit breaker → portefeuille cible. La sélection s'appuie sur les prédictions ML de l'univers tradable; les scores techniques restent des vetos ou diagnostics.",
        tables="risk_decisions, portfolio_targets",
        deps="ml_predict, signal_aggregator",
        account_usage="alpaca",
    ),
    PipelineStepDefinition(
        key="execution",
        num="12",
        name="Execution",
        desc="Run overnight canonique : snapshot des targets, requests, ordres broker, fills observés, reconstruction positions/lots, réconciliation actionnable et TCA. Photographie aussi l'état broker du compte.",
        tables="execution_runs, execution_targets_snapshot, execution_order_requests, execution_broker_orders, execution_broker_fills, execution_positions, execution_position_lots, execution_reconciliation_results, execution_events, broker_positions_snapshots, broker_account_snapshots",
        deps="risk_management",
        account_usage="alpaca",
    ),
    PipelineStepDefinition(
        key="corporate_actions_sync",
        num="13",
        name="Corporate Actions Sync",
        desc="Récupère dividendes/splits pour les symboles détenus en portefeuille. Fournisseur sélectionné via market_data.bars_provider (Alpaca ou EODHD), sans cross-check Yahoo.",
        tables="corporate_actions_events",
        deps="execution (broker_positions_snapshots requis)",
        account_usage="alpaca",
    ),
    PipelineStepDefinition(
        key="corporate_actions_apply",
        num="14",
        name="Corporate Actions Apply",
        desc="Application des dividendes/splits sur les positions existantes. Se fait APRÈS la sync et l'exécution.",
        tables="corporate_actions_applications, portfolio_cash_ledger",
        deps="corporate_actions_sync",
        account_usage="alpaca",
    ),
)

PIPELINE_AUXILIARY_STEPS: tuple[PipelineStepDefinition, ...] = (
    PipelineStepDefinition(
        key="import_alpaca_assets",
        num="B1",
        name="Import univers Alpaca",
        desc="Bootstrap / rafraîchissement de l'univers `stock_metadata` depuis Alpaca.",
        tables="stock_metadata",
        deps="—",
    ),
    PipelineStepDefinition(
        key="update_sector",
        num="B2",
        name="Mise à jour fondamentaux",
        desc="Enrichit `stock_metadata` avec secteur et capitalisation via Finnhub par défaut, ou EODHD, sans Yahoo. EODHD refusé (401/403) : fallback Finnhub. Classification fournisseur à harmoniser ; valeurs absentes non inventées.",
        tables="stock_metadata",
        deps="import_alpaca_assets (recommandé) ou univers déjà chargé",
    ),
    PipelineStepDefinition(
        key="eodhd_backfill_history",
        num="B3",
        name="Backfill historique (Alpaca / EODHD)",
        desc="Remplit stock_bars et stock_bars_daily selon market_data.bars_provider, comme l'étape 1. "
             "Alpaca : flux market_data.alpaca_backfill_feed (SIP par défaut), compte sélectionné, "
             "séances clôturées uniquement, reprise par symbole, sans fallback ni remapping implicite. "
             "EODHD : historique long selon la couverture du fournisseur, bookmark dans "
             "artifacts/eodhd_cache/backfill_state.json. "
             "Depuis l'IHM, le mode par défaut est `write` pour persister directement dans la base ; "
             "il reste possible de repasser en dry-run en décochant `B3 — mode écriture`. "
             "La profondeur demandée ne garantit pas la disponibilité. Écriture : les clés existantes sont mises à jour.",
        tables="stock_bars, stock_bars_daily",
        deps="import_alpaca_assets (univers requis)",
        account_usage="alpaca",
    ),
    PipelineStepDefinition(
        key="analyst_snapshot_collect",
        num="B4",
        name="Collecte Analyst Yahoo (directionnel)",
        blocked_reason="DROITS / PRUDENCE — collecte automatisée Yahoo suspendue : autorisation non qualifiée. "
                       "Ne pas lancer, même pour la recherche. Déblocage uniquement après autorisation écrite "
                       "couvrant automatisation, archivage et usages analytiques/ML, ou remplacement par un fournisseur qualifié.",
        desc="Collecte prospective PIT Yahoo Finance via yfinance (EPS/revenue estimates, tendances "
             "et révisions EPS, price targets, recommandations) dans les tables append-only "
             "`stock_analyst_*_history`. RECHERCHE PERSONNELLE/ÉDUCATIVE UNIQUEMENT : source non "
             "officielle, sans SLA, non licenciée pour redistribution et sans intégration PROD "
             "(ni Global Rank, ni Oracle, ni cascade, ni live). "
             "Univers configuré (`batch.yaml` → `analyst_snapshot_collection.symbols_file`), "
             "explicite et jamais recalculé. Aucun stockage fichier : MySQL = source de vérité "
             "(`raw_payload_json` + `raw_hash` conservés). Idempotent : relancer ne crée aucun doublon. "
             "Contrat PIT : `available_at` = prochaine séance après observation.",
        tables="stock_analyst_estimate_history, stock_analyst_eps_trend_history, stock_analyst_eps_revision_history, stock_analyst_target_history, stock_analyst_recommendation_history, analyst_snapshot_collection_run",
        deps="— (univers figé ; réseau Yahoo requis)",
    ),
)


def get_pipeline_steps() -> tuple[PipelineStepDefinition, ...]:
    return PIPELINE_STEPS


def pipeline_page_default_options(*, trade_date: str) -> PipelineLaunchOptions:
    """Fresh US page defaults, without Streamlit or broker/session-dependent state.

    Only the scheduler's date is pinned: resuming an old selection snapshot is
    inappropriate when rebuilding the current daily pipeline from step one.
    """
    from dataclasses import fields
    known = {item.name for item in fields(PipelineLaunchOptions)}
    preset = get_capital_preset_by_key(DEFAULT_PIPELINE_CAPITAL_PRESET_KEY)
    if preset is None:
        raise ValueError('Missing default Pipeline capital preset')
    values = {}
    for key, value in preset.to_session_state_values().items():
        name = key.removeprefix('pipeline_')
        if name in known and name.startswith(('screener_', 'selector_')):
            if name == 'selector_require_above_ma200':
                value = value in (True, 'auto', 'true')
            values[name] = value
    return replace(PipelineLaunchOptions(), **PAGE_SENTIMENT_DEFAULTS, **values,
        trade_date=trade_date, capital_preset_key=DEFAULT_PIPELINE_CAPITAL_PRESET_KEY,
        force_trade_date_to_latest_snapshot=False)


def resolve_step_display_name(step: PipelineStepDefinition) -> str:
    """Résout le nom d'affichage dynamique d'une étape du pipeline.

    Pour l'étape 1 (import bars), le nom reflète le provider actif
    (EODHD ou Alpaca) plutôt qu'un libellé statique.
    """
    if step.key == "import_alpaca_bar":
        provider = _resolve_bars_provider_for_ihm().upper()
        return f"Import Bars {provider} + rattrapage auto"
    if step.key == "eodhd_backfill_history":
        return f"Backfill historique {_resolve_bars_provider_for_ihm().upper()}"
    return step.name


def get_pipeline_workflow_steps(
    *,
    start_step: WorkflowStartStep = "1",
    include_ml_train: bool = False,
    include_corporate_actions_sync: bool = False,
    include_corporate_actions_apply: bool = False,
    selected_step_keys: tuple[str, ...] | None = None,
) -> tuple[PipelineStepDefinition, ...]:
    normalized_start = "3" if start_step == "3" else "1"
    include_sync = include_corporate_actions_sync or include_corporate_actions_apply
    normalized_selected_step_keys = (
        {str(step_key).strip() for step_key in selected_step_keys if str(step_key).strip()}
        if selected_step_keys is not None
        else None
    )

    selected_steps: list[PipelineStepDefinition] = []
    for step in PIPELINE_STEPS:
        explicitly_selectable_action = (
            normalized_selected_step_keys is not None and step.num in ('13', '14')
        )
        if not is_workflow_core_step_number(step.num) and not explicitly_selectable_action:
            continue
        step_num = parse_pipeline_step_number(step.num)
        if normalized_selected_step_keys is not None:
            if step.key not in normalized_selected_step_keys:
                continue
        else:
            if step_num is None or step_num < int(normalized_start):
                continue
            if step.key == "alpha_scanner":
                continue
            if step.key == "ml_train" and not include_ml_train:
                continue
        selected_steps.append(step)

    # Legacy include flags still append their prerequisites, but an explicit
    # selection must not be silently dropped or execute the same action twice.
    if include_sync and not any(s.key == "corporate_actions_sync" for s in selected_steps):
        selected_steps.append(next(step for step in PIPELINE_STEPS if step.key == "corporate_actions_sync"))
    if include_corporate_actions_apply and not any(s.key == "corporate_actions_apply" for s in selected_steps):
        selected_steps.append(next(step for step in PIPELINE_STEPS if step.key == "corporate_actions_apply"))

    selected_keys = {step.key for step in selected_steps}
    # In mixed explicit/legacy selection, an appended sync still precedes apply.
    return tuple(step for step in PIPELINE_STEPS if step.key in selected_keys)


def get_pipeline_auxiliary_steps() -> tuple[PipelineStepDefinition, ...]:
    return PIPELINE_AUXILIARY_STEPS


def _normalize_trade_date(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def _normalize_run_id(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def _normalize_optional_date(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def _normalize_symbol(value: str | None, default: str) -> str:
    cleaned = (value or "").strip().upper()
    return cleaned or default


def _normalize_optional_symbol(value: str | None) -> str | None:
    cleaned = (value or "").strip().upper()
    return cleaned or None


def _normalize_symbol_list(value: str | None) -> str | None:
    normalized = sorted({part.strip().upper() for part in (value or "").split(",") if part and part.strip()})
    return ",".join(normalized) if normalized else None


def _with_default_sentiment_pending_max_batches(
    options: PipelineLaunchOptions,
    *,
    default_value: int = 0,
) -> PipelineLaunchOptions:
    """Applique un défaut IHM/wrapper pour `--sentiment-pending-max-batches`.

    On ne touche pas aux appels où l'utilisateur a explicitement fourni une
    valeur. En revanche, pour le scoring standard manuel et les wrappers auto,
    on veut un comportement implicite « drainer jusqu'au bout » même si la
    valeur n'a pas été renseignée côté appelant.
    """

    if options.sentiment_pending_max_batches_per_run is not None:
        return options
    return replace(options, sentiment_pending_max_batches_per_run=int(default_value))


def _build_powershell_file_command(script_path: Path, arguments: list[str] | None = None) -> list[str]:
    return [
        "powershell.exe" if os.name == "nt" else "pwsh",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
        *(arguments or []),
    ]


def _extend_event_sentiment_cli_common_args(
    command: list[str],
    options: PipelineLaunchOptions,
    *,
    include_contextual_scoring: bool,
) -> None:
    """Ajoute les flags supportés par les CLIs Python Event Sentiment."""

    scoring_mode = _resolve_event_sentiment_scoring_mode(options)

    news_provider = options.sentiment_news_provider or "eodhd"
    command.extend(["--news-provider", news_provider])

    if (
        options.sentiment_ticker_relevance_mode
        and options.sentiment_ticker_relevance_mode != "provider_default"
    ):
        command.extend([
            "--ticker-relevance-mode",
            options.sentiment_ticker_relevance_mode,
        ])

    if (
        options.sentiment_ticker_relevance_mode == "scored"
        and options.sentiment_min_relevance_score is not None
        and options.sentiment_min_relevance_score > 0.0
    ):
        command.extend([
            "--min-relevance-score",
            f"{float(options.sentiment_min_relevance_score):g}",
        ])

    if include_contextual_scoring and scoring_mode == "contextual_only":
        command.extend(["--scoring-mode", "contextual_only"])
    elif include_contextual_scoring and scoring_mode == "standard_and_contextual":
        command.append("--enable-contextual-scoring")

    if include_contextual_scoring and scoring_mode != "standard_only":
        if (
            options.sentiment_contextual_min_relevance is not None
            and options.sentiment_contextual_min_relevance > 0.0
        ):
            command.extend([
                "--contextual-min-relevance",
                f"{float(options.sentiment_contextual_min_relevance):g}",
            ])
        if (
            options.sentiment_contextual_max_pairs is not None
            and options.sentiment_contextual_max_pairs > 0
        ):
            command.extend([
                "--contextual-max-pairs",
                str(int(options.sentiment_contextual_max_pairs)),
            ])

def _extend_event_sentiment_runtime_args(
    command: list[str],
    options: PipelineLaunchOptions,
    *,
    include_feature_flush: bool = True,
) -> None:
    """Ajoute les réglages de débit/runtime communs au CLI principal Event Sentiment."""

    if options.sentiment_pending_limit is not None and options.sentiment_pending_limit > 0:
        command.extend([
            "--sentiment-pending-limit",
            str(int(options.sentiment_pending_limit)),
        ])
    if options.sentiment_pending_max_batches_per_run is not None:
        command.extend([
            "--sentiment-pending-max-batches",
            str(int(options.sentiment_pending_max_batches_per_run)),
        ])
    if (
        include_feature_flush
        and
        options.sentiment_feature_flush_every_n_batches is not None
        and options.sentiment_feature_flush_every_n_batches > 0
    ):
        command.extend([
            "--feature-flush-every-n-batches",
            str(int(options.sentiment_feature_flush_every_n_batches)),
        ])
    if options.sentiment_finbert_batch_size is not None and options.sentiment_finbert_batch_size > 0:
        command.extend([
            "--finbert-batch-size",
            str(int(options.sentiment_finbert_batch_size)),
        ])


def _extend_event_sentiment_scope_args(
    command: list[str],
    *,
    start_utc: str | None,
    end_utc: str | None,
    symbols: str | None,
) -> None:
    if start_utc:
        command.extend(["--start-utc", start_utc])
    if end_utc:
        command.extend(["--end-utc", end_utc])
    if symbols:
        command.extend(["--symbols", symbols])


def _extend_relevance_backfill_scope_args(
    command: list[str],
    *,
    start_utc: str | None,
    end_utc: str | None,
    symbols: str | None,
    symbol_source: str | None = None,
    max_symbols: int | None = None,
) -> None:
    if start_utc:
        command.extend(["--start-date", str(start_utc)[:10]])
    if end_utc:
        command.extend(["--end-date", str(end_utc)[:10]])
    if symbols:
        command.extend(["--symbols", symbols])
    elif symbol_source:
        command.extend(["--symbol-source", symbol_source])
    if max_symbols is not None and max_symbols > 0:
        command.extend(["--max-symbols", str(int(max_symbols))])


def _build_sentiment_standard_command(
    options: PipelineLaunchOptions,
    *,
    sentiment_start_utc: str | None,
    sentiment_end_utc: str | None,
    sentiment_symbols: str | None,
    sentiment_symbol_source: str | None = None,
    sentiment_max_symbols: int | None = None,
    skip_ingestion: bool,
) -> list[str]:
    effective_options = _with_default_sentiment_pending_max_batches(options)
    command = [sys.executable, "-u", "-m", "event_sentiment"]
    if skip_ingestion:
        command.append("--skip-ingestion")
    command.extend(["--skip-features", "--scoring-mode", "standard_only"])
    _extend_event_sentiment_cli_common_args(
        command,
        effective_options,
        include_contextual_scoring=False,
    )
    _extend_event_sentiment_runtime_args(command, effective_options, include_feature_flush=False)
    _extend_event_sentiment_scope_args(
        command,
        start_utc=sentiment_start_utc,
        end_utc=sentiment_end_utc,
        symbols=None,
    )
    _extend_event_sentiment_symbol_scope_args(
        command,
        symbols=sentiment_symbols,
        symbol_source=str(sentiment_symbol_source or ""),
        max_symbols=sentiment_max_symbols,
    )
    return command


def _build_sentiment_relevance_backfill_command(
    options: PipelineLaunchOptions,
    *,
    sentiment_start_utc: str | None,
    sentiment_end_utc: str | None,
    sentiment_symbols: str | None,
    sentiment_symbol_source: str | None = None,
    sentiment_max_symbols: int | None = None,
) -> list[str]:
    command = [
        sys.executable, "-u", "-m", "event_sentiment.relevance_backfill",
        "--news-provider", str(options.sentiment_news_provider or "eodhd"),
        "--batch-size", str(int(options.backfill_relevance_batch_size or 500)),
    ]
    _extend_relevance_backfill_scope_args(
        command,
        start_utc=sentiment_start_utc,
        end_utc=sentiment_end_utc,
        symbols=sentiment_symbols,
        symbol_source=sentiment_symbol_source,
        max_symbols=sentiment_max_symbols,
    )
    if options.backfill_relevance_rescore_all:
        command.append("--rescore-all")
    if (
        options.backfill_relevance_purge_below is not None
        and options.backfill_relevance_purge_below > 0.0
    ):
        command.extend(["--purge-below", f"{float(options.backfill_relevance_purge_below):g}"])
    return command


def _build_sentiment_history_backfill_command(
    *,
    sentiment_start_utc: str | None,
    sentiment_end_utc: str | None,
    ticker_symbols: str | None = None,
    ticker_symbol_source: str | None = None,
    ticker_max_symbols: int | None = None,
    ingestion_source: str | None = None,
    recent_days: int | None = None,
) -> list[str]:
    command = [sys.executable, "-u", "-m", "event_sentiment.history_backfill"]
    if sentiment_start_utc:
        command.extend(["--start-date", str(sentiment_start_utc)[:10]])
    if sentiment_end_utc:
        command.extend(["--end-date", str(sentiment_end_utc)[:10]])
    if recent_days is not None:
        if sentiment_start_utc:
            raise ValueError('Daily sentiment window cannot override an explicit historical start')
        command.extend(['--recent-days', str(recent_days)])
        command.append('--resume-features')
    if ingestion_source:
        command.extend(["--ingestion-source", ingestion_source])
    if ticker_symbols:
        command.extend(["--ticker-symbols", ticker_symbols])
    elif ticker_symbol_source:
        command.extend(["--ticker-symbol-source", ticker_symbol_source])
    if ticker_max_symbols is not None and ticker_max_symbols > 0:
        command.extend(["--ticker-max-symbols", str(int(ticker_max_symbols))])
    return command


def _build_sentiment_contextual_command(
    options: PipelineLaunchOptions,
    *,
    sentiment_start_utc: str | None,
    sentiment_end_utc: str | None,
    sentiment_symbols: str | None,
    sentiment_symbol_source: str | None = None,
    sentiment_max_symbols: int | None = None,
) -> list[str]:
    command = [
        sys.executable,
        "-u",
        "-m",
        "event_sentiment",
        "--skip-ingestion",
        "--skip-features",
        "--scoring-mode",
        "contextual_only",
    ]
    _extend_event_sentiment_cli_common_args(
        command,
        options,
        include_contextual_scoring=True,
    )
    if (
        "--contextual-min-relevance" not in command
        and options.sentiment_contextual_min_relevance is not None
        and options.sentiment_contextual_min_relevance > 0.0
    ):
        command.extend([
            "--contextual-min-relevance",
            f"{float(options.sentiment_contextual_min_relevance):g}",
        ])
    if (
        "--contextual-max-pairs" not in command
        and options.sentiment_contextual_max_pairs is not None
        and options.sentiment_contextual_max_pairs > 0
    ):
        command.extend([
            "--contextual-max-pairs",
            str(int(options.sentiment_contextual_max_pairs)),
        ])
    _extend_event_sentiment_runtime_args(command, options, include_feature_flush=False)
    _extend_event_sentiment_scope_args(
        command,
        start_utc=sentiment_start_utc,
        end_utc=sentiment_end_utc,
        symbols=None,
    )
    _extend_event_sentiment_symbol_scope_args(
        command,
        symbols=sentiment_symbols,
        symbol_source=str(sentiment_symbol_source or ""),
        max_symbols=sentiment_max_symbols,
    )
    return command


def _build_import_news_command(
    options: PipelineLaunchOptions,
    *,
    import_start_date: str | None,
    import_end_date: str | None,
    import_symbols: str | None,
    import_symbol_source: str,
    import_max_symbols: int | None,
    resume_from_checkpoint: bool,
    force_symbol_source: bool = False,
) -> list[str]:
    command = [
        sys.executable,
        "-u",
        "-m",
        "event_sentiment.importe_news",
    ]
    if import_start_date:
        command.extend(["--start-date", import_start_date])
    if import_end_date:
        command.extend(["--end-date", import_end_date])
    _extend_event_sentiment_cli_common_args(
        command,
        options,
        include_contextual_scoring=False,
    )
    if force_symbol_source and not import_symbols and import_symbol_source:
        command.extend(["--symbol-source", import_symbol_source])
        if import_max_symbols is not None and import_max_symbols > 0:
            command.extend(["--max-symbols", str(int(import_max_symbols))])
        if resume_from_checkpoint:
            command.append("--resume-checkpoints")
    else:
        _extend_import_news_cli_args(
            command,
            symbols=import_symbols,
            symbol_source=import_symbol_source,
            max_symbols=import_max_symbols,
            resume_from_checkpoint=resume_from_checkpoint,
        )
    return command


def _extend_event_sentiment_powershell_args(
    command_args: list[str],
    options: PipelineLaunchOptions,
    *,
    include_contextual_scoring: bool,
) -> None:
    """Ajoute les paramètres Event Sentiment pour les wrappers PowerShell."""

    scoring_mode = _resolve_event_sentiment_scoring_mode(options)

    news_provider = options.sentiment_news_provider or "eodhd"
    command_args.extend(["-NewsProvider", news_provider])

    if (
        options.sentiment_ticker_relevance_mode
        and options.sentiment_ticker_relevance_mode != "provider_default"
    ):
        command_args.extend([
            "-TickerRelevanceMode",
            options.sentiment_ticker_relevance_mode,
        ])

    if (
        options.sentiment_ticker_relevance_mode == "scored"
        and options.sentiment_min_relevance_score is not None
        and options.sentiment_min_relevance_score > 0.0
    ):
        command_args.extend([
            "-MinRelevanceScore",
            f"{float(options.sentiment_min_relevance_score):g}",
        ])

    if include_contextual_scoring and scoring_mode == "contextual_only":
        command_args.extend(["-ScoringMode", "contextual_only"])
    elif include_contextual_scoring and scoring_mode == "standard_and_contextual":
        command_args.append("-EnableContextualScoring")

    if include_contextual_scoring and scoring_mode != "standard_only":
        if (
            options.sentiment_contextual_min_relevance is not None
            and options.sentiment_contextual_min_relevance > 0.0
        ):
            command_args.extend([
                "-ContextualMinRelevance",
                f"{float(options.sentiment_contextual_min_relevance):g}",
            ])
        if (
            options.sentiment_contextual_max_pairs is not None
            and options.sentiment_contextual_max_pairs > 0
        ):
            command_args.extend([
                "-ContextualMaxPairs",
                str(int(options.sentiment_contextual_max_pairs)),
            ])

    if options.sentiment_pending_limit is not None and options.sentiment_pending_limit > 0:
        command_args.extend([
            "-SentimentPendingLimit",
            str(int(options.sentiment_pending_limit)),
        ])
    if options.sentiment_pending_max_batches_per_run is not None:
        command_args.extend([
            "-SentimentPendingMaxBatches",
            str(int(options.sentiment_pending_max_batches_per_run)),
        ])
    if (
        options.sentiment_feature_flush_every_n_batches is not None
        and options.sentiment_feature_flush_every_n_batches > 0
    ):
        command_args.extend([
            "-FeatureFlushEveryNBatches",
            str(int(options.sentiment_feature_flush_every_n_batches)),
        ])
    if options.sentiment_finbert_batch_size is not None and options.sentiment_finbert_batch_size > 0:
        command_args.extend([
            "-FinBertBatchSize",
            str(int(options.sentiment_finbert_batch_size)),
        ])


def _resolve_event_sentiment_scoring_mode(options: PipelineLaunchOptions) -> SentimentScoringMode:
    if options.sentiment_enable_contextual_scoring:
        if options.sentiment_scoring_mode == "contextual_only":
            return "contextual_only"
        return "standard_and_contextual"
    if options.sentiment_scoring_mode in {"standard_only", "contextual_only", "standard_and_contextual"}:
        return options.sentiment_scoring_mode
    return "standard_only"


def _extend_import_news_cli_args(
    command: list[str],
    *,
    symbols: str | None,
    symbol_source: str,
    max_symbols: int | None,
    resume_from_checkpoint: bool = False,
) -> None:
    if symbols:
        command.extend(["--symbols", symbols])
    elif symbol_source and symbol_source != "stock_scores_all":
        command.extend(["--symbol-source", symbol_source])

    if max_symbols is not None and max_symbols > 0:
        command.extend(["--max-symbols", str(int(max_symbols))])

    if resume_from_checkpoint:
        command.append("--resume-checkpoints")


def _extend_import_news_powershell_args(
    command_args: list[str],
    *,
    symbols: str | None,
    symbol_source: str,
    max_symbols: int | None,
    resume_from_checkpoint: bool = False,
) -> None:
    if symbols:
        command_args.extend(["-Symbols", symbols])
    elif symbol_source and symbol_source != "stock_scores_all":
        command_args.extend(["-SymbolSource", symbol_source])

    if max_symbols is not None and max_symbols > 0:
        command_args.extend(["-MaxSymbols", str(int(max_symbols))])

    if resume_from_checkpoint:
        command_args.append("-ResumeCheckpoints")


def _extend_event_sentiment_symbol_scope_args(
    command: list[str],
    *,
    symbols: str | None,
    symbol_source: str,
    max_symbols: int | None,
) -> None:
    if symbols:
        command.extend(["--symbols", symbols])
    elif symbol_source:
        command.extend(["--symbol-source", symbol_source])

    if max_symbols is not None and max_symbols > 0:
        command.extend(["--max-symbols", str(int(max_symbols))])


def _extend_relevance_backfill_powershell_args(
    command_args: list[str],
    options: PipelineLaunchOptions,
) -> None:
    """Ajoute les paramètres ``relevance_backfill`` pour le wrapper PowerShell auto."""

    command_args.extend([
        "-RelevanceBackfillBatchSize",
        str(int(options.backfill_relevance_batch_size or 500)),
    ])

    if options.backfill_relevance_dry_run:
        command_args.append("-RelevanceBackfillDryRun")

    if options.backfill_relevance_rescore_all:
        command_args.append("-RelevanceBackfillRescoreAll")

    if (
        options.backfill_relevance_purge_below is not None
        and options.backfill_relevance_purge_below > 0.0
    ):
        command_args.extend([
            "-RelevanceBackfillPurgeBelow",
            f"{float(options.backfill_relevance_purge_below):g}",
        ])

    # Paramètres contextuels toujours transmis au PS1 (le script décide s'il les utilise).
    if options.backfill_relevance_contextual_min_relevance > 0.0:
        command_args.extend([
            "-RelevanceBackfillContextualMinRelevance",
            f"{float(options.backfill_relevance_contextual_min_relevance):g}",
        ])

    if (
        options.backfill_relevance_contextual_max_pairs is not None
        and options.backfill_relevance_contextual_max_pairs > 0
    ):
        command_args.extend([
            "-RelevanceBackfillContextualMaxPairs",
            str(int(options.backfill_relevance_contextual_max_pairs)),
        ])



def _build_import_news_pending_loop_command(
    options: PipelineLaunchOptions,
    *,
    news_import_start_date: str | None,
    news_import_end_date: str | None,
    news_import_symbols: str | None,
    news_import_symbol_source: str,
    news_import_max_symbols: int | None,
    skip_import: bool = False,
) -> list[str]:
    effective_options = _with_default_sentiment_pending_max_batches(options)
    if news_import_start_date is None:
        raise ValueError("La date de début est obligatoire pour le pipeline auto news.")
    script_path = PROJECT_ROOT / "scripts" / "windows" / "import_news_and_score_pending.ps1"
    command_args = [
        "-ProjectRoot",
        str(PROJECT_ROOT),
        "-PythonExe",
        sys.executable,
        "-StartDate",
        news_import_start_date,
    ]
    if news_import_end_date:
        command_args.extend(["-EndDate", news_import_end_date])
    _extend_event_sentiment_powershell_args(
        command_args,
        effective_options,
        include_contextual_scoring=True,
    )
    _extend_import_news_powershell_args(
        command_args,
        symbols=news_import_symbols,
        symbol_source=news_import_symbol_source,
        max_symbols=news_import_max_symbols,
        resume_from_checkpoint=bool(options.news_import_resume_from_checkpoint),
    )
    _extend_relevance_backfill_powershell_args(command_args, effective_options)
    if skip_import:
        command_args.append("-SkipImport")
    return _build_powershell_file_command(script_path, command_args)


def is_gpu_available() -> bool:
    try:
        import torch

        return bool(torch.cuda.is_available())
    except Exception:
        return False


def _build_chained_ps_commands(
    steps: list[tuple[str, list[str]]],
    title: str | None = None,
    *, prelude: str | None = None, final_log_command: list[str] | None = None,
) -> list[str]:
    """Chaîne N commandes Python via PowerShell inline avec labels de progression.

    Chaque étape n'est lancée que si la précédente a réussi (exit=0).
    Un Write-Host affiche le label de chaque étape avant son exécution.
    Si ``title`` est fourni, un bandeau jaune est affiché avant les étapes.
    """

    def _quote(arg: str) -> str:
        if " " in arg or '"' in arg or "'" in arg:
            escaped = arg.replace('"', '\\"')
            return f'"{escaped}"'
        return arg

    project_root_escaped = str(PROJECT_ROOT).replace("'", "''")
    total = len(steps)
    parts: list[str] = [
        f"Push-Location '{project_root_escaped}'",
        "$ec = 0",
    ]
    if prelude:
        parts.append(prelude)
    if title:
        safe_title = title.replace("'", "''")
        divider = "=" * 60
        parts.append(
            f"Write-Host '{divider}' -ForegroundColor Yellow; "
            f"Write-Host '  {safe_title}' -ForegroundColor Yellow; "
            f"Write-Host '{divider}' -ForegroundColor Yellow"
        )
    for i, (label, cmd) in enumerate(steps, 1):
        cmd_str = " ".join(_quote(a) for a in cmd)
        safe_label = label.replace("'", "''")
        parts.append(
            f"if ($ec -eq 0) {{"
            f" Write-Host '[{i}/{total}] {safe_label}' -ForegroundColor Cyan;"
            f" & {cmd_str};"
            f" $ec = $LASTEXITCODE"
            f" }}"
        )
    if final_log_command:
        # Log even when a substep failed, but never erase its exit code.
        final_command = ' '.join(_quote(arg) for arg in final_log_command)
        parts.append(f'& {final_command}; if ($ec -eq 0 -and $LASTEXITCODE -ne 0) {{ $ec = $LASTEXITCODE }}')
    parts.extend(["Pop-Location", "exit $ec"])
    ps_script = "; ".join(parts)
    return ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script]


def path_directional_options(options: PipelineLaunchOptions) -> PipelineLaunchOptions:
    """A selected signed path bundle owns its selection, not an options/LLM batch."""
    if options.q051_paper_enabled:
        # Q051 owns the optional post-ranking LLM veto and its sealed lineage.
        return options
    batch=(options.ml_predict_batch_id if options.ml_predict_use_historical_range else
           options.ml_live_predict_batch_id) or options.ml_predict_batch_id
    if batch:
        from modelFactory.oracle_path.directional import requested
        if requested(options.ml_artifacts_dir,batch):
            day=options.trade_date
            if not options.ml_predict_use_historical_range:
                from common.us_signal_date import resolve_us_signal_date
                day=resolve_us_signal_date(day or None).isoformat()
            return replace(options,llm_filter_enabled=False,llm_filter_run_id=None,
                llm_specific_protections=False,options_filter_enabled=False,options_filter_run_id=None,
                force_trade_date_to_latest_snapshot=False,trade_date=day)
    return options


def build_pipeline_command(step_key: str, options: PipelineLaunchOptions) -> list[str]:
    """Construit la commande subprocess correspondant à une étape."""
    if options.q051_paper_enabled and step_key in ('ml_predict', 'risk_management', 'execution'):
        if options.execution_mode != 'paper' or not options.q051_run_id or not options.trade_date:
            raise ValueError('Q051 : PAPER, séance figée et identifiant de sélection requis')
        batch = options.ml_live_predict_batch_id or options.ml_predict_batch_id
        if not batch:
            raise ValueError('Q051 : modèle H10 explicite requis')
        command = [sys.executable, '-u', '-m', 'service.q051_paper.pipeline',
            '--stage', {'ml_predict':'predict','risk_management':'risk','execution':'execution'}[step_key],
            '--run-id', options.q051_run_id, '--batch-id', batch,
            '--trade-date', options.trade_date, '--account', options.account_id or 'default',
            '--artifacts-dir', options.ml_artifacts_dir, '--profile-id', options.q051_profile_id]
        if options.llm_filter_enabled and step_key == 'ml_predict':
            command.append('--llm-filter')
        return command
    options=path_directional_options(options)
    if step_key in ('risk_management', 'execution') and options.allow_fractional_shares:
        from common.winner_pyramiding import load_winner_pyramiding_config
        if load_winner_pyramiding_config().enabled:
            options = replace(options, allow_fractional_shares=False)
    if step_key == 'sync_latest_quotes':
        from ihm.services.pipeline_quote_scope import resolve_quote_scope
        options = resolve_quote_scope(options)
    blocked_step = next((step for step in (*PIPELINE_STEPS, *PIPELINE_AUXILIARY_STEPS)
                         if step.key == step_key and step.blocked_reason), None)
    if blocked_step is not None:
        raise ValueError(blocked_step.blocked_reason)
    trade_date = _normalize_trade_date(options.trade_date)
    run_id = _normalize_run_id(options.execution_run_id)
    account_id = (options.account_id or "").strip() or None
    news_import_start_date = _normalize_optional_date(options.news_import_start_date)
    news_import_end_date = _normalize_optional_date(options.news_import_end_date)
    news_import_symbols = _normalize_symbol_list(options.news_import_symbols)
    requested_news_import_source = str(options.news_import_symbol_source or "").strip()
    news_import_symbol_source = (
        normalize_universe_file_source(requested_news_import_source)
        if is_universe_file_source(requested_news_import_source)
        else requested_news_import_source
        if requested_news_import_source in {
            "tradable-universe",
            "stock_scores",
            "stock_scores_history",
            "stock_scores_all",
            "stock_bars_daily",
        }
        else "stock_scores_all"
    )
    news_import_max_symbols = (
        int(options.news_import_max_symbols)
        if options.news_import_max_symbols is not None and int(options.news_import_max_symbols) > 0
        else None
    )
    sentiment_start_utc = _normalize_optional_date(options.sentiment_start_utc)
    sentiment_end_utc = _normalize_optional_date(options.sentiment_end_utc)
    sentiment_symbols = _normalize_symbol_list(options.sentiment_symbols)
    quotes_from_date = _normalize_optional_date(options.data_integrity_quotes_from_date)
    quotes_to_date = _normalize_optional_date(options.data_integrity_quotes_to_date)
    quotes_start_symbol = _normalize_optional_symbol(options.data_integrity_quotes_start_symbol)
    earnings_from_date = _normalize_optional_date(options.data_integrity_earnings_from_date)
    earnings_to_date = _normalize_optional_date(options.data_integrity_earnings_to_date)
    quotes_symbol_source = normalize_symbol_source(options.data_integrity_quotes_symbol_source)
    earnings_symbol_source = normalize_symbol_source(options.data_integrity_earnings_symbol_source)
    screener_max_workers = options.screener_max_workers if options.screener_max_workers and options.screener_max_workers > 0 else None
    screener_benchmark_symbol = _normalize_symbol(options.screener_benchmark_symbol, DEFAULT_SCREENER_BENCHMARK_SYMBOL)
    selector_max_workers = options.selector_max_workers if options.selector_max_workers and options.selector_max_workers > 0 else None
    quotes_limit = options.data_integrity_quotes_limit if options.data_integrity_quotes_limit and options.data_integrity_quotes_limit > 0 else None
    earnings_limit = options.data_integrity_earnings_limit if options.data_integrity_earnings_limit and options.data_integrity_earnings_limit > 0 else None
    fundamentals_limit = options.data_integrity_fundamentals_limit if options.data_integrity_fundamentals_limit and options.data_integrity_fundamentals_limit > 0 else None

    ca_start_date = _normalize_optional_date(options.corporate_actions_start_date)
    ca_end_date = _normalize_optional_date(options.corporate_actions_end_date)
    ml_benchmark_symbol = _normalize_symbol(options.ml_benchmark_symbol, DEFAULT_ML_BENCHMARK_SYMBOL)
    ml_artifacts_dir = (options.ml_artifacts_dir or "").strip() or DEFAULT_ML_ARTIFACTS_DIR
    ml_training_end_date = _normalize_optional_date(options.ml_training_end_date)
    requested_ml_train_source = str(options.ml_train_symbol_source or "").strip().lower()
    raw_ml_train_source = (
        "ticket-recherche"
        if requested_ml_train_source == "ticket-recherche"
        else normalize_universe_file_source(requested_ml_train_source)
    )
    ml_train_symbol_source = {
        "stock-bars-daily": "stock-bars-daily",
        "stock_bars_daily": "stock-bars-daily",
        "tradable-universe": "tradable-universe",
        "ticket-recherche": "ticket-recherche",
    }.get(
        raw_ml_train_source,
        raw_ml_train_source
        if is_universe_file_source(raw_ml_train_source)
        else "tradable-universe",
    )
    ml_train_start_symbol = _normalize_optional_symbol(options.ml_train_start_symbol)
    requested_ml_predict_source = str(options.ml_predict_symbol_source or "").strip().lower()
    raw_ml_predict_source = (
        "ticket-recherche"
        if requested_ml_predict_source == "ticket-recherche"
        else normalize_universe_file_source(requested_ml_predict_source)
    )
    ml_predict_symbol_source = {
        "stock-bars-daily": "stock-bars-daily",
        "stock_bars_daily": "stock-bars-daily",
        "tradable-universe": "tradable-universe",
        "ticket-recherche": "ticket-recherche",
    }.get(
        raw_ml_predict_source,
        raw_ml_predict_source
        if is_universe_file_source(raw_ml_predict_source)
        else "tradable-universe",
    )
    if step_key == "import_alpaca_assets":
        return [sys.executable, "-u", "-m", "dataIntegrityEngine.import_alpaca_assets"]

    if step_key == "import_alpaca_bar":
        # Phase 6 EODHD : route dynamiquement vers le bon module selon
        # ``market_data.bars_provider`` (alpaca | eodhd). Garde la même clé
        # ``import_alpaca_bar`` pour ne pas casser l'historique IHM.
        provider = _resolve_bars_provider_for_ihm()
        if provider == "eodhd":
            command = [sys.executable, "-u", "-m", "dataIntegrityEngine.import_eodhd_bar", "--write"]
            if options.eodhd_write_commit_every_symbols > 0:
                command.extend(["--commit-every-symbols", str(int(options.eodhd_write_commit_every_symbols))])
            if not options.eodhd_enable_stooq_cross_check:
                command.append("--no-stooq-cross-check")
            if options.eodhd_import_target_date:
                command.extend(['--target-date', options.eodhd_import_target_date])
            if options.eodhd_import_symbol_source:
                command.extend(['--symbol-source', options.eodhd_import_symbol_source])
            if options.eodhd_import_wait_for_publication:
                command.append('--wait-for-publication')
            if options.eodhd_import_require_target_coverage:
                command.extend(['--require-target-coverage', '--min-target-coverage',
                    str(options.eodhd_import_min_target_coverage), '--benchmark-symbol',
                    options.eodhd_import_benchmark_symbol])
            return command
        if options.eodhd_import_require_target_coverage:
            if provider != 'alpaca':
                raise ValueError('market_data.bars_provider doit être alpaca ou eodhd')
            if not options.eodhd_import_target_date or not options.eodhd_import_symbol_source:
                raise ValueError('Import SIP quotidien : date J et source univers explicites requises')
            command = [sys.executable, '-u', '-m', 'dataIntegrityEngine.import_alpaca_session',
                '--write', '--require-target-coverage', '--target-date', options.eodhd_import_target_date,
                '--symbol-source', options.eodhd_import_symbol_source,
                '--min-target-coverage', str(options.eodhd_import_min_target_coverage),
                '--benchmark-symbol', options.eodhd_import_benchmark_symbol,
                '--account', account_id or 'default']
            if options.eodhd_import_wait_for_publication:
                command.append('--wait-for-publication')
            return command
        return [sys.executable, "-u", "-m", "dataIntegrityEngine.import_alpaca_bar"]

    if step_key == "update_sector":
        fundamentals_provider = (
            options.data_integrity_fundamentals_provider
            if options.data_integrity_fundamentals_provider in {"eodhd", "finnhub", "fmp"}
            else "finnhub"
        )
        command = [
            sys.executable,
            "-u",
            "-m",
            "dataIntegrityEngine.update_sector",
            "--provider",
            fundamentals_provider,
            "--sleep-seconds",
            str(options.data_integrity_fundamentals_sleep_seconds),
            "--log-every",
            str(options.data_integrity_fundamentals_log_every),
        ]
        if fundamentals_limit is not None:
            command.extend(["--limit", str(fundamentals_limit)])
        if options.data_integrity_fundamentals_overwrite_existing:
            command.append("--overwrite-existing")
        return command

    if step_key == "eodhd_backfill_history":
        provider = _resolve_bars_provider_for_ihm()
        if provider not in ('alpaca','eodhd'):
            raise ValueError('market_data.bars_provider doit être alpaca ou eodhd')
        command = [
            sys.executable, "-u", "-m",
            "dataIntegrityEngine.backfill_eodhd_history" if provider == 'eodhd' else "dataIntegrityEngine.backfill_alpaca_history",
            "--years", str(int(options.eodhd_backfill_years or 30)),
        ]
        if provider == 'alpaca':
            from common.config_loader import load_config
            feed = str(((load_config() or {}).get('market_data') or {}).get('alpaca_backfill_feed','sip')).lower()
            if feed != 'sip':raise ValueError('market_data.alpaca_backfill_feed doit être sip')
            command.extend(['--feed',feed,'--account',account_id or 'default'])
        if options.eodhd_backfill_write:
            command.append("--write")
        # Reprise sur bookmark par défaut ; --no-resume pour forcer
        if options.eodhd_backfill_resume:
            command.append("--resume")
        else:
            command.append("--no-resume")
        if options.eodhd_backfill_symbols:
            symbols = [s.strip().upper() for s in options.eodhd_backfill_symbols.split(",") if s.strip()]
            if symbols:
                command.append("--symbols")
                command.extend(symbols)
        return command

    if step_key == "analyst_snapshot_collect":
        # Collecte prospective Yahoo analyst (RESEARCH ONLY, todo3.txt)
        command = [
            sys.executable, "-u",
            str(PROJECT_ROOT / "scripts" / "collect_yahoo_analyst_snapshots.py"),
            "--universe", "analyst_research",
        ]
        if options.analyst_snapshot_write_db:
            command.append("--write-db")
        if options.analyst_snapshot_resume:
            command.append("--resume")
        if options.analyst_snapshot_symbols:
            symbols = [s.strip().upper() for s in options.analyst_snapshot_symbols.split(",") if s.strip()]
            if symbols:
                command.append("--symbols")
                command.append(",".join(symbols))
        return command

    if step_key == "corporate_actions_sync":
        # --portfolio-only : sync uniquement les symboles détenus en portefeuille
        # pas de --skip-existing : on re-interroge Alpaca à chaque fois pour ne rater aucun nouvel événement
        command = [sys.executable, "-u", "-m", "corporate_actions", "sync", "--portfolio-only", "--cross-check", "none"]
        if options.corporate_actions_skip_existing:
            command.append("--skip-existing")
        if options.corporate_actions_batch_size and options.corporate_actions_batch_size > 0:
            command.extend(["--batch-size", str(options.corporate_actions_batch_size)])
        if options.corporate_actions_use_custom_window:
            if ca_start_date:
                command.extend(["--start", ca_start_date])
            if ca_end_date:
                command.extend(["--end", ca_end_date])
        if account_id:
            command.extend(["--account", account_id])
        return command

    if step_key == "data_sanitizer_daily":
        return [sys.executable, "-u", "-m", "dataIntegrityEngine.data_sanitizer_daily"]

    if step_key == "stock_screener":
        preset = get_capital_preset_by_key(str(options.capital_preset_key or "").strip())
        if preset is None:
            preset = resolve_capital_preset_for_equity(float(options.risk_account_equity))
        if preset is None:
            raise ValueError("Aucun preset capital ne correspond à l'equity du pipeline.")
        command = [
            sys.executable,
            "-u",
            "-m",
            "screener.stock_screener",
            "--chunk-size",
            str(options.screener_chunk_size),
            "--benchmark",
            screener_benchmark_symbol,
            "--liquidity-threshold-usd",
            str(options.screener_liquidity_threshold_usd),
            "--min-relative-strength-index",
            str(options.screener_min_relative_strength_index),
            "--historical-range-lookback-days",
            str(options.screener_historical_range_lookback_days),
            "--min-historical-range-score",
            str(options.screener_min_historical_range_score),
            "--first-pass-window-days",
            str(options.screener_first_pass_window_days),
            "--capital-preset-key",
            preset.key,
            "--market-code",
            "US_EQ",
        ]
        if screener_max_workers is not None:
            command.extend(["--max-workers", str(screener_max_workers)])
        if not options.screener_enable_two_pass_loading:
            command.append("--disable-two-pass-loading")
        # Univers personnalisé : priorité à l'option explicite, sinon fallback config.yaml
        _custom_universe = options.screener_custom_universe_file or _resolve_screener_custom_universe_file_from_config()
        if _custom_universe:
            command.extend(["--custom-universe-file", _custom_universe])
        if trade_date:
            command.extend(["--trade-date", trade_date])
        return command

    if step_key == "sync_latest_quotes":
        command = [
            sys.executable,
            "-u",
            "-m",
            "dataIntegrityEngine.sync_latest_quotes",
            "--batch-size",
            str(options.data_integrity_quotes_batch_size),
        ]
        if quotes_symbol_source:
            command.extend(["--symbol-source", quotes_symbol_source])
        if quotes_from_date:
            command.extend(["--from-date", quotes_from_date])
        if quotes_to_date:
            command.extend(["--to-date", quotes_to_date])
        if quotes_start_symbol:
            command.extend(["--start-symbol", quotes_start_symbol])
        if quotes_limit is not None:
            command.extend(["--limit", str(quotes_limit)])
        command.extend(['--feed', 'sip'])
        return command

    if step_key == "sync_earnings_calendar":
        command = [
            sys.executable,
            "-u",
            "-m",
            "dataIntegrityEngine.sync_earnings_calendar",
            "--sleep-seconds",
            str(options.data_integrity_earnings_sleep_seconds),
            "--log-every",
            str(options.data_integrity_earnings_log_every),
            "--batch-size",
            str(options.data_integrity_earnings_batch_size),
        ]
        if earnings_symbol_source:
            command.extend(["--symbol-source", earnings_symbol_source])
        if earnings_from_date:
            command.extend(["--from-date", earnings_from_date])
        if earnings_to_date:
            command.extend(["--to-date", earnings_to_date])
        if earnings_limit is not None:
            command.extend(["--limit", str(earnings_limit)])
        earnings_provider = str(options.data_integrity_earnings_provider or "finnhub").strip().lower()
        if earnings_provider == "sec":
            command.extend(["--provider", "sec"])
        command.append("--resume" if options.data_integrity_earnings_resume else "--no-resume")
        return command

    if step_key == "publish_tradable_universe":
        preset = get_capital_preset_by_key(str(options.capital_preset_key or "").strip())
        if preset is None:
            preset = resolve_capital_preset_for_equity(float(options.risk_account_equity))
        if preset is None:
            raise ValueError("Aucun preset capital ne correspond à l'equity du pipeline.")
        command = [
            sys.executable,
            "-u",
            "-m",
            "common.publish_tradable_universe",
            "--capital-preset-key",
            preset.key,
            "--market-code",
            "US_EQ",
        ]
        if trade_date:
            command.extend(["--trade-date", trade_date])
        return command

    if step_key == "alpha_scanner":
        command = [
            sys.executable,
            "-u",
            "-m",
            "selector.alpha_scanner",
            "--chunk-size",
            str(options.selector_chunk_size),
            "--selection-size",
            str(options.selector_selection_size),
            "--short-selection-size",
            str(options.selector_short_selection_size),
            "--liquidity-threshold",
            str(options.selector_liquidity_threshold),
            "--min-close",
            str(options.selector_min_close),
            "--max-volatility-ratio",
            str(options.selector_max_volatility_ratio),
            "--min-relative-strength-index",
            str(options.selector_min_relative_strength_index),
            "--min-high-52w-proximity",
            str(options.selector_min_high_52w_proximity),
            "--min-weekly-trend-score",
            str(options.selector_min_weekly_trend_score),
            "--min-atr-pct-20",
            str(options.selector_min_atr_pct_20),
            "--max-atr-pct-20",
            str(options.selector_max_atr_pct_20),
            "--min-market-cap",
            str(options.selector_min_market_cap),
            "--min-beta-126",
            str(options.selector_min_beta_126),
            "--max-spread-bps",
            str(options.selector_max_spread_bps),
            "--earnings-blackout-days",
            str(options.selector_earnings_blackout_days),
            "--max-anomaly-count",
            str(options.selector_max_anomaly_count),
            "--sector-cap-ratio",
            str(options.selector_sector_cap_ratio),
            "--log-level",
            str(options.selector_log_level or DEFAULT_SELECTOR_LOG_LEVEL).upper(),
        ]
        if selector_max_workers is not None:
            command.extend(["--max-workers", str(selector_max_workers)])
        if options.selector_require_above_ma200:
            command.append("--require-above-ma200")
        if trade_date:
            command.extend(["--trade-date", trade_date])
        return command

    if step_key == "sentiment_pipeline":
        pipeline_source = (normalize_symbol_source(options.sentiment_pipeline_symbol_source)
                           if options.sentiment_pipeline_symbol_source else None)
        sentiment_scope_symbols = sentiment_symbols
        sentiment_scope_symbol_source = None if sentiment_scope_symbols else (pipeline_source or "tradable-universe")
        import_start_date = str(sentiment_start_utc)[:10] if sentiment_start_utc else None
        import_end_date = str(sentiment_end_utc)[:10] if sentiment_end_utc else None
        cmd0 = _build_import_news_command(
            options,
            import_start_date=import_start_date,
            import_end_date=import_end_date,
            import_symbols=None,
            import_symbol_source=pipeline_source or "stock_scores_all",
            import_max_symbols=None,
            resume_from_checkpoint=bool(options.news_import_resume_from_checkpoint),
            force_symbol_source=True,
        )
        # A daily workflow is not an implicit one-year historical backfill.
        from event_sentiment.import_runtime import load_import_runtime
        sentiment_recent_days = None
        if not import_start_date:
            sentiment_runtime = load_import_runtime()
            sentiment_recent_days = sentiment_runtime.pipeline_feature_recalc_days
            cmd0.extend(['--lookback-days',str(sentiment_runtime.pipeline_lookback_days)])
        cmd0.append('--continue-on-symbol-error')
        cmd0.extend(['--summary-path','$newsImportSummary'])
        summary_root = str(PROJECT_ROOT/'artifacts/news_import_runs').replace("'", "''")
        summary_prelude = (f"$newsImportSummary = Join-Path '{summary_root}' "
                           "('stage8-' + [guid]::NewGuid().ToString('N') + '.json')")
        cmd1 = _build_sentiment_standard_command(
            options,
            sentiment_start_utc=sentiment_start_utc,
            sentiment_end_utc=sentiment_end_utc,
            sentiment_symbols=sentiment_scope_symbols,
            sentiment_symbol_source=sentiment_scope_symbol_source,
            skip_ingestion=True,
        )
        cmd2 = _build_sentiment_relevance_backfill_command(
            options,
            sentiment_start_utc=sentiment_start_utc,
            sentiment_end_utc=sentiment_end_utc,
            sentiment_symbols=sentiment_scope_symbols,
            sentiment_symbol_source=sentiment_scope_symbol_source,
        )
        cmd3 = _build_sentiment_history_backfill_command(
            sentiment_start_utc=sentiment_start_utc,
            sentiment_end_utc=(sentiment_end_utc or _normalize_optional_date(options.trade_date))
                if sentiment_recent_days is not None else sentiment_end_utc,
            ticker_symbols=sentiment_scope_symbols,
            ticker_symbol_source=sentiment_scope_symbol_source,
            ingestion_source=options.sentiment_news_provider,
            recent_days=sentiment_recent_days,
        )
        cmd4 = _build_sentiment_contextual_command(
            options,
            sentiment_start_utc=sentiment_start_utc,
            sentiment_end_utc=sentiment_end_utc,
            sentiment_symbols=sentiment_scope_symbols,
            sentiment_symbol_source=sentiment_scope_symbol_source,
        )

        return _build_chained_ps_commands(
            [
                ("Import news brut (scope " + (pipeline_source or "stock_scores_all") + ")", cmd0),
                ("Calcul relevance_score (scope univers tradable / override CSV)", cmd2),
                ("Scoring FinBERT standard (scope univers tradable / override CSV)", cmd1),
                ("Scoring FinBERT contextuel (scope univers tradable / override CSV)", cmd4),
                ("Agregation features : ticker=univers tradable, secteur=scope large importe", cmd3),
            ],
            title="ETAPE 8 — Sentiment Pipeline",
            prelude=summary_prelude,
            final_log_command=[sys.executable,'-u','-m','event_sentiment.import_runtime',
                               '--report','$newsImportSummary'],
        )

    if step_key == "relevance_backfill":
        # Outil de maintenance : scoring FinBERT contextuel uniquement.
        # --contextual-only  → pas de recalcul relevance_score (appartient à l'étape 7).
        # --rescore-contextual → active systématiquement la Phase 2 FinBERT contextuel.
        contextual_cmd = [
            sys.executable,
            "-u",
            "-m",
            "event_sentiment.relevance_backfill",
            "--news-provider",
            str(options.sentiment_news_provider or "eodhd"),
            "--contextual-only",    # ne touche pas relevance_score
            "--rescore-contextual", # Phase 2 FinBERT toujours active
            "--batch-size",
            str(int(options.backfill_relevance_batch_size or 500)),
        ]
        if sentiment_start_utc:
            contextual_cmd.extend(["--start-date", str(sentiment_start_utc)[:10]])
        if sentiment_end_utc:
            contextual_cmd.extend(["--end-date", str(sentiment_end_utc)[:10]])
        if sentiment_symbols:
            contextual_cmd.extend(["--symbols", sentiment_symbols])
        if (
            options.backfill_relevance_purge_below is not None
            and options.backfill_relevance_purge_below > 0.0
        ):
            contextual_cmd.extend([
                "--purge-below",
                f"{float(options.backfill_relevance_purge_below):g}",
            ])
        if options.backfill_relevance_contextual_min_relevance > 0.0:
            contextual_cmd.extend([
                "--contextual-min-relevance",
                f"{float(options.backfill_relevance_contextual_min_relevance):g}",
            ])
        if (
            options.backfill_relevance_contextual_max_pairs is not None
            and options.backfill_relevance_contextual_max_pairs > 0
        ):
            contextual_cmd.extend([
                "--contextual-max-pairs",
                str(int(options.backfill_relevance_contextual_max_pairs)),
            ])
        return _build_chained_ps_commands(
            [("Scoring FinBERT contextuel (Niveau 4 — news_ticker_sentiment)", contextual_cmd)],
            title="MAINTENANCE — Contextual FinBERT",
        )

    if step_key == "score_sentiment_only":
        if news_import_start_date is None:
            raise ValueError("La date de début est obligatoire pour scorer le sentiment sur le scope manuel sentiment.")
        command = [sys.executable, "-u", "-m", "event_sentiment", "--skip-ingestion"]
        _extend_event_sentiment_cli_common_args(
            command,
            options,
            include_contextual_scoring=True,
        )
        _extend_event_sentiment_runtime_args(command, options, include_feature_flush=True)
        command.extend(["--start-utc", f"{news_import_start_date}T00:00:00Z"])
        if news_import_end_date:
            command.extend(["--end-utc", f"{news_import_end_date}T23:59:59Z"])
        _extend_event_sentiment_symbol_scope_args(
            command,
            symbols=news_import_symbols,
            symbol_source=news_import_symbol_source,
            max_symbols=news_import_max_symbols,
        )
        return command

    if step_key == "sentiment_standard_scoring":
        if news_import_start_date is None:
            raise ValueError("La date de début est obligatoire pour le scoring FinBERT standard manuel.")
        return _build_sentiment_standard_command(
            options,
            sentiment_start_utc=f"{news_import_start_date}T00:00:00Z",
            sentiment_end_utc=f"{news_import_end_date}T23:59:59Z" if news_import_end_date else None,
            sentiment_symbols=news_import_symbols,
            sentiment_symbol_source=None if news_import_symbols else news_import_symbol_source,
            sentiment_max_symbols=news_import_max_symbols,
            skip_ingestion=True,
        )

    if step_key == "sentiment_relevance_backfill":
        command = _build_sentiment_relevance_backfill_command(
            options,
            sentiment_start_utc=f"{news_import_start_date}T00:00:00Z" if news_import_start_date else None,
            sentiment_end_utc=f"{news_import_end_date}T23:59:59Z" if news_import_end_date else None,
            sentiment_symbols=news_import_symbols,
        )
        if not news_import_symbols:
            _extend_relevance_backfill_scope_args(
                command,
                start_utc=None,
                end_utc=None,
                symbols=None,
                symbol_source=news_import_symbol_source,
                max_symbols=news_import_max_symbols,
            )
        return command

    if step_key == "sentiment_contextual_scoring":
        command = _build_sentiment_contextual_command(
            options,
            sentiment_start_utc=f"{news_import_start_date}T00:00:00Z" if news_import_start_date else None,
            sentiment_end_utc=f"{news_import_end_date}T23:59:59Z" if news_import_end_date else None,
            sentiment_symbols=None,
        )
        _extend_event_sentiment_symbol_scope_args(
            command,
            symbols=news_import_symbols,
            symbol_source=news_import_symbol_source,
            max_symbols=news_import_max_symbols,
        )
        return command

    if step_key == "rebuild_daily_sentiment_features_only":
        rebuild_start_date = news_import_start_date or (str(sentiment_start_utc)[:10] if sentiment_start_utc else None)
        rebuild_end_date = news_import_end_date or (str(sentiment_end_utc)[:10] if sentiment_end_utc else None)
        if rebuild_start_date is None:
            raise ValueError("La date de début est obligatoire pour reconstruire les features journalières sentiment.")
        return _build_sentiment_history_backfill_command(
            sentiment_start_utc=f"{rebuild_start_date}T00:00:00Z",
            sentiment_end_utc=f"{rebuild_end_date}T23:59:59Z" if rebuild_end_date else None,
            ticker_symbols=news_import_symbols,
            ticker_symbol_source=None if news_import_symbols else news_import_symbol_source,
            ticker_max_symbols=news_import_max_symbols,
            ingestion_source=options.sentiment_news_provider,
        )

    if step_key == "import_news":
        if news_import_start_date is None:
            raise ValueError("La date de début est obligatoire pour l'import des news.")
        command = _build_import_news_command(
            options,
            import_start_date=news_import_start_date,
            import_end_date=news_import_end_date,
            import_symbols=news_import_symbols,
            import_symbol_source=news_import_symbol_source,
            import_max_symbols=news_import_max_symbols,
            resume_from_checkpoint=bool(options.news_import_resume_from_checkpoint),
        )
        return command

    if step_key == "import_news_pending_loop":
        return _build_import_news_pending_loop_command(
            options,
            news_import_start_date=news_import_start_date,
            news_import_end_date=news_import_end_date,
            news_import_symbols=news_import_symbols,
            news_import_symbol_source=news_import_symbol_source,
            news_import_max_symbols=news_import_max_symbols,
        )

    if step_key == "score_history_relevance_backfill_auto":
        return _build_import_news_pending_loop_command(
            options,
            news_import_start_date=news_import_start_date,
            news_import_end_date=news_import_end_date,
            news_import_symbols=news_import_symbols,
            news_import_symbol_source=news_import_symbol_source,
            news_import_max_symbols=news_import_max_symbols,
            skip_import=True,
        )

    if step_key == "signal_aggregator":
        command = [
            sys.executable,
            "-u",
            "-m",
            "event_sentiment.signal_aggregator",
            "--sentiment-weight",
            str(options.signal_aggregator_sentiment_weight),
            "--macro-weight",
            str(options.signal_aggregator_macro_weight),
            "--lookback-days",
            str(options.signal_aggregator_lookback_days),
            "--min-news-count",
            str(options.signal_aggregator_min_news_count),
            "--time-decay-half-life-days",
            str(options.signal_aggregator_time_decay_half_life_days),
            "--log-level",
            str(options.signal_aggregator_log_level or DEFAULT_SIGNAL_AGGREGATOR_LOG_LEVEL).upper(),
        ]
        if trade_date:
            command.extend(["--trade-date", trade_date])
        if options.signal_aggregator_all_symbols:
            command.append("--all-symbols")
        return command

    if step_key == "ml_train":
        from modelFactory.oracle_path.backend import resolve_backend
        if options.ml_oracle_path_p2_enabled and not options.ml_oracle_path_expected_value_enabled:
            raise ValueError('P2 brut requiert le reclassement par espérance de gain.')
        if options.ml_oracle_path_expected_value_enabled and not (options.ml_oracle_path_model_only
                and options.ml_oracle_path_directional_enabled and options.ml_oracle_horizon==10
                and options.ml_oracle_path_directional_feature_mode=='compact_volatility'):
            raise ValueError('Espérance de gain — bundle Oracle H10 avec variables per-symbol B requis.')
        path_backend=(resolve_backend(options.ml_oracle_path_backend,enable_catboost=options.ml_enable_catboost)
                      if options.ml_oracle_path_model_only else None)
        effective_target_mode = (
            "ternary" if options.ml_directional_profiles_enabled else options.ml_target_mode
        )
        effective_forecast_horizon = (
            DIRECTIONAL_TARGET_HORIZON
            if options.ml_directional_profiles_enabled
            else options.ml_forecast_horizon
        )
        effective_target_up_threshold = (
            DIRECTIONAL_TARGET_UP_THRESHOLD
            if options.ml_directional_profiles_enabled
            else options.ml_target_up_threshold
        )
        effective_target_down_threshold = (
            DIRECTIONAL_TARGET_DOWN_THRESHOLD
            if options.ml_directional_profiles_enabled
            else options.ml_target_down_threshold
        )
        command = [
            sys.executable,
            "-u",
            "-m",
            "modelFactory",
            "--mode",
            "train",
            "--accelerator",
            options.ml_accelerator,
            "--target-mode",
            effective_target_mode,
        ]
        # ML Sprint 1 — ajouter num-classes pour mode ternaire / régression
        if effective_target_mode == "ternary":
            command.extend(["--num-classes", "3"])
            command.extend([
                "--ternary-weight-short", str(options.ml_ternary_weight_short),
                "--ternary-weight-flat", str(options.ml_ternary_weight_flat),
                "--ternary-weight-long", str(options.ml_ternary_weight_long),
                "--ternary-threshold-short", str(options.ml_ternary_threshold_short),
                "--ternary-threshold-long", str(options.ml_ternary_threshold_long),
                "--ternary-top2-margin", str(options.ml_ternary_top2_margin),
            ])
        elif effective_target_mode == "regression":
            command.extend(["--num-classes", "1"])
        if options.ml_training_mode != "per_symbol" and not options.ml_oracle_path_directional_enabled:
            command.extend(["--training-mode", options.ml_training_mode])
        command.extend([
            "--forecast-horizon" if effective_forecast_horizon != 0 else "--forecast-horizons",
            str(effective_forecast_horizon) if effective_forecast_horizon != 0 else "3,5,10,15,20",
            "--target-up-threshold",
            str(effective_target_up_threshold),
            "--target-down-threshold",
            str(effective_target_down_threshold),
            "--decision-threshold",
            str(options.ml_decision_threshold),
            "--calibration-method",
            options.ml_calibration_method,
            "--calibration-min-samples",
            str(options.ml_calibration_min_samples),
            "--calibration-max-iter",
            str(options.ml_calibration_max_iter),
            "--feature-set",
            options.ml_feature_set,
            "--benchmark-symbol",
            ml_benchmark_symbol,
            "--sequence-length",
            str(options.ml_sequence_length),
            "--batch-size",
            str(options.ml_batch_size),
            "--hidden-size",
            str(options.ml_hidden_size),
            "--ml-mode",
            options.ml_mode,
            "--training-start-date",
            options.ml_training_start_date,
            "--symbol-source",
            ml_train_symbol_source,
            "--artifacts-dir",
            ml_artifacts_dir,
            "--max-workers",
            str(options.ml_max_workers),
            "--max-epochs",
            str(options.ml_max_epochs),
            "--patience",
            str(options.ml_patience),
            "--cross-sectional-min-universe",
            str(options.ml_cross_sectional_min_universe),
            "--lgbm-max-depth",
            str(options.ml_lgbm_max_depth),
            "--lgbm-n-estimators",
            str(options.ml_lgbm_n_estimators),
            "--lgbm-learning-rate",
            str(options.ml_lgbm_learning_rate),
            "--catboost-depth",
            str(options.ml_catboost_depth),
            "--catboost-iterations",
            str(options.ml_catboost_iterations),
            "--catboost-learning-rate",
            str(options.ml_catboost_learning_rate),
            # ── LightGBM tuning (conditionnel) ──
            *([
                "--lgbm-reg-alpha", str(options.ml_lgbm_reg_alpha),
                "--lgbm-reg-lambda", str(options.ml_lgbm_reg_lambda),
                "--lgbm-min-child-samples", str(options.ml_lgbm_min_child_samples),
                "--lgbm-subsample", str(options.ml_lgbm_subsample),
                "--lgbm-colsample-bytree", str(options.ml_lgbm_colsample_bytree),
            ] if options.ml_lgbm_tuning_enabled else []),
            # ── CatBoost tuning (conditionnel) ──
            *([
                "--catboost-l2-leaf-reg", str(options.ml_catboost_l2_leaf_reg),
                "--catboost-border-count", str(options.ml_catboost_border_count),
                "--catboost-random-strength", str(options.ml_catboost_random_strength),
                "--catboost-bagging-temperature", str(options.ml_catboost_bagging_temperature),
                "--catboost-od-type", str(options.ml_catboost_od_type),
                "--catboost-od-wait", str(options.ml_catboost_od_wait),
                "--catboost-loss-function", str(options.ml_catboost_loss_function),
            ] if options.ml_catboost_tuning_enabled else []),
            "--default-champion",
            ("catboost" if path_backend=='catboost' else "lightgbm") if options.ml_oracle_path_model_only else options.ml_default_champion,
            "--heartbeat-interval-seconds",
            str(options.ml_heartbeat_interval_seconds),
            "--log-level",
            str(options.ml_log_level or DEFAULT_ML_LOG_LEVEL).upper(),
        ])
        # Contrat IHM : la valeur affichée dans « ML — feature set » doit être
        # la valeur effectivement utilisée par l'entraînement per-symbol. Le CLI
        # conserve force_v1_lstm=True par défaut pour la compatibilité historique ;
        # il faut donc lever explicitement ce forçage lorsque l'utilisateur choisit
        # le jeu Expert dans l'IHM.
        if options.ml_feature_set == "expert":
            command.append("--no-force-v1-lstm")
        if options.ml_watchdog_timeout_seconds and options.ml_watchdog_timeout_seconds > 0:
            command.extend(["--watchdog-timeout-seconds", str(int(options.ml_watchdog_timeout_seconds))])
        if ml_training_end_date:
            command.extend(["--training-end-date", ml_training_end_date])
        if ml_train_start_symbol:
            command.extend(["--start-symbol", ml_train_start_symbol])
        if options.ml_global_model_only and not options.ml_directional_profiles_enabled and not options.ml_oracle_path_model_only and not options.ml_oracle_barrier_model_only:
            # P0-6 : --global-model-only active déjà --enable-global-model implicitement
            # côté cli → on ne l'émet pas ici pour éviter le doublon dans la commande.
            # 2026-08-28 : si exclude_per_symbol_per_sector est coché, on ne l'émet
            # PAS — ce flag fait un return tôt côté orchestrator et tuerait l'Oracle
            # qu'on veut justement conserver avec le nouveau flag.
            command.append("--global-model-only")
        # 2026-08-28 : Exclude per-symbol & per-sector (garde Global Ranking + Oracle)
        if (options.ml_exclude_per_symbol_per_sector and not options.ml_global_model_only
                and not options.ml_directional_profiles_enabled and not options.ml_oracle_path_model_only and not options.ml_oracle_barrier_model_only):
            command.append("--exclude-per-symbol-per-sector")
        # Oracle Extreme (O0) — 2026-08-20
        if options.ml_oracle_barrier_model_only:
            if options.ml_oracle_path_model_only or options.ml_directional_profiles_enabled:
                raise ValueError("Choisir TP avant SL OU Oracle parcours/bundle.")
            from modelFactory.config import load_oracle_barrier_config, OracleBarrierConfig
            values = asdict(load_oracle_barrier_config())
            values.update({name: value for name, value in {
                "take_profit_pct": options.ml_oracle_barrier_tp_pct,
                "stop_loss_pct": options.ml_oracle_barrier_sl_pct,
                "max_sessions": options.ml_oracle_barrier_max_sessions}.items() if value is not None})
            barrier = OracleBarrierConfig(**values)
            command.extend(["--oracle-barrier-model-only", "--oracle-barrier-tp-pct", str(barrier.take_profit_pct),
                "--oracle-barrier-sl-pct", str(barrier.stop_loss_pct),
                "--oracle-barrier-max-sessions", str(barrier.max_sessions)])
            if options.ml_standalone_oracle_feature_profile != "dynamic":
                command.extend(["--standalone-oracle-feature-profile", options.ml_standalone_oracle_feature_profile])
        elif options.ml_oracle_path_model_only:
            if options.ml_directional_profiles_enabled:
                raise ValueError("Choisir Oracle parcours OU le bundle Oracle terminal.")
            from modelFactory.oracle_path import validate_horizon
            if options.ml_oracle_path_anti_sl_enabled and (not options.ml_oracle_path_directional_enabled
                    or options.ml_oracle_horizon!=10 or options.ml_oracle_path_directional_feature_mode!='compact_volatility'):
                raise ValueError('Anti-SL : bundle Oracle H10 avec variables per-symbol B requis.')
            command.extend(["--oracle-path-model-only", "--oracle-horizon", str(validate_horizon(options.ml_oracle_horizon))])
            if options.ml_oracle_path_directional_enabled:
                command.append('--oracle-path-directional')
                mode=options.ml_oracle_path_directional_feature_mode
                if mode not in ('compact','compact_volatility','oracle'):
                    raise ValueError('Variables per-symbol du bundle Oracle invalides.')
                if mode!='compact':command.extend(['--oracle-path-directional-features',mode])
            if options.ml_oracle_path_anti_sl_enabled:command.append('--oracle-path-anti-sl')
            if options.ml_oracle_path_expected_value_enabled:command.append('--oracle-path-expected-value')
            if options.ml_oracle_path_p2_enabled:command.append('--oracle-path-p2')
            if options.ml_oracle_path_backend is not None:
                command.extend(['--oracle-path-backend',path_backend])
            if options.ml_standalone_oracle_feature_profile != "dynamic":
                command.extend(["--standalone-oracle-feature-profile", options.ml_standalone_oracle_feature_profile])
        elif options.ml_directional_profiles_enabled:
            command.extend([
                "--directional-feature-profiles",
                "--oracle-horizon", str(int(options.ml_oracle_horizon)),
                "--oracle-feature-profile", options.ml_oracle_feature_profile,
                "--long-feature-profile", options.ml_long_feature_profile,
                "--short-feature-profile", options.ml_short_feature_profile,
                "--enable-oracle-model",
            ])
        elif options.ml_oracle_model_only:
            command.append("--oracle-model-only")
            command.append("--enable-oracle-model")  # implicite
            command.extend(["--oracle-horizon", str(int(options.ml_oracle_horizon))])
            if options.ml_oracle_universe_mode == "pit_dynamic_bars":
                command.extend(["--oracle-universe-mode", "pit_dynamic_bars"])
            if options.ml_standalone_oracle_feature_profile != "dynamic":
                command.extend(["--standalone-oracle-feature-profile", options.ml_standalone_oracle_feature_profile])
        elif options.ml_enable_oracle_model:
            command.append("--enable-oracle-model")
            command.extend(["--oracle-horizon", str(int(options.ml_oracle_horizon))])
            if options.ml_standalone_oracle_feature_profile != "dynamic":
                command.extend(["--standalone-oracle-feature-profile", options.ml_standalone_oracle_feature_profile])
        if options.ml_include_sentiment and not options.ml_directional_profiles_enabled:
            command.append("--include-sentiment")
        if options.ml_include_screener_scores and not options.ml_directional_profiles_enabled:
            command.append("--include-screener-scores")
        if options.ml_include_short_score and not options.ml_directional_profiles_enabled:
            command.append("--include-short-score")
        if options.ml_include_macro_vix and not options.ml_directional_profiles_enabled:
            command.append("--include-macro-vix")
        if options.ml_include_macro_vxn and not options.ml_directional_profiles_enabled:
            command.append("--include-macro-vxn")
        if options.ml_include_macro_vix3m and not options.ml_directional_profiles_enabled:
            command.append("--include-macro-vix3m")
        if options.ml_include_macro_move and not options.ml_directional_profiles_enabled:
            command.append("--include-macro-move")
        if options.ml_include_fundamentals and not options.ml_directional_profiles_enabled:
            command.append("--include-fundamentals")
        if options.ml_include_factors and not options.ml_directional_profiles_enabled:
            command.append("--include-factors")
        if options.ml_include_volume_features and not options.ml_directional_profiles_enabled:
            command.append("--include-volume-features")
        if options.ml_include_macro_regime and not options.ml_directional_profiles_enabled:
            command.append("--include-macro-regime")
        if not options.ml_include_score_components and not options.ml_directional_profiles_enabled:
            command.append("--no-include-score-components")  # default True, explicit disable
        if options.ml_target_skip_vol_scaling and not options.ml_directional_profiles_enabled:
            command.append("--target-skip-vol-scaling")
        if options.ml_target_excess_vs_spy and not options.ml_directional_profiles_enabled:
            command.append("--target-excess-vs-spy")
        if options.ml_target_intra_sector_rank and not options.ml_directional_profiles_enabled:
            command.append("--target-intra-sector-rank")
        if options.ml_target_ternary_intra_sector and not options.ml_directional_profiles_enabled:
            command.append("--target-ternary-intra-sector")
            command.extend(["--target-ternary-quantile", str(options.ml_target_ternary_quantile)])
        if options.ml_ranking_top_k_features > 0:
            command.extend(["--ranking-top-k-features", str(options.ml_ranking_top_k_features)])
        if options.ml_global_ranking_max_symbols > 0:
            command.extend(["--global-ranking-max-symbols", str(options.ml_global_ranking_max_symbols)])
            if getattr(options, "ml_global_ranking_selection_mode", "top_volume") == "stratified":
                command.append("--global-ranking-selection-stratified")
        if getattr(options, "ml_ranking_sector_group", "all") != "all":
            command.extend(["--ranking-sector-group", str(options.ml_ranking_sector_group)])
        if getattr(options, "ml_ranking_raw_target", False):
            command.extend(["--ranking-raw-target"])
        if options.ml_per_symbol_max_symbols > 0:
            command.extend(["--per-symbol-max-symbols", str(options.ml_per_symbol_max_symbols)])
            if getattr(options, "ml_per_symbol_selection_mode", "top_volume") == "stratified":
                command.append("--per-symbol-selection-stratified")
        if options.ml_exclude_ticket_symbols:
            command.append("--exclude-ticket-symbols")
        if options.ml_debug_train:
            command.append("--debug-train")
        if (path_backend in ('lightgbm','auto') if path_backend else options.ml_enable_lightgbm):
            command.append("--compare-lightgbm")
        if (path_backend in ('catboost','auto') if path_backend else options.ml_enable_catboost):
            command.append("--enable-catboost")
        if options.ml_enable_global_model and not options.ml_global_model_only and not options.ml_oracle_barrier_model_only and not options.ml_oracle_path_model_only:
            # global-model-only active déjà --enable-global-model (implicite cli).
            command.append("--enable-global-model")
        if (options.ml_enable_global_model or options.ml_global_model_only) and not options.ml_global_champion and not options.ml_oracle_barrier_model_only and not options.ml_oracle_path_model_only:
            # P3-3 : en mode champion, --global-model-name est REDONDANT
            # (--global-champion force les 3 candidats LightGBM/CatBoost/XGBoost
            # côté core et ignore model_name) → on ne l'émet pas.
            command.extend(["--global-model-name", options.ml_global_model_name])
        if options.ml_global_champion and not options.ml_oracle_barrier_model_only and not options.ml_oracle_path_model_only:
            # P3-3 : --global-champion entraîne les 3 candidats
            # (CatBoost + LightGBM + XGBoost) côté core.
            command.append("--global-champion")
        if options.ml_enable_global_stacking and not options.ml_oracle_barrier_model_only and not options.ml_oracle_path_model_only:
            command.append("--enable-global-stacking")
        if options.ml_enable_cross_sectional:
            command.append("--enable-cross-sectional")
        if getattr(options, "ml_include_directional_features", False):
            command.append("--include-directional-features")
        if options.ml_enable_liquidity_filter:
            command.extend([
                "--enable-liquidity-filter",
                "--liquidity-min-avg-volume-20d", str(options.ml_liquidity_min_avg_volume_20d),
                "--liquidity-min-market-cap", str(int(options.ml_liquidity_min_market_cap)),
                "--liquidity-max-market-cap", str(int(options.ml_liquidity_max_market_cap)),
                "--liquidity-min-daily-dollar-volume", str(int(options.ml_liquidity_min_daily_dollar_volume)),
                "--liquidity-min-price", str(options.ml_liquidity_min_price),
                "--liquidity-max-avg-high-low-range-pct", str(options.ml_liquidity_max_avg_high_low_range_pct),
                "--liquidity-max-spread-bps", str(options.ml_liquidity_max_spread_bps),
                "--liquidity-spread-fallback-mode", str(options.ml_liquidity_spread_fallback_mode),
                "--liquidity-spread-max-quote-age-days", str(options.ml_liquidity_spread_max_quote_age_days),
            ])
        if options.ml_select_champion:
            command.append("--select-champion")
        if options.ml_optimize_thresholds:
            command.extend([
                "--optimize-thresholds",
                "--min-action-rate",
                str(options.ml_min_action_rate),
                "--max-action-rate",
                str(options.ml_max_action_rate),
                "--min-precision-long",
                str(options.ml_min_precision_long),
            ])
            if options.ml_candidate_decision_thresholds:
                command.append("--candidate-decision-thresholds")
                command.extend(str(v) for v in options.ml_candidate_decision_thresholds)
        if options.ml_optimize_target and not options.ml_directional_profiles_enabled:
            command.append("--optimize-target")
            command.extend(["--min-trades-fraction", str(options.ml_min_trades_fraction)])
            if options.ml_candidate_horizons:
                command.append("--candidate-horizons")
                command.extend(str(v) for v in options.ml_candidate_horizons)
            if options.ml_candidate_up_thresholds:
                command.append("--candidate-up-thresholds")
                command.extend(str(v) for v in options.ml_candidate_up_thresholds)
            if options.ml_candidate_down_thresholds:
                command.append("--candidate-down-thresholds")
                command.extend(str(v) for v in options.ml_candidate_down_thresholds)
        if options.ml_walkforward:
            command.extend([
                "--walkforward",
                "--wf-min-train-size",
                str(options.ml_wf_min_train_size),
                "--wf-val-size",
                str(options.ml_wf_val_size),
                "--wf-test-size",
                str(options.ml_wf_test_size),
                "--wf-step-size",
                str(options.ml_wf_step_size),
                "--wf-max-splits",
                str(options.ml_wf_max_splits),
            ])
        if options.ml_comment:
            command.extend(["--comment", options.ml_comment])
        return command

    if step_key == "ml_predict":
        _predict_artifacts_dir = ml_artifacts_dir
        # Historical and LIVE selectors are independent. A stale backtest choice
        # must not override the explicitly selected LIVE batch.
        if options.llm_filter_enabled or options.ml_predict_use_historical_range:
            _bid = options.ml_predict_batch_id or options.ml_live_predict_batch_id
        else:
            _bid = options.ml_live_predict_batch_id or options.ml_predict_batch_id
        if options.options_filter_enabled and not _bid:
            from service.options_directional.config import load_options_filter_config
            _bid = load_options_filter_config().default_oracle_batch_id
        if _bid:
            _root = Path(ml_artifacts_dir)
            _predict_artifacts_dir = str(_root if _root.name == _bid else _root / _bid)
        command = [
            sys.executable,
            "-u",
            "-m",
            "modelFactory",
            "--mode",
            "predict",
            "--accelerator",
            options.ml_accelerator,
            "--symbol-source",
            ml_predict_symbol_source,
            "--artifacts-dir",
            _predict_artifacts_dir,
            "--log-level",
            str(options.ml_log_level or DEFAULT_ML_LOG_LEVEL).upper(),
            "--max-workers",
            str(options.ml_max_workers),
        ]
        if _bid:
            command.extend(["--batch-id", _bid])
        if options.ml_predict_use_historical_range:
            command.extend([
                "--training-start-date",
                options.ml_training_start_date,
            ])
            if ml_training_end_date:
                command.extend(["--training-end-date", ml_training_end_date])
        if options.ml_predict_max_date_workers > 1:
            command.extend(["--predict-max-date-workers", str(options.ml_predict_max_date_workers)])
        if options.ml_oracle_shadow:
            command.append("--oracle-shadow")
        return _wrap_directional_command('predict', command, options)

    if step_key == "risk_management":
        # Risk planning uses the selected broker environment even when step 12
        # simulates the orders. Only an explicit risk dry-run uses research capital.
        risk_mode = ('shadow' if options.risk_dry_run else
                     'live' if options.execution_mode == 'live' else 'paper')
        command = [
            sys.executable,
            "-u",
            "-m",
            "risk_management",
            "--run-mode",
            risk_mode,
            "--account-equity",
            str(options.risk_account_equity),
            "--risk-per-trade-pct",
            str(options.risk_per_trade_pct),
            "--max-positions",
            str(options.risk_max_positions),
            "--max-position-weight",
            str(options.risk_max_position_weight),
            "--max-sector-weight",
            str(options.risk_max_sector_weight),
            "--min-position-notional",
            str(options.risk_min_position_notional),
            "--score-weight",
            str(options.risk_score_weight),
            "--prediction-weight",
            str(options.risk_prediction_weight),
            "--correlation-threshold",
            str(options.risk_correlation_threshold),
            "--correlation-lookback-days",
            str(options.risk_correlation_lookback_days),
            "--correlation-min-overlap",
            str(options.risk_correlation_min_overlap),
            "--assumed-payoff-ratio",
            str(options.risk_payoff_ratio),
            "--kelly-fraction-multiplier",
            str(options.risk_kelly_fraction_multiplier),
            "--log-level",
            str(options.risk_log_level or DEFAULT_RISK_LOG_LEVEL).upper(),
        ]
        if options.allow_fractional_shares:
            command.append("--allow-fractional-shares")
        if options.risk_enable_kelly:
            command.append("--enable-kelly-sizing")
        if options.risk_max_portfolio_drawdown_pct > 0:
            command.extend(["--max-portfolio-drawdown-pct", str(options.risk_max_portfolio_drawdown_pct)])
        if options.risk_max_daily_loss_pct > 0:
            command.extend(["--max-daily-loss-pct", str(options.risk_max_daily_loss_pct)])
        if options.risk_target_annual_vol > 0:
            command.extend([
                "--target-annual-vol",
                str(options.risk_target_annual_vol),
                "--vol-target-lookback-days",
                str(options.risk_vol_target_lookback_days),
            ])
        if options.risk_min_ml_coverage_ratio > 0:
            command.extend(["--min-ml-coverage-ratio", str(options.risk_min_ml_coverage_ratio)])
        if options.risk_enable_shadow_compare:
            command.append("--enable-shadow-compare")
        if options.risk_shadow_compare_run_id:
            command.extend(["--shadow-compare-run-id", str(options.risk_shadow_compare_run_id)])
        if options.risk_dry_run:
            command.append("--dry-run")
        # ── P2-1 : allocation des poids live (opt-in) ──
        _sizing_mode = str(getattr(options, "risk_sizing_mode", DEFAULT_RISK_SIZING_MODE) or "atr").strip().lower()
        if _sizing_mode and _sizing_mode != "atr":
            command.extend(["--sizing-mode", _sizing_mode])
            _sector_path = str(getattr(options, "risk_sector_multipliers_path", None) or "").strip()
            if _sector_path:
                command.extend(["--sector-multipliers-path", _sector_path])
        if trade_date:
            command.extend(["--trade-date", trade_date])
        if account_id:
            command.extend(["--account", account_id])
        # Keep step 11 on the same standalone path batch as step 10. No
        # cross-batch fallback; the model gives amplitude, policy gives LONG.
        _path_batch = options.ml_live_predict_batch_id or options.ml_predict_batch_id
        if _path_batch and not options.llm_filter_enabled:
            from modelFactory.oracle_path.train import is_path_batch
            if is_path_batch(options.ml_artifacts_dir, _path_batch):
                command.extend(["--oracle-batch-id", _path_batch,
                    "--oracle-tradable-policy", "filter_then_top20",
                    "--oracle-artifacts-dir", options.ml_artifacts_dir])
        # ── V1 Multi-Horizon : injecter best_horizon (SIZING only) ──
        # --best-horizon alimente RiskConfig.best_horizon → maps stop/TP.
        # Par défaut on utilise `batch_diagnostics.live_horizon` (config.yaml,
        # gelé H20 pour B25) — décision 2026-08-17 : Test B (H20 risk) validé
        # PF 1.52 vs 1.06 en H10. Fallback : best_horizon du batch (metadata).
        from common.config_loader import load_config
        _live_h = (load_config() or {}).get("batch_diagnostics", {}).get("live_horizon")
        _best_h = None
        if _live_h not in (None, "", 0):
            _best_h = int(_live_h)
        elif (options.ml_predict_batch_id or options.ml_live_predict_batch_id):
            try:
                from modelFactory.predictor import _load_best_horizon_for_batch
                _best_h = _load_best_horizon_for_batch(
                    options.ml_predict_batch_id or options.ml_live_predict_batch_id
                )
            except Exception:
                pass  # best-effort : fallback H10 du dataclass
        if _best_h is not None:
            command.extend(["--best-horizon", str(_best_h)])
        return _wrap_directional_command('risk', command, options)

    if step_key == "execution":
        command = [sys.executable, "-u", str(PROJECT_ROOT / "run_execution.py"), options.execution_mode]
        if trade_date:
            command.extend(["--date", trade_date])
        if run_id:
            command.extend(["--run-id", run_id])
        if options.execution_debug:
            command.append("--debug")
        if options.allow_outside_rth:
            command.append("--allow-outside-rth")
        if options.auto_rebalance:
            command.append("--auto-rebalance")
        if options.allow_fractional_shares:
            command.append("--allow-fractional-shares")
        command.extend(["--account-type", options.execution_account_type])
        # --swing-only utilise BooleanOptionalAction côté backend (cf. run_execution.py)
        command.append("--swing-only" if options.execution_swing_only else "--no-swing-only")
        # Stratégie de protection (P1) — toujours transmise pour reproductibilité
        command.extend(["--submission-window", options.execution_submission_window])
        command.extend(["--profit-taker-pct", str(options.execution_take_profit_pct)])
        command.extend(["--trailing-stop-pct", str(options.execution_trailing_stop_pct)])
        command.extend(["--max-entry-gap-pct", str(options.execution_max_entry_gap_pct)])
        command.extend(["--trailing-activation-trigger", options.execution_trailing_trigger])
        if options.execution_trailing_trigger == "multiple_r":
            command.extend(["--trailing-activation-r-multiple", str(options.execution_trailing_r_multiple)])
        else:
            command.extend(["--trailing-activation-profit-pct", str(options.execution_trailing_profit_pct)])
        # Transition trigger trailing (P2 avancé)
        if options.execution_protection_transition_timeout_seconds and options.execution_protection_transition_timeout_seconds > 0:
            command.extend([
                "--protection-transition-timeout-seconds",
                str(int(options.execution_protection_transition_timeout_seconds)),
            ])
        if options.execution_protection_transition_poll_interval_seconds and options.execution_protection_transition_poll_interval_seconds > 0:
            command.extend([
                "--protection-transition-poll-interval-seconds",
                str(options.execution_protection_transition_poll_interval_seconds),
            ])
        if account_id:
            command.extend(["--account", account_id])
        if options.execution_mode == "live" and options.execution_live_approval_token:
            command.extend(["--approval-token", str(options.execution_live_approval_token)])
        if options.execution_run_plan_file:
            command.extend(["--run-plan-file", str(options.execution_run_plan_file)])
        return _wrap_directional_command('execute', command, options)

    if step_key == "corporate_actions_apply":
        command = [sys.executable, "-u", "-m", "corporate_actions", "apply"]
        if trade_date:
            command.extend(["--as-of", trade_date])
        if account_id:
            command.extend(["--account", account_id])
        return command

    raise KeyError(f"Étape de pipeline inconnue : {step_key}")


def _wrap_directional_command(phase: str, command: list[str], options: PipelineLaunchOptions) -> list[str]:
    batch=options.ml_live_predict_batch_id or options.ml_predict_batch_id
    if batch and not options.ml_predict_use_historical_range:
        from modelFactory.oracle_path.directional import requested
        if requested(options.ml_artifacts_dir,batch):
            from common.us_signal_date import pin_command_date,resolve_us_signal_date
            return pin_command_date(command,phase,resolve_us_signal_date(options.trade_date or None).isoformat())
    if options.llm_filter_enabled and options.options_filter_enabled:
        raise ValueError('Choisir un seul filtre après Oracle : LLM ou options ; cumul non qualifié')
    if options.llm_filter_enabled:
        return _wrap_llm_command(phase, command, options)
    if not options.options_filter_enabled:
        return command
    from service.options_directional.config import load_options_filter_config
    config = load_options_filter_config()
    if not config.enabled:
        raise ValueError('Filtre options désactivé dans config.yaml')
    if (options.execution_mode != 'paper'
            or options.allow_outside_rth or options.auto_rebalance):
        raise ValueError('Filtre options : PAPER, sans rééquilibrage automatique ni hors séance')
    if options.ml_predict_use_historical_range or options.ml_oracle_shadow:
        raise ValueError('Filtre options prospectif uniquement, pas historique/shadow')
    if options.risk_enable_kelly:
        raise ValueError('Filtre options : sizing Kelly interdit, score non calibré')
    batch = options.ml_live_predict_batch_id or options.ml_predict_batch_id or config.default_oracle_batch_id
    from common.us_signal_date import resolve_us_signal_date, pin_command_date
    day = resolve_us_signal_date(options.trade_date or _llm_today_ny()).isoformat()
    command = pin_command_date(command, phase, day)
    return [sys.executable, '-u', '-m', 'service.options_directional.pipeline',
            '--phase', phase, '--run-id', options.options_filter_run_id or 'auto',
            '--account',options.account_id or 'default',
            '--trade-date', day, '--batch-id', batch,
            '--symbol-source', options.ml_predict_symbol_source,
            '--capital-preset-key', options.capital_preset_key or 'capital_2001_5000',
            '--artifacts-dir', options.ml_artifacts_dir, '--command-json', json.dumps(command)]


def _wrap_llm_command(phase: str, command: list[str], options: PipelineLaunchOptions) -> list[str]:
    """Opt-in paper-only handoff, no implicit latest run or historical web search."""
    if (options.account_id or 'default') != 'default':
        raise ValueError('Filtre LLM réservé au compte principal default PAPER')
    if options.execution_mode == 'live' or options.allow_outside_rth or options.auto_rebalance:
        raise ValueError('LLM : LIVE, hors séance et rééquilibrage automatique interdits')
    if options.ml_predict_use_historical_range or options.ml_oracle_shadow:
        raise ValueError('LLM : pas de recherche Web historique ni Oracle shadow')
    if options.risk_enable_kelly:
        raise ValueError('LLM : sizing Kelly interdit (note non calibrée)')
    if phase == 'execute':
        command = list(command)
        command[3] = 'paper'  # run_execution.py mode positional argument
        if '--run-plan-file' in command:
            raise ValueError('LLM : plan d’exécution externe interdit; cibles du run risque lié uniquement')
    batch = options.ml_predict_batch_id or options.ml_live_predict_batch_id
    if phase == 'predict' and not batch:
        raise ValueError('Sélectionner explicitement un batch Oracle pour le filtre LLM')
    from common.us_signal_date import resolve_us_signal_date, pin_command_date
    signal_date = resolve_us_signal_date(options.trade_date or _llm_today_ny()).isoformat()
    command = pin_command_date(command, phase, signal_date)
    wrapped = [sys.executable, '-u', '-m', 'service.llm_directional.pipeline',
               '--phase', phase, '--run-id', options.llm_filter_run_id or 'auto',
               '--trade-date', signal_date,
               '--symbol-source', options.ml_predict_symbol_source,
               '--capital-preset-key', options.capital_preset_key or 'capital_2001_5000',
               '--command-json', json.dumps(command)]
    if batch:
        wrapped.extend(['--batch-id', batch])
    from service.llm_directional.config import load_filter_config
    filter_config = load_filter_config()
    profile = filter_config.protections
    enabled = options.llm_specific_protections
    if enabled is None:
        enabled = bool(profile and profile.enabled)
    if type(enabled) is not bool:
        raise ValueError('Choix protections LLM : booléen requis')
    if (enabled or filter_config.allow_short) and phase in ('risk', 'execute'):
        # MOO/GTC protections require whole shares. Preserve the legacy command
        # byte-for-byte when GPT or its dedicated protections are disabled.
        command = [part for part in command if part != '--allow-fractional-shares']
        wrapped[wrapped.index('--command-json')+1] = json.dumps(command)
    wrapped.append('--specific-protections' if enabled else '--no-specific-protections')
    return wrapped


def _llm_today_ny():
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo('America/New_York')).date().isoformat()


def format_command_for_display(command: list[str]) -> str:
    return subprocess.list2cmdline(command)


def build_subprocess_env(
    db_config: dict[str, str | None] | None = None,
    base_env: dict[str, str] | None = None,
) -> dict[str, str]:
    """Construit l'environnement d'un sous-processus déclenché depuis l'IHM."""
    env = dict(base_env or os.environ)

    pythonpath_entries = [str(PROJECT_ROOT)]
    existing_pythonpath = env.get("PYTHONPATH")
    if existing_pythonpath:
        pythonpath_entries.append(existing_pythonpath)
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")

    if db_config:
        host = db_config.get("host")
        name = db_config.get("name")
        user = db_config.get("user")
        password = db_config.get("password")
        if host:
            env["DB_HOST"] = str(host)
        if name:
            env["DB_NAME"] = str(name)
        if user:
            env["LOGIN_DB"] = str(user)
        if password:
            env["PASSWORD_DB"] = str(password)

    return env


def _build_live_snapshot(
    *,
    step_key: str,
    command_display: str,
    status: PipelineExecutionStatus,
    stdout_lines: list[str],
    stderr_lines: list[str],
    started_at: datetime,
    started_perf: float,
    account_id: str | None,
    returncode: int | None = None,
) -> PipelineLiveSnapshot:
    return PipelineLiveSnapshot(
        step_key=step_key,
        command_display=command_display,
        status=status,
        stdout="".join(stdout_lines),
        stderr="".join(stderr_lines),
        duration_seconds=round(time.perf_counter() - started_perf, 2),
        executed_at=started_at.isoformat(timespec="seconds"),
        account_id=account_id,
        returncode=returncode,
        stdout_lines=len(stdout_lines),
        stderr_lines=len(stderr_lines),
    )


def _stream_subprocess(
    command: list[str],
    *,
    step_key: str,
    account_id: str | None,
    env: dict[str, str],
    cwd: Path,
    timeout_seconds: int | None = None,
    on_update: Callable[[PipelineLiveSnapshot], None] | None = None,
) -> PipelineRunResult:
    command_display = format_command_for_display(command)
    started_at = datetime.now()
    started_perf = time.perf_counter()
    stdout_lines: list[str] = []
    stderr_lines: list[str] = []
    events: queue.Queue[tuple[str, str]] = queue.Queue()

    process = subprocess.Popen(
        command,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )

    def _reader(stream: subprocess.PIPE | None, stream_name: str) -> None:  # type: ignore[type-arg]
        if stream is None:
            return
        try:
            for line in iter(stream.readline, ""):
                events.put((stream_name, line))
        finally:
            stream.close()

    stdout_thread = threading.Thread(target=_reader, args=(process.stdout, "stdout"), daemon=True)
    stderr_thread = threading.Thread(target=_reader, args=(process.stderr, "stderr"), daemon=True)
    stdout_thread.start()
    stderr_thread.start()

    if on_update is not None:
        on_update(
            _build_live_snapshot(
                step_key=step_key,
                command_display=command_display,
                status="starting",
                stdout_lines=stdout_lines,
                stderr_lines=stderr_lines,
                started_at=started_at,
                started_perf=started_perf,
                account_id=account_id,
            )
        )

    timed_out = False
    last_push = 0.0

    while True:
        drained = False
        while True:
            try:
                stream_name, line = events.get_nowait()
            except queue.Empty:
                break
            drained = True
            if stream_name == "stdout":
                stdout_lines.append(line)
            else:
                stderr_lines.append(line)

        elapsed = time.perf_counter() - started_perf
        current_returncode = process.poll()

        if timeout_seconds is not None and elapsed > timeout_seconds and current_returncode is None:
            process.kill()
            timed_out = True
            stderr_lines.append("\nTimeout d'exécution dépassé.\n")
            current_returncode = -2

        if on_update is not None and (drained or (time.perf_counter() - last_push) >= 0.5):
            live_status: PipelineExecutionStatus = "timeout" if timed_out else "running"
            if current_returncode is not None and not timed_out:
                live_status = "completed" if current_returncode == 0 else "failed"
            on_update(
                _build_live_snapshot(
                    step_key=step_key,
                    command_display=command_display,
                    status=live_status,
                    stdout_lines=stdout_lines,
                    stderr_lines=stderr_lines,
                    started_at=started_at,
                    started_perf=started_perf,
                    account_id=account_id,
                    returncode=current_returncode,
                )
            )
            last_push = time.perf_counter()

        if current_returncode is not None and events.empty() and not stdout_thread.is_alive() and not stderr_thread.is_alive():
            break

        time.sleep(0.1)

    process.wait()
    final_returncode = -2 if timed_out else process.returncode

    if on_update is not None:
        final_status: PipelineExecutionStatus
        if timed_out:
            final_status = "timeout"
        else:
            final_status = "completed" if final_returncode == 0 else "failed"
        on_update(
            _build_live_snapshot(
                step_key=step_key,
                command_display=command_display,
                status=final_status,
                stdout_lines=stdout_lines,
                stderr_lines=stderr_lines,
                started_at=started_at,
                started_perf=started_perf,
                account_id=account_id,
                returncode=final_returncode,
            )
        )

    return PipelineRunResult(
        step_key=step_key,
        command=command,
        command_display=command_display,
        returncode=final_returncode,
        stdout="".join(stdout_lines),
        stderr="".join(stderr_lines),
        duration_seconds=round(time.perf_counter() - started_perf, 2),
        executed_at=started_at.isoformat(timespec="seconds"),
        account_id=account_id,
    )


def run_pipeline_step(
    step_key: str,
    options: PipelineLaunchOptions,
    *,
    db_config: dict[str, str | None] | None = None,
    timeout_seconds: int | None = None,
    on_update: Callable[[PipelineLiveSnapshot], None] | None = None,
) -> PipelineRunResult:
    """Exécute une étape de pipeline et capture stdout/stderr."""
    command = build_pipeline_command(step_key, options)
    env = build_subprocess_env(db_config=db_config)
    try:
        return _stream_subprocess(
            command,
            step_key=step_key,
            account_id=options.account_id,
            env=env,
            cwd=PROJECT_ROOT,
            timeout_seconds=timeout_seconds,
            on_update=on_update,
        )
    except Exception as exc:
        return PipelineRunResult(
            step_key=step_key,
            command=command,
            command_display=format_command_for_display(command),
            returncode=-1,
            stdout="",
            stderr=str(exc),
            duration_seconds=0.0,
            executed_at=datetime.now().isoformat(timespec="seconds"),
            account_id=options.account_id,
        )

