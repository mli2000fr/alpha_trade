"""Transfer frozen C25/20 policy to B TOP10, plus exact B identity replay.

No training or policy adjustment. B annual models/signals and B intraday
supplements are preserved; Q051 C remains an immutable separate comparator.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research import us_q051_modulated_budget_20261130 as c_study
from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget,market_states
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest


ROOT=Path('artifacts/research/us_b_c_budget/20261130-v1')
SOURCE=replay.ROOT
CASES={'B_CONTROL':'B seul TOP10 — contrôle identique','B_C':'B seul TOP10 + protection C Vol25/20'}
C_REFERENCE=c_study.result_path('C_VOL25_20_RECOVERY')


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files'])
        return
    old=replay.read(SOURCE/'protocol.json');replay.verify(old['files'])
    proof=replay.read(SOURCE/'cases/B/validation.json')
    if proof.get('status')!='PASS' or proof.get('pilot') is not False:
        raise ValueError('B reference not qualified')
    if replay.read(c_study.ROOT/'validation.json').get('status')!='PASS':
        raise ValueError('C policy reference not qualified')
    states_path=c_study.ROOT/'inputs/C_VOL25_20_RECOVERY-states.parquet'
    states=pd.read_parquet(states_path)
    spy=pd.read_parquet(SOURCE/'inputs/close.parquet',columns=['SPY']).SPY
    pd.testing.assert_frame_equal(states,market_states(spy,'C_VOL25_20_RECOVERY'))
    for cut in ['2021-12-31','2022-12-30','2024-12-31','2025-06-30']:
        pd.testing.assert_frame_equal(states.loc[:cut],market_states(spy.loc[:cut],'C_VOL25_20_RECOVERY'))
    if not states.loc['2020-12-31':'2026-09-30'].qualified.all():
        raise ValueError('Missing prior-close market states')
    sources=dict(old['files'])
    for path in [Path(__file__),Path('scripts/research/q051_modulated_budget_20261130.py'),
                 states_path,c_study.ROOT/'validation.json',C_REFERENCE/'report.json',
                 C_REFERENCE/'equity-daily.csv',SOURCE/'cases/B/validation.json',
                 SOURCE/'cases/B/result/report.json',SOURCE/'cases/B/result/configuration.json',
                 SOURCE/'cases/B/result/equity-daily.csv',SOURCE/'cases/B/result/trades.csv',
                 SOURCE/'cases/B/result/events.csv']:
        sources[str(path)]=digest(path)
    for case in CASES:
        folder=ROOT/'variants'/case
        (folder/'inputs').mkdir(parents=True,exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions','signals-B']:
            origin=SOURCE/'inputs'/f'{name}.parquet';target=folder/'inputs'/origin.name
            shutil.copyfile(origin,target);sources[str(target)]=digest(target)
        for origin,target in [(states_path,folder/'inputs/states.parquet'),(SOURCE/'tapes.json',folder/'tapes.json')]:
            shutil.copyfile(origin,target);sources[str(target)]=digest(target)
    old.update(files=sources,cases=CASES,study='B TOP10 with unchanged C25/20 recovery-priority budget',
        initial_equity=4000.,start='2021-01-01',end='2026-10-01',
        reference_family='B29, annual B Oracle models and frozen B TOP10 signals, no anti-SL',
        intraday_source_case='B including original B supplementary tapes',
        transferred_C_policy='25% normal /20% alert,60 prior-session covariance,unchanged C market states',
        activation='2 closes: SPY<98%SMA200 AND return20<0 AND NOT recovery',
        recovery='3 closes: SPY>EMA20 AND return5>0; priority over raw danger',
        decision_at='Close J, effective opening J+1',
        held_positions='Unchanged SL5/open11; no forced liquidation',
        new_training=0,threshold_changes=False,same_B_candidates=True,no_refill=True,
        no_GPT_options_or_anti_SL=True,strict_pit=False,independent_holdout=False,
        production_changes=False,created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',old)
    for case in CASES:atomic_json(ROOT/'variants'/case/'protocol.json',old)
    atomic_json(ROOT/'preflight.json',dict(status='PASS',identical_C_timeline=True,causal_prefix_checks=4,
        B_signal_file_unchanged=True,B_tapes_including_supplements=True))
    atomic_json(ROOT/'progress.json',dict(status='READY',total=2,completed=0))


def run_case(case,pilot=False):
    import backtesting.winner_portfolio_budget as policies
    root=ROOT/'variants'/case
    original=policies.replay_protections;receipts=[]

    def factory(close,**kwargs):
        if kwargs.get('target') is not None or kwargs.get('regime') is not False or kwargs.get('daily_entry') is not True:
            raise ValueError('Unexpected B baseline overlays')
        if case=='B_CONTROL':
            receipts.append(dict(control=True));return original(close,**kwargs)
        states=pd.read_parquet(root/'inputs/states.parquet')
        pd.testing.assert_frame_equal(states,market_states(close.SPY,'C_VOL25_20_RECOVERY'))
        receipts.append(dict(C_policy=True,normal_target=.25,protected_target=.20))
        return ModulatedBudget(close,states),None

    with patch.object(replay,'ROOT',root),patch.object(policies,'replay_protections',factory):
        replay.run_case('B',pilot=pilot)
    folder=root/('pilot' if pilot else 'cases')/'B';out=folder/'result'
    if receipts:atomic_json(out/'overlay-receipt.json',receipts)
    elif not (out/'overlay-receipt.json').exists():raise ValueError('Missing C/control evidence')
    actual=replay.read(out/'configuration.json')['portfolio']
    expected=replay.read(SOURCE/'cases/B/result/configuration.json')['portfolio']
    if pilot:expected['end_date']=actual['end_date']
    if actual!=expected:raise ValueError('B portfolio parameters changed beyond external budget')
    if case=='B_C':
        audit=pd.read_csv(out/'portfolio-risk-decisions.csv')
        states=pd.read_parquet(root/'inputs/states.parquet').reindex(pd.to_datetime(audit.signal_date)).reset_index(drop=True)
        if not np.array_equal(audit.target,states.target) or not np.array_equal(audit.active,states.active):
            raise ValueError('C applied state/target mismatch')
        if (audit.final_quantity>audit.native_quantity).any():raise ValueError('C enlarged native quantity')
        entry_days=pd.to_datetime(audit.time,utc=True).dt.tz_convert('America/New_York').dt.date
        if not (pd.to_datetime(audit.signal_date).dt.date<entry_days).all():raise ValueError('Future C decision')
        used=audit.covariance_end.notna()
        if not (pd.to_datetime(audit.loc[used,'covariance_end'])<=pd.to_datetime(audit.loc[used,'signal_date'])).all():
            raise ValueError('Future covariance')
    elif not pilot:
        for name in ['equity-daily.csv','trades.csv','events.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name),pd.read_csv(SOURCE/'cases/B/result'/name))
    report=replay.read(out/'report.json')
    report.update(research_case=case,label=CASES[case],B_models_and_signals_unchanged=True,
        C_policy_applied=case=='B_C',finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json',report)
    with patch.object(replay,'ROOT',root):replay.validate_case('B',pilot=pilot)
    atomic_json(folder/'transfer-validation.json',dict(status='PASS',case=case,pilot=pilot,
        same_B_configuration=True,same_C_timing_and_targets=case=='B_C',
        native_control_identical=case=='B_CONTROL' and not pilot))


def result_path(case):return ROOT/'variants'/case/'cases/B/result'


def finish():
    replay.verify(replay.read(ROOT/'protocol.json')['files'])
    rows=[];curves=[];annual=[]
    specs=[(c,l,result_path(c)) for c,l in CASES.items()]+[
        ('Q051_C','C sur Q051 TOP10',C_REFERENCE),
        ('Q051_CONTROL','Q051 témoin TOP10',SOURCE/'cases/Q051_TOP10/result')]
    for case,label,out in specs:
        if replay.read(out.parent/'validation.json').get('status')!='PASS':raise ValueError('Invalid arithmetic/price result')
        if case in CASES:
            proof=replay.read(out.parent/'transfer-validation.json')
            if proof.get('status')!='PASS' or proof.get('pilot') is not False:raise ValueError('Invalid transfer result')
        r=replay.read(out/'report.json');e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
        rows.append(dict(case=case,label=label,**{k:r[k] for k in ['final_equity','return_pct','max_drawdown_pct',
            'win_pct','closed_lot_trades','costs','average_gross_capital','average_gross_equity_ratio']},
            closing_dd_pct=float(100*(e/e.cummax().clip(lower=4000.)-1).min())))
        curves.append(e.rename(case));annual.append(pd.read_csv(out/'annual-summary.csv').assign(case=case))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    pd.concat(annual,ignore_index=True).to_csv(ROOT/'annual-comparison.csv',index=False)
    chart=pd.concat(curves,axis=1);chart.to_csv(ROOT/'capital-curves.csv')
    if chart.isna().any().any():raise ValueError('Mismatched calendars')
    from ihm.services.backtesting_import import import_continuous_winner
    for case in CASES:
        folder=result_path(case).parent
        record=import_continuous_winner(folder,run_id='20261130_b_c_budget_'+case.lower(),
            label=CASES[case]+' — 2021–2026 — prix corrigés',result_subdir='result')
        atomic_json(folder/'ihm.json',dict(run_id=record['run_id']))
    plot(chart,rows)
    lines=['# Protection C appliquée à B seul TOP10','',
        '2021 au 1er octobre2026,4000USD continus. Même C que sur Q051 : budget25 % permanent, '
        '20 % en alerte, covariance60séances et priorité à la reprise. Les modèles annuels B, '
        'les signaux TOP10 et leurs compléments intraday sont conservés sans entraînement.', '',
        '| Cas | Capital final | Rendement | DD intraday | Gagnants | Exposition moyenne |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:
        lines.append(f"| {r['label']} | {r['final_equity']:.2f}USD | {r['return_pct']:+.2f}% | {r['max_drawdown_pct']:.2f}% | {r['win_pct']:.2f}% | {100*r['average_gross_equity_ratio']:.2f}% |")
    lines+=['','B témoin est reproduit exactement (capital, trades et événements). '
        'Seul le budget externe change pour B+C ; mêmes SL5/open11, frais8pb/côté, financement6,5 %, '
        'risque1,25 %, poids20 %, plafond achats1× et capacitémargin2×. Aucun filtre GPT, options ou anti-SL. '
        'Les positions détenues ne sont pas liquidées à la bascule.', '',
        'B possède des modèles Oracle annuels différents de ceux de Q051. La comparaison de transfert pertinente '
        'est B+C contre B. Les années ont déjà été étudiées : résultats exploratoires, univers rétrospectif, '
        'intraday partiel, repli OHLC et conversions simplifiées. Aucun changement de production.', '',
        'Archives : `artifacts/research/us_b_c_budget/20261130-v1`. '
        'Règles et sources : `protocol.json`. Résultats annuels : `annual-comparison.csv`. '
        'Courbes capital/DD aux clôtures : `comparison.png`.']
    content='\n'.join(lines)+'\n';(ROOT/'results.md').write_text(content,encoding='utf-8')
    Path('doc/backtesting/b_protection_c_20261130.md').write_text(content,encoding='utf-8')
    doc=Path('doc/ml/experiences_done.md');marker='<!-- B_C_BUDGET_20261130 -->'
    if marker not in doc.read_text(encoding='utf-8'):
        with doc.open('a',encoding='utf-8') as stream:stream.write('\n'+marker+'\n\n'+content)
    atomic_json(ROOT/'validation.json',dict(status='PASS',B_control_identical=True,C_policy_unchanged=True,
        cases=list(CASES),production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=2,total=2,cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def plot(chart,rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(13,9),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    colors=['#d77c20','#138b71','#315ed0','#999999']
    for r,color in zip(rows,colors):
        e=chart[r['case']]
        axes[0].plot(e.index,e,label=f"{r['label']} : {r['return_pct']:+.2f}%",color=color,lw=1.5)
        axes[1].plot(e.index,100*(e/e.cummax().clip(lower=4000.)-1),color=color,lw=1.2)
    axes[0].set_title('Protection C sur B seul TOP10 — comparaison appariée')
    axes[0].set_ylabel('Capital (USD)');axes[0].legend(fontsize=9)
    axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:ax.grid(alpha=.2)
    fig.text(.07,.015,'2021–1 octobre2026,4000USD continus,frais inclus. B conserve ses propres modèles annuels ; même C25/20.\nSL5/open11, aucune liquidation à la bascule. Résultats exploratoires ; intraday partiel.',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1));fig.savefig(ROOT/'comparison.png',dpi=150);plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--phase',choices=['prepare','case','finish','all'],required=True)
    parser.add_argument('--case',choices=list(CASES));parser.add_argument('--pilot',action='store_true');a=parser.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        prepare();(ROOT/'logs').mkdir(exist_ok=True);active=[];failures=[]
        for case in CASES:
            stream=(ROOT/'logs'/f'{case}.log').open('ab')
            child=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','scripts.research.us_b_c_budget_20261130',
                '--phase','case','--case',case],stdout=stream,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((case,child,stream))
        while active:
            for item in active[:]:
                case,child,stream=item
                if child.poll() is not None:
                    active.remove(item);stream.close()
                    if child.returncode:failures.append(case)
            done=[c for c in CASES if (result_path(c).parent/'transfer-validation.json').exists()]
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',completed=len(done),total=2,
                running=[c for c,_,_ in active],failed=failures,updated_at_utc=datetime.now(timezone.utc).isoformat()))
            if active:time.sleep(5)
        if failures:raise ValueError('Failed cases: '+', '.join(failures))
        finish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True);atomic_json(ROOT/'progress.json',dict(status='FAILED',error=str(exc)));raise
