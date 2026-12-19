"""Complete the same two research cases using the dated TOELY/TELWY transition.

The downloaded daily successor observations share the frozen predecessor's
split-adjusted scale (checked over eleven overlapping sessions). They serve
valuation/exits only; no training input, score or entry selection is changed.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys

import numpy as np
import pandas as pd

from scripts.research import resume_q051_window60_cuk_20261129 as prior
from scripts.research import us_q051_window60_20261129 as study
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

EFFECTIVE=pd.Timestamp('2026-09-17')
NOTICE='https://www.tel.com/news/ir/2026/b4np7600000000ii-att/20260917_001_e.pdf'
RAW=study.ROOT/'recovery-telwy/yahoo-chart.json'
PRIOR_READER=prior.corrected_reader
PRIOR_PRICES=prior.successor_prices


def observations():
    result=json.loads(RAW.read_text())['chart']['result'][0]
    if result['meta']['symbol']!='TELWY' or result['meta']['currency']!='USD':
        raise ValueError('Unqualified successor symbol/currency')
    frame=pd.DataFrame(result['indicators']['quote'][0])
    frame.index=pd.to_datetime(result['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
    if frame.index.duplicated().any() or not np.isfinite(frame).all().all():
        raise ValueError('Incomplete successor observations')
    if not (frame.volume.gt(0)&frame.low.le(frame[['open','close']].min(axis=1))&frame.high.ge(frame[['open','close']].max(axis=1))).all():
        raise ValueError('Invalid successor OHLCV')
    return frame


def corrected_reader(original):
    reader=PRIOR_READER(original)
    frame=observations()
    def read(path,*args,**kwargs):
        result=reader(path,*args,**kwargs)
        p=Path(path)
        if p.parent==study.ROOT/'inputs' and p.stem in ('open','high','low','close','volume'):
            result=result.copy();after=result.index>=EFFECTIVE
            values=frame[p.stem].reindex(result.index[after])
            if values.isna().any():raise ValueError('Unqualified successor date')
            result.loc[after,'TOELY']=values.to_numpy()
        return result
    return read


def successor_prices(base):
    class Prices(PRIOR_PRICES(base)):
        def day(self,day):
            groups=super().day(day)
            if pd.Timestamp(day)>=EFFECTIVE:
                groups.pop('TOELY',None)
            return groups
    return Prices


def qualify():
    frame=observations();checks=[]
    for field in ['open','high','low','close']:
        old=pd.read_parquet(study.ROOT/'inputs'/(field+'.parquet')).TOELY
        overlap=old.reindex(frame.index[frame.index<EFFECTIVE]).dropna()
        if len(overlap)!=11 or not np.allclose(overlap,frame[field].reindex(overlap.index),rtol=0,atol=.001):
            raise ValueError('Successor adjustment scale differs from frozen predecessor')
        checks.append(dict(field=field,overlap=len(overlap),maximum_difference=float(abs(overlap-frame[field].reindex(overlap.index)).max())))
    for name in study.CASES:
        signals=pd.read_parquet(study.ROOT/'inputs'/f'signals-{name}.parquet')
        if not signals[signals.symbol.eq('TOELY')&signals.trade_date.ge(EFFECTIVE)].empty:
            raise ValueError('No new predecessor entries after transition')
    return checks


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--case',choices=list(study.CASES));a=parser.parse_args()
    checks=qualify()
    prior.corrected_reader=corrected_reader;prior.successor_prices=successor_prices
    root=study.ROOT
    if a.case:
        prior.case(a.case)
        folder=root/'cases'/a.case
        for file,datecol,identity in [('events.csv','time','execution_symbol'),('trades.csv','exit_date','exit_execution_symbol')]:
            path=folder/'result'/file;frame=pd.read_csv(path)
            mask=frame.symbol.eq('TOELY')&pd.to_datetime(frame[datecol],utc=True).dt.tz_localize(None).ge(EFFECTIVE)
            frame.loc[mask,identity]='TELWY';frame.to_csv(path,index=False)
        for path in [folder/'protocol.json',folder/'result/report.json']:
            atomic_json(path,{**study.read(path),'provider_calls':1,'successor_daily_recovery':dict(
                predecessor='TOELY',successor='TELWY',effective='2026-09-17',ratio=1.,
                price_basis='Same split-adjusted scale as frozen EODHD, eleven overlapping sessions checked',
                source=NOTICE,prices='Yahoo chart',prices_sha256=digest(RAW),adjusted_daily_fallback=True,
                conversion_delay_fees_not_simulated=True)})
        return
    receipt=root/'telwy-transition-amendment.json'
    record=dict(status='RUNNING',source=NOTICE,effective='2026-09-17',predecessor='TOELY',successor='TELWY',ratio=1.,
        prices_sha256=digest(RAW),source_sha256=digest(Path(__file__)),checks=checks,provider_successful_downloads=1,
        training_inputs_changed=False,signals_changed=False,original_frozen_prices_changed=False,
        adjustment_basis='Retain existing split-adjusted OHLC units; no artificial 5x jump',
        started_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(receipt,record);active=[]
    atomic_json(root/'progress.json',dict(status='REPLAYING_AFTER_TELWY_TRANSITION',completed_training_chunks=432,completed_anti_years=6))
    try:
        for name in study.CASES:
            stream=(root/'logs'/f'replay-telwy-{name}.log').open('ab')
            p=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','scripts.research.resume_q051_window60_telwy_20261129','--case',name],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((name,p,stream))
        for name,p,stream in active:
            code=p.wait();stream.close()
            if code:raise ValueError('Transition replay failed: '+name)
        study.finish()
        from scripts.research.audit_q051_window60_20261129 import audit
        audit()
        atomic_json(receipt,{**record,'status':'COMPLETED'})
        notes=('\n\nReprises de données : CUK→CCL au 7 mai 2026 (1:1), TOELY→TELWY au 17 septembre 2026 '
            '(1:1, mêmes unités de cours ajustés ; 11 séances communes vérifiées). Un téléchargement Yahoo figé pour TELWY. '
            'Identifiants de campagnes conservés ; conversion économique sans délai ni frais de dépositaire, '
            'et sans agrégation des plafonds par ticker successeur. Aucun cours brut fabriqué, aucun modèle ni signal modifié.\n')
        for path in [root/'results.md',Path('doc/ml/q051_window60_20261129.md')]:
            with path.open('a',encoding='utf-8') as stream:stream.write(notes)
    except BaseException as exc:
        atomic_json(receipt,{**record,'status':'FAILED','error':str(exc)})
        atomic_json(root/'progress.json',dict(status='FAILED',error=str(exc)));raise


if __name__=='__main__':main()
