"""Qualify sealed TP gap-capped replays without changing their economics.

Keep all ordinary entry/exit price checks. A conservative TP gap limit is
validated against the exact archived opening candle, not required to equal it.
No SQL/provider/broker calls and no changes to the running replay launcher.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import time

import numpy as np
import pandas as pd

from scripts.research import us_q051_tp_grid_20261203 as grid
from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


def qualify_tp_fill(*, entry, price, tp, reason, bar):
    """The limit must be reachable under the native stop-first candle policy."""
    from common.winner_pyramiding import resolve_bar_exit
    limit = round(float(entry)*(1+tp), 2)
    if not np.isclose(price, limit, rtol=0, atol=1e-8):
        raise ValueError('TP fill is not its rounded limit')
    answer = resolve_bar_exit(dict(stop=round(float(entry)*.95, 2), tp=limit), bar)
    if answer is None or answer[1] != reason or not np.isclose(price, answer[0], rtol=0, atol=1e-8):
        raise ValueError(f'TP fill cannot be reproduced from its frozen candle: entry={entry} price={price} reason={reason} answer={answer} bar={bar}')


def qualify(case, tp):
    out = grid.output(case, tp); folder = out.parent
    if tp is None:
        raise ValueError('The five identity controls remain untouched')
    from scripts.research.us_q051_feature_groups_replay_20261116 import validate_case as accounting
    r = accounting(folder)
    expected = replay.read(grid.reference(case)/'configuration.json')['portfolio']
    expected['exec_config']['winner_pyramiding']['take_profit_pct'] = tp
    if replay.read(out/'configuration.json')['portfolio'] != expected:
        raise ValueError('Configuration delta outside TP')
    economic_files = ['trades.csv', 'equity-daily.csv', 'equity-5m.parquet', 'events.csv', 'annual-summary.csv']
    before = {name: digest(out/name) for name in economic_files}
    trades = pd.read_csv(out/'trades.csv'); events = pd.read_csv(out/'events.csv')
    fallback = {(str(row.date)[:10], row.symbol) for row in events.loc[events.event.eq('DAILY_OHLC_FALLBACK')].itertuples()}
    fields = {f: pd.read_parquet(grid.SOURCE/'inputs'/(f+'.parquet')) for f in ['open', 'high', 'low', 'close']}
    tape = replay.Tape(grid.source_case(case)); evidence = []
    for t in trades.itertuples():
        is_tp = str(t.exit_reason).startswith('TP')
        for date, price, kind in [(t.entry_date, t.entry_price, 'entry'), (t.exit_date, t.exit_price, 'exit')]:
            stamp = pd.Timestamp(date); local = stamp.tz_convert('America/New_York')
            day = local.tz_localize(None).normalize()
            op, lo, hi = [float(fields[f].at[day, t.symbol]) for f in ['open', 'low', 'high']]
            if not np.isfinite([op, lo, hi]).all():
                raise ValueError('Missing canonical price')
            capped = kind == 'exit' and t.exit_reason == 'TP_GAP_CAPPED'
            if not capped:
                if not lo*.99-.02 <= price <= hi*1.01+.02:
                    raise ValueError('Non-capped realized price outside canonical range')
                if (local.hour, local.minute) == (9, 30) and abs(price/op-1) > .0100000001:
                    raise ValueError('Non-capped opening differs from canonical open')
            if kind != 'exit' or not is_tp:
                continue
            if (str(day.date()), t.symbol) in fallback:
                bar = {f: float(fields[f].at[day, t.symbol]) for f in fields}
                source = 'CANONICAL_DAILY_OHLC'
                if capped and (local.hour, local.minute) != (9, 30):
                    raise ValueError('Daily TP gap not at opening')
            else:
                groups = tape.day(day.date()); g = groups.get(t.symbol)
                if g is None:
                    raise ValueError('Native TP candle missing')
                # The replay records an intrabar touch at the candle's closing
                # bound; opening gaps retain their actual opening timestamp.
                candle_at = stamp-pd.Timedelta(minutes=5) if t.exit_reason == 'TP' else stamp
                match = g.loc[pd.to_datetime(g.timestamp, utc=True).eq(candle_at)]
                if len(match) != 1:
                    raise ValueError('Native TP candle missing/duplicate')
                bar = {f: float(match.iloc[0][f]) for f in ['open', 'high', 'low', 'close']}
                source = 'FROZEN_5M'
            qualify_tp_fill(entry=t.entry_price, price=price, tp=tp, reason=t.exit_reason, bar=bar)
            evidence.append(dict(symbol=t.symbol, exit_at=t.exit_date, entry=t.entry_price,
                limit=round(t.entry_price*(1+tp), 2), price=price, reason=t.exit_reason,
                source=source, bar=bar))
    fees = events.loc[events.event.isin(['BUY_FILL', 'SELL_FILL']), 'costs'].sum()
    if not np.isclose(fees, r['costs'], rtol=0, atol=1e-6):
        raise ValueError('Fee reconciliation failed')
    if case == 'C':
        audit = pd.read_csv(out/'portfolio-risk-decisions.csv')
        states = pd.read_parquet(grid.C_STATES).reindex(pd.to_datetime(audit.signal_date)).reset_index(drop=True)
        if not np.array_equal(audit.target, states.target):
            raise ValueError('C target differs from sealed state')
    exits = trades.loc[trades.exit_reason.str.startswith('TP')]
    curve = pd.read_csv(out/'equity-daily.csv', index_col=0, parse_dates=True)
    control = pd.read_csv(grid.output(case, None)/'equity-daily.csv', index_col=0, parse_dates=True)
    if len(exits):
        first = pd.to_datetime(exits.exit_date, utc=True).min().tz_convert('America/New_York').tz_localize(None).normalize()
        pd.testing.assert_frame_equal(curve.loc[curve.index < first], control.loc[control.index < first], check_exact=True)
    else:
        pd.testing.assert_frame_equal(curve, control, check_exact=True)
    report = replay.read(out/'report.json')
    report.update(profile=case, take_profit_pct=tp, source_reference=str(grid.reference(case)),
        sole_parameter_change='winner_pyramiding.take_profit_pct', tp_exits=len(exits),
        exit_reasons=trades.exit_reason.value_counts().to_dict(),
        finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json', report)
    after = {name: digest(out/name) for name in economic_files}
    if before != after:
        raise ValueError('Economic archive changed during qualification')
    atomic_json(folder/'tp-gap-validation.json', dict(status='PASS', accounting=True,
        economic_outputs_unchanged=True, economic_hashes=after,
        ordinary_price_checks_preserved=True, every_tp_candle_reproduced=True, tp_evidence=evidence,
        validator_sha256=digest(Path(__file__))))
    atomic_json(folder/'validation.json', dict(status='PASS', accounting=True, realized_price_scales=True,
        every_realized_trade_checked=True, no_trade_removed=True, trades=len(trades), pilot=False,
        source_report_sha256=digest(out/'report.json'),
        capped_TP_exception='Exact sealed candle validates conservative limit fill; ordinary prices unchanged'))
    atomic_json(folder/'tp-validation.json', dict(status='PASS', identity_control_exact=False,
        sole_configuration_delta='take_profit_pct', configuration_matches_reference=True,
        unchanged_before_first_tp=True, tp_limits_checked=True, C_states_unchanged=case == 'C',
        trade_count=len(trades), tp_exits=len(exits), production_changes=False,
        economic_outputs_unchanged=True, gap_capped_prices_validated_against_candle=True))
    atomic_json(folder/'progress.json', dict(status='COMPLETED_EXPLORATORY'))
    print(f'Qualified {grid.key(case, tp)}: {len(exits)} TP exits', flush=True)


def recover(watch=False):
    replay.verify(replay.read(grid.ROOT/'protocol.json')['files'])
    while True:
        errors, completed = [], []
        for case in grid.CASES:
            for tp in grid.TPS:
                folder = grid.output(case, tp).parent
                if (folder/'tp-validation.json').exists():
                    completed.append(grid.key(case, tp)); continue
                if tp is not None and (folder/'price-errors.json').exists():
                    try:
                        qualify(case, tp); completed.append(grid.key(case, tp))
                    except Exception as exc:
                        errors.append(dict(case=case, tp=tp, error=str(exc)))
        atomic_json(grid.ROOT/'recovery-progress.json', dict(status='QUALIFYING_ARCHIVES',
            completed=len(completed), total=20, errors=errors,
            updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if errors:
            raise ValueError(str(errors))
        if len(completed) == 20:
            grid.finish()
            atomic_json(grid.ROOT/'recovery-progress.json', dict(status='COMPLETED_EXPLORATORY', completed=20, total=20))
            return
        if not watch:
            return
        time.sleep(10)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--watch', action='store_true'); a = p.parse_args()
    recover(a.watch)
