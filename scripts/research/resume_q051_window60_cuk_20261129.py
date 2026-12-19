"""Research-only, documented 1:1 CUK-to-CCL share continuation.

Frozen inputs/models/engine remain unchanged. CUK is a logical campaign key;
from the exchange date its price observations are the real successor CCL's.
This is an economic lot continuation, not an invented CUK price or a sale.
The engine still keeps separate campaign identifiers, including if CCL is held.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pandas as pd

from scripts.research import us_q051_window60_20261129 as study
from scripts.research import us_winner_vol20_extensions_20261109 as market
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest

EFFECTIVE = pd.Timestamp('2026-05-07')
SOURCE = 'https://www.sec.gov/Archives/edgar/data/876661/000087666126000397/ruleprovisionnotice.htm'
SOURCE_8K = 'https://www.sec.gov/Archives/edgar/data/1125259/000110465926057200/tm2613680d1_8k.htm'


def corrected_reader(original):
    def read(path, *args, **kwargs):
        frame = original(path, *args, **kwargs)
        p = Path(path)
        if (p.parent == study.ROOT / 'inputs' and p.stem in ('open', 'high', 'low', 'close', 'volume')):
            frame = frame.copy()
            after = frame.index >= EFFECTIVE
            if frame.loc[after, 'CCL'].isna().any():
                raise ValueError('Unqualified successor daily observations')
            frame.loc[after, 'CUK'] = frame.loc[after, 'CCL']
        return frame
    return read


def successor_prices(base):
    class Prices(base):
        def day(self, day):
            groups = dict(super().day(day))
            if pd.Timestamp(day) >= EFFECTIVE:
                groups.pop('CUK', None)
                if 'CCL' in groups:
                    groups['CUK'] = groups['CCL'].copy().assign(symbol='CUK')
            return groups
    return Prices


def case(name):
    root = study.ROOT
    signals = pd.read_parquet(root / 'inputs' / f'signals-{name}.parquet')
    if not signals[signals.symbol.eq('CUK') & signals.trade_date.ge(EFFECTIVE)].empty:
        raise ValueError('No new entry under suspended predecessor identifier permitted')
    # The frozen supplemental tape must not replace the qualified successor.
    for f in (root / 'inputs/intraday').glob('*.parquet'):
        if pd.Timestamp(f.stem) < EFFECTIVE:
            continue
        frame = pd.read_parquet(f)
        if not frame.empty and frame.symbol.eq('CUK').any():
            raise ValueError('Unexpected post-exchange predecessor supplemental tape')
    folder = root / 'cases' / name
    if folder.exists():
        if (folder / 'result/report.json').exists():
            raise ValueError('A completed case must never be overwritten')
        archive = root / 'failed-before-cuk-conversion'
        archive.mkdir(exist_ok=True)
        destination = archive / name
        if destination.exists():
            destination = archive / (name + '-' + datetime.now(timezone.utc).strftime('%H%M%S'))
        if not folder.resolve().is_relative_to(root.resolve()) or not destination.resolve().is_relative_to(root.resolve()):
            raise ValueError('Archive outside study')
        folder.rename(destination)
    with patch.object(pd, 'read_parquet', corrected_reader(pd.read_parquet)), patch.object(
            market, 'ExtendedPrices', successor_prices(market.ExtendedPrices)):
        study.replay(name)
    # Expose actual execution identity without changing logical lot attribution.
    for file, column in [('events.csv', 'time'), ('trades.csv', 'exit_date')]:
        p = folder / 'result' / file
        frame = pd.read_csv(p)
        frame['execution_symbol' if file == 'events.csv' else 'exit_execution_symbol'] = frame.symbol
        eligible = frame.symbol.eq('CUK') & pd.to_datetime(frame[column], utc=True).dt.tz_localize(None).ge(EFFECTIVE)
        frame.loc[eligible, 'execution_symbol' if file == 'events.csv' else 'exit_execution_symbol'] = 'CCL'
        frame.to_csv(p, index=False)
    for p in [folder / 'protocol.json', folder / 'result/report.json']:
        atomic_json(p, {**study.read(p), 'share_conversion': dict(predecessor='CUK', successor='CCL',
            effective=str(EFFECTIVE.date()), ratio=1., source=SOURCE, logical_campaign_identifier_retained=True,
            separate_campaign_position_limits=True, broker_conversion_timing_not_simulated=True)})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=list(study.CASES))
    args = parser.parse_args()
    if args.case:
        case(args.case)
        return
    root = study.ROOT
    receipt = root / 'share-conversion-amendment.json'
    atomic_json(receipt, dict(status='RUNNING', source=SOURCE, source_8k=SOURCE_8K,
        effective='2026-05-07', predecessor='CUK', successor='CCL', ratio=1.,
        source_sha256=digest(Path(__file__)), models_unchanged=True, signals_unchanged=True,
        frozen_prices_unchanged=True, price_overlay_only=True,
        limitation='Logical lot CUK retained; no broker conversion delay or post-conversion aggregated ticker cap simulation',
        started_at_utc=datetime.now(timezone.utc).isoformat()))
    active=[]
    try:
        for name in study.CASES:
            log=(root/'logs'/f'replay-conversion-{name}.log').open('ab')
            process=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',
                'scripts.research.resume_q051_window60_cuk_20261129','--case',name],
                stdout=log,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((name,process,log))
        for name,process,log in active:
            result=process.wait();log.close()
            if result:raise ValueError('Conversion replay failed: '+name)
        study.finish()
        from scripts.research.audit_q051_window60_20261129 import audit
        audit()
        atomic_json(receipt,{**study.read(receipt),'status':'COMPLETED'})
    except BaseException as exc:
        atomic_json(receipt,{**study.read(receipt),'status':'FAILED','error':str(exc)})
        atomic_json(root/'progress.json',dict(status='FAILED',error=str(exc)))
        raise


if __name__=='__main__':main()
