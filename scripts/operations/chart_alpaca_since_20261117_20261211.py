"""Read-only daily-close account curves, aligned to the frozen return audit."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.operations import audit_alpaca_since_20261117_20261211 as audit
from scripts.operations import audit_alpaca_last10_sessions_20261205 as prior

SOURCE=Path('artifacts/operations/alpaca_since_20261117/20261211T004206Z/report.json')


def collect(item,sessions):
    account=prior.AccountRegistry.get().resolve(item['account_id'])
    client=audit.client_for(account)
    closes=[prior.closing_value(client,s) for s in sessions]
    for row in closes:
        if datetime.fromisoformat(row['selected']['utc'])!=prior.closes_at(row['session']):
            raise ValueError('Exact official-close valuation unavailable')
    if not np.isclose(float(closes[-1]['selected']['equity']),float(item['final_equity_usd']),atol=.005,rtol=0):
        raise ValueError('Latest close differs from frozen performance audit')
    points={pd.Timestamp(item['starting_open']['utc']):float(item['initial_equity_usd'])}
    points.update({pd.Timestamp(r['selected']['utc']):float(r['selected']['equity']) for r in closes})
    return item['account_id'],points,closes


def main():
    os.environ.pop('SSLKEYLOGFILE',None);prior.transport._MAX_RETRIES=1
    source=json.loads(SOURCE.read_text(encoding='utf-8'));folder=SOURCE.parent/'chart';folder.mkdir(exist_ok=True)
    for a in source['accounts']:
        if a['external_flows']!=0:raise ValueError('Flows need a return index before charting')
    c=audit.client_for(prior.AccountRegistry.get().resolve('default'))
    sessions=c._request('GET','/v2/calendar',params=dict(start=source['start'],end=source['final_session']['date']))
    if [s['date'] for s in sessions]!=source['accounts'][0]['sessions']:raise ValueError('Calendar differs from original audit')
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(lambda item:collect(item,sessions),source['accounts']))
    raw={name:dict(points=points,closes=closes) for name,points,closes in rows}
    (folder/'daily-close-evidence.json').write_text(json.dumps({
        name:dict(closes=r['closes']) for name,r in raw.items()},ensure_ascii=False,indent=2),encoding='utf-8')
    frame=pd.DataFrame({name:pd.Series(points) for name,points,_ in rows}).sort_index()
    normal=frame.div(frame.iloc[0]).mul(100)
    bars=source['benchmark']['raw_bars']['bars']['SPY']
    byday={datetime.fromisoformat(b['t'].replace('Z','+00:00')).astimezone(prior.NY).date().isoformat():b for b in bars}
    benchmark={normal.index[0]:100.}
    for s in sessions:
        benchmark[pd.Timestamp(prior.closes_at(s))]=100*float(byday[s['date']]['c'])/source['benchmark']['initial_price']
    normal['SPY']=pd.Series(benchmark).reindex(normal.index)
    if normal.isna().any().any():raise ValueError('Curve has missing daily closing marks')
    expected={a['account_id']:float(a['return_pct']) for a in source['accounts']}
    expected['SPY']=float(source['benchmark']['return_pct'])
    for name,pct in expected.items():
        if not np.isclose(normal[name].iloc[-1]-100,pct,atol=1e-8,rtol=0):raise ValueError('Endpoint mismatch '+name)
    frame.to_csv(folder/'account-equity-usd.csv');normal.to_csv(folder/'comparison-base100.csv')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
    fig,ax=plt.subplots(figsize=(13.5,7.3),facecolor='#f6f8fc');ax.set_facecolor('white')
    colors={'default':'#2563eb','test1':'#0d9488','test2':'#a855f7','SPY':'#e18412'}
    labels={'default':'Compte défaut','test1':'Compte test1','test2':'Compte test2','SPY':'SPY'}
    for key in ['default','test1','test2','SPY']:
        pct=expected[key];label=f'{labels[key]} : {pct:+.2f} %'.replace('.',',')
        ax.plot(normal.index,normal[key],color=colors[key],linewidth=2.3 if key!='SPY' else 2.7,
            marker='o',markersize=3.5,label=label)
        ax.annotate(f'{pct:+.2f} %'.replace('.',','),xy=(normal.index[-1],normal[key].iloc[-1]),
            xytext=(12,0),textcoords='offset points',va='center',color=colors[key],fontweight='bold',fontsize=12)
    ax.axhline(100,color='#94a3b8',linestyle='--',linewidth=1)
    ax.set_ylabel('Valeur relative — base 100 au départ')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value,pos:f'{value:.0f}'))
    ax.set_xlim(normal.index[0]-pd.Timedelta(hours=15),normal.index[-1]+pd.Timedelta(days=2.7))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=6,maxticks=9))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m',tz=prior.NY))
    ax.grid(alpha=.22);ax.spines[['top','right']].set_visible(False)
    ax.legend(loc='lower left',framealpha=.95,fontsize=10)
    fig.suptitle('Évolution des trois comptes Alpaca et de SPY',x=.08,ha='left',y=.975,fontweight='bold',fontsize=20)
    fig.text(.08,.91,'17 novembre 2026 à l’ouverture → 10 décembre 2026 à la clôture · 17 séances',fontsize=12,color='#475569')
    fig.text(.08,.055,'Comptes : cash + positions aux clôtures, gains/pertes réalisés et latents, frais comptabilisés inclus.',fontsize=10,color='#475569')
    fig.text(.08,.027,'SPY : cours SIP, hors dividendes et frais. Aucun dépôt/retrait sur la période. Données Alpaca en lecture seule.',fontsize=9.7,color='#475569')
    fig.subplots_adjust(left=.08,right=.95,top=.86,bottom=.14)
    fig.savefig(folder/'comparison.png',dpi=160);fig.savefig(folder/'comparison.svg');plt.close(fig)
    (folder/'validation.json').write_text(json.dumps(dict(status='PASS',daily_sessions=len(sessions),
        exact_official_close_snapshots=True,endpoints_match_audit=True,external_flows=0,
        broker_mutations=0,SQL_writes=0,source=str(SOURCE)),indent=2),encoding='utf-8')
    print(normal.iloc[-1].to_string());print('CHART',folder/'comparison.png')


if __name__=='__main__':main()
