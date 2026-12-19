"""Isolated replays using corrected split-adjusted prices and frozen annual signals."""
from dataclasses import replace, asdict
from pathlib import Path
from unittest.mock import patch
import sys
import requests
import pandas as pd
import numpy as np
from scripts.research import us_q051_price_repair_20261129 as archive
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest

ROOT = Path('artifacts/research/us_b_qualification/20261212-v1')
CASES = {'B': ('B',4000,20), 'V': ('VOL20_TOP10',4000,20),
         'B25': ('B',1000,5), 'V75': ('VOL20_TOP10',3000,15),
         'B50': ('B',2000,10), 'V50': ('VOL20_TOP10',2000,10)}
for method in ('RAW','MONO','QUAL','POOL','VOL25','BAND'):
    CASES[method] = ('B',4000,20)


def run(case, *, signal_file=None, output_folder=None):
    from backtesting.simulator import BacktestEngine
    from backtesting.winner_campaign_replay import metrics
    from backtesting.winner_portfolio_budget import replay_protections
    from backtesting.risk_overlay import RegimeFilterConfig
    from backtesting.isolation import ReadOnlyReplay
    from common.config_loader import replay_market_registry
    source, capital, slots = CASES[case]
    path = ROOT / case if output_folder is None else Path(output_folder)
    path.mkdir(exist_ok=True, parents=True)
    data = archive.ROOT / 'inputs'
    spec = archive.read(archive.ROOT/'protocol.json')
    # The driver has evolved since the November replay. Verify all market and engine inputs.
    archive.verify({p:h for p,h in spec['files'].items() if Path(p).resolve()!=Path(archive.__file__).resolve()})
    config = archive.witness.configuration()
    config.initial_equity = capital
    config.max_positions = slots
    config.risk_config = replace(config.risk_config, account_equity=capital, max_positions=slots, max_long_positions=slots)
    config.exec_config = replace(config.exec_config, simulated_account_equity=capital)
    protected = source == 'VOL20_TOP10'
    if protected:
        config.risk_overlay.regime_filter = RegimeFilterConfig(enabled=True, sma_window=200, bear_threshold=-.02)
    signals = data/f'signals-{source}.parquet'
    if case in ('RAW','MONO','QUAL','POOL'):
        signals = ROOT/f'{case}.parquet'
    if signal_file is not None:
        if output_folder is None or case!='B':
            raise ValueError('Alternative signals require a separate B research folder')
        signals = Path(signal_file)
    target = .25 if case in ('VOL25','BAND') else .2 if protected else None
    atomic_json(path/'protocol.json',dict(config=asdict(config), signal_hash=digest(signals),
                target=target, upper=.30 if case=='BAND' else None, rule='J close, open J+1, floor retained',
                driver=digest(Path(archive.__file__)), inputs=digest(archive.ROOT/'protocol.json')))
    def tick(done,total,day):
        if done%10==0 or done==total:
            atomic_json(path/'progress.json',dict(done=done,total=total,date=str(day)))
    prices = {k:pd.read_parquet(data/f'{k}.parquet') for k in ('open','close','high','low','volume')}
    policy,gate = replay_protections(prices['close'],daily_entry=True,target=target, regime=protected)
    from contextlib import nullcontext
    journal, hook = [], nullcontext()
    if target==.25:
        from scripts.research.us_b_corridor_20261212 import controller
        hook = patch('backtesting.winner_global_liquidation.GlobalLiquidation',
                     controller(policy.returns, case=='BAND', journal))
    registry = archive.witness.shared.restore_registry(archive.BASE)
    from scripts.research.b_targeted_protection_20261210 import fast_deadline_runtime
    import backtesting.winner_intraday as native
    with (ReadOnlyReplay(path).install(), replay_market_registry(registry), hook,
          patch.object(requests.Session,'request',archive.no_http),
          patch.object(native,'WinnerCampaignRuntime',fast_deadline_runtime(native.WinnerCampaignRuntime))):
        result = BacktestEngine(config).run(open_df=prices.pop('open'), **prices, signals_df=pd.read_parquet(signals),
            sector_map=pd.read_parquet(data/'sectors.parquet').set_index('symbol').sector.to_dict(),
            intraday_source=archive.Tape(source), winner_research_assumptions=True,
            winner_progress=tick, winner_corporate_actions=pd.read_parquet(data/'actions.parquet').to_dict('records'),
            winner_selection_source=gate, winner_entry_risk_policy=policy)
        report = metrics(result,capital)
        curve = result.intraday_equity_curve
        trades = result.closed_trades_df
        events = result.trade_events_df
        curve.to_parquet(path/'curve.parquet',index=False)
        result.equity_curve.rename('equity').to_csv(path/'daily.csv')
        trades.to_csv(path/'trades.csv',index=False)
        events.to_csv(path/'events.csv',index=False)
        atomic_json(path/'report.json',report)
        if journal:
            atomic_json(path/'risk-decisions.json',dict(rows=journal))
    if not np.allclose((trades.exit_price-trades.entry_price)*trades.quantity-trades.entry_fees-trades.exit_fees+trades.dividends,trades.pnl):
        raise ValueError('PnL reconciliation')
    fills = events[events.event.isin(['BUY_FILL','SELL_FILL'])]
    if not np.isclose(fills.costs.sum(), report['costs'],atol=1e-6,rtol=0):
        raise ValueError('Costs')
    amounts = fills.quantity.where(fills.event.eq('BUY_FILL'), -fills.quantity)
    holdings = amounts.groupby(fills.symbol).cumsum()
    counts = ((holdings>0).astype(int)-((holdings-amounts)>0).astype(int)).cumsum()
    if holdings.min()<0:
        raise ValueError('Sale exceeds holding')
    if counts.max()>slots or counts.min()<0:
        raise ValueError('Position quota')
    if case in ('B','V') and signal_file is None:
        ref = archive.ROOT/'cases'/source/'result'
        pd.testing.assert_frame_equal(pd.read_parquet(ref/'equity-5m.parquet'),curve.reset_index(drop=True))
        pd.testing.assert_frame_equal(pd.read_csv(ref/'trades.csv'),pd.read_csv(path/'trades.csv'))
    atomic_json(path/'validated.json',dict(case=case,max_positions=int(counts.max()),status='PASS'))
    print(case, report['final_equity'], report['max_drawdown_pct'],flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        run(name)
