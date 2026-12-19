"""Matched TOP10 ablation: keep SPY regime, remove only the Vol20 budget."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import json
import shutil
from unittest.mock import patch

import pandas as pd

from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

SOURCE=replay.ROOT
ROOT=Path('artifacts/research/us_q051_regime_only/20261129-v1')
INTERNAL_CASE='VOL20_TOP10'


def without_vol20(native,receipts):
    def build(close,**kwargs):
        if kwargs.get('target')!=.20 or kwargs.get('regime') is not True or kwargs.get('daily_entry') is not True:
            raise ValueError('Expected exact Vol20 + regime daily reference')
        applied={**kwargs,'target':None}
        budget,gate=native(close,**applied)
        if budget is not None or gate is None:raise ValueError('Vol20 must be absent; SPY gate retained')
        receipts.append(dict(requested_target=.20,applied_target=None,regime=True,daily_entry=True,
            other_overlay_arguments={k:v for k,v in kwargs.items() if k not in ('target','regime','daily_entry')}))
        return budget,gate
    return build


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files']);return
    if replay.read(SOURCE/'validation.json')['status']!='PASS':raise ValueError('Corrected reference unqualified')
    old=replay.read(SOURCE/'protocol.json');replay.verify(old['files'])
    inputs=ROOT/'inputs';inputs.mkdir(exist_ok=True)
    for name in ['open','high','low','close','volume','sectors','actions']:
        shutil.copyfile(SOURCE/'inputs'/(name+'.parquet'),inputs/(name+'.parquet'))
    name=f'signals-{INTERNAL_CASE}.parquet'
    shutil.copyfile(SOURCE/'inputs'/name,inputs/name)
    shutil.copyfile(SOURCE/'tapes.json',ROOT/'tapes.json')
    sources=dict(old['files'])
    for p in [*inputs.iterdir(),ROOT/'tapes.json',Path(__file__),SOURCE/'validation.json']:
        sources[str(p)]=digest(p)
    atomic_json(ROOT/'protocol.json',{**old,'files':sources,'ablation':'SPY regime retained, portfolio volatility budget disabled',
        'reference_source':str(SOURCE/'cases/VOL20_TOP10'),'vol20_enabled':False,'regime_enabled':True,
        'created_at_utc':datetime.now(timezone.utc).isoformat()})
    atomic_json(ROOT/'progress.json',dict(status='READY',total_sessions=1443))


def finish():
    folder=ROOT/'cases'/INTERNAL_CASE;out=folder/'result';report=replay.read(out/'report.json')
    report.update(case='REGIME_ONLY_TOP10',native_reference_case=INTERNAL_CASE,
        vol20_enabled=False,regime_enabled=True,finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json',report)
    reference=replay.read(SOURCE/'cases/VOL20_TOP10/result/configuration.json')['portfolio']
    actual=replay.read(out/'configuration.json')['portfolio']
    if actual!=reference:raise ValueError('Portfolio differs beyond external volatility hook')
    pd.testing.assert_frame_equal(pd.read_parquet(ROOT/'inputs'/f'signals-{INTERNAL_CASE}.parquet'),
        pd.read_parquet(SOURCE/'inputs'/f'signals-{INTERNAL_CASE}.parquet'))
    with patch.object(replay,'ROOT',ROOT):replay.validate_case(INTERNAL_CASE)
    protocol=replay.read(folder/'protocol.json')
    if not isinstance(protocol.get('reference'),dict) or not isinstance(protocol.get('annual_models'),dict):
        raise ValueError('IHM model metadata missing')
    from ihm.services.backtesting_import import import_continuous_winner
    record=import_continuous_winner(folder,run_id='20261129_q051_regime_only_top10',
        label='Q051 TOP10 — régime SPY seul, sans Vol20 — prix corrigés — 2021–2026',result_subdir='result')
    atomic_json(folder/'ihm.json',dict(run_id=record['run_id']))
    specs=[('VOL20_REGIME',SOURCE/'cases/VOL20_TOP10/result'),
           ('REGIME_ONLY',out),('NO_VOL_NO_REGIME',SOURCE/'cases/Q051_TOP10/result')]
    rows=[];curves=[]
    for case,path in specs:
        r=replay.read(path/'report.json')
        rows.append(dict(case=case,**{k:r[k] for k in ['final_equity','return_pct','max_drawdown_pct','win_pct',
            'closed_lot_trades','average_gross_capital','average_gross_equity_ratio','costs']}))
        curves.append(pd.read_csv(path/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(curves,axis=1).to_csv(ROOT/'capital-curves.csv')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,(ax,dd)=plt.subplots(2,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    labels={'VOL20_REGIME':'Vol20 + régime TOP10','REGIME_ONLY':'Régime SPY seul TOP10',
        'NO_VOL_NO_REGIME':'Témoin TOP10 sans Vol20 ni régime'}
    for row,curve in zip(rows,curves):
        ax.plot(curve.index,curve,label=labels[row['case']]+f" : {row['return_pct']:+.2f} %")
        dd.plot(curve.index,100*(curve/curve.cummax().clip(lower=4000.)-1))
    ax.set_title('Q051 TOP10 — retirer uniquement le budget Vol20');ax.set_ylabel('Capital ($)');ax.legend(fontsize=9)
    dd.set_ylabel('DD aux clôtures (%)');ax.grid(alpha=.2);dd.grid(alpha=.2)
    fig.text(.07,.01,'2021–1 octobre 2026, 4 000 $ continus, prix corrigés, SL5/open11. Frais inclus ; résultats exploratoires.',fontsize=9)
    fig.tight_layout(rect=(0,.04,1,1));fig.savefig(ROOT/'comparison.png',dpi=140);plt.close(fig)
    lines=['# Q051 TOP10 avec régime SPY sans Vol20','',
        '2021 au 1er octobre 2026 ; 4 000 USD continus, mêmes modèles, signaux et prix corrigés que la référence. '
        'Seul le budget de volatilité du portefeuille est retiré. Le filtre SPY > 98 % de sa moyenne 200 séances '
        'reste appliqué aux nouvelles entrées. Risque 1,25 %, poids 20 %, plafond achats 1×, capacité margin 2×, '
        'position complète, entrée open J+1, SL5 %, aucun TP/trailing/renforcement, sortie open11, sans B4.',
        '', '| Variante | Capital final | Rendement | DD max intraday | Taux gagnant |',
        '| --- | ---: | ---: | ---: | ---: |']
    for row in rows:lines.append(f"| {labels[row['case']]} | {row['final_equity']:.2f} $ | {row['return_pct']:+.2f} % | {row['max_drawdown_pct']:.2f} % | {row['win_pct']:.2f} % |")
    lines+=['','Le DD du graphique est aux clôtures. Les résultats utilisent un univers rétrospectif et une période '
        'déjà étudiée ; prix ajustés, conversions et remplissages simplifiés, couverture 5m partielle. '
        'Les scores sont conservés pour isoler le retrait de Vol20. Aucun changement de production ni ordre broker.']
    content='\n'.join(lines)+'\n';(ROOT/'results.md').write_text(content,encoding='utf-8')
    Path('doc/backtesting/q051_regime_seul_20261129.md').write_text(content,encoding='utf-8')
    atomic_json(ROOT/'validation.json',dict(status='PASS',only_volatility_budget_removed=True,regime_retained=True,
        same_portfolio_configuration=True,same_signals=True,realized_price_checks=True,production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',action='store_true');args=parser.parse_args()
    prepare()
    import backtesting.winner_portfolio_budget as policies
    receipts=[]
    atomic_json(ROOT/'progress.json',dict(status='REPLAYING',case='REGIME_ONLY_TOP10',pilot=args.pilot))
    with patch.object(replay,'ROOT',ROOT),patch.object(policies,'replay_protections',without_vol20(policies.replay_protections,receipts)):
        replay.run_case(INTERNAL_CASE,pilot=args.pilot)
    if not receipts:raise ValueError('Ablation hook never executed')
    atomic_json(ROOT/('pilot-overlay.json' if args.pilot else 'overlay-validation.json'),dict(status='PASS',calls=receipts))
    if not args.pilot:finish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True);atomic_json(ROOT/'progress.json',dict(status='FAILED',error=str(exc)));raise
