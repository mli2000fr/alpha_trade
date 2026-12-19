"""Read-only peak audit of corrected archived trades; no SQL/broker/provider calls."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path('artifacts/research/us_q051_price_repair/20261129-v1')
OUT = Path('artifacts/operations/q051_trade_peaks_20261203')
BASE_DIRS = [
    Path('artifacts/research/us_winner_continuous_q051_q088/20261108-v2/inputs/base/intraday'),
    Path('artifacts/research/us_winner_continuous_q051_q088/20261108-v2/inputs/extra-intraday'),
    Path('artifacts/research/us_winner_vol20_extensions/20261109-v1/inputs/intraday'),
]
EXTRA = Path('artifacts/research/us_q051_feature_groups/20261116-lot1/inputs/intraday')
ANTI = Path('artifacts/research/us_q051_b_early_sl/20261116-v1/inputs/intraday')
CASES = {k: ROOT/'cases'/k/'result' for k in ['Q051_TOP10', 'B', 'B_ANTI', 'VOL20_TOP10']}
CASES['C'] = Path('artifacts/research/us_q051_modulated_budget/20261130-v1/variants/C_VOL25_20_RECOVERY/cases/Q051_TOP10/result')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    seals = json.loads((ROOT/'tapes.json').read_text())
    high = pd.read_parquet(ROOT/'inputs/high.parquet')
    daily_open = pd.read_parquet(ROOT/'inputs/open.parquet')
    requests = defaultdict(list)
    records = {}
    inputs = {str(ROOT/'inputs/high.parquet'): sha(ROOT/'inputs/high.parquet')}
    for case, folder in CASES.items():
        trades = pd.read_csv(folder/'trades.csv')
        events = pd.read_csv(folder/'events.csv')
        fallback = {(str(r.date)[:10], r.symbol) for r in events.loc[events.event.eq('DAILY_OHLC_FALLBACK')].itertuples()}
        for name in ['trades.csv', 'events.csv']:
            inputs[str(folder/name)] = sha(folder/name)
        for i, row in trades.iterrows():
            entry, exit_ = pd.Timestamp(row.entry_date), pd.Timestamp(row.exit_date)
            first = entry.tz_convert('America/New_York').tz_localize(None).normalize()
            last = exit_.tz_convert('America/New_York').tz_localize(None).normalize()
            assert row.side == 'buy' and exit_ >= entry
            rec = dict(case=case, row=int(i), symbol=row.symbol, entry_at=str(entry), exit_at=str(exit_),
                       entry_price=float(row.entry_price), exit_price=float(row.exit_price),
                       realized_net_pct=100*row.return_pct, lower=max(row.entry_price, row.exit_price),
                       upper=max(row.entry_price, row.exit_price), daily_exit_ambiguous=False,
                       exit_reason=row.exit_reason)
            key = (case, int(i)); records[key] = rec
            for day in high.index[(high.index >= first) & (high.index <= last)]:
                # HORIZON_OPEN is sold at the opening print: no high from that session.
                if day == last and row.exit_reason == 'HORIZON_OPEN':
                    continue
                if (str(day.date()), row.symbol) in fallback:
                    value = float(high.at[day, row.symbol])
                    assert np.isfinite(value)
                    rec['upper'] = max(rec['upper'], value)
                    if day < last:
                        rec['lower'] = max(rec['lower'], value)
                    else:
                        # Daily OHLC cannot order the high relative to a stop fill.
                        rec['daily_exit_ambiguous'] = True
                else:
                    requests[str(day.date())].append(key)
    checked = {}
    for done, (day, keys) in enumerate(sorted(requests.items()), 1):
        names = {records[key]['symbol'] for key in keys}
        by_dir = {}
        for directory in [*BASE_DIRS, EXTRA, ANTI]:
            path = directory/(day+'.parquet')
            expected = seals.get(str(path))
            if expected is None:
                raise ValueError('Unsealed source: '+str(path))
            actual = sha(path)
            if actual != expected:
                raise ValueError('Changed source: '+str(path))
            checked[str(path)] = actual
            schema = pq.read_schema(path)
            if 'symbol' not in schema.names or pa.types.is_null(schema.field('symbol').type):
                by_dir[directory] = pd.DataFrame(); continue
            frame = pd.read_parquet(path, columns=['symbol', 'timestamp', 'open', 'high'],
                                   filters=[('symbol', 'in', sorted(names))])
            by_dir[directory] = frame
        for key in keys:
            rec = records[key]; case, _ = key; symbol = rec['symbol']
            directories = [*BASE_DIRS]
            if case in ('B', 'B_ANTI'):
                directories.append(EXTRA)
            if case == 'B_ANTI':
                directories.append(ANTI)
            parts = [by_dir[d].loc[by_dir[d].symbol.eq(symbol)] for d in directories if len(by_dir[d])]
            frame = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
            if frame.empty or frame.timestamp.duplicated().any():
                raise ValueError('Missing/duplicate native observations: '+str((day, key, symbol)))
            stamps = pd.to_datetime(frame.timestamp, utc=True)
            entry, exit_ = pd.Timestamp(rec['entry_at']), pd.Timestamp(rec['exit_at'])
            # Complete bars strictly before the stop bar are unambiguous.
            before = frame.loc[(stamps >= entry) & (stamps + pd.Timedelta(minutes=5) <= exit_), 'high']
            until = frame.loc[(stamps >= entry) & (stamps <= exit_), 'high']
            if len(before):
                rec['lower'] = max(rec['lower'], float(before.max()))
            if len(until):
                rec['upper'] = max(rec['upper'], float(until.max()))
        if done % 100 == 0:
            print(f'{done}/{len(requests)} sessions', flush=True)
    summary = []
    for case in CASES:
        rows = [r for (c, _), r in records.items() if c == case]
        for row in rows:
            row['peak_lower_pct'] = 100*(row['lower']/row['entry_price']-1)
            row['peak_upper_pct'] = 100*(row['upper']/row['entry_price']-1)
        sure = [r for r in rows if r['peak_lower_pct'] > 50]
        possible = [r for r in rows if r['peak_upper_pct'] > 50]
        best = max(rows, key=lambda r: r['peak_lower_pct'])
        summary.append(dict(case=case, closed_trades=len(rows), peaks_gt50_certain=len(sure),
                            peaks_gt50_possible=len(possible), share_certain_pct=100*len(sure)/len(rows),
                            max_peak_lower_pct=best['peak_lower_pct'], max_peak_upper_pct=max(r['peak_upper_pct'] for r in rows),
                            best=best, peaks_gt50=sure,
                            threshold_ambiguous=[r for r in possible if r not in sure]))
    result = dict(status='COMPLETED_READ_ONLY', period='2021-01-01 / 2026-10-01',
                  definition='Maximum replay high between actual entry and sale; horizon sale-session high excluded; initial/exit fills included. Gross price move, not attainable net return.',
                  uncertainty='Stop bar and daily stop-session high included only in upper bound; full preceding bars/sessions in lower bound.',
                  summary=summary, input_hashes=inputs, tape_hashes=checked,
                  daily_open_hash=sha(ROOT/'inputs/open.parquet'), script_sha256=sha(Path(__file__)),
                  provider_calls=0, SQL_writes=0, broker_orders=0)
    (OUT/'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    run()
