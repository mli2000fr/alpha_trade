"""Services de construction des commandes backtesting pour l'IHM Streamlit."""
from __future__ import annotations

import subprocess
import sys
import json
from dataclasses import dataclass
from typing import Literal

from common.universe_files import default_universe_file_source_or
from ihm.services.cn_replay_launch import CNResearchReplayOptions, build_cn_replay_command
from ihm.services.fr_replay_launch import FRResearchReplayOptions, build_fr_replay_command

from core.ml_selection_contract import MLFirstSelectionContract, SelectionCapacity
from ihm.services.pipeline_runner import PROJECT_ROOT, build_subprocess_env

BacktestingCommandKind = Literal[
    "run",
    "cn-research-replay",
    "fr-research-replay",
    "backfill-scores-history",
    "diagnose-screener",
    "recommend-screener",
    "calibrate-sentiment-weights",
    "calibrate-conviction-weights",
    "walk-forward-sentiment",
    "walk-forward-conviction",
]


@dataclass(frozen=True, slots=True)
class BacktestRunOptions:
    """Options de la commande `python -m backtesting run`."""

    start: str
    end: str | None = None
    equity: float = 100_000.0
    capital_preset_key: str | None = None
    tp: float = 0.08
    ts: float = 0.05
    atr_ts: float = 0.0
    ts_long: float | None = None
    ts_short: float | None = None
    atr_risk_stop_multiple: float = 0.0
    tp_atr_multiple: float = 0.0
    tp_max_pct: float = 0.0
    use_canonical_costs: bool = False
    margin_interest_rate: float = 0.0
    use_live_protection_logic: bool = True
    max_positions: int = 20
    fees: float | None = None
    commission_bps: float | None = None
    slippage_bps: float | None = None
    account_type: Literal["margin", "cash"] = "margin"
    swing_only: bool = False
    # E19 — restreindre le trading à un seul côté (long only / short only).
    no_shorts: bool = False
    no_longs: bool = False
    allow_fractional_shares: bool = True
    sentiment_lookback: int = 365
    no_save: bool = False
    ml_mode: Literal["auto", "off", "rebuild-missing"] = "auto"
    sentiment_mode: Literal["auto", "off", "rebuild-missing"] = "auto"
    engine_mode: Literal["research", "pipeline"] = "research"
    scores_pit_mode: Literal["exact", "asof_latest"] = "exact"
    macro_pit_mode: Literal["yaml_default", "asof_inclusive", "j_minus_1_strict"] = "yaml_default"
    force_macro_missing: bool = False
    ml_pit_strategy: Literal["auto", "use-persisted", "rebuild-missing", "walk-forward-train-then-predict"] = "auto"
    phase2_mode: Literal["off", "risk", "risk_execution"] = "off"
    phase3_mode: Literal["off", "execution_replay"] = "off"
    phase4_mode: Literal["off", "protection_replay"] = "off"
    phase5_mode: Literal["off", "watcher_replay"] = "off"
    phase7_mode: Literal["off", "exit_lifecycle_replay"] = "off"
    allow_neutral_fallback_on_missing_macro_data: bool = False
    fidelity_baseline_id: str | None = None
    fidelity_baseline_catalog: str | None = None
    artifacts_dir: str = "artifacts/models"
    ml_batch_id: str | None = None
    cascade_batch_id: str | None = None
    batch_diagnostics_batch_id: str | None = None
    # P5.2 — seuil top/bottom de la cascade ML (fraction). None = config.yaml
    # (cascade.top_pct). Défaut aligné benchmark B25 : 0.10.
    cascade_top_pct: float | None = 0.10
    cascade_min_prob: float | None = None
    # Pool Oracle Extreme (indépendant de cascade.top_pct / Global Rank).
    extreme_gate_pct: float | None = 0.20
    extreme_gate_top_n: int | None = None
    # Persistent Rank DIP filter — overrides config.yaml
    # (persistent_dip_filter_long.backtest_*). None = lire config.yaml. L'IHM
    # préremplit ces champs avec les valeurs par défaut du config.yaml (l'utilisateur
    # ne change rien → pas de flag émis → comportement identique à config.yaml).
    dip_enabled: bool | None = None
    dip_rank_horizon: int | None = None
    dip_rank_threshold: float | None = None
    dip_persist_days: int | None = None
    dip_pct: float | None = None
    # Reclaim (confirmation de rebond avant entrée). None = config.yaml
    # (backtest_reclaim_ratio null = R désactivé / D0 direct). 0 = R off.
    dip_reclaim_ratio: float | None = None
    dip_reclaim_max_wait: int | None = None
    # S6 (Oracle Layer) — mode de rang cascade. Les modes oracle_* / extreme_gate
    # combinent le rang global (batch sélectionné) et proba_extreme (Oracle Extreme,
    # source table oracle_extreme_predictions).
    cascade_rank_mode: Literal[
        "ml", "random", "oracle", "oracle_filter", "oracle_rerank", "oracle_pool",
        "extreme_gate", "extreme_gate_directional"
    ] = "ml"
    # Source Oracle Extreme : table oracle_extreme_predictions (filtre batch strict).
    # None = défaut CLI (ml_batch_id si parquet absent).
    oracle_batch_id: str | None = None
    oracle_calibration: Literal["none", "rank", "isotonic"] = "none"
    directional_bundle_gate: Literal["strict", "discovery", "off"] | None = None
    extreme_gate_per_symbol: Literal["filter", "no_filter", "bypass"] = "filter"
    # E-recherche — priorité N4X2 jours saturés (pool Oracle TOP20 intact) :
    # réordonnancement lexicographique (bande de rang Oracle → N4X2 → score)
    # UNIQUEMENT quand candidats > slots disponibles. Défaut off (gate dur actuel).
    extreme_gate_dip_saturated: bool = False
    extreme_gate_dip_band: float = 0.02
    extreme_gate_direction_margin: float = 0.02
    oracle_tradable_policy: Literal[
        "off", "filter_then_top20", "top20_then_filter"
    ] = "off"
    score_column: Literal["auto", "final_score_walk_forward", "final_score_sentiment", "final_score"] = "auto"
    walk_forward_artifacts_dir: str | None = None
    disable_walk_forward: bool = False
    output_dir: str | None = None
    # Phase A (refactor) — reproductibilité + risk-free rate
    risk_free_rate: float = 0.0
    seed: int | None = None
    # Phase B (refactor) — micro-structure
    slippage_model: Literal["fixed", "linear", "sqrt"] = "fixed"
    slippage_base_bps: float = 0.0
    slippage_impact_coef: float = 0.0
    initial_stop_pct: float = 0.0
    max_entry_gap_pct: float = 0.0
    intrabar_priority: Literal["conservative", "tp_first", "ts_first", "random"] = "conservative"
    # Phase C (refactor) — risk overlays
    sizing_mode: Literal["equal_weight", "conviction_weighted", "rank_weighted"] = "equal_weight"
    sizing_min_weight_pct: float = 0.005
    sizing_max_weight_pct: float = 0.20
    # P2-1 inc.3 — multiplicateurs sectoriels (JSON {secteur: facteur} ou @fichier)
    sector_multipliers_json: str | None = None
    regime_filter: bool = False
    regime_sma_window: int = 200
    regime_bear_threshold: float = -0.02
    max_sector_exposure_pct: float = 0.0
    # Ablation cap sectoriel (2026-08-27) : override config.yaml
    # (--max-tickers-per-sector / --no-sector-cap). None = config.yaml.
    max_tickers_per_sector: int | None = None
    no_sector_cap: bool = False
    # Smart sector cap (research 2026-08-27) : C0=count, C1=exposure, C2=hybrid.
    sector_cap_mode: Literal["count", "exposure", "hybrid"] | None = None
    max_portfolio_dd_pct: float = 0.0
    dd_recovery_pct: float = 0.92
    # E23 — politique du drawdown breaker. None = config.yaml risk_management.policy.
    dd_breaker_policy: str | None = None
    target_annual_vol: float | None = None
    min_ml_coverage_ratio: float | None = None
    # Conviction/Kelly calibration (opt-in, Phase 2 only)
    conviction_calibration_mode: Literal["off", "auto", "pinned"] = "off"
    conviction_calibration_run_id: str | None = None
    # Dedicated intraday route; legacy positional arguments keep their order.
    winner_enabled: bool = False
    winner_pilot_settings: dict[str,object] | None = None
    winner_top_n: int = 20
    winner_symbol_source: str = 'universe-file:config/univers_batch/univers_filtred_tradable.txt'
    winner_max_leverage: float = 1.0
    winner_cost_per_leg_bps: float | None = None
    winner_factor_model: bool | None = None
    winner_factor_market_cap_check: bool = True
    winner_excluded_symbols: str = ''
    winner_ignore_missing_intraday: bool = False
    winner_research_assumptions: bool = False
    winner_min_oracle_coverage: float | None = None
    winner_options_filter_enabled: bool | None = None
    winner_per_symbol_long_enabled: bool | None = None
    winner_per_symbol_allow_long: bool = True
    winner_per_symbol_allow_short: bool = False
    winner_per_symbol_top_long: int | None = None
    winner_per_symbol_top_short: int | None = None
    winner_per_symbol_min_long_probability: float | None = None
    winner_per_symbol_min_long_auc: float | None = None
    winner_risk_overrides: dict[str,object] | None = None
    winner_policy_overrides: dict[str,object] | None = None
    winner_drawdown_controller_enabled: bool = True  # Existing commands keep their controller; UI sets its own default.
    winner_daily_entry_enabled: bool = False
    winner_portfolio_vol_target: float | None = None
    winner_portfolio_vol_lookback: int = 60
    winner_entry_regime_filter: bool = False
    winner_entry_regime_sma_window: int = 200
    winner_entry_regime_bear_threshold: float = -.02

    @property
    def ml_first_selection_contract(self) -> MLFirstSelectionContract:
        """Contrat cible partagé, sans modifier encore la commande CLI."""
        return MLFirstSelectionContract(
            capacity=SelectionCapacity(
                max_positions=self.max_positions,
                max_long_positions=self.max_positions,
                max_short_positions=min(2, self.max_positions),
            )
        )


@dataclass(frozen=True, slots=True)
class BackfillScoresHistoryOptions:
    """Options de la commande `python -m backtesting backfill-scores-history`."""

    start: str
    end: str | None = None
    capital: float | None = None
    capital_preset_key: str | None = None
    overwrite_existing: bool = False
    limit_days: int | None = None
    chunk_size: int = 1000
    selection_size: int = 100
    screener_workers: int | None = 4
    universe_only: bool = False
    symbol_source: str | None = default_universe_file_source_or("tradable-universe")


@dataclass(frozen=True, slots=True)
class DiagnoseScreenerOptions:
    """Options de la commande `python -m backtesting diagnose-screener`."""

    start: str
    end: str | None = None
    limit_days: int | None = None
    mode: Literal["oat", "grid"] = "oat"
    chunk_size: int = 500
    selection_size: int = 100
    max_positions: int = 20
    screener_workers: int | None = None
    max_scenarios: int = 64
    rs_values: str = "100,102,105"
    range_lookback_values: str = "252,504,756"
    historical_range_score_values: str = "65,70,75"
    liquidity_threshold_values: str = "5000000,10000000,20000000"
    output_dir: str = "artifacts/screener_diagnostics"
    capital_preset_key: str | None = None


@dataclass(frozen=True, slots=True)
class RecommendScreenerOptions:
    """Options de la commande `python -m backtesting recommend-screener`."""

    input_dir: str = "artifacts/screener_diagnostics"
    summary_csv: str | None = None
    daily_csv: str | None = None
    output_dir: str | None = None
    baseline_name: str | None = None
    target_horizon: int = 20
    capital_preset_key: str | None = None


@dataclass(frozen=True, slots=True)
class CalibrateSentimentWeightsOptions:
    """Options de `python -m backtesting calibrate-sentiment-weights` (Sprint S26)."""

    start: str
    end: str
    top_n: int = 20
    horizons: str = "5,10,20"
    output_dir: str = "artifacts/sentiment_calibration"
    all_symbols: bool = False
    capital_preset_key: str | None = None
    symbol_source: str | None = None


@dataclass(frozen=True, slots=True)
class CalibrateConvictionWeightsOptions:
    """Options de `python -m backtesting calibrate-conviction-weights` (P2 2026-06-25)."""

    start: str
    end: str
    top_n: int = 20
    horizons: str = "5,10,20"
    output_dir: str = "artifacts/conviction_calibration"
    scope: str = "all"  # "conviction", "kelly", "all"
    backtest_kelly: bool = False  # Sprint 3
    top_n_long: int | None = None
    top_n_short: int | None = None


@dataclass(frozen=True, slots=True)
class WalkForwardConvictionOptions:
    """Options de `python -m backtesting walk-forward-conviction` (Sprint 4)."""

    start: str
    end: str
    top_n: int = 20
    horizons: str = "5,10,20"
    min_train_days: int = 252
    test_days: int = 63
    step_days: int | None = None
    output_dir: str = "artifacts/walk_forward_conviction"
    backtest_kelly: bool = False
    # Sprint 5/6 — market-neutral + grilles symétriques
    symmetric_grid: str | None = None
    top_n_long: int | None = None
    top_n_short: int | None = None
    enforce_net_exposure: bool = False
    net_exposure_target: float = 0.0


@dataclass(frozen=True, slots=True)
class WalkForwardSentimentOptions:
    """Options de `python -m backtesting walk-forward-sentiment` (Sprint S26)."""

    start: str
    end: str
    top_n: int = 20
    horizons: str = "5,10,20"
    min_train_days: int = 252
    test_days: int = 63
    step_days: int | None = None
    max_positions: int = 20
    equity: float = 100_000.0
    tp: float = 0.08
    ts: float = 0.05
    atr_ts: float = 2.0
    fees: float = 0.001
    output_dir: str = "artifacts/sentiment_walk_forward"
    all_symbols: bool = False
    capital_preset_key: str | None = None
    symbol_source: str | None = None


def build_backtesting_command(
    kind: BacktestingCommandKind,
    options: BacktestRunOptions
    | CNResearchReplayOptions
    | FRResearchReplayOptions
    | BackfillScoresHistoryOptions
    | DiagnoseScreenerOptions
    | RecommendScreenerOptions
    | CalibrateSentimentWeightsOptions
    | CalibrateConvictionWeightsOptions
    | WalkForwardConvictionOptions
    | WalkForwardSentimentOptions,
) -> list[str]:
    """Construit la commande subprocess correspondant au backtesting."""
    if kind == "fr-research-replay":
        if not isinstance(options, FRResearchReplayOptions):
            raise TypeError("Options FRResearchReplayOptions requises")
        return build_fr_replay_command(options)
    if kind == "cn-research-replay":
        if not isinstance(options, CNResearchReplayOptions):
            raise TypeError("options doit être CNResearchReplayOptions pour le replay CN")
        return build_cn_replay_command(options)
    command = [sys.executable, "-u", "-m", "backtesting", kind]

    if kind == "run":
        if not isinstance(options, BacktestRunOptions):
            raise TypeError("options doit être une instance de BacktestRunOptions pour kind='run'.")
        if options.winner_enabled:
            if not options.oracle_batch_id or not options.end or not options.output_dir:
                raise ValueError('Winner : modèle Oracle, date de fin et dossier neuf requis')
            if not options.winner_research_assumptions:
                raise ValueError('Winner : accepter explicitement les limites du replay OHLC')
            command = [sys.executable, '-u', '-m', 'backtesting.winner_campaign_replay',
                '--oracle-batch-id', options.oracle_batch_id, '--artifacts-dir', options.artifacts_dir,
                '--start-date', options.start, '--end-date', options.end,
                '--symbol-source', options.winner_symbol_source, '--top-n', str(options.winner_top_n),
                *(['--min-oracle-coverage', str(options.winner_min_oracle_coverage)]
                  if options.winner_min_oracle_coverage is not None else []),
                '--initial-equity', str(options.equity), '--max-positions', str(options.max_positions),
                '--account-type', options.account_type, '--max-leverage', str(options.winner_max_leverage),
                '--margin-interest-annual', str(options.margin_interest_rate),
                '--research-assumptions', '--output-dir', options.output_dir]
            if options.winner_pilot_settings is not None:
                from backtesting.winner_pilot_book import PilotSettings
                PilotSettings(**options.winner_pilot_settings)
                command.extend(['--pilot-settings-json',json.dumps(options.winner_pilot_settings,allow_nan=False)])
            if options.winner_cost_per_leg_bps is not None:
                command.extend(['--cost-per-leg-bps', str(options.winner_cost_per_leg_bps)])
            if options.winner_factor_model is not None:
                command.append('--factor-model' if options.winner_factor_model else '--no-factor-model')
            if type(options.winner_drawdown_controller_enabled) is not bool:
                raise ValueError('Winner drawdown controller: boolean required')
            command.append('--drawdown-controller' if options.winner_drawdown_controller_enabled else '--no-drawdown-controller')
            if type(options.winner_daily_entry_enabled) is not bool:
                raise ValueError('Winner daily entry: boolean required')
            command.append('--daily-entry' if options.winner_daily_entry_enabled else '--no-daily-entry')
            if options.winner_portfolio_vol_target is not None or options.winner_entry_regime_filter:
                if not options.winner_daily_entry_enabled:
                    raise ValueError('Budget volatilité/régime : activer l’entrée journalière J+1')
                if options.winner_portfolio_vol_target is not None:
                    command.extend(['--portfolio-vol-target', str(options.winner_portfolio_vol_target),
                        '--portfolio-vol-lookback', str(options.winner_portfolio_vol_lookback)])
                if options.winner_entry_regime_filter:
                    command.extend(['--entry-regime-filter', '--entry-regime-sma-window',
                        str(options.winner_entry_regime_sma_window), '--entry-regime-bear-threshold',
                        str(options.winner_entry_regime_bear_threshold)])
            command.append('--factor-market-cap-check' if options.winner_factor_market_cap_check else '--no-factor-market-cap-check')
            from backtesting.winner_exclusions import excluded_symbols
            excluded=excluded_symbols(options.winner_excluded_symbols)
            if excluded:command.extend(['--exclude-symbols',','.join(excluded)])
            if options.winner_ignore_missing_intraday:command.append('--ignore-missing-intraday')
            if options.winner_options_filter_enabled is not None:
                command.append('--options-filter' if options.winner_options_filter_enabled else '--no-options-filter')
            if options.winner_per_symbol_long_enabled is not None:
                command.append('--per-symbol-long' if options.winner_per_symbol_long_enabled else '--no-per-symbol-long')
            if options.winner_per_symbol_long_enabled:
                command.append('--per-symbol-longs' if options.winner_per_symbol_allow_long else '--no-per-symbol-longs')
                command.append('--per-symbol-shorts' if options.winner_per_symbol_allow_short else '--no-per-symbol-shorts')
                for flag,count in [('--per-symbol-top-long',options.winner_per_symbol_top_long),
                                   ('--per-symbol-top-short',options.winner_per_symbol_top_short)]:
                    if count is not None:command.extend([flag,str(count)])
                threshold=options.winner_per_symbol_min_long_probability
                if threshold is not None:
                    from backtesting.per_symbol_selection import PerSymbolSelection
                    PerSymbolSelection(min_long_probability=threshold)  # Validate before spawning a run.
                    command.extend(['--per-symbol-min-long-probability',str(threshold)])
                auc=options.winner_per_symbol_min_long_auc
                if auc is not None:
                    from backtesting.per_symbol_selection import PerSymbolSelection
                    PerSymbolSelection(min_long_auc=auc)
                    command.extend(['--per-symbol-min-long-auc',str(auc)])
            from backtesting.winner_settings import risk_overrides, policy_overrides
            for flag,value,validate in [('--risk-overrides-json',options.winner_risk_overrides,risk_overrides),
                                       ('--policy-overrides-json',options.winner_policy_overrides,policy_overrides)]:
                if value:
                    command.extend([flag,json.dumps(validate(value),allow_nan=False)])
            return command
        command.append('--no-winner-pyramiding')
        if options.no_shorts and options.no_longs:
            raise ValueError("Long only et Short only ne peuvent pas être activés simultanément.")
        command.extend(["--start", options.start])
        if options.end:
            command.extend(["--end", options.end])
        command.extend([
            "--equity", str(options.equity),
            "--max-positions", str(options.max_positions),
            "--account-type", options.account_type,
            "--sentiment-lookback", str(options.sentiment_lookback),
            "--ml-mode", options.ml_mode,
            "--sentiment-mode", options.sentiment_mode,
            "--engine-mode", options.engine_mode,
            "--scores-pit-mode", options.scores_pit_mode,
            "--macro-pit-mode", options.macro_pit_mode,
            "--ml-pit-strategy", options.ml_pit_strategy,
            "--phase2-mode", options.phase2_mode,
            "--phase3-mode", options.phase3_mode,
            "--phase4-mode", options.phase4_mode,
            "--phase5-mode", options.phase5_mode,
            "--phase7-mode", options.phase7_mode,
            "--artifacts-dir", options.artifacts_dir,
            "--score-column", options.score_column,
        ])
        if options.ml_batch_id:
            command.extend(["--ml-batch-id", options.ml_batch_id])
        if options.cascade_batch_id:
            command.extend(["--cascade-batch-id", options.cascade_batch_id])
        if options.batch_diagnostics_batch_id:
            command.extend(["--batch-diagnostics-batch-id", options.batch_diagnostics_batch_id])
        # ── V1 Multi-Horizon : injecter best_horizon (parité live pipeline_runner) ──
        # --best-horizon alimente la cascade ET RiskConfig.best_horizon (maps
        # stop/TP). Priorité : backtest_horizon (config.yaml, gel) > best_horizon
        # du batch (metadata, via cascade/ml batch). Si indisponible → pas de flag
        # → la CLI retombe sur ses défauts (gel H20 ou dataclass 10).
        if not any(a == "--best-horizon" for a in command):
            _bt_h: int | None = None
            try:
                from common.config_loader import load_config
                _bt_h_cfg = (load_config() or {}).get("batch_diagnostics", {}).get("backtest_horizon")
            except Exception:
                _bt_h_cfg = None
            if _bt_h_cfg not in (None, "", 0):
                _bt_h = int(_bt_h_cfg)
            elif options.cascade_batch_id or options.ml_batch_id:
                try:
                    from modelFactory.predictor import _load_best_horizon_for_batch
                    from ihm.services.db import get_engine as _get_engine
                    _bt_h = _load_best_horizon_for_batch(
                        options.cascade_batch_id or options.ml_batch_id,
                        engine=_get_engine(),
                    )
                except Exception:
                    pass  # best-effort : pas de flag → défauts CLI
            if _bt_h is not None:
                command.extend(["--best-horizon", str(int(_bt_h))])
        # P5.2 — seuil top/bottom cascade ML (aligné benchmark : 0.10)
        if (
            options.cascade_rank_mode not in ("extreme_gate", "extreme_gate_directional")
            and options.cascade_top_pct is not None
            and float(options.cascade_top_pct) > 0
        ):
            command.extend(["--cascade-top-pct", str(options.cascade_top_pct)])
        if options.cascade_min_prob is not None:
            command.extend(["--cascade-min-prob", str(float(options.cascade_min_prob))])
        # Persistent Rank DIP filter — overrides optionnels du config.yaml.
        # Aucun flag émis si tous les champs sont None → la CLI lit config.yaml.
        _effective_dip_enabled = options.dip_enabled
        if (
            options.cascade_rank_mode in ("extreme_gate", "extreme_gate_directional")
            and not options.extreme_gate_dip_saturated
        ):
            # Persistent Rank DIP appartient à la branche Global Ranking. En
            # Extreme Gate, seule la priorité N4X2 saturée peut l'activer sans
            # transformer le DIP en gate Oracle dur.
            _effective_dip_enabled = False
        if _effective_dip_enabled is not None:
            command.append("--dip-enabled" if _effective_dip_enabled else "--no-dip-enabled")
        if _effective_dip_enabled is not False and options.dip_rank_horizon is not None:
            command.extend(["--dip-rank-horizon", str(int(options.dip_rank_horizon))])
        if _effective_dip_enabled is not False and options.dip_rank_threshold is not None:
            command.extend(["--dip-rank-threshold", str(float(options.dip_rank_threshold))])
        if _effective_dip_enabled is not False and options.dip_persist_days is not None:
            command.extend(["--dip-persist-days", str(int(options.dip_persist_days))])
        if _effective_dip_enabled is not False and options.dip_pct is not None:
            command.extend(["--dip-pct", str(float(options.dip_pct))])
        if _effective_dip_enabled is not False and options.dip_reclaim_ratio is not None:
            command.extend(["--dip-reclaim-ratio", str(float(options.dip_reclaim_ratio))])
        if _effective_dip_enabled is not False and options.dip_reclaim_max_wait is not None:
            command.extend(["--dip-reclaim-max-wait", str(int(options.dip_reclaim_max_wait))])
        # S6 (Oracle Layer) — rang cascade remplacé par P(top10)
        if options.cascade_rank_mode and options.cascade_rank_mode != "ml":
            command.extend(["--cascade-rank-mode", options.cascade_rank_mode])
        if options.oracle_batch_id:
            command.extend(["--oracle-batch-id", options.oracle_batch_id])
        if options.cascade_rank_mode in (
            "oracle", "oracle_filter", "oracle_rerank", "oracle_pool",
            "extreme_gate", "extreme_gate_directional",
        ):
            command.extend(["--oracle-calibration", options.oracle_calibration])
        # Also pass the scope in standard mode: Oracle-only campaigns are
        # detected by the CLI and switch to Extreme Gate there.
        if options.extreme_gate_top_n is not None:
            if options.extreme_gate_top_n not in (10, 20, 50):
                raise ValueError("TOP Oracle : choisir 10, 20 ou 50 titres")
            command.extend(["--extreme-gate-top-n", str(options.extreme_gate_top_n)])
        elif options.extreme_gate_pct is not None and float(options.extreme_gate_pct) > 0:
            command.extend(["--extreme-gate-pct", str(float(options.extreme_gate_pct))])
        if options.cascade_rank_mode in ("extreme_gate", "extreme_gate_directional"):
            command.extend(["--extreme-gate-per-symbol", options.extreme_gate_per_symbol])
            command.extend([
                "--oracle-tradable-policy",
                options.oracle_tradable_policy,
            ])
        if (
            options.cascade_rank_mode in ("extreme_gate", "extreme_gate_directional")
            and options.directional_bundle_gate is not None
        ):
            command.extend(["--directional-bundle-gate", options.directional_bundle_gate])
        # E-recherche — priorité N4X2 jours saturés (pool Oracle TOP20 intact).
        if options.extreme_gate_dip_saturated:
            command.append("--extreme-gate-dip-saturated")
            command.extend(["--extreme-gate-dip-band", str(float(options.extreme_gate_dip_band or 0.02))])
        if options.cascade_rank_mode == "extreme_gate_directional":
            command.extend([
                "--extreme-gate-direction-margin",
                str(float(options.extreme_gate_direction_margin)),
            ])
        if options.use_live_protection_logic:
            command.append("--use-live-protection-logic")
        else:
            command.extend([
                "--use-fixed-protection-logic",
                "--tp", str(options.tp),
                "--ts", str(options.ts),
            ])
        # P1 — ATR trailing stop (indépendant du mode de protection)
        if options.atr_ts and float(options.atr_ts) > 0:
            command.extend(["--atr-ts", str(options.atr_ts)])
        # P2-4 — trailing par côté (plancher) + fidélité live du stop ATR
        if options.ts_long is not None:
            command.extend(["--ts-long", str(options.ts_long)])
        if options.ts_short is not None:
            command.extend(["--ts-short", str(options.ts_short)])
        if options.atr_risk_stop_multiple and float(options.atr_risk_stop_multiple) > 0:
            command.extend(["--atr-risk-stop-multiple", str(options.atr_risk_stop_multiple)])
        # P2-4 — TP de production + coûts canoniques
        if options.tp_atr_multiple and float(options.tp_atr_multiple) > 0:
            command.extend(["--tp-atr-multiple", str(options.tp_atr_multiple)])
        if options.tp_max_pct and float(options.tp_max_pct) > 0:
            command.extend(["--tp-max-pct", str(options.tp_max_pct)])
        if options.use_canonical_costs:
            # Fix 2026-08-14 : sans flags explicites, les défauts CLI
            # (commission 12 bps + slippage 20 bps) étaient appliqués au
            # P&L legacy. On fixe les valeurs du modèle canonique (1+2 bps)
            # pour que le rapport CLI reflète les coûts réels appliqués.
            command.extend([
                "--use-canonical-costs",
                "--commission-bps", "1",
                "--slippage-bps", "2",
            ])
        if options.margin_interest_rate and float(options.margin_interest_rate) > 0:
            command.extend(["--margin-interest-rate", str(options.margin_interest_rate)])
        if options.allow_fractional_shares:
            command.append("--allow-fractional-shares")
        if not options.use_canonical_costs and options.commission_bps is not None:
            command.extend(["--commission-bps", str(options.commission_bps)])
        if not options.use_canonical_costs and options.slippage_bps is not None:
            command.extend(["--slippage-bps", str(options.slippage_bps)])
        if options.commission_bps is None and options.slippage_bps is None and options.fees is not None:
            command.extend(["--fees", str(options.fees)])
        if options.force_macro_missing:
            command.extend([
                "--force-macro-missing",
                "--allow-neutral-fallback-on-missing-macro-data",
            ])
        elif options.allow_neutral_fallback_on_missing_macro_data:
            command.append("--allow-neutral-fallback-on-missing-macro-data")
        else:
            command.append("--fail-on-missing-macro-data")
        if options.capital_preset_key:
            command.extend(["--capital-preset-key", options.capital_preset_key])
        if options.disable_walk_forward:
            # Passe un répertoire inexistant pour empêcher l'auto-découverte
            # dans resilience._apply_walk_forward_overlay.
            command.extend(["--walk-forward-artifacts-dir", "__none__/skip_walk_forward"])
        elif options.walk_forward_artifacts_dir:
            command.extend(["--walk-forward-artifacts-dir", options.walk_forward_artifacts_dir])
        if options.fidelity_baseline_id:
            command.extend(["--fidelity-baseline-id", options.fidelity_baseline_id])
        if options.fidelity_baseline_catalog:
            command.extend(["--fidelity-baseline-catalog", options.fidelity_baseline_catalog])
        if options.swing_only:
            command.append("--swing-only")
        # E19 — restreindre le trading à un seul côté (long only / short only).
        if options.no_shorts:
            command.append("--no-shorts")
        if options.no_longs:
            command.append("--no-longs")
        if options.output_dir:
            command.extend(["--output-dir", options.output_dir])
        if options.no_save:
            command.append("--no-save")
        # Phase A (refactor) — reproductibilité + risk-free rate.
        if options.risk_free_rate:
            command.extend(["--risk-free-rate", str(options.risk_free_rate)])
        if options.seed is not None:
            command.extend(["--seed", str(options.seed)])
        # Phase B (refactor) — micro-structure (n'émet que si non-default pour
        # garder les commandes courtes et compatibles avec les pipelines existants).
        if options.slippage_model != "fixed":
            command.extend(["--slippage-model", options.slippage_model])
        if options.slippage_base_bps:
            command.extend(["--slippage-base-bps", str(options.slippage_base_bps)])
        if options.slippage_impact_coef:
            command.extend(["--slippage-impact-coef", str(options.slippage_impact_coef)])
        if (not options.use_live_protection_logic) and options.initial_stop_pct:
            command.extend(["--initial-stop-pct", str(options.initial_stop_pct)])
        if options.max_entry_gap_pct:
            command.extend(["--max-entry-gap-pct", str(options.max_entry_gap_pct)])
        if options.intrabar_priority != "conservative":
            command.extend(["--intrabar-priority", options.intrabar_priority])
        # Phase C (refactor) — risk overlays.
        if options.sizing_mode != "equal_weight":
            command.extend(["--sizing-mode", options.sizing_mode])
            command.extend(["--sizing-min-weight-pct", str(options.sizing_min_weight_pct)])
            command.extend(["--sizing-max-weight-pct", str(options.sizing_max_weight_pct)])
        if options.sector_multipliers_json:
            command.extend(["--sector-multipliers-json", options.sector_multipliers_json])
        if options.regime_filter:
            command.append("--regime-filter")
            command.extend(["--regime-sma-window", str(options.regime_sma_window)])
            command.extend(["--regime-bear-threshold", str(options.regime_bear_threshold)])
        if options.max_sector_exposure_pct:
            command.extend(["--max-sector-exposure-pct", str(options.max_sector_exposure_pct)])
        if options.max_tickers_per_sector is not None:
            command.extend(["--max-tickers-per-sector", str(int(options.max_tickers_per_sector))])
        if options.no_sector_cap:
            command.append("--no-sector-cap")
        if options.sector_cap_mode is not None:
            command.extend(["--sector-cap-mode", options.sector_cap_mode])
        if options.max_portfolio_dd_pct:
            command.extend(["--max-portfolio-dd-pct", str(options.max_portfolio_dd_pct)])
            command.extend(["--dd-recovery-pct", str(options.dd_recovery_pct)])
        if options.dd_breaker_policy:
            command.extend(["--dd-breaker-policy", options.dd_breaker_policy])
        if options.target_annual_vol is not None:
            command.extend(["--target-annual-vol", str(options.target_annual_vol)])
        if options.min_ml_coverage_ratio is not None:
            command.extend(["--min-ml-coverage-ratio", str(options.min_ml_coverage_ratio)])
        if options.conviction_calibration_mode != "off":
            command.extend(["--conviction-calibration-mode", options.conviction_calibration_mode])
            if options.conviction_calibration_run_id:
                command.extend(["--conviction-calibration-run-id", options.conviction_calibration_run_id])
        return command

    if kind == "backfill-scores-history":
        if not isinstance(options, BackfillScoresHistoryOptions):
            raise TypeError(
                "options doit être une instance de BackfillScoresHistoryOptions pour kind='backfill-scores-history'."
            )
        command.extend(["--start", options.start])
        if options.end:
            command.extend(["--end", options.end])
        if options.capital is not None:
            command.extend(["--capital", str(options.capital)])
        if options.capital_preset_key:
            command.extend(["--capital-preset-key", options.capital_preset_key])
        if options.overwrite_existing:
            command.append("--overwrite-existing")
        if options.limit_days is not None:
            command.extend(["--limit-days", str(options.limit_days)])
        command.extend([
            "--chunk-size", str(options.chunk_size),
            "--selection-size", str(options.selection_size),
        ])
        if options.screener_workers is not None:
            command.extend(["--screener-workers", str(options.screener_workers)])
        if options.universe_only:
            command.append("--universe-only")
        if options.symbol_source:
            command.extend(["--symbol-source", options.symbol_source])
        return command

    if kind == "diagnose-screener":
        if not isinstance(options, DiagnoseScreenerOptions):
            raise TypeError(
                "options doit être une instance de DiagnoseScreenerOptions pour kind='diagnose-screener'."
            )
        command.extend(["--start", options.start])
        if options.end:
            command.extend(["--end", options.end])
        if options.limit_days is not None:
            command.extend(["--limit-days", str(options.limit_days)])
        command.extend([
            "--mode", options.mode,
            "--chunk-size", str(options.chunk_size),
            "--selection-size", str(options.selection_size),
            "--max-positions", str(options.max_positions),
            "--max-scenarios", str(options.max_scenarios),
            "--rs-values", options.rs_values,
            "--range-lookback-values", options.range_lookback_values,
            "--historical-range-score-values", options.historical_range_score_values,
            "--liquidity-threshold-values", options.liquidity_threshold_values,
            "--output-dir", options.output_dir,
        ])
        if options.screener_workers is not None:
            command.extend(["--screener-workers", str(options.screener_workers)])
        if options.capital_preset_key:
            command.extend(["--capital-preset-key", options.capital_preset_key])
        return command

    if kind == "recommend-screener":
        if not isinstance(options, RecommendScreenerOptions):
            raise TypeError(
                "options doit être une instance de RecommendScreenerOptions pour kind='recommend-screener'."
            )
        command.extend(["--input-dir", options.input_dir])
        if options.summary_csv:
            command.extend(["--summary-csv", options.summary_csv])
        if options.daily_csv:
            command.extend(["--daily-csv", options.daily_csv])
        if options.output_dir:
            command.extend(["--output-dir", options.output_dir])
        if options.baseline_name:
            command.extend(["--baseline-name", options.baseline_name])
        command.extend(["--target-horizon", str(options.target_horizon)])
        return command

    if kind == "calibrate-sentiment-weights":
        if not isinstance(options, CalibrateSentimentWeightsOptions):
            raise TypeError(
                "options doit être une instance de CalibrateSentimentWeightsOptions pour kind='calibrate-sentiment-weights'."
            )
        command.extend([
            "--start", options.start,
            "--end", options.end,
            "--top-n", str(options.top_n),
            "--horizons", options.horizons,
            "--output-dir", options.output_dir,
        ])
        if options.all_symbols:
            command.append("--all-symbols")
        if options.capital_preset_key:
            command.extend(["--capital-preset-key", options.capital_preset_key])
        if options.symbol_source:
            command.extend(["--symbol-source", options.symbol_source])
        return command

    if kind == "calibrate-conviction-weights":
        if not isinstance(options, CalibrateConvictionWeightsOptions):
            raise TypeError(
                "options doit être une instance de CalibrateConvictionWeightsOptions "
                "pour kind='calibrate-conviction-weights'."
            )
        command.extend([
            "--start", options.start,
            "--end", options.end,
            "--top-n", str(options.top_n),
            "--horizons", options.horizons,
            "--output-dir", options.output_dir,
            "--scope", options.scope,
        ])
        if options.backtest_kelly:
            command.append("--backtest-kelly")
        if options.top_n_long is not None:
            command.extend(["--top-n-long", str(options.top_n_long)])
        if options.top_n_short is not None:
            command.extend(["--top-n-short", str(options.top_n_short)])
        return command

    if kind == "walk-forward-sentiment":
        if not isinstance(options, WalkForwardSentimentOptions):
            raise TypeError(
                "options doit être une instance de WalkForwardSentimentOptions pour kind='walk-forward-sentiment'."
            )
        command.extend([
            "--start", options.start,
            "--end", options.end,
            "--top-n", str(options.top_n),
            "--horizons", options.horizons,
            "--min-train-days", str(options.min_train_days),
            "--test-days", str(options.test_days),
            "--max-positions", str(options.max_positions),
            "--equity", str(options.equity),
            "--tp", str(options.tp),
            "--ts", str(options.ts),
            "--atr-ts", str(options.atr_ts),
            "--fees", str(options.fees),
            "--output-dir", options.output_dir,
        ])
        if options.step_days is not None:
            command.extend(["--step-days", str(options.step_days)])
        if options.all_symbols:
            command.append("--all-symbols")
        if options.capital_preset_key:
            command.extend(["--capital-preset-key", options.capital_preset_key])
        if options.symbol_source:
            command.extend(["--symbol-source", options.symbol_source])
        return command

    if kind == "walk-forward-conviction":
        if not isinstance(options, WalkForwardConvictionOptions):
            raise TypeError(
                "options doit être une instance de WalkForwardConvictionOptions "
                "pour kind='walk-forward-conviction'."
            )
        command.extend([
            "--start", options.start,
            "--end", options.end,
            "--top-n", str(options.top_n),
            "--horizons", options.horizons,
            "--min-train-days", str(options.min_train_days),
            "--test-days", str(options.test_days),
            "--output-dir", options.output_dir,
        ])
        if options.step_days is not None:
            command.extend(["--step-days", str(options.step_days)])
        if options.backtest_kelly:
            command.append("--backtest-kelly")
        # Sprint 5/6 — market-neutral + grilles
        if options.symmetric_grid:
            command.extend(["--symmetric-grid", options.symmetric_grid])
        if options.top_n_long is not None:
            command.extend(["--top-n-long", str(options.top_n_long)])
        if options.top_n_short is not None:
            command.extend(["--top-n-short", str(options.top_n_short)])
        if options.enforce_net_exposure:
            command.append("--enforce-net-exposure")
            command.extend(["--net-exposure-target", str(options.net_exposure_target)])
        return command

    raise KeyError(f"Commande backtesting inconnue : {kind}")


def format_command_for_display(command: list[str]) -> str:
    return subprocess.list2cmdline(command)


__all__ = [
    "PROJECT_ROOT",
    "build_subprocess_env",
    "BacktestingCommandKind",
    "BacktestRunOptions",
    "CNResearchReplayOptions",
    "BackfillScoresHistoryOptions",
    "DiagnoseScreenerOptions",
    "RecommendScreenerOptions",
    "CalibrateSentimentWeightsOptions",
    "CalibrateConvictionWeightsOptions",
    "WalkForwardSentimentOptions",
    "WalkForwardConvictionOptions",
    "build_backtesting_command",
    "format_command_for_display",
]

