"""Verify archived v12 pre-open ballots and score outcomes. No LLM/broker calls."""
from pathlib import Path
from hashlib import sha256
import json
import os
import pandas as pd
import numpy as np
from sqlalchemy import bindparam, text
from common.daily_bar_sources import select_daily_bars
from modelFactory.oracle.build_labels import nyse_sessions

OUT = Path('artifacts/research/us_b_qualification/20261212-v1/gpt')
END = pd.Timestamp('2026-12-11')
COLS = ['llm_probability_up_without_stop','llm_probability_stop_touch','llm_probability_positive_exit']

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def sheets():
    panels = []
    sessions = pd.DatetimeIndex(nyse_sessions(pd.Timestamp('2026-11-01').date(),pd.Timestamp('2027-01-15').date()))
    for path in sorted(Path('artifacts/q051_paper').glob('*/selection.json')):
        folder = path.parent
        meta = read(path)
        details = meta.get('llm_filter') or {}
        if details.get('protocol')!='oracle-long-probabilities-v12' or meta['trade_date']>'2026-12-11':
            continue
        ballot = folder/'selection.parquet'
        if not (meta['status']=='COMPLETED' and read(folder/'seal.json')['report_sha256']==digest(path)
                and digest(ballot)==meta['selection_sha256'] and details['horizon']==10
                and details['contract']['stop_loss_pct']==.05):
            raise ValueError('Unverified cohort')
        day = pd.Timestamp(meta['trade_date'])
        window = sessions[sessions>day][:11]
        opening = window[0].tz_localize('America/New_York')+pd.Timedelta(hours=9,minutes=30)
        approval = read(folder/'human_selection.json')
        if not (pd.Timestamp(meta['cutoff'])<=pd.Timestamp(approval['approved_at'])<opening
                and approval['report_sha256']==digest(path) and approval['selection_sha256']==digest(ballot)):
            raise ValueError('Late or unverified approval')
        d = pd.read_parquet(ballot)
        a = d.loc[d.selected_before_llm,['date','symbol','long_rank','long_probability','llm_evidence_quality']+COLS].copy()
        if not (len(a)==details['requested']==10 and a.date.eq(day).all()):
            raise ValueError('Candidate set')
        a['entry'] = window[0]
        a['due'] = window[-1]
        a['batch'] = meta['batch_id']
        a['approved'] = a.symbol.isin(approval['selected_symbols'])
        a['B5'] = a.long_rank.le(5)
        a['GPT5'] = a.sort_values([COLS[0],'long_rank','symbol'],ascending=[False,True,True])[COLS[0]].rank(
            ascending=False,method='first').le(5)
        panels.append(a)
    sheet = pd.concat(panels).sort_values(['date','long_rank']).reset_index(drop=True)
    if sheet.duplicated(['date','symbol']).any() or sheet.batch.nunique()!=1:
        raise ValueError('Incompatible slates')
    return sheet,sessions

def fetch(sheet):
    from database.connection import get_sqlalchemy_engine
    engine = get_sqlalchemy_engine()
    if engine.url.database!='alpha_trade':
        raise ValueError('US only')
    q = text('SELECT symbol, date, open, high, low, close, adj_close, volume, is_filled, '
        'instrument_id, data_source, data_adjustment FROM stock_bars_daily WHERE '
        'date BETWEEN :first AND :last AND symbol IN :names ORDER BY symbol,date').bindparams(
            bindparam('names',expanding=True))
    with engine.connect() as c:
        c.exec_driver_sql('SET SESSION TRANSACTION READ ONLY')
        bars = pd.read_sql(q,c,params={'first':sheet.entry.min().date(),'last':END.date(),
            'names':sorted(sheet.symbol.unique())},parse_dates=['date'])
    bars = select_daily_bars(bars)
    bars.to_parquet(OUT/'prices.parquet',index=False)
    return bars

def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    OUT.mkdir(exist_ok=True,parents=True)
    sheet,sessions = sheets()
    sheet.to_csv(OUT/'frozen.csv',index=False)
    bars = pd.read_parquet(OUT/'prices.parquet') if (OUT/'prices.parquet').exists() else fetch(sheet)
    print('Dates, candidates, matured by calendar, last available price:',sheet.date.nunique(),len(sheet),
          sheet.due.le(END).sum(),bars.date.max())
    for idx,t in sheet.iterrows():
        if t.due>END:
            continue
        w = bars.loc[bars.symbol.eq(t.symbol)].set_index('date').reindex(sessions[(sessions>=t.entry)&(sessions<=t.due)])
        if len(w)!=11 or not w.is_filled.eq(0).all() or w.instrument_id.nunique(dropna=False)!=1 or not (
                np.isfinite(w[['open','low']])&(w[['open','low']]>0)).all().all():
            continue
        entry = w.open.iloc[0]
        target = w.open.iloc[-1]
        stops = w.iloc[:10][w.low.iloc[:10]<=.95*entry]
        stop = not stops.empty
        sale = min(.95*entry,stops.open.iloc[0]) if stop else target
        sheet.loc[idx,['up_no_sl','stop','up','net_win','net_pct']] = [
            int(not stop and target>entry),int(stop),int(target>entry),int(sale*.9992>entry*1.0008),
            100*(sale*.9992/(entry*1.0008)-1)]
    sheet.to_csv(OUT/'evaluated.csv',index=False)
    completed = sheet.loc[sheet.groupby('date').net_win.transform('count').eq(10)]
    rows = []
    for method in ['all','B5','GPT5','approved']:
        a = completed if method=='all' else completed[completed[method]]
        row = dict(method=method,signals=len(a),dates=a.date.nunique(),stocks=a.symbol.nunique(),
                   wins=a.net_win.sum(),net_win=a.net_win.mean(),net_pct=a.net_pct.mean())
        for col,event in zip(COLS,['up_no_sl','stop','up']):
            row.update({event:a[event].mean(),'mean_'+event:a[col].mean(),'brier_'+event:((a[col]-a[event])**2).mean()})
        rows.append(row)
    report = pd.DataFrame(rows)
    report.to_csv(OUT/'comparison.csv',index=False)
    print(report.round(4).to_string(index=False))

if __name__=='__main__':
    main()
