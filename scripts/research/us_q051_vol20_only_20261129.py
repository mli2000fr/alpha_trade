"""Matched corrected-price TOP10: Vol20 retained, SPY entry regime disabled."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import json
import shutil
from unittest.mock import patch

import pandas as pd

from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

SOURCE=replay.ROOT
REGIME_ONLY=Path('artifacts/research/us_q051_regime_only/20261129-v1')
ROOT=Path('artifacts/research/us_q051_vol20_only/20261129-v1')
INTERNAL_CASE='Q051_TOP10'


def vol20_without_regime(native,receipts):
    def build(close,**kwargs):
        if kwargs.get('target') is not None or kwargs.get('regime') is not False or kwargs.get('daily_entry') is not True:
            raise ValueError('Expected unchanged daily TOP10 baseline without overlays')
        budget,gate=native(close,**{**kwargs,'target':.20})
        if budget is None or gate is not None:raise ValueError('Vol20 required; SPY gate must be absent')
        receipts.append(dict(applied_target=.20,regime=False,daily_entry=True,
            other_overlay_arguments={k:v for k,v in kwargs.items() if k not in ('target','regime','daily_entry')}))
        return budget,gate
    return build


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files']);return
    if replay.read(SOURCE/'validation.json')['status']!='PASS':raise ValueError('Corrected reference invalid')
    old=replay.read(SOURCE/'protocol.json');replay.verify(old['files'])
    inputs=ROOT/'inputs';inputs.mkdir(exist_ok=True)
    for name in ['open','high','low','close','volume','sectors','actions']:
        shutil.copyfile(SOURCE/'inputs'/(name+'.parquet'),inputs/(name+'.parquet'))
    name=f'signals-{INTERNAL_CASE}.parquet';shutil.copyfile(SOURCE/'inputs'/name,inputs/name)
    pd.testing.assert_frame_equal(pd.read_parquet(inputs/name),pd.read_parquet(SOURCE/'inputs/signals-VOL20_TOP10.parquet'))
    shutil.copyfile(SOURCE/'tapes.json',ROOT/'tapes.json')
    sources=dict(old['files'])
    for path in [*inputs.iterdir(),ROOT/'tapes.json',Path(__file__),SOURCE/'validation.json']:sources[str(path)]=digest(path)
    atomic_json(ROOT/'protocol.json',{**old,'files':sources,'ablation':'Retain portfolio Vol20; disable only SPY entry regime',
        'vol20_enabled':True,'regime_enabled':False,'created_at_utc':datetime.now(timezone.utc).isoformat()})


def finish():
    folder=ROOT/'cases'/INTERNAL_CASE;out=folder/'result';report=replay.read(out/'report.json')
    report.update(case='VOL20_ONLY_TOP10',vol20_enabled=True,regime_enabled=False)
    report.setdefault('finished_at_utc',datetime.now(timezone.utc).isoformat());atomic_json(out/'report.json',report)
    expected=deepcopy(replay.read(SOURCE/'cases/VOL20_TOP10/result/configuration.json')['portfolio'])
    expected['risk_overlay']['regime_filter']['enabled']=False
    if replay.read(out/'configuration.json')['portfolio']!=expected:raise ValueError('Unexpected portfolio configuration change')
    if not (out/'portfolio-risk-decisions.csv').exists() or (out/'regime-decisions.csv').exists():
        raise ValueError('Incorrect active overlay evidence')
    with patch.object(replay,'ROOT',ROOT):replay.validate_case(INTERNAL_CASE)
    protocol=replay.read(folder/'protocol.json')
    if not isinstance(protocol.get('reference'),dict) or not isinstance(protocol.get('annual_models'),dict):
        raise ValueError('IHM model metadata missing')
    from ihm.services.backtesting_import import import_continuous_winner
    record=import_continuous_winner(folder,run_id='20261129_q051_vol20_only_top10',
        label='Q051 TOP10 — Vol20 seul, sans régime SPY — prix corrigés — 2021–2026',result_subdir='result')
    atomic_json(folder/'ihm.json',dict(run_id=record['run_id']))
    specs=[('VOL20_REGIME',SOURCE/'cases/VOL20_TOP10/result'),('VOL20_ONLY',out),
        ('REGIME_ONLY',REGIME_ONLY/'cases/VOL20_TOP10/result'),('NO_VOL_NO_REGIME',SOURCE/'cases/Q051_TOP10/result')]
    labels=dict(VOL20_REGIME='Vol20 + régime TOP10',VOL20_ONLY='Vol20 seul TOP10',
        REGIME_ONLY='Régime seul TOP10',NO_VOL_NO_REGIME='Sans Vol20 ni régime TOP10')
    rows=[];curves=[]
    for case,path in specs:
        r=replay.read(path/'report.json')
        rows.append(dict(case=case,**{k:r[k] for k in ['final_equity','return_pct','max_drawdown_pct','win_pct',
            'closed_lot_trades','average_gross_capital','average_gross_equity_ratio','costs']}))
        curves.append(pd.read_csv(path/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False);pd.concat(curves,axis=1).to_csv(ROOT/'capital-curves.csv')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,(ax,dd)=plt.subplots(2,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    for row,curve in zip(rows,curves):
        ax.plot(curve.index,curve,label=labels[row['case']]+f" : {row['return_pct']:+.2f} %")
        dd.plot(curve.index,100*(curve/curve.cummax().clip(lower=4000.)-1))
    ax.set_title('Q051 TOP10 — effets séparés de Vol20 et du régime SPY');ax.set_ylabel('Capital ($)');ax.legend(fontsize=9)
    dd.set_ylabel('DD aux clôtures (%)');ax.grid(alpha=.2);dd.grid(alpha=.2)
    fig.text(.07,.01,'2021–1 octobre 2026, 4 000 $ continus, prix corrigés, SL5/open11. Frais inclus ; résultats exploratoires.',fontsize=9)
    fig.tight_layout(rect=(0,.04,1,1));fig.savefig(ROOT/'comparison.png',dpi=140);plt.close(fig)
    lines=['# Q051 TOP10 avec Vol20 sans régime SPY','',
        '2021 au 1er octobre 2026, 4 000 USD continus, mêmes modèles, signaux, prix corrigés et règles du portefeuille. '
        'Le budget de volatilité 20 % est conservé ; seul le filtre d’entrée SPY est désactivé. '
        'Risque 1,25 %, poids 20 %, plafond des achats 1×, capacité margin 2×, position complète, '
        'entrée open J+1, SL5 %, aucun TP/trailing/renforcement, sortie open11, sans B4.',
        '', '| Variante | Capital final | Rendement | DD max intraday | Gagnants |',
        '| --- | ---: | ---: | ---: | ---: |']
    for r in rows:lines.append(f"| {labels[r['case']]} | {r['final_equity']:.2f} $ | {r['return_pct']:+.2f} % | {r['max_drawdown_pct']:.2f} % | {r['win_pct']:.2f} % |")
    lines+=['','Le DD du graphique est aux clôtures. Univers rétrospectif, période déjà étudiée, scores conservés, '
        'prix ajustés, conversions et remplissages simplifiés, couverture 5m partielle. Aucun changement de production ni ordre broker.']
    content='\n'.join(lines)+'\n';(ROOT/'results.md').write_text(content,encoding='utf-8')
    Path('doc/backtesting/q051_vol20_seul_20261129.md').write_text(content,encoding='utf-8')
    marker='<!-- Q051_VOL20_ONLY_CORRECTED_20261129 -->';p=Path('doc/ml/experiences_done.md')
    if marker not in p.read_text(encoding='utf-8'):
        with p.open('a',encoding='utf-8') as stream:stream.write('\n'+marker+'\n\n'+content)
    atomic_json(ROOT/'validation.json',dict(status='PASS',only_SPY_regime_removed=True,vol20_retained=True,
        only_configuration_difference='risk_overlay.regime_filter.enabled',same_signals=True,realized_prices_checked=True,production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',action='store_true');a=parser.parse_args()
    if (ROOT/'progress.json').exists() and replay.read(ROOT/'progress.json').get('status')=='COMPLETED_EXPLORATORY':
        print(json.dumps(replay.read(ROOT/'progress.json'),ensure_ascii=False));return
    prepare();import backtesting.winner_portfolio_budget as policies
    receipts=[]
    atomic_json(ROOT/'progress.json',dict(status='REPLAYING',case='VOL20_ONLY_TOP10',pilot=a.pilot))
    with patch.object(replay,'ROOT',ROOT),patch.object(policies,'replay_protections',vol20_without_regime(policies.replay_protections,receipts)):
        replay.run_case(INTERNAL_CASE,pilot=a.pilot)
    evidence=ROOT/('pilot-overlay.json' if a.pilot else 'overlay-validation.json')
    if receipts:atomic_json(evidence,dict(status='PASS',calls=receipts))
    elif not evidence.exists() or replay.read(evidence)['status']!='PASS':raise ValueError('Missing overlay evidence')
    if not a.pilot:finish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True);atomic_json(ROOT/'progress.json',dict(status='FAILED',error=str(exc)));raise
