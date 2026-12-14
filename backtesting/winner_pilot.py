"""Pilot replay with causal ranking, independent follower accounting and standard UI exports."""
from dataclasses import asdict
from datetime import datetime, UTC
import json
import logging
import time

import numpy as np
import pandas as pd

from backtesting.winner_campaign_replay import atomic_json, metrics, export_annual, export_ui_report
from backtesting.winner_pilot_book import ARCHIVE, PilotSettings, Book, priority, sizes
from backtesting.winner_pilot_data import STEP, archive
from service.q051_paper import virtual_p2

LOG = logging.getLogger(__name__)


def order_by_risk(config, prices, i, slate, book):
    names = slate.symbol.tolist()
    if not names or not config.expected_value:
        return names, ''
    if slate.ev.isna().all():
        return names, 'NO_EV_YEAR_BOUNDARY'
    if not np.isfinite(slate.ev).all():
        raise ValueError('Espérance partiellement absente')
    if not config.t3:
        return names, ''
    returns = {s:prices.ret[i-60:i,prices.cols[s]] for s in set(names)|set(book.held)}
    weights = {s:prices.close[i-1,prices.cols[s]]*lot['qty']/book.nav for s,lot in book.held.items()}
    if not all(len(v)==60 and np.isfinite(v).all() for v in returns.values()):
        return names, 'NO_T3_HISTORY'
    ranked = priority(names, dict(zip(names,slate.ev)), returns, weights, config.weight)
    if config.uses_p2:
        ranked = virtual_p2.order(ranked, {r.symbol: {'score': r.p2_score} for r in slate.itertuples()})
    return ranked, ''


def simulate(args, output, config, prices, scores, sessions):
    from backtesting.simulator import BacktestResult
    if not sessions:
        raise ValueError('Aucune séance à simuler')
    fee = (args.cost_per_leg_bps if args.cost_per_leg_bps is not None else 8.)/10000
    book = Book('account', config, args.initial_equity, fee, args.margin_interest_annual)
    pilot = Book('pilot', config, args.initial_equity, fee, args.margin_interest_annual) if config.pilot else None
    slates = dict(tuple(scores.sort_values(['trade_date','rank']).groupby('trade_date')))
    history, decisions, gaps, events, trades, marks = [], [], [], [], [], []
    daily, openings = {}, {}
    audit = []
    pilot_nav = []
    p4_history, p4_details = {}, {}
    if book.mixed:
        spy = prices.cols['SPY']
        book.mixed.observe(book, prices.open[sessions[0][1], spy], {})
    for j,(day,i,stamp,n,data,div) in enumerate(sessions):
        signal = prices.dates[i-1]
        slate = slates.get(signal,scores.iloc[:0])
        if config.uses_p2:
            joint = dict(zip(slate.symbol, slate.p2_score, strict=True))
        if config.uses_p4:
            from common.p4_signal_decay import evaluate
            p4_history, p4_details = evaluate(slate,p4_history,j,signal.date(),args.oracle_batch_id)
        ranked, reason = order_by_risk(config,prices,i,slate,pilot or book)
        openings[str(day)] = stamp
        required = set(ranked)|set(book.held)|(set(pilot.held) if pilot else set())
        if callable(data):
            data = data(sorted(required))
        if required-set(data):
            raise ValueError(f'Cours absents le {day} pour {sorted(required-set(data))}')
        tape = {s:data[s][1] for s in required}
        px = {s:float(x[0,0]) for s,x in tape.items()}
        px.update({s:float(prices.open[i,prices.cols[s]]) for s in ranked})
        account_prior = set(book.held)
        prior = account_prior|(set(pilot.held) if pilot else set())
        inputs = day,j,px,tape,n,div
        targets = dict.fromkeys(ranked,config.weight)
        if pilot:
            targets = pilot.settle(*inputs,targets)
            pilot_nav.append(dict(date=day,equity=pilot.nav,held=len(pilot.held)))
        coefficients = dict.fromkeys(targets,1.)
        if pilot and config.sizing != 'T3':
            history = [(k,v) for k,v in history if k>=j-252]
            earlier = [v for k,v in history]
            for s in targets:
                raw = prices.risk(i,s)
                factors = sizes(raw,earlier)
                base = 'P1-A' if config.uses_p2 or config.uses_p4 else config.sizing
                coeff = factors[base]
                if config.uses_p2:
                    coeff = virtual_p2.coefficient(coeff, joint[s])
                if config.uses_p4:
                    coeff *= p4_details[s]['p4_factor']
                coefficients[s] = coeff
                history.append((j,raw))
        mixed_details = {}
        if book.mixed:
            for s in coefficients:
                coefficients[s] *= book.mixed.factor
            mixed_details = dict(mixed_active=book.mixed.active, mixed_stops=sum(book.mixed.stops))
        offset = len(book.orders)
        bought = book.settle(*inputs,{s:w*coefficients[s] for s,w in targets.items()})
        if book.mixed:
            book.mixed.observe(book, prices.close[i, spy], {s:tape[s][-1,2] for s in book.held})
        for s in sorted(prior|set(bought)|(set(targets) if pilot else set())):
            row = data[s]
            method = getattr(row,'method','DAILY_OHLC_FALLBACK' if row[0] else 'FULL')
            audit.append(dict(date=str(day),symbol=s,account=s in account_prior or s in bought,
                              method=method,expected=n,observed=getattr(row,'observed',n if not row[0] else 0),
                              scale=getattr(row,'scale',1.)))
            if row[0]:
                gaps.append(dict(date=str(day),symbol=s,reason=method))
        for rank,s in enumerate(ranked,1):
            decisions.append(dict(trade_date=signal,entry_date=day,symbol=s,priority=rank,
                fallback=reason,target=targets.get(s),coefficient=coefficients.get(s),weight=bought.get(s),
                **p4_details.get(s,{}), **mixed_details))
        for order in book.orders[offset:]:
            q,p = order['qty'],order['price']
            t = stamp + pd.Timedelta(minutes=order['minute'])
            s = order['symbol']
            events.append(dict(time=t,symbol=s,event=order['side'].upper()+'_FILL',quantity=q,price=p,
                               costs=q*p*fee,reason=order['reason']))
            if order['side']=='sell' and order['reason']!='MIXED_TRIM':
                entry = openings[order['entry']]
                ep = order['entry_price']
                initial_qty = order.get('initial_qty', q)
                trades.append(dict(symbol=s,quantity=initial_qty,entry_date=entry,exit_date=t,entry_price=ep,exit_price=p,
                    pnl=order['pnl'],return_pct=order['pnl']/(initial_qty*ep),holding_days=(t-entry).total_seconds()/86400,
                    exit_reason=order['reason'],is_day_trade=t.date()==entry.date(),side='buy',
                    entry_fees=initial_qty*ep*fee,exit_fees=q*p*fee,dividends=order['dividend']))
                if book.mixed:
                    trades[-1].update(adjustment_fees=order.get('adjustment_fees', 0.), exit_quantity=q)
        if book.last_interest:
            events.append(dict(time=stamp+n*STEP,event='FINANCING',costs=book.last_interest))
        daily[pd.Timestamp(day)] = book.nav
        marks.append(pd.DataFrame(dict(timestamp=pd.date_range(stamp+STEP,periods=n,freq=STEP),
                                      equity=book.last_equity,gross=book.last_gross)))
        if j%10==0 or j+1==len(sessions):
            LOG.info('Portefeuille %s — %d/%d séances, %s',config.sizing,j+1,len(sessions),day)
            atomic_json(output/'progress.json',dict(status='RUNNING',phase='SIMULATION',
                        completed=j+1,total=len(sessions),date=str(day)))
    pd.DataFrame(audit,columns=['date','symbol','account','method','expected','observed','scale']).to_csv(
        output/'intraday-quality.csv',index=False)
    if pilot:
        pd.DataFrame(pilot_nav).to_csv(output/'pilot-daily.csv',index=False)
        pd.DataFrame(pilot.orders).to_csv(output/'pilot-orders.csv',index=False)
    details = pd.DataFrame(decisions,columns=['trade_date','entry_date','symbol','priority','fallback',
                                            'target','coefficient','weight']+(
        ['p4_previous_date','p4_previous_long','p4_previous_rank','p4_factor'] if config.uses_p4 else [])
        + (['mixed_active','mixed_stops'] if book.mixed else []))
    details.merge(scores,on=['trade_date','symbol'],how='left',validate='one_to_one').to_csv(
        output/'pilot-decisions.csv',index=False)
    closed = pd.DataFrame(trades) if trades else pd.DataFrame(columns=['symbol','pnl','exit_date','holding_days'])
    result = BacktestResult(equity_curve=pd.Series(daily,name='equity'),closed_trades_df=closed,
        trade_events_df=pd.DataFrame(events) if events else pd.DataFrame(columns=['time','event','costs']),
        intraday_equity_curve=pd.concat(marks,ignore_index=True),drawdown_breaker_df=pd.DataFrame())
    result.tracker_snapshot = dict(winner_replay=dict(
        status='INCOMPLETE_COVERAGE' if gaps else 'COMPLETED_EXPLORATORY',full_live_parity=False,
        costs=book.fees,margin_interest=book.interest,open_positions=len(book.held),coverage_gaps=gaps,
        ranking_fallback_signals=details.loc[details.fallback.ne(''),'fallback'].value_counts().to_dict()))
    return result


def run_pilot(args,output,started):
    raw = json.loads(args.pilot_settings_json)
    if not isinstance(raw,dict):
        raise ValueError('Paramètres pilote invalides')
    config = PilotSettings(**raw)
    if (not args.daily_entry or args.drawdown_controller or args.per_symbol_shorts or args.options_filter
            or args.factor_model or args.risk_overrides_json or args.policy_overrides_json
            or args.portfolio_vol_target or args.entry_regime_filter or args.exclude_symbols
            or args.account_type!='margin' or not np.isfinite(args.initial_equity)):
        raise ValueError('Options incompatibles avec le replay pilote LONG à l’ouverture')
    protocol = dict(observed_at_utc=datetime.now(UTC).isoformat(),oracle_batch_id=args.oracle_batch_id,
        arguments=vars(args),settings_profile='pilot',initial_entry=dict(mode='DAILY_OPEN_J_PLUS_1',
            confirmation_required=False,price_source='CANONICAL_DAILY_OPEN'),
        risk=dict(max_positions=config.positions,max_position_weight=config.weight,max_gross_exposure=1.),
        winner_policy=dict(horizon_sessions=10,stop_loss_pct=.05,take_profit_pct=None,
                           trailing_stop_pct=None,confirmation_bars=0,reinforcement_enabled=False),
        start_date=str(args.start_date),end_date=str(args.end_date),initial_equity=args.initial_equity,
        pilot=asdict(config),oracle_fraction=.10,horizon=10,top_long=10,min_long_probability=.5,
        min_long_auc=.5,anti_sl=False,stop_loss_pct=.05,daily_entry=True,drawdown_controller_enabled=False,
        margin_interest_annual=args.margin_interest_annual,cost_per_leg_bps=args.cost_per_leg_bps or 8.)
    if config.uses_p4:
        from common.p4_signal_decay import WINDOW, REDUCTION
        protocol.update(p4=dict(base='P2' if config.uses_p2 else 'P1-A',window_sessions=WINDOW,reduced_factor=REDUCTION))
    if args.oracle_batch_id==ARCHIVE:
        protocol.update(oracle_top_n=179,source='ARCHIVED_B_ANNUAL',universe_size=1790)
        if config.uses_p2:
            from backtesting.winner_pilot_data import P2_HASH
            protocol.update(p2_source='ARCHIVED_RAW',p2_signals_sha256=P2_HASH)
        data = archive(args,config)
        result = simulate(args,output,config,*data)
    else:
        from backtesting.winner_pilot_sql import simulate_batch
        result = simulate_batch(args,output,config,protocol,simulate)
    atomic_json(output/'protocol.json',protocol)
    result.equity_curve.to_csv(output/'equity-daily.csv')
    result.intraday_equity_curve.to_csv(output/'equity-5m.csv',index=False)
    result.closed_trades_df.to_csv(output/'trades.csv',index=False)
    result.trade_events_df.to_csv(output/'events.csv',index=False)
    report = metrics(result,args.initial_equity)
    export_annual(result,report,output,args.initial_equity)
    pd.DataFrame(report['coverage_gaps'],columns=['date','symbol','reason']).to_csv(
        output/'daily-protection-fallback.csv',index=False)
    report.update(elapsed_seconds=time.monotonic()-started,limitations=[
        'Simulation exploratoire. Exécution à l’ouverture, frais modélisés, sans carnet historique.',
        'Séries partielles utilisables dès 90 % de couverture et au plus 15 min consécutives absentes. '
        'Dernier prix connu entre les observations, contrôle du plus bas journalier à la clôture. '
        'Sinon repli journalier. Les heures de stop et le drawdown intraday restent approximatifs.',
        'Compte et pilote réinitialisés au début de la plage. Historique de dimensionnement vide au démarrage.'])
    export_ui_report(result,report,protocol,output,args.initial_equity)
    report['artifacts']['pilot_decisions_csv'] = str(output/'pilot-decisions.csv')
    report['artifacts']['intraday_quality_csv'] = str(output/'intraday-quality.csv')
    report['artifacts']['daily_protection_fallback_csv'] = str(output/'daily-protection-fallback.csv')
    if config.pilot:
        report['artifacts'].update(pilot_daily_csv=str(output/'pilot-daily.csv'),
                                   pilot_orders_csv=str(output/'pilot-orders.csv'))
    atomic_json(output/'report.json',report)
    total = len(result.equity_curve)
    atomic_json(output/'progress.json',dict(status=report['status'],completed=total,total=total,
                                          elapsed_seconds=report['elapsed_seconds']))
    LOG.info('Capital final %.2f $, rendement %.2f %%, DD %.2f %%',report['final_equity'],
             report['return_pct'],report['max_drawdown_pct'])
    return report
