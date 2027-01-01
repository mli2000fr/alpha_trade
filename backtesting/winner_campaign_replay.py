"""US Oracle-path -> five-minute campaign replay, no broker or SQL writes.

Example: python -m backtesting.winner_campaign_replay --help
Outputs are local, new-directory-only. Existing predictions are required; no
training or automatic prediction. Optional missing-data recovery calls providers.
"""
import argparse
from dataclasses import asdict, replace
from datetime import UTC, date, datetime, timedelta
import hashlib
import json
import logging
import math
from pathlib import Path
import time
import uuid

import pandas as pd
from sqlalchemy import bindparam, text

LOG = logging.getLogger(__name__)


def atomic_json(path, value):
    temporary = path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    try:
        temporary.write_text(json.dumps(value, indent=2, default=str, allow_nan=False), encoding='utf-8')
        for attempt in range(12):
            try:
                temporary.replace(path)
                return
            except PermissionError:
                if attempt == 11:
                    raise
                time.sleep(.1*(attempt+1))
    finally:
        temporary.unlink(missing_ok=True)


class SqlIntradaySource:
    def __init__(self, conn, *, discard_unqualified=False,allow_daily_fallback=False):
        self.conn = conn
        self.discard_unqualified=discard_unqualified
        self.allow_daily_fallback=allow_daily_fallback
        self.receipts = []

    def __call__(self, day, symbols):
        if not symbols:
            return pd.DataFrame()
        query = text('SELECT symbol, bar_timestamp AS timestamp, bar_end_timestamp, '
            'open, high, low, close, volume, payload_hash FROM stock_bars_intraday '
            "WHERE trade_date=:day AND symbol IN :symbols AND interval_code='5m' "
            "AND data_source='alpaca_sip' AND provider='alpaca' AND market_code='US_EQ' "
            "AND session_tag='regular' AND data_adjustment='raw' AND is_filled=0 "
            'ORDER BY symbol, bar_timestamp').bindparams(bindparam('symbols', expanding=True))
        frame = pd.read_sql(query, self.conn, params={'day': day, 'symbols': symbols})
        if self.discard_unqualified and not frame.empty:
            from backtesting.winner_intraday_recovery import qualified_frame
            parts=[]
            for symbol in symbols:
                try:parts.append(qualified_frame(frame.loc[frame.symbol.eq(symbol)],symbol,day))
                except ValueError:
                    if not self.allow_daily_fallback:raise
                    LOG.warning('Séance 5m ambiguë %s %s : repli protections OHLC daily, sans exclusion d’entrée',symbol,day)
            frame=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
        if not frame.empty:
            start, end = pd.to_datetime(frame.timestamp, utc=True), pd.to_datetime(frame.bar_end_timestamp, utc=True)
            if not (end-start).eq(pd.Timedelta(minutes=5)).all() or frame.payload_hash.isna().any():
                raise ValueError('Intraday duration/provenance unqualified')
        self.receipts.append(dict(day=day, symbols=list(symbols), rows=len(frame), sha256=
            hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest()))
        return frame


def validate_scores(frame, *, profile_hash, folds, expected_days, top_n, horizon=20,
                    universe_size=None, min_coverage=.9, coverage_symbols=None, contract=None):
    """Validate the complete scoring set BEFORE ranking; never read labels."""
    from modelFactory.oracle_path import target_name
    target = target_name(horizon)
    if frame.empty:
        requested = sorted(expected_days)
        bounds = f'{requested[0]} → {requested[-1]}' if requested else 'la période demandée'
        raise ValueError(f'Aucune prédiction Oracle enregistrée pour les signaux {bounds}. '
            'Lancer ML Predict sur ces dates avec le même batch avant de relancer le backtest ; '
            'aucune prédiction n’est générée par cette simulation en lecture seule.')
    if frame.duplicated(['trade_date', 'symbol']).any():
        raise ValueError('Prédictions Oracle dupliquées par date et symbole ; corriger les scores avant le replay.')
    days = pd.to_datetime(frame.trade_date)
    scores = pd.to_numeric(frame.proba_extreme, errors='coerce')
    expected_hash = pd.to_datetime(frame.fold_start).dt.strftime('%Y-%m-%d').map(
        {k: v['model_sha256'] for k, v in folds.items()})
    # SQL lineage must agree with the immutable training receipt, not merely
    # assert an arbitrary past availability for future-trained weights.
    availability = {}
    for name, fold in folds.items():
        metrics = fold.get('metrics', {})
        bounds = [pd.Timestamp(metrics.get(k)) for k in ('train_available_max', 'val_available_max')]
        if any(pd.isna(value) for value in bounds):
            raise ValueError('Oracle-path lineage: archived availability missing')
        availability[name] = max(bounds).normalize()
    expected_available = pd.to_datetime(frame.fold_start).dt.strftime('%Y-%m-%d').map(availability)
    if (not scores.between(0, 1).all() or not pd.to_datetime(frame.model_available_date).lt(days).all()
            or not frame.target_name.eq(target).all() or not frame.target_horizon.eq(horizon).all()
            or not frame.feature_profile_sha256.eq(profile_hash).all()
            or expected_hash.isna().any() or not frame.model_sha256.eq(expected_hash).all()
            or not pd.to_datetime(frame.model_available_date).eq(expected_available).all()
            or not pd.to_datetime(frame.fold_start).le(days).all()
            or not pd.to_datetime(frame.fold_start).eq(pd.to_datetime(frame.lineage_fold_start)).all()):
        raise ValueError('Oracle-path lineage absent, non-causal or inconsistent with archived model')
    frame = frame.copy()
    frame['trade_date'] = days.dt.date
    if coverage_symbols is not None:
        from common.universe_files import us_coverage_symbols
        from modelFactory.oracle_path.predict import coverage_minimum
        scope = us_coverage_symbols(coverage_symbols)
        universe_size = len(scope)
        # All rows have already passed lineage checks. Only eligible symbols count.
        counts = frame[frame.symbol.isin(scope)].groupby('trade_date').symbol.nunique()
        minimum = coverage_minimum(universe_size, contract or {}, min_coverage, top_n=top_n)
    else:
        counts = frame.groupby('trade_date').size()
        minimum = max(top_n, math.ceil((universe_size or top_n)*min_coverage))
    missing = [f'{day} ({counts.get(day,0)}/{universe_size or top_n})'
               for day in expected_days if counts.get(day, 0) < minimum]
    if missing:
        raise ValueError(f'Couverture Oracle insuffisante (minimum {minimum}) : '+', '.join(missing[:30])+
            '. Dates de signal J, pour une entrée à la séance suivante J+1 : prévoir la dernière séance '
            'précédant la première entrée, même dans l’année précédente. Compléter ML Predict sur les '
            'dates manquantes pour ce batch ; le backtest reste en lecture seule et ne les invente pas.')
    ordered = frame.sort_values(['trade_date', 'proba_extreme', 'symbol'], ascending=[True, False, True])
    ordered['rank'] = ordered.groupby('trade_date').cumcount()+1
    ordered['selected'] = ordered['rank'] <= top_n
    ordered['side'] = 'long'
    return ordered.loc[ordered.selected].copy()


def metrics(result, initial):
    curve = result.intraday_equity_curve
    values = pd.concat([pd.Series([initial]), curve.equity], ignore_index=True)
    trades = result.closed_trades_df
    pnl = trades.pnl if not trades.empty else pd.Series(dtype=float)
    wins, losses = pnl[pnl > 0], pnl[pnl < 0]
    mean = lambda x: float(x.mean()) if len(x) else None
    final = result.final_value()
    meta = result.tracker_snapshot['winner_replay']
    return meta | dict(initial_equity=initial,
        final_equity=final, return_pct=100*(final/initial-1),
        max_drawdown_pct=100*float((values/values.cummax()-1).min()),
        closed_lot_trades=len(pnl), winners=len(wins), losers=len(losses), flat=int(pnl.eq(0).sum()),
        win_pct=100*len(wins)/len(pnl) if len(pnl) else None,
        loss_pct=100*len(losses)/len(pnl) if len(pnl) else None,
        gross_winning_pnl=float(wins.sum()), gross_losing_pnl=float(losses.sum()),
        average_winning_pnl=mean(wins), average_losing_pnl=mean(losses),
        average_winning_holding_days=mean(trades.loc[trades.pnl.gt(0), 'holding_days']) if len(pnl) else None,
        average_losing_holding_days=mean(trades.loc[trades.pnl.lt(0), 'holding_days']) if len(pnl) else None,
        average_gross_capital=mean(curve.gross), maximum_gross_capital=float(curve.gross.max()),
        average_gross_equity_ratio=mean(curve.gross/curve.equity))


def per_symbol_settings(protocol,args):
    """Resolve explicit replay overrides without mutating the trained contract."""
    from modelFactory.oracle_path.directional import use_long_selection
    from backtesting.per_symbol_selection import PerSymbolSelection
    if not use_long_selection(protocol,getattr(args,'per_symbol_long',None)):
        return None
    long_count=getattr(args,'per_symbol_top_long',None)
    short_count=getattr(args,'per_symbol_top_short',None)
    selected_n=protocol['directional_contract']['selected_n']
    settings=PerSymbolSelection(oracle_top_n=args.top_n,
        allow_long=getattr(args,'per_symbol_longs',True),allow_short=getattr(args,'per_symbol_shorts',False),
        long_top_n=selected_n if long_count is None else long_count,
        short_top_n=selected_n if short_count is None else short_count,
        min_long_probability=getattr(args,'per_symbol_min_long_probability',None),
        min_long_auc=getattr(args,'per_symbol_min_long_auc',None))
    if settings.oracle_top_n>len(protocol['universe']):
        raise ValueError('TOP Oracle supérieur à l’univers du modèle')
    return settings


def read_oracle_scores(conn, batch_id, prior, end, universe):
    query = text('SELECT p.prediction_date AS trade_date, p.symbol, p.proba_extreme, p.fold_start, '
        'l.fold_start AS lineage_fold_start, l.model_available_date, l.target_name, l.target_horizon, '
        'l.model_sha256, l.feature_profile_sha256 FROM oracle_extreme_predictions p '
        'LEFT JOIN oracle_path_prediction_lineage l ON p.batch_id=l.batch_id '
        'AND p.symbol=l.symbol AND p.prediction_date=l.prediction_date '
        'WHERE p.batch_id=:batch AND p.prediction_date>=:start AND p.prediction_date<:end '
        'AND p.symbol IN :symbols').bindparams(bindparam('symbols', expanding=True))
    return pd.read_sql(query, conn, params=dict(batch=batch_id, start=prior,
        end=end, symbols=universe))


def run(args):
    from backtesting.simulator import BacktestConfig, BacktestEngine
    from backtesting.trading_constraints import TradingConstraintConfig
    from common.market_calendar import get_market_calendar
    from common.universe_files import load_universe_file_symbols, matches_us_model_universe, US_RETIRED_SYMBOLS, us_coverage_symbols
    from common.winner_pyramiding import load_winner_pyramiding_config
    from common.daily_bar_sources import preferred_daily_source
    from database.connection import get_sqlalchemy_engine
    from execution_engine.config import ExecutionConfig, load_leverage_config_from_yaml
    from modelFactory.oracle_path.predict import load_contract
    from modelFactory.oracle_path.train import digest
    from risk_management.config import load_risk_config
    from backtesting.winner_settings import production_risk_defaults, apply_risk_settings, apply_policy_settings, mapping

    if not args.research_assumptions:
        raise ValueError('--research-assumptions required: no historical bid/ask/fill/sector-PIT certification')
    if args.end_date < args.start_date or args.initial_equity <= 0 or not 1 <= args.top_n <= 1000:
        raise ValueError('Invalid dates, equity or TOP-N')
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    missing_audit=None
    recovery=None
    atomic_json(output/'progress.json', dict(status='RUNNING', completed=0, phase='READ_ONLY_INPUTS'))
    try:
        if getattr(args, "min_oracle_coverage", None) is None:
            from modelFactory.oracle_path.predict import prediction_coverage_ratio
            args.min_oracle_coverage = prediction_coverage_ratio()
        if getattr(args, 'pilot_settings_json', None) is not None:
            from backtesting.winner_pilot import run_pilot
            return run_pilot(args, output, started)
        root, protocol, _, folds = load_contract(args.artifacts_dir, args.oracle_batch_id)
        from modelFactory.oracle_path.directional import read_predictions
        directional_selection=per_symbol_settings(protocol,args)
        directional_bundle=directional_selection is not None
        if directional_bundle:
            if directional_selection.allow_short:
                raise ValueError('Classement SHORT configuré, mais exécution SHORT non raccordée au replay Winner. '
                                 'Aucune simulation ni collecte lancée ; choisir LONG uniquement pour ce moteur.')
        from service.options_directional.config import load_options_filter_config
        options_config=load_options_filter_config()
        options_enabled=getattr(args,'options_filter',False)
        if options_enabled is None:
            options_enabled=options_config.enabled
        if directional_bundle:
            options_enabled=False
            LOG.info('%s -> risque -> Winner ; sans filtre options/GPT',directional_selection.describe())
        if options_enabled:
            options_config=replace(options_config,enabled=True,oracle_top_n=args.top_n)
        policy = apply_policy_settings(replace(load_winner_pyramiding_config(), enabled=True),
            getattr(args,'policy_overrides_json',None))
        leverage = load_leverage_config_from_yaml()
        # An explicit limit may LOWER production leverage, never grant more.
        allowed = min(args.max_leverage, leverage.max_leverage if leverage.enabled else 1.,
            1. if args.account_type == 'cash' else 2.)
        leverage = replace(leverage, max_leverage=allowed, dry_run_simulated_leverage=allowed,
            enabled=allowed > 1, mode='regt_swing' if allowed > 1 else 'disabled')
        exec_cfg = ExecutionConfig(winner_pyramiding=policy, account_type=args.account_type,
            dry_run=True, simulated_account_equity=args.initial_equity, leverage=leverage,
            simulated_margin_buying_power_multiplier=allowed)
        risk = production_risk_defaults(load_risk_config(equity=args.initial_equity,
            cli_overrides={'account_equity':args.initial_equity}))
        risk = apply_risk_settings(risk,getattr(args,'risk_overrides_json',None))
        risk = replace(risk,fixed_stop_pct=policy.stop_loss_pct,disable_price_take_profit=True,
                       allow_fractional_shares=False)
        if getattr(args, 'factor_model', None) is not None:
            risk = replace(risk, enable_factor_model=args.factor_model)
        if getattr(args, 'max_positions', None) is not None:
            if args.max_positions < 1:
                raise ValueError('Maximum positions must be positive')
            risk = replace(risk, max_positions=args.max_positions,max_long_positions=args.max_positions,
                           effective_max_positions_override=None)
        risk = replace(risk, max_gross_exposure=min(risk.max_gross_exposure, allowed))
        from backtesting.winner_drawdown_control import effective_drawdown_settings,controller_snapshot
        drawdown_enabled=getattr(args,'drawdown_controller',True)
        daily_entry=getattr(args,'daily_entry',False)
        LOG.info('Entrée initiale : %s', 'journalier, ouverture J+1, sans confirmation 5m' if daily_entry
            else 'Winner intraday, confirmations et politique d’ordre configurées')
        risk,exec_cfg=effective_drawdown_settings(risk,exec_cfg,drawdown_enabled)
        cfg = BacktestConfig(start_date=args.start_date, end_date=args.end_date, initial_equity=args.initial_equity,
            risk_config=risk, exec_config=exec_cfg, use_canonical_costs=True,
            winner_drawdown_controller_enabled=drawdown_enabled,
            winner_daily_entry_enabled=daily_entry,
            margin_interest_rate_annual=args.margin_interest_annual,
            cost_round_trip_bps=(2*args.cost_per_leg_bps if getattr(args, 'cost_per_leg_bps', None) is not None else 0.),
            trading_constraints=TradingConstraintConfig(account_type=args.account_type, swing_only=False))
        cal = get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
        sessions = [s.session_date for s in cal.sessions(args.start_date-timedelta(days=14), args.end_date) if s.is_open]
        actual = [d for d in sessions if d >= args.start_date]
        if not actual:
            raise ValueError('No requested US sessions')
        prior = max(d for d in sessions if d < actual[0])
        signal_days = [prior]+actual[:-1]
        from backtesting.winner_universe import MODEL_UNIVERSE_SOURCE,universe_from_model
        universe=(universe_from_model(protocol) if args.symbol_source==MODEL_UNIVERSE_SOURCE
            else load_universe_file_symbols(args.symbol_source))
        if not universe:
            raise ValueError('Empty universe')
        if directional_bundle and not matches_us_model_universe(universe, protocol['universe']):
            raise ValueError('Bundle parcours : choisir le fichier contenant l’univers entier du batch avant le classement per-symbol. '
                f'Fichier choisi : {len(set(universe))} titres ; modèle : {len(set(protocol["universe"]))} titres. '
                'Top N Oracle ne modifie pas l’univers d’entraînement.')
        if directional_bundle:
            # Validate saved ranks against the full contract before applying exclusions.
            universe=universe_from_model(protocol)
        coverage_symbols = us_coverage_symbols(universe) if directional_bundle else None
        from backtesting.winner_exclusions import excluded_symbols,apply_exclusions
        manual_exclusions=excluded_symbols(getattr(args,'exclude_symbols',''))
        exclusions=sorted(set(manual_exclusions) | (US_RETIRED_SYMBOLS & set(universe)))
        if set(exclusions)-set(universe):
            raise ValueError('Titres exclus hors de l’univers demandé : '+', '.join(sorted(set(exclusions)-set(universe))))
        engine = get_sqlalchemy_engine(db_name='alpha_trade')
        with engine.connect() as conn, conn.begin():
            # Database-enforced, next transaction read-only; no ensure_table or
            # prediction loader with hidden fallback CREATE is called here.
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            if conn.execute(text('SELECT DATABASE()')).scalar() != 'alpha_trade':
                raise ValueError('US alpha_trade required')
            scores = read_oracle_scores(conn, args.oracle_batch_id, prior, actual[-1], universe)
            selected = validate_scores(scores, profile_hash=digest(root/'feature_profile.json'),
                folds=folds, expected_days=signal_days,
                top_n=args.top_n, horizon=protocol['horizon'],
                universe_size=len(universe), min_coverage=args.min_oracle_coverage,
                coverage_symbols=coverage_symbols, contract=protocol)
            if directional_bundle:
                ranked=read_predictions(engine,root,scores,args.oracle_batch_id)
                from backtesting.per_symbol_selection import select_per_symbol
                if directional_selection.min_long_auc is not None and directional_selection.allow_long:
                    from backtesting.per_symbol_selection import attach_calibration_auc
                    ranked=attach_calibration_auc(ranked,root)
                ranked=select_per_symbol(ranked,directional_selection)
                if 'anti_sl_rejected' in ranked:
                    LOG.info('Anti-SL du batch automatique : %d LONG exclus après le TOP, %d abstentions explicites, sans remplacement',
                        int(ranked.anti_sl_rejected.sum()),int(ranked.anti_sl_probability.isna().sum()))
                LOG.info('Sélection per-symbol : %d LONG dans le TOP avant seuil, %d refusés par score, %d avant filtre AUC ; seuil=%s (strict >)',
                    int(ranked.long_selected_before_threshold.sum()),
                    int(ranked.reason.eq('LONG_SCORE_NOT_ABOVE_THRESHOLD').sum()),int(ranked.long_selected_before_auc.sum()),
                    directional_selection.min_long_probability)
                if directional_selection.min_long_auc is not None:
                    LOG.info('Filtre AUC LONG calibration >= %s : %d sous le seuil, %d AUC absentes, '
                        '%d AUC futures ; %d LONG retenus, aucun remplacement',directional_selection.min_long_auc,
                        int(ranked.reason.eq('LONG_AUC_BELOW_THRESHOLD').sum()),
                        int(ranked.reason.eq('MISSING_LONG_CALIBRATION_AUC').sum()),
                        int(ranked.reason.eq('LONG_AUC_NOT_YET_AVAILABLE').sum()),int(ranked.retain_long.sum()))
                ranked.to_csv(output/'per-symbol-ranking.csv',index=False)
                # Historical report consumers still read this alias.
                ranked.to_csv(output/'oracle-long-ranking.csv',index=False)
                selected=ranked[ranked.selected].copy().rename(columns={'date':'trade_date'})
                selected['oracle_amplitude_rank']=selected.oracle_rank
                selected['rank']=selected['rank'].astype(int)
            original_selection_hash=hashlib.sha256(selected.to_csv(index=False).encode()).hexdigest()
            selected,excluded_signals=apply_exclusions(selected,exclusions)
            LOG.info('Exclusions Winner sur toute la période : %s ; %d signaux retirés, aucun remplacement',
                ','.join(exclusions) or 'aucune',len(excluded_signals))
            source = SqlIntradaySource(conn,discard_unqualified=daily_entry or getattr(args,'ignore_missing_intraday',False),
                allow_daily_fallback=daily_entry)
            if daily_entry:
                LOG.info('Mode journalier : aucune exclusion sur disponibilité intraday future, aucun rattrapage fournisseur ; '
                         'protections 5m complètes sinon OHLC daily, SL prioritaire.')
            if getattr(args,'ignore_missing_intraday',False) and not daily_entry:
                from backtesting.winner_missing_intraday import screen_missing_intraday
                def audit_progress(done,total):
                    atomic_json(output/'progress.json',dict(status='RUNNING',phase='AUDIT_INTRADAY_COVERAGE',
                        completed=done,total=total,elapsed_seconds=time.monotonic()-started))
                audit_progress(0,int(selected.symbol.nunique()))
                missing_audit=screen_missing_intraday(conn,selected,args.end_date,policy,progress=audit_progress,daily_entry=daily_entry)
                from backtesting.winner_intraday_recovery import RecoveringIntradaySource
                def repair_progress(done,total):
                    atomic_json(output/'progress.json',dict(status='RUNNING',phase='RECOVER_INTRADAY',
                        completed=done,total=total,elapsed_seconds=time.monotonic()-started))
                recovery=RecoveringIntradaySource(source,args.end_date,policy,progress=repair_progress,daily_entry=daily_entry)
                missing_audit=recovery.prepare(missing_audit)
                source=recovery
                recovery.export(output)
                atomic_json(output/'missing-intraday.json',missing_audit)
                pd.DataFrame(missing_audit['gaps'],columns=['symbol','date','expected_bars','qualified_bars',
                    'missing_bars','reason','first_bar','last_bar']).to_csv(output/'missing-intraday.csv',index=False)
                LOG.warning('Mode diagnostic : %d séances réparées ; %d lacunes restantes ; exclusion par date d’entrée, aucun remplacement Oracle',
                    missing_audit['repaired_sessions'],missing_audit['missing_sessions'])
            from backtesting.winner_data import daily_bars, HistoricalFactorSource, HistoricalOptionsSource
            cap_check=getattr(args,'factor_market_cap_check',True)
            proxies=({'SPY','IWM','MTUM'} if cap_check else {'SPY','MTUM'}) if risk.enable_factor_model else {'SPY'}
            symbols = sorted(set(selected.symbol)|proxies)
            bars = daily_bars(conn, symbols, prior-timedelta(days=650), actual[-1])
            pivots = {k: bars.pivot(index='date', columns='symbol', values=k).astype(float)
                for k in ('open', 'high', 'low', 'close', 'volume')}
            sectors = pd.read_sql(text('SELECT symbol, sector FROM stock_metadata WHERE symbol IN :symbols').bindparams(
                bindparam('symbols', expanding=True)), conn, params={'symbols': symbols})
            if sectors.duplicated('symbol').any():
                raise ValueError('Ambiguous current sector metadata')
            ca = pd.read_sql(text('SELECT symbol, ca_type, ex_date, payable_date, amount_per_share, currency FROM corporate_actions_events '
                'WHERE symbol IN :symbols AND ex_date BETWEEN :start AND :end').bindparams(
                bindparam('symbols', expanding=True)), conn, params=dict(symbols=symbols, start=prior, end=args.end_date))
            factors = HistoricalFactorSource(conn,pivots['close'],universe=universe,
                start=prior-timedelta(days=650),end=actual[-1],output=output,market_cap_check=cap_check) if risk.enable_factor_model else None
            options_source=HistoricalOptionsSource(conn,options_config) if options_enabled else None
            from backtesting.winner_portfolio_budget import replay_protections
            portfolio_policy,selection_source=replay_protections(pivots['close'],daily_entry=daily_entry,
                target=getattr(args,'portfolio_vol_target',None),lookback=getattr(args,'portfolio_vol_lookback',60),
                regime=getattr(args,'entry_regime_filter',False),
                sma_window=getattr(args,'entry_regime_sma_window',200),
                bear_threshold=getattr(args,'entry_regime_bear_threshold',-.02),upstream=options_source)
            if portfolio_policy is not None and policy.reinforcement_enabled:
                raise ValueError('Budget volatilité portefeuille : désactiver le renforcement')
            from backtesting.winner_clock import observation_offset
            frozen = dict(arguments=vars(args), winner_policy=asdict(policy), risk=asdict(risk),
                entry_portfolio_budget=dict(target_annual_vol=getattr(args,'portfolio_vol_target',None),
                    covariance_sessions=getattr(args,'portfolio_vol_lookback',60),annualization=252,
                    entry_only=True,held_position_liquidation=False),
                entry_regime_filter=dict(enabled=getattr(args,'entry_regime_filter',False),
                    sma_window=getattr(args,'entry_regime_sma_window',200),
                    bear_threshold=getattr(args,'entry_regime_bear_threshold',-.02),prior_session_only=True),
                drawdown_controller=controller_snapshot(drawdown_enabled,risk,exec_cfg),
                initial_entry=dict(mode='DAILY_OPEN_J_PLUS_1' if daily_entry else 'INTRADAY_WINNER',
                    price_source='CANONICAL_DAILY_OPEN' if daily_entry else 'OBSERVED_5M_OPEN',
                    confirmation_required=not daily_entry and policy.confirmation_bars>0,
                    intraday_coverage_required_for_entry=not daily_entry),
                protection_resolution_policy=('COMPLETE_COMPATIBLE_5M_ELSE_DAILY_OHLC' if daily_entry else 'STRICT_5M'),
                settings_profile='production_defaults_with_explicit_replay_overrides',
                selection_exclusions=dict(symbols=exclusions,removed_signals=len(excluded_signals),
                    manual_symbols=manual_exclusions,retired_symbols=sorted(US_RETIRED_SYMBOLS.intersection(universe)),
                    policy='AFTER_ORACLE_TOP_N_NO_REFILL',original_selection_sha256=original_selection_hash,
                    qualification='USER_DEFINED_SUBUNIVERSE_POSSIBLE_POST_HOC_SELECTION_BIAS'),
                missing_intraday_screen={k:v for k,v in missing_audit.items() if k!='gaps'} if missing_audit else
                    dict(enabled=False,uses_future_data_availability=False,entry_exclusion_policy='NONE'),
                factor_input_policy='QUALIFIED_ARCHIVE_ELSE_CAUSAL_RECONSTRUCTION' if cap_check else 'RECONSTRUCT_PRICE_FACTORS_NO_SIZE',
                factor_market_cap_check=cap_check,disabled_risk_factors=[] if cap_check else ['size'],
                execution_assumptions='conservative 5m OHLC, adverse collision first, no retroactive fill; current non-PIT sectors',
                replay_clock=dict(observation_offset_seconds=observation_offset(policy),
                    execution='Off-grid delayed decisions: one IOC proxy at next SAME-session observed 5m open; '
                              'reserve capital and frozen limit, cancel if missing/unfillable; no later retry of this order',
                    stop_amendments='Off-grid amendment effective at next observed open; old stop until then',
                    full_live_parity=False),
                risk_overrides=mapping(getattr(args,'risk_overrides_json',None)),
                policy_overrides=mapping(getattr(args,'policy_overrides_json',None)),
                leverage=asdict(leverage), costs='canonical BacktestEngine cost model',
                requested_max_leverage=args.max_leverage, allowed_max_leverage=allowed,
                per_symbol_long_enabled=directional_bundle,
                per_symbol_selection=directional_selection.snapshot() if directional_selection else None,
                universe_resolution=dict(source=args.symbol_source,
                    coverage_count=len(coverage_symbols or universe),coverage_ratio=args.min_oracle_coverage,
                    coverage_basis='CURRENT_US_SIP_STATIC' if directional_bundle else 'REQUESTED_UNIVERSE',
                    mode='MODEL_CONTRACT' if args.symbol_source==MODEL_UNIVERSE_SOURCE else 'EXPLICIT_FILE',
                    symbol_count=len(universe),symbols=universe,
                    sha256=hashlib.sha256(json.dumps(sorted(universe)).encode()).hexdigest()),
                selection=(directional_selection.describe()+' -> risque -> Winner' if directional_bundle else
                    ('Oracle TOP-N -> CALL/PUT + OI -> risque -> Winner' if options_enabled else 'Oracle TOP-N -> risque -> Winner')),
                options_filter=options_config.snapshot() if options_enabled else None,
                options_decision_cutoff='next_entry_session_open_minus_1_second',
                daily_bars_preference=preferred_daily_source(), daily_rows=len(bars),
                daily_sha256=hashlib.sha256(bars.to_csv(index=False).encode()).hexdigest(),
                sectors_sha256=hashlib.sha256(sectors.to_csv(index=False).encode()).hexdigest(),
                corporate_actions_sha256=hashlib.sha256(ca.to_csv(index=False).encode()).hexdigest(),
                current_sectors_non_pit=True, observed_at_utc=datetime.now(UTC),
                model_protocol_sha256=digest(root/'protocol.json'),
                signals_sha256=hashlib.sha256(selected.to_csv(index=False).encode()).hexdigest())
            atomic_json(output/'protocol.json', frozen)
            selected.to_csv(output/'signals.csv', index=False)
            excluded_signals.to_csv(output/'excluded-signals.csv',index=False)
            atomic_json(output/'progress.json',dict(status='RUNNING',phase='SIMULATION',completed=0,total=len(actual),
                elapsed_seconds=time.monotonic()-started))
            def progress(done, total, day):
                elapsed = time.monotonic()-started
                atomic_json(output/'progress.json', dict(status='RUNNING', completed=done, total=total,
                    last_date=day, elapsed_seconds=elapsed, remaining_seconds_estimate=elapsed*(total-done)/done))
                LOG.info('%d/%d sessions; %s', done, total, day)
            result = BacktestEngine(cfg).run(open_df=pivots['open'], close=pivots['close'], high=pivots['high'],
                low=pivots['low'], volume=pivots['volume'], signals_df=selected,
                sector_map=sectors.set_index('symbol').sector.to_dict(), intraday_source=source,
                winner_research_assumptions=True, winner_progress=progress, winner_corporate_actions=ca.to_dict('records'),
                winner_factor_source=factors,winner_selection_source=selection_source,
                winner_entry_risk_policy=portfolio_policy)
            pd.DataFrame(portfolio_policy.receipts if portfolio_policy else []).to_csv(output/'portfolio-risk-decisions.csv',index=False)
            regime_receipts=getattr(selection_source,'receipts',[]) if getattr(args,'entry_regime_filter',False) else []
            pd.DataFrame(regime_receipts).to_csv(output/'regime-decisions.csv',index=False)
            if recovery is not None:
                recovery.export(output)
                missing_audit['blocked_entry_dates']=len(recovery.exclusions)
                frozen['missing_intraday_screen']['blocked_entry_dates']=len(recovery.exclusions)
                atomic_json(output/'missing-intraday.json',missing_audit)
                atomic_json(output/'protocol.json',frozen)
            if missing_audit and missing_audit['missing_sessions']:
                meta=result.tracker_snapshot['winner_replay']
                meta['status']='INCOMPLETE_COVERAGE'
                meta['coverage_gaps'].extend(dict(date=r['date'],symbol=r['symbol'],reason='UNRESOLVED_INTRADAY_ENTRY_GATE')
                    for r in missing_audit['gaps'])
            atomic_json(output/'data-receipts.json', source.receipts)
            atomic_json(output/'factor-receipts.json', factors.receipts if factors else [])
            atomic_json(output/'factor-reconstruction-receipts.json',
                factors.reconstruction.receipts if factors and factors.reconstruction else [])
            atomic_json(output/'sec-capitalization-receipts.json',
                factors.reconstruction.sec.receipts if factors and factors.reconstruction and factors.reconstruction.sec else [])
            atomic_json(output/'options-receipts.json',options_source.receipts if options_source else [])
            if options_source:
                pd.DataFrame([dict(trade_date=r['trade_date'],cutoff_utc=r['cutoff_utc'],**row)
                    for r in options_source.receipts for row in r['rows']]).to_csv(output/'options-selection.csv',index=False)
        result.closed_trades_df.to_csv(output/'trades.csv', index=False)
        result.trade_events_df.to_csv(output/'events.csv', index=False)
        result.intraday_equity_curve.to_csv(output/'equity-5m.csv', index=False)
        result.equity_curve.to_csv(output/'equity-daily.csv')
        result.drawdown_breaker_df.to_csv(output/'risk-5m.csv', index=False)
        report = metrics(result, args.initial_equity)
        report['entry_portfolio_budget']={**frozen['entry_portfolio_budget'],
            'decisions':len(portfolio_policy.receipts) if portfolio_policy else 0,
            'missing_history':sum(r['status']=='UNQUALIFIED_HISTORY' for r in portfolio_policy.receipts) if portfolio_policy else 0}
        report['entry_regime_filter']={**frozen['entry_regime_filter'],
            'decisions':len(regime_receipts),'blocked_sessions':sum(not r['entry_allowed'] for r in regime_receipts)}
        if daily_entry:
            resolution=report['protection_resolution']
            table=pd.DataFrame(resolution['sessions'],columns=['date','symbol','reason','evidence',
                'intraday_timing_known','reinforcement_available','entry_excluded'])
            table.to_csv(output/'daily-protection-fallback.csv',index=False)
            LOG.warning('Bilan protections journalières : %d séances/titres traitées en OHLC daily ; '
                        'aucune entrée exclue pour lacune intraday. Détail : daily-protection-fallback.csv',len(table))
            for row in table.to_dict('records'):
                LOG.info('Protection DAILY | %s | %s | %s | entrée non exclue',row['date'],row['symbol'],row['reason'])
        report['selection_exclusions']=frozen['selection_exclusions']
        report['missing_intraday_screen']=frozen['missing_intraday_screen']
        report['factor_inputs']=dict(enabled=risk.enable_factor_model,
            policy='ARCHIVE_THEN_RECONSTRUCT' if cap_check else 'RECONSTRUCT_PRICE_FACTORS_NO_SIZE',
            market_cap_check=cap_check,disabled_factors=[] if cap_check else ['size'],
            archived_contexts=sum(r.get('qualified') and r.get('mode')=='ARCHIVED_OBSERVATIONS'
                for r in factors.receipts) if factors else 0,
            reconstructed_contexts=sum(r.get('qualified') and r.get('mode')=='RECONSTRUCTED_HISTORICAL_INPUTS'
                for r in factors.receipts) if factors else 0,
            rejected_contexts=sum(not r.get('qualified') for r in factors.receipts) if factors else 0,
            reconstruction_sessions=len(factors.reconstruction.receipts) if factors and factors.reconstruction else 0)
        export_annual(result, report, output, args.initial_equity)
        report.update(allowed_max_leverage=allowed, elapsed_seconds=time.monotonic()-started,
            limitations=['OHLC prices + configurable costs, no historical quotes/fill queue',
                'Off-grid delayed signals: next observed 5m open is an IOC execution proxy, not a historical live fill; '
                'off-grid stop amendments take effect at the next observed open, with old stop retained until then',
                'Current non-PIT sectors; canonical daily history may be revised',
                'Reconstructed factors use current canonical historical prices and a frozen current universe; '
                'capitalizations are dated observations or public as-reported SEC shares times a contemporaneous raw 5m close; '
                'SEC current extracts and CIK mapping are not a complete archived historical security master; '
                'reconstructions are research artifacts, never backdated live snapshots',
                'Stops can gap; risk caps do not guarantee maximum drawdown',
                'Cash dividends require USD/amount/payment date; share actions abort while held; coverage not certified',
                'Final equity includes marked open holdings; no forced terminal liquidation',
                'User-defined symbol exclusions apply to the entire run after Oracle TOP-N with no refill; '
                'post-hoc data-driven exclusions change the tested population and may introduce selection bias',
                ('Daily mode: no future intraday entry screen; incomplete/incompatible 5m sessions use daily OHLC, '
                 'SL first on unknown chronology, no fabricated candles, no 5m reinforcement on fallback sessions; '
                 'daily trailing updates only at close for next open, daily stop proceeds available at close; '
                 'carried opening marks are not observed intraday equity; pending basket liquidation without an executable '
                 'fallback price waits until the next official open' if daily_entry else
                 'Automatic missing-intraday recovery/gating, when enabled, screens future data availability per entry/holding window; '
                 'this is a post-hoc diagnostic population, not a causal/live-compatible selection rule'),
                'Recovery tries SIP then Yahoo then EODHD, only missing timestamps; fallback needs same-day SIP price anchors. '
                'Recovery responses are cached with actual retrieval time; SQL unchanged; fallback is not SIP or historical PIT evidence',
                ('Native breaker enabled; ' if drawdown_enabled else 'Drawdown/daily-loss/B4 controller explicitly disabled for this replay; ')+
                'native sizing/constraints, correlation/concentration and vol target remain; no full macro tape'])
        export_ui_report(result, report, frozen, output, args.initial_equity)
        atomic_json(output/'report.json', report)
        atomic_json(output/'progress.json', dict(status=report['status'], completed=len(actual), total=len(actual),
            elapsed_seconds=report['elapsed_seconds']))
        LOG.info('Replay %s; final equity %.2f', report['status'], report['final_equity'])
        if missing_audit is not None:
            from backtesting.winner_missing_intraday import log_missing_summary
            log_missing_summary(missing_audit)
        return report
    except Exception as exc:
        atomic_json(output/'progress.json', dict(status='FAILED', error_type=type(exc).__name__, error=str(exc),
            elapsed_seconds=time.monotonic()-started))
        if missing_audit is not None:
            from backtesting.winner_missing_intraday import log_missing_summary
            log_missing_summary(missing_audit)
        if recovery is not None:
            recovery.export(output)
        raise


def export_annual(result, report, output, initial_equity):
    from backtesting.simulator import BacktestResult
    annual, opening_equity = [], initial_equity
    intraday = result.intraday_equity_curve
    for year in sorted(result.equity_curve.index.year.unique()):
        daily = result.equity_curve.loc[result.equity_curve.index.year == year]
        closed = result.closed_trades_df
        closed = closed.loc[pd.to_datetime(closed.exit_date, utc=True).dt.year.eq(year)] if not closed.empty else closed
        year_result = BacktestResult(equity_curve=daily, closed_trades_df=closed,
            intraday_equity_curve=intraday.loc[pd.to_datetime(intraday.timestamp).dt.year.eq(year)],
            tracker_snapshot={'winner_replay': {'status': report['status'], 'full_live_parity': False}})
        row = metrics(year_result, opening_equity)
        events = result.trade_events_df
        events = events.loc[pd.to_datetime(events.time, utc=True).dt.year.eq(year)]
        row['costs_and_financing'] = float(pd.to_numeric(events.get('costs', pd.Series(dtype=float)), errors='coerce').sum())
        row['year'] = int(year)
        annual.append(row)
        opening_equity = float(daily.iloc[-1])
    pd.DataFrame(annual).to_csv(output/'annual-summary.csv', index=False)


def export_ui_report(result, report, protocol, output, initial_equity):
    """Keep research metrics and add the standard Backtest page manifest."""
    from backtesting.report import generate_report, save_equity_curve_csv, save_equity_curve
    summary = generate_report(result, initial_equity).to_serializable_dict()
    # Winner already observes the whole book on its regular five-minute grid.
    # Prefer those measures to the generic report's daily-event defaults.
    summary['average_gross_capital']=report.get('average_gross_capital')
    ratio=report.get('average_gross_equity_ratio')
    summary['gross_exposure_avg_pct']=100.*ratio if ratio is not None else None
    summary['capital_observation_basis']=report.get('capital_observation_basis','REGULAR_5M_MARKS')
    # Winner observes drawdown intraday, unlike the generic daily summary.
    summary['max_drawdown_pct'] = abs(report['max_drawdown_pct'])
    artifacts = dict(equity_curve_csv=str(save_equity_curve_csv(result, output)),
        equity_curve_png=str(save_equity_curve(result, output)), trades_csv=str(output/'trades.csv'),
        annual_summary_csv=str(output/'annual-summary.csv'))
    if 'protection_resolution' in report:
        artifacts['daily_protection_fallback_csv']=str(output/'daily-protection-fallback.csv')
    report.update(summary=summary, artifacts=artifacts, params=protocol,
        diagnostics=dict(status=report['status'], coverage_gaps=report.get('coverage_gaps', []),
                         limitations=report['limitations']),
        run_metadata=dict(engine='winner_campaign_replay', full_live_parity=False,
                          observed_at_utc=protocol['observed_at_utc']))


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot-settings-json', help='Simulation dédiée T3 / P1, indépendante des réglages de production')
    parser.add_argument('--oracle-batch-id', required=True)
    parser.add_argument('--artifacts-dir', default='artifacts/models')
    parser.add_argument('--start-date', type=date.fromisoformat, required=True)
    parser.add_argument('--end-date', type=date.fromisoformat, required=True)
    parser.add_argument('--symbol-source', default='universe-file:config/univers_batch/univers_filtred_tradable.txt',
        help='model-universe : liste figée du batch (IHM automatique) ; anciens chemins universe-file conservés.')
    parser.add_argument('--top-n', type=int, default=20)
    parser.add_argument('--per-symbol-long',action=argparse.BooleanOptionalAction,default=None,
        help='Activer le classement per-symbol ; défaut automatique selon le contrat du batch')
    parser.add_argument('--per-symbol-longs',action=argparse.BooleanOptionalAction,default=True)
    parser.add_argument('--per-symbol-shorts',action=argparse.BooleanOptionalAction,default=False)
    parser.add_argument('--per-symbol-top-long',type=int,default=None)
    parser.add_argument('--per-symbol-top-short',type=int,default=None)
    parser.add_argument('--per-symbol-min-long-probability',type=float,default=None,
        help='Retenir uniquement les LONG de score strictement supérieur à ce seuil, après TOP-N ; aucun remplacement. '
             'Anciennes commandes sans option : aucun seuil.')
    parser.add_argument('--per-symbol-min-long-auc',type=float,default=None,
        help='AUC LONG de calibration >= seuil, connue avant la décision ; après TOP-N, aucun remplacement. '
             'AUC absente/future : exclusion. Jamais l’AUC du test de la même année.')
    parser.add_argument('--exclude-symbols',default='',help='Run-wide symbol exclusions after Oracle TOP-N, no refill, e.g. SDGR,APP')
    parser.add_argument('--ignore-missing-intraday',action=argparse.BooleanOptionalAction,default=False,
        help='Try SIP -> Yahoo -> EODHD for missing 5m bars; block only entry dates crossing residual gaps, post-hoc audit')
    from modelFactory.oracle_path.predict import prediction_coverage_ratio
    parser.add_argument('--min-oracle-coverage', type=float, default=prediction_coverage_ratio())
    parser.add_argument('--initial-equity', type=float, default=4000.)
    parser.add_argument('--account-type', choices=['cash', 'margin'], default='margin')
    parser.add_argument('--max-leverage', type=float, choices=[1., 2.], default=2.)
    parser.add_argument('--margin-interest-annual', type=float, default=.065)
    parser.add_argument('--cost-per-leg-bps', type=float, default=None,
        help='Explicit total commission + slippage per leg; omitted = canonical costs')
    parser.add_argument('--max-positions', type=int, default=None, help='Omitted = production risk preset')
    parser.add_argument('--risk-overrides-json',default=None,help='Réglages de risque propres à ce replay')
    parser.add_argument('--policy-overrides-json',default=None,help='Réglages Winner propres à ce replay')
    parser.add_argument('--factor-model', action=argparse.BooleanOptionalAction, default=None,
        help='Omitted = production risk config; requires genuinely archived factor inputs')
    parser.add_argument('--daily-entry',action=argparse.BooleanOptionalAction,default=False,
                        help='Replay only: initial purchase at the next official daily open, with native sizing and 5m protections.')
    parser.add_argument('--drawdown-controller',action=argparse.BooleanOptionalAction,default=True,
        help='Replay only: disable DD/daily-loss/B4 controller and associated liquidation; position protections remain active')
    parser.add_argument('--portfolio-vol-target',type=float,default=None,
        help='Annual portfolio covariance entry budget, e.g. 0.20; daily J+1 only, no reinforcement')
    parser.add_argument('--portfolio-vol-lookback',type=int,default=60)
    parser.add_argument('--entry-regime-filter',action=argparse.BooleanOptionalAction,default=False)
    parser.add_argument('--entry-regime-sma-window',type=int,default=200)
    parser.add_argument('--entry-regime-bear-threshold',type=float,default=-.02)
    parser.add_argument('--factor-market-cap-check',action=argparse.BooleanOptionalAction,default=True,
        help='Disable only capitalization/size factor in the replay; market and momentum risk stay active')
    parser.add_argument('--options-filter',action=argparse.BooleanOptionalAction,default=None,
        help='Omitted = options_directional_filter.enabled in config.yaml; no historical OI imputation')
    parser.add_argument('--research-assumptions', action='store_true')
    parser.add_argument('--output-dir', required=True)
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if not 0 < args.min_oracle_coverage <= 1:
        parser.error('Oracle coverage must be in (0,1]')
    if not 0 <= args.margin_interest_annual <= 1:
        parser.error('Invalid annual financing rate')
    if args.cost_per_leg_bps is not None and not 0 < args.cost_per_leg_bps <= 1000:
        parser.error('Cost per leg must be positive and <=1000 bps')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    run(args)


if __name__ == '__main__':
    main()
