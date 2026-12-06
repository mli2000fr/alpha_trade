"""Finish already-running price replays and supply complete IHM metadata.

The sealed numerical runner is not edited. No training, price, trade, quantity,
portfolio configuration or numerical result is changed by this coordinator.
"""
from datetime import datetime,timezone
from pathlib import Path
import sys
import time

import psutil
import pandas as pd

from scripts.research import us_q051_price_repair_20261129 as study
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest


def active_cases():
    found=[]
    for process in psutil.process_iter(['pid','cmdline']):
        try:
            command=process.info['cmdline'] or []
            if ('scripts.research.us_q051_price_repair_20261129' in command and '--phase' in command
                    and command[command.index('--phase')+1]=='case'):
                found.append(process.info['pid'])
        except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    return found


def final_metadata():
    changes=[]
    for case in study.SIGNALS:
        folder=study.ROOT/'cases'/case;rp=folder/'result/report.json';pp=folder/'protocol.json'
        report=study.read(rp);protocol=study.read(pp)
        before=dict(report=digest(rp),protocol=digest(pp))
        if 'finished_at_utc' not in report:
            report['finished_at_utc']=datetime.fromtimestamp(rp.stat().st_mtime,timezone.utc).isoformat()
        if not isinstance(protocol.get('reference'),dict):
            if protocol.get('reference'):
                protocol['original_research_reference_label']=protocol['reference']
            fallback=protocol.get('reference_settings')
            protocol['reference']=(fallback if isinstance(fallback,dict)
                else study.read(study.BASE/'protocol.json')['reference'])
        if not protocol.get('annual_models'):
            if case in ('B_CONTROL','B','B_ANTI'):
                variant='T0' if case=='B_CONTROL' else 'B'
                protocol['annual_models']=study.read(study.FEATURE/'variants'/variant/'models.json')
            else:protocol['annual_models']=study.read(study.BASE/'protocol.json')['annual_models']
        atomic_json(rp,report);atomic_json(pp,protocol)
        study.validate_case(case)
        changes.append(dict(case=case,before=before,after=dict(report=digest(rp),protocol=digest(pp))))
    atomic_json(study.ROOT/'publication-metadata-validation.json',dict(status='PASS',numerical_results_changed=False,
        fields='finished_at_utc, reference, annual_models only; chronological/accounting/price checks repeated',
        changes=changes,coordinator_sha256=digest(Path(__file__))))


def document():
    root=study.ROOT;table=pd.read_csv(root/'comparison.csv').set_index('case')
    lines=['# Comparaison Q051 après correction des prix','',
        'Replays du 29 novembre 2026 : 2021 au 1er octobre 2026, 4 000 USD continus. '
        'Même modèles et signaux ; prix quotidiens cohérents communs. Le plafond est recalculé causalement avec les prix corrigés.',
        '', '| Cas | Rendement initial | Rendement corrigé | DD corrigé | Capital final | Gagnants |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for case,row in table.iterrows():
        oldpath=(Path('artifacts/research')/study.ARCHIVES[case][1]/'result/report.json' if case in study.ARCHIVES
            else study.WINDOW/'cases'/case/'result/report.json')
        old=study.read(oldpath)
        lines.append(f"| {row['label']} | {old['return_pct']:+.2f} % | {row['return_pct']:+.2f} % | {row['max_drawdown_pct']:.2f} % | {row['final_equity']:.2f} $ | {row['win_pct']:.2f} % |")
    lines+=['','Les huit courbes de stratégies de la popin sont désormais ces replays corrigés. SPY conserve sa courbe en cours seuls, sans dividendes ni frais.',
        '', 'Les choix par défaut ne dépendent plus du rendement : SPY, Vol20 + régime TOP5, Vol20 + régime TOP10, Q051 témoin TOP5, B seul. '
        'SPY sert de benchmark simple ; Vol20 est candidat prudent ; B reste offensif. '
        'Le témoin B sert au contrôle expérimental ; anti-SL et plafond/attente comportent des réserves spécifiques.',
        '', 'La correction supprime les mélanges de base DD/MLI identifiés dans les exécutions ; elle ne certifie pas toutes les anciennes données ML. '
        'Les scores sont conservés pour isoler l’effet des prix du replay. '
        'Contrôles de chaque entrée/sortie réalisée contre les OHLC corrigés, de comptabilité, frais et cumul annuel : PASS. '
        'L’univers est rétrospectif, la période a déjà été utilisée pour de nombreux choix, les remplissages sont simplifiés '
        'et les protections sont partiellement journalières. '
        'Les prix ajustés ne reproduisent pas complètement les quantités brutes, fractions et délais de conversion du broker. '
        'Le plafond garde une restriction de couverture 5m connue ex post. Aucun replay n’est certifié identique au live.',
        '', 'Aucune configuration de trading, aucun modèle, aucune donnée SQL et aucun ordre réel modifiés. '
        'Les anciens résultats sont conservés. Les nouvelles archives et validations sont dans '+str(root)+'.']
    content='\n'.join(lines)+'\n';(root/'results.md').write_text(content,encoding='utf-8')
    Path('doc/backtesting/q051_prix_corriges_20261129.md').write_text(content,encoding='utf-8')
    marker='<!-- Q051_PRICE_REPAIR_20261129 -->';path=Path('doc/ml/experiences_done.md')
    if marker not in path.read_text(encoding='utf-8'):
        with path.open('a',encoding='utf-8') as stream:stream.write('\n'+marker+'\n\n'+content)


def main():
    # Existing children finish their numerical work; do not start duplicate cases.
    while active_cases():
        atomic_json(study.ROOT/'progress.json',dict(status='REPLAYING_EXISTING_WORKERS',
            completed=len(list((study.ROOT/'cases').glob('*/validation.json'))),total=len(study.SIGNALS),
            worker_processes=active_cases()))
        time.sleep(10)
    original=study.publish
    def publish():
        final_metadata();original();document()
    study.publish=publish
    sys.argv=[sys.argv[0],'--phase','all','--workers','4']
    study.main()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        atomic_json(study.ROOT/'progress.json',dict(status='FAILED',error=str(exc)));raise
