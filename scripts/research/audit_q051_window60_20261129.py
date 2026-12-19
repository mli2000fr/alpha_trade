"""Postflight temporal, execution and accounting checks; never fits a model."""
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research import us_q051_window60_20261129 as study
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest


def audit():
    from common.config_loader import replay_market_registry
    from common.market_calendar import get_market_calendar
    root=study.ROOT;plan=study.read(root/'protocol.json')
    if study.read(root/'validation.json')['status']!='PASS':raise ValueError('Study not complete')
    study.verify(plan['sources'])
    study.verify(study.read(root/'inputs/market-manifest.json')['files'])
    counts={};models=0;heads=0
    for year in range(2021,2027):
        for task in [t for t in plan['tasks'] if t['year']==year]:
            folder=root/'jobs'/task['key'];done=study.read(folder/'done.json');study.verify(done['files'])
            for record in study.read(folder/'models.json')['models']:
                boundary=pd.Timestamp(record['year']-1,1,1);limit=pd.Timestamp(record['year'],1,1)
                if (pd.Timestamp(record['fit_end'])>=boundary or pd.Timestamp(record['fit_available_max'])>=boundary
                        or pd.Timestamp(record['calibration_end'])>=limit or pd.Timestamp(record['available'])>=limit):
                    raise ValueError('Unpurged LONG model')
                if record['window_sha256']!=plan['window_sha256'] or digest(record['file'])!=record['sha256']:
                    raise ValueError('LONG model contract/hash mismatch')
                models+=1
        folder=root/'heads'/str(year);study.verify(study.read(folder/'done.json')['files'])
        manifest=study.read(folder/'models.json')
        if manifest['window_sha256']!=plan['anti_window_sha256']:raise ValueError('Anti window contract mismatch')
        for record in manifest['models']:
            if 'file' not in record:continue
            if (pd.Timestamp(record['fit_available_max'])>=pd.Timestamp(record['year']-1,1,1)
                    or pd.Timestamp(record['available'])>=pd.Timestamp(record['year'],1,1)
                    or not 0<=record['threshold']<=1 or digest(record['file'])!=record['sha256']):
                raise ValueError('Anti head future/threshold/hash invalid')
            heads+=1
    # Canonical prices used by the old witness cannot be silently revised.
    for field in ['open','high','low','close','volume']:
        old=pd.read_parquet(study.witness.ROOT/'inputs'/(field+'.parquet'))
        new=pd.read_parquet(root/'inputs'/(field+'.parquet'))
        if not old.index.equals(new.index):raise ValueError('Market calendar expanded beyond matched witness')
        pd.testing.assert_frame_equal(new.loc[:,old.columns],old,check_freq=False)
    with replay_market_registry(study.classic.shared.restore_registry(study.classic.shared.ROOT)):
        calendar=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
        sessions=[s for s in calendar.sessions(pd.Timestamp('2020-12-01').date(),pd.Timestamp('2026-11-01').date()) if s.is_open]
    indices={s.session_date:i for i,s in enumerate(sessions)}
    openings={s.session_date:pd.Timestamp(s.open_at_utc) for s in sessions}
    original=pd.read_parquet(study.witness.ROOT/'inputs/signals-REFERENCE.parquet')
    days=[s.session_date for s in sessions if plan['start']<=str(s.session_date)<=plan['end']]
    protected=study.classic.shared.supplemental_windows([original],days,set(),horizon=10)
    for day in days:
        extra=pd.read_parquet(root/'inputs/intraday'/(str(day)+'.parquet'))
        if not extra.empty and set(extra.symbol)&protected[day]:raise ValueError('Changed original witness intraday coverage')
    selection={c:pd.read_parquet(root/'inputs'/f'signals-{c}.parquet') for c in study.CASES}
    decision=pd.read_parquet(root/'inputs/anti-decisions.parquet')
    key=lambda f:set(zip(pd.to_datetime(f.trade_date),f.symbol))
    retained=key(selection['LONG60_ANTI60']);expected=key(decision[~decision.anti_excluded].rename(columns={'date':'trade_date'}))
    if retained!=expected or not retained<=key(selection['LONG60']):raise ValueError('Anti selection refilled/mismatched')
    configs=[];checks=[]
    for case,signals in selection.items():
        if (not signals.long_probability.gt(.5).all() or not signals.long_auc.ge(.5).all()
                or not pd.to_datetime(signals.long_auc_available_date).lt(pd.to_datetime(signals.trade_date)).all()):
            raise ValueError('Unqualified score/calibration in selected LONG')
        folder=root/'cases'/case;out=folder/'result';report=study.read(out/'report.json')
        configs.append(study.read(out/'configuration.json')['portfolio'])
        events=pd.read_csv(out/'events.csv');trades=pd.read_csv(out/'trades.csv')
        buys=events[events.event.eq('BUY_FILL')]
        for fill in buys.itertuples():
            date=pd.Timestamp(fill.time).tz_convert('America/New_York').date()
            signal=pd.Timestamp(fill.signal_date)
            if fill.price_source!='CANONICAL_DAILY_OPEN' or pd.Timestamp(fill.time)!=openings[date]:raise ValueError('Not a daily opening entry')
            if indices[date]-indices[signal.date()]!=1 or (signal,fill.symbol) not in key(signals):raise ValueError('Entry outside fixed original signal')
        for trade in trades.itertuples():
            en=pd.Timestamp(trade.entry_date).tz_convert('America/New_York');ex=pd.Timestamp(trade.exit_date).tz_convert('America/New_York')
            held=indices[ex.date()]-indices[en.date()]
            if not 0<=held<=10:raise ValueError('Incorrect holding horizon')
            if trade.exit_reason=='HORIZON_OPEN' and (held!=10 or ex!=openings[ex.date()]):raise ValueError('Not open11')
        pnl=(trades.exit_price-trades.entry_price)*trades.quantity-trades.entry_fees-trades.exit_fees+trades.dividends
        if not np.allclose(pnl,trades.pnl,rtol=1e-10,atol=1e-7):raise ValueError('PnL reconciliation failed')
        fees=events.loc[events.event.isin(['BUY_FILL','SELL_FILL']),'costs'].sum()
        if not np.isclose(fees,report['costs'],rtol=1e-10,atol=1e-7):raise ValueError('Fees mismatch')
        total=report['settled_cash']+report['unsettled_cash']+report['gross']+report.get('dividends_receivable',0)
        if not np.isclose(total,report['final_equity'],rtol=1e-10,atol=1e-7):raise ValueError('Final cash/positions mismatch')
        eq=pd.read_parquet(out/'equity-5m.parquet').equity
        eq=pd.concat([pd.Series([4000.]),eq],ignore_index=True)
        if not np.isclose(100*(eq/eq.cummax()-1).min(),report['max_drawdown_pct'],atol=1e-8):raise ValueError('Drawdown mismatch')
        isolation=study.read(folder/'isolation.json')
        if isolation['status']!='COMPLETED' or isolation.get('violations'):raise ValueError('Isolation violation')
        stops=trades.exit_reason.str.contains('STOP')
        same=pd.to_datetime(trades.entry_date,utc=True).dt.tz_convert('America/New_York').dt.date.eq(
            pd.to_datetime(trades.exit_date,utc=True).dt.tz_convert('America/New_York').dt.date)
        checks.append(dict(case=case,status='PASS',signals=len(signals),buys=len(buys),closed_trades=len(trades),
            stops=int(stops.sum()),first_session_stops=int((stops&same).sum())))
    if configs[0]!=configs[1]:raise ValueError('Native portfolio parameters changed between cases')
    result=dict(status='PASS',checks=checks,long_models=models,anti_heads=heads,
        unchanged_witness_daily_prices=True,unchanged_witness_intraday_coverage=True,
        no_refill=True,training_serving_prefix=study.read(root/'training-serving-prefix-validation.json')['status'],
        production_changes=False,source_sha256=digest(Path(__file__)),review='separate scalar postflight, same assistant')
    atomic_json(root/'supplementary-validation.json',result);print(json.dumps(result),flush=True)


if __name__=='__main__':audit()
