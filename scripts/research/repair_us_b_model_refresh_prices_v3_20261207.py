"""Qualify genuine cross-vendor OTC prices with explicit measurement uncertainty.

V2 required near-identical OHLC. LNVGY has different venue coverage: its OHLC
differs by under 1%, with notably different volume. V3 checks identity/currency,
no split and the existing replay's 1% cross-feed price-basis tolerance, archives
every discrepancy and makes no claim that these are identical market prints.
No prices, model scores or trading thresholds are fitted to trade outcomes.
"""
from datetime import datetime,UTC
import numpy as np
import pandas as pd
from scripts.research import repair_us_b_model_refresh_prices_20261207 as v2

ROOT=v2.ORIGINAL/'price-repair-v3'


def qualify_overlap(original,recovered,symbol):
    a=original.loc[original.symbol.eq(symbol)]
    b=recovered.loc[recovered.symbol.eq(symbol)]
    joined=a.merge(b,on=['date','symbol'],suffixes=('_db','_recovered'),validate='one_to_one')
    if len(joined)<2:raise ValueError('Two historical overlap sessions required for '+symbol)
    errors={c:float(np.max(np.abs(joined[c+'_recovered'].to_numpy(float)/joined[c+'_db'].to_numpy(float)-1)))
        for c in ['open','high','low','close']}
    if not all(np.isfinite(v) and v<=.01+1e-12 for v in errors.values()):
        raise ValueError('Cross-provider price unit/scale exceeds the native 1% tolerance: '+symbol)
    return dict(symbol=symbol,sessions=len(joined),currency='USD',OHLC_overlap='PASS_WITH_CROSS_VENDOR_DIFFERENCES',
        max_relative_error_by_field=errors,limit=.01,volume_not_equated=True,
        from_date=str(joined.date.min().date()),through_date=str(joined.date.max().date()))


def main():
    from modelFactory.oracle_path.train import atomic_json,digest
    ROOT.mkdir(exist_ok=True)
    policy=dict(adapter_sha256=digest(__file__),native_price_basis_source='backtesting/winner_daily_protection.py',
        native_price_basis_sha256=digest('backtesting/winner_daily_protection.py'),
        relative_tolerance=.01,provider_variation='Explicit, not identical OHLC or volume',
        supersedes='price-repair-v2: overly strict near-identical OHLC check',
        no_trade_results_used_to_select_price_tolerance=True)
    marker=ROOT/'qualification-policy.json'
    if marker.exists() and v2.study.read(marker)!=policy:raise ValueError('Price qualification changed')
    atomic_json(marker,policy)
    v2.ROOT=ROOT
    v2.verify_overlap=qualify_overlap
    v2.main()


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error=str(exc),phase='price_repair_v3',observed_at=datetime.now(UTC).isoformat())
        atomic_json(ROOT/'failure.json',failure);atomic_json(v2.ORIGINAL/'progress.json',failure)
        raise
