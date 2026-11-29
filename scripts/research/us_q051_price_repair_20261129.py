"""Matched research replays on coherent daily prices, then atomic UI publication.

Original archives/models/signals remain unchanged. No SQL/provider/broker calls.
Eight comparison strategies and the two already-authorized window60 cases.
"""
import argparse
from contextlib import ExitStack
from dataclasses import asdict
from datetime import datetime,timezone
from functools import lru_cache
from pathlib import Path
import json
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd
import requests

from scripts.research import us_q051_decline_rebound_20261126 as witness
from scripts.research import us_q051_entry_ceiling_20261127 as ceiling
from scripts.research.audit_q051_comparison_realism_20261129 import CASES as ARCHIVES
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_q051_price_repair/20261129-v1')
DAILY=Path('artifacts/research/us_q051_feature_groups/20261116-lot1/inputs')
WINDOW=Path('artifacts/research/us_q051_window60/20261129-v2')
BASE=witness.shared.ROOT
FEATURE=DAILY.parent
ANTI=Path('artifacts/research/us_q051_b_early_sl/20261116-v1')
TAPE_BASE=[BASE/'inputs/base/intraday',BASE/'inputs/extra-intraday',witness.EXT/'inputs/intraday']
SIGNALS={
 'Q051_TOP5':BASE/'inputs/signals-Q051_050.parquet',
 'VOL20_TOP5':BASE/'inputs/signals-Q051_050.parquet',
 'Q051_TOP10':witness.classic.SELECTION/'inputs/signals-TOP10_SCORE050.parquet',
 'VOL20_TOP10':witness.classic.SELECTION/'inputs/signals-TOP10_SCORE050.parquet',
 'B_CONTROL':FEATURE/'variants/T0/signals.parquet',
 'B':FEATURE/'variants/B/signals.parquet',
 'B_ANTI':ANTI/'variants/SL10/signals.parquet',
 'CEILING_WAIT2':witness.classic.SELECTION/'inputs/signals-TOP10_SCORE050.parquet',
 'LONG60':WINDOW/'inputs/signals-LONG60.parquet',
 'LONG60_ANTI60':WINDOW/'inputs/signals-LONG60_ANTI60.parquet'}
LABELS={k:v[0] for k,v in ARCHIVES.items()}|{
 'LONG60':'LONG fenêtre J-60..J','LONG60_ANTI60':'LONG et anti-SL fenêtre J-60..J'}
UI_LABELS=['Q051 témoin — TOP5','Volatilité 20 % + régime — TOP5',
 'Volatilité 20 % + régime — TOP10','Q051 témoin — TOP10',
 'Témoin B — 24 variables, mêmes Oracle','B seul — 29 variables, TOP10',
 'B + anti-SL témoin — TOP10','Q051 témoin TOP10 — plafond, attente deux séances']
UI_CASES=['Q051_TOP5','VOL20_TOP5','VOL20_TOP10','Q051_TOP10','B_CONTROL','B','B_ANTI','CEILING_WAIT2']


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def verify(files):
    for path,sha in files.items():
        if digest(path)!=sha:raise ValueError('Changed frozen input: '+path)


def no_http(*a,**kw):raise ValueError('No network in corrected Q051 replay')


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True);inputs=ROOT/'inputs';inputs.mkdir(exist_ok=True)
    if (ROOT/'protocol.json').exists():
        verify(read(ROOT/'protocol.json')['files']);return
    from scripts.research.resume_q051_window60_telwy_20261129 import observations,qualify
    qualify();successor=observations();changes=[]
    canonical={f:pd.read_parquet(DAILY/(f+'.parquet')) for f in ['open','high','low','close','volume']}
    old={f:pd.read_parquet(witness.ROOT/'inputs'/(f+'.parquet')) for f in canonical}
    for field,frame in canonical.items():
        if frame.index.has_duplicates or frame.columns.has_duplicates or not frame.index.equals(old[field].index):
            raise ValueError('Ambiguous canonical price calendar')
        compare=old[field].reindex_like(frame)
        mask=frame.notna()&compare.notna()&~np.isclose(frame,compare,rtol=1e-8,atol=.00001)
        for column in frame.columns[mask.any()]:
            changes.append(dict(field=field,symbol=column,changed_cells=int(mask[column].sum())))
        # Economic continuation, fixed 1:1 units; no cash profit or share sale.
        frame=frame.copy();after=frame.index>=pd.Timestamp('2026-05-07')
        frame.loc[after,'CUK']=frame.loc[after,'CCL']
        after=frame.index>=pd.Timestamp('2026-09-17')
        values=successor[field].reindex(frame.index[after])
        if values.isna().any():raise ValueError('Successor daily observation missing')
        frame.loc[after,'TOELY']=values.to_numpy()
        canonical[field]=frame
        frame.to_parquet(inputs/(field+'.parquet'))
    valid=canonical['open'].notna()
    for f in ['high','low','close']:
        if not canonical[f].notna().equals(valid):raise ValueError('Incomplete OHLC candle')
    if ((canonical['low']>canonical['open'])|(canonical['low']>canonical['close'])|
            (canonical['high']<canonical['open'])|(canonical['high']<canonical['close'])).any().any():
        raise ValueError('Invalid canonical OHLC range')
    for name in ['sectors','actions']:
        (inputs/(name+'.parquet')).write_bytes((DAILY/(name+'.parquet')).read_bytes())
    for case,path in SIGNALS.items():
        f=pd.read_parquet(path)
        if f.duplicated(['trade_date','symbol']).any() or set(f.symbol)-set(canonical['open']):
            raise ValueError('Signal identity outside common corrected archive')
        f.to_parquet(inputs/f'signals-{case}.parquet',index=False)
    pd.DataFrame(changes).to_csv(inputs/'daily-changes.csv',index=False)
    sources={str(p):digest(p) for p in [*SIGNALS.values(),*DAILY.glob('*.parquet'),
        WINDOW/'recovery-telwy/yahoo-chart.json',Path(__file__),Path(ceiling.__file__),
        Path('backtesting/winner_intraday.py'),Path('backtesting/winner_daily_entry.py'),
        Path('backtesting/winner_daily_protection.py'),Path('backtesting/winner_portfolio_budget.py')]}
    for p in inputs.iterdir():sources[str(p)]=digest(p)
    # Seal source tapes; each worker checks the files again as it reads them.
    tapes={}
    for directory in [*TAPE_BASE,DAILY/'intraday',ANTI/'inputs/intraday',WINDOW/'inputs/intraday']:
        for p in directory.glob('*.parquet'):tapes[str(p)]=digest(p)
    atomic_json(ROOT/'tapes.json',tapes);sources[str(ROOT/'tapes.json')]=digest(ROOT/'tapes.json')
    atomic_json(ROOT/'protocol.json',dict(start='2021-01-01',end='2026-10-01',initial_equity=4000.,
        files=sources,models_and_scores_unchanged=True,no_refill=True,annual_reset=False,
        canonical_daily=str(DAILY),daily_basis='Coherent frozen split-adjusted research units; not broker raw share-lifecycle parity',
        conversions=[dict(symbol='CUK',successor='CCL',effective='2026-05-07',ratio=1.),
                     dict(symbol='TOELY',successor='TELWY',effective='2026-09-17',ratio=1.)],
        price_qualification='Validate every realized entry/exit against coherent canonical OHLC; no ex-post trade deletion',
        original_archives_unchanged=True,provider_calls=0,SQL_writes=0,broker_orders=0,
        cases=list(SIGNALS),created_at_utc=datetime.now(timezone.utc).isoformat()))
    atomic_json(ROOT/'progress.json',dict(status='READY',completed=0,total=len(SIGNALS)))


class Tape:
    def __init__(self,case):self.case=case;self.hashes=read(ROOT/'tapes.json')

    @lru_cache(maxsize=6)
    def day(self,day):
        directories=list(TAPE_BASE)
        if self.case in ('B_CONTROL','B','B_ANTI'):directories.append(DAILY/'intraday')
        if self.case=='B_ANTI':directories.append(ANTI/'inputs/intraday')
        if self.case.startswith('LONG60'):directories.append(WINDOW/'inputs/intraday')
        groups={}
        for directory in directories:
            path=directory/(str(day)+'.parquet')
            if str(path) not in self.hashes or digest(path)!=self.hashes[str(path)]:raise ValueError('Changed tape: '+str(path))
            frame=pd.read_parquet(path)
            for symbol,g in frame.groupby('symbol') if not frame.empty else []:
                if symbol in groups:raise ValueError('Tape supplement replaces existing symbol')
                groups[symbol]=g
        if pd.Timestamp(day)>=pd.Timestamp('2026-05-07'):
            groups.pop('CUK',None)
            if 'CCL' in groups:groups['CUK']=groups['CCL'].copy().assign(symbol='CUK')
        if pd.Timestamp(day)>=pd.Timestamp('2026-09-17'):groups.pop('TOELY',None)
        return groups

    def __call__(self,day,symbols):
        groups=self.day(day);parts=[groups[s] for s in sorted(symbols) if s in groups]
        return pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()


def run_case(case,pilot=False):
    from backtesting.simulator import BacktestEngine,BacktestResult
    from backtesting.winner_campaign_replay import metrics
    from backtesting.winner_portfolio_budget import replay_protections
    from backtesting.isolation import ReadOnlyReplay
    from common.config_loader import replay_market_registry
    import backtesting.winner_intraday as native
    import backtesting.winner_daily_entry as daily
    plan=read(ROOT/'protocol.json');verify(plan['files'])
    folder=ROOT/('pilot' if pilot else 'cases')/case
    if (folder/'validation.json').exists():return read(folder/'validation.json')
    folder.mkdir(parents=True,exist_ok=True);out=folder/'result';out.mkdir(exist_ok=True)
    cfg=witness.configuration()
    if pilot:cfg.end_date=pd.Timestamp('2021-01-08').date()
    vol=case in ('VOL20_TOP5','VOL20_TOP10')
    if vol:
        from backtesting.risk_overlay import RegimeFilterConfig
        cfg.risk_overlay.regime_filter=RegimeFilterConfig(enabled=True,sma_window=200,bear_threshold=-.02)
    pivots={f:pd.read_parquet(ROOT/'inputs'/(f+'.parquet')) for f in ['open','high','low','close','volume']}
    sectors=pd.read_parquet(ROOT/'inputs/sectors.parquet');actions=pd.read_parquet(ROOT/'inputs/actions.parquet')
    signals=pd.read_parquet(ROOT/'inputs'/f'signals-{case}.parquet');prices=Tape(case);timing=None
    budget,gate=replay_protections(pivots['close'],daily_entry=True,target=.20 if vol else None,regime=vol)
    original=daily.enter_daily_candidates
    if case=='CEILING_WAIT2':
        from common.market_calendar import get_market_calendar
        with replay_market_registry(witness.shared.restore_registry(BASE)):
            cal=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
            sessions=cal.session_dates(pd.to_datetime(signals.trade_date).min().date(),pd.Timestamp('2026-10-10').date())
        panel=ceiling.ceiling_panel(signals,pivots['high'],pivots['low'],pivots['close'])
        signals,_=ceiling.expand_windows(panel,sessions);timing=ceiling.CeilingTiming(pivots['open'],prices)
    original_protocol=read(Path('artifacts/research')/ARCHIVES[case][1]/'protocol.json') if case in ARCHIVES else read(WINDOW/'cases'/case/'protocol.json')
    atomic_json(folder/'protocol.json',{**original_protocol,**plan,'case':case,'reference':original_protocol.get('reference',plan.get('reference',{})),
        'signals_sha256':digest(ROOT/'inputs'/f'signals-{case}.parquet'),'price_repair':True})
    atomic_json(out/'configuration.json',dict(profile=case,portfolio=asdict(cfg)))
    def capped(rows,*args,**kwargs):
        before=len(kwargs['book'].events);result=original(rows,*args,**kwargs)
        by_symbol={r['symbol']:r for r in rows.to_dict('records')}
        for event in kwargs['book'].events[before:]:
            if event.get('event')=='BUY_FILL':
                row=by_symbol[event['symbol']]
                event.update(origin_id=row['origin_id'],origin_signal_date=str(pd.Timestamp(row['origin_signal_date']).date()),
                    entry_ceiling=float(row['ceiling']),wait_session=int(row.get('wait_session',1)))
        return result
    with ExitStack() as stack:
        stack.enter_context(ReadOnlyReplay(folder).install())
        stack.enter_context(replay_market_registry(witness.shared.restore_registry(BASE)))
        stack.enter_context(patch.object(requests.Session,'request',no_http))
        if timing:
            stack.enter_context(patch.object(native,'run_winner_replay',ceiling.adapted_replay()))
            stack.enter_context(patch.object(daily,'enter_daily_candidates',capped))
        def tick(done,total,day):atomic_json(folder/'progress.json',dict(status='REPLAYING',completed=done,total=total,last_date=str(day)))
        result=BacktestEngine(cfg).run(open_df=pivots['open'],close=pivots['close'],high=pivots['high'],low=pivots['low'],volume=pivots['volume'],
            signals_df=signals,sector_map=sectors.set_index('symbol').sector.to_dict(),intraday_source=prices,
            winner_research_assumptions=True,winner_progress=tick,winner_corporate_actions=actions.to_dict('records'),
            winner_selection_source=gate,winner_entry_risk_policy=budget,winner_entry_timing_source=timing)
        result.equity_curve.rename('equity').to_csv(out/'equity-daily.csv');result.intraday_equity_curve.to_parquet(out/'equity-5m.parquet',index=False)
        result.closed_trades_df.to_csv(out/'trades.csv',index=False);result.trade_events_df.to_csv(out/'events.csv',index=False)
        result.drawdown_breaker_df.to_csv(out/'risk-5m.csv',index=False)
        if budget:pd.DataFrame(budget.receipts).to_csv(out/'portfolio-risk-decisions.csv',index=False)
        if gate:pd.DataFrame(gate.receipts).to_csv(out/'regime-decisions.csv',index=False)
        if timing:pd.DataFrame(timing.audit).to_csv(out/'entry-audit.csv',index=False)
        report=metrics(result,4000.);annual=[];opening=4000.
        for year in sorted(set(result.equity_curve.index.year)):
            e=result.equity_curve[result.equity_curve.index.year==year];t=result.closed_trades_df;m=result.intraday_equity_curve
            part=BacktestResult(equity_curve=e,closed_trades_df=t[pd.to_datetime(t.exit_date,utc=True).dt.year.eq(year)],
                intraday_equity_curve=m[pd.to_datetime(m.timestamp,utc=True).dt.year.eq(year)],
                tracker_snapshot={'winner_replay':dict(status=report['status'],full_live_parity=False)})
            annual.append(dict(year=int(year),**metrics(part,opening)));opening=float(e.iloc[-1])
        pd.DataFrame(annual).to_csv(out/'annual-summary.csv',index=False)
        report.update(case=case,price_repair=True,selected_signals=len(signals),models_and_scores_unchanged=True,
            annual_reset=False,model_timing_oos=True,strict_pit=False,full_live_parity=False,
            provider_calls=0,SQL_writes=0,broker_orders=0,production_changes=False,
            share_conversion_basis=plan['conversions'],price_basis=plan['daily_basis'])
        atomic_json(out/'report.json',report)
    validate_case(case,pilot=pilot)
    atomic_json(folder/'progress.json',dict(status='COMPLETED_EXPLORATORY'))
    return report


def validate_case(case,pilot=False):
    from scripts.research.us_q051_feature_groups_replay_20261116 import validate_case as accounting
    folder=ROOT/('pilot' if pilot else 'cases')/case;r=accounting(folder);out=folder/'result'
    trades=pd.read_csv(out/'trades.csv');events=pd.read_csv(out/'events.csv')
    fields={f:pd.read_parquet(ROOT/'inputs'/(f+'.parquet')) for f in ['open','high','low']}
    errors=[]
    for t in trades.itertuples():
        for date,price,kind in [(t.entry_date,t.entry_price,'entry'),(t.exit_date,t.exit_price,'exit')]:
            stamp=pd.Timestamp(date).tz_convert('America/New_York');day=stamp.tz_localize(None).normalize()
            op=fields['open'].at[day,t.symbol];lo=fields['low'].at[day,t.symbol];hi=fields['high'].at[day,t.symbol]
            if not np.isfinite([op,lo,hi]).all() or not lo*.99-.02<=price<=hi*1.01+.02:
                errors.append(dict(symbol=t.symbol,date=str(day.date()),kind=kind,price=price,low=lo,high=hi))
            # Match the engine's declared 1% daily/SIP opening tolerance;
            # reject scale breaks, without claiming identical vendor prints.
            if (stamp.hour,stamp.minute)==(9,30) and abs(price/op-1)>.0100000001:
                errors.append(dict(symbol=t.symbol,date=str(day.date()),kind=kind,price=price,opening=op))
    if errors:
        atomic_json(folder/'price-errors.json',errors);raise ValueError('Realized trade/canonical price mismatch: '+str(errors[:3]))
    fees=events.loc[events.event.isin(['BUY_FILL','SELL_FILL']),'costs'].sum()
    if not np.isclose(fees,r['costs'],rtol=0,atol=1e-6):raise ValueError('Fee reconciliation failed')
    atomic_json(folder/'validation.json',dict(status='PASS',accounting=True,realized_price_scales=True,
        every_realized_trade_checked=True,no_trade_removed=True,trades=len(trades),pilot=pilot,
        source_report_sha256=digest(out/'report.json')))
    return r


def publish():
    from ihm.services.backtesting_import import import_continuous_winner
    rows=[];specs={}
    for case in SIGNALS:
        validate_case(case);folder=ROOT/'cases'/case;out=folder/'result';r=read(out/'report.json')
        rows.append(dict(case=case,label=LABELS[case],**{k:r.get(k) for k in ['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades','average_gross_equity_ratio']}))
        rec=import_continuous_winner(folder,run_id='20261129_q051_price_repair_'+case.lower(),label=LABELS[case]+' — prix corrigés — 2021–2026',result_subdir='result')
        atomic_json(folder/'ihm.json',dict(run_id=rec['run_id']))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    for label,case in zip(UI_LABELS,UI_CASES):
        folder=ROOT/'cases'/case
        specs[label]=dict(case=case,folder=str(folder/'result'),report_sha256=digest(folder/'result/report.json'),
            equity_sha256=digest(folder/'result/equity-daily.csv'),validation=str(folder/'validation.json'),
            qualification='Prix réalisés contrôlés — recherche',
            reserve=('Disponibilité 5m connue ex post ; remplissages simplifiés' if case=='CEILING_WAIT2' else
                     'Modèle supplémentaire ; discordance historique de label à conserver' if case=='B_ANTI' else
                     'Univers rétrospectif ; exécution simplifiée ; couverture 5m partielle'))
    atomic_json(ROOT/'validation.json',dict(status='PASS',cases=list(SIGNALS),models_unchanged=True,
        signals_unchanged_except_corrected_causal_ATR_ceiling=True,strict_pit=False,full_live_parity=False))
    # Written last, atomically: the UI never combines partially completed cases.
    atomic_json(ROOT/'published.json',dict(status='PASS',specifications=specs,validation=str(ROOT/'validation.json'),
        validation_sha256=digest(ROOT/'validation.json'),published_at_utc=datetime.now(timezone.utc).isoformat()))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=len(SIGNALS),total=len(SIGNALS),cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','case','publish','all'],required=True)
    p.add_argument('--case',choices=list(SIGNALS));p.add_argument('--pilot',action='store_true');p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='publish':publish()
    else:
        prepare();pending=[c for c in SIGNALS if not (ROOT/'cases'/c/'validation.json').exists()];active=[];failures=[]
        while pending or active:
            while pending and len(active)<a.workers:
                case=pending.pop(0);(ROOT/'logs').mkdir(exist_ok=True);stream=(ROOT/'logs'/(case+'.log')).open('ab')
                process=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','scripts.research.us_q051_price_repair_20261129','--phase','case','--case',case],
                    stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                active.append((case,process,stream))
            for item in active[:]:
                case,process,stream=item
                if process.poll() is not None:
                    stream.close();active.remove(item)
                    if process.returncode:failures.append(case)
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in active],pending=pending,
                completed=len(list((ROOT/'cases').glob('*/validation.json'))),total=len(SIGNALS),failed=failures))
            if active:time.sleep(5)
        if failures:raise ValueError('Failed cases: '+', '.join(failures))
        publish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True);atomic_json(ROOT/'progress.json',dict(status='FAILED',error=str(exc)));raise
