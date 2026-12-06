"""Own the model and replay stages, maintain durable progress and final reports."""
from datetime import datetime,timezone
from pathlib import Path
import json
import os
import subprocess
import sys
import time

from scripts.research.us_concentrated_historical_tapes import atomic_json

ROOT=Path('artifacts/research/us_pipeline_improvements/20261205-v1')


def status(phase,**extra):
    atomic_json(ROOT/'progress.json',dict(phase=phase,updated_at_utc=datetime.now(timezone.utc).isoformat(),
                production_changes=False,**extra))


def call(module,args,log):
    env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    with (ROOT/log).open('ab') as stream:
        p=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',module,*args],stdout=stream,
                stderr=subprocess.STDOUT,env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        atomic_json(ROOT/'controller-child.json',dict(pid=p.pid,module=module,args=args))
        while p.poll() is None:time.sleep(5)
    if p.returncode:raise RuntimeError('Stage failed: '+module+'; see '+log)


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    atomic_json(ROOT/'controller.json',dict(pid=os.getpid(),started_at_utc=datetime.now(timezone.utc).isoformat()))
    try:
        status('TRAINING_LONG_MODELS',status='RUNNING')
        call('scripts.research.us_b_calibration_refresh_20261205',['--phase','all','--workers','2'],'models-controller.log')
        status('REPLAYING_LONG_MODEL_VARIANTS',status='RUNNING')
        call('scripts.research.us_b_calibration_replays_20261205',['--phase','all'],'model-replays-controller.log')
        from scripts.research import us_b_risk_budget_20261205 as risk
        while not all((risk.output(c).parent/'budget-validation.json').exists() for c in risk.CASES):
            status('WAITING_RISK_REPLAYS',status='RUNNING')
            time.sleep(20)
        # FIXED60 recovery retains the original frozen script and protocol.
        risk.finish()
        finish()
        status('COMPLETED_EXPLORATORY',status='COMPLETED_EXPLORATORY')
    except BaseException as exc:
        status('FAILED',status='FAILED',error_type=type(exc).__name__,error=str(exc));raise


def finish():
    import pandas as pd
    from scripts.research import us_b_risk_budget_20261205 as risk
    from scripts.research import us_b_calibration_replays_20261205 as models
    comparison=pd.concat([pd.read_csv(risk.ROOT/'comparison.csv').assign(study='RISK'),
                          pd.read_csv(models.ROOT/'comparison.csv').assign(study='MODELS')],ignore_index=True)
    comparison.to_csv(ROOT/'comparison.csv',index=False)
    lines=['# B — actualisation/calibration et budgets de risque','',
           '2021–1er octobre 2026 ; 4 000 USD continus ; Oracle et B29 gelés pour les témoins ; SL5/open11 ; frais inclus.',
           'Toutes les périodes ont déjà été explorées. Univers rétrospectif, couverture intraday partielle, aucun changement de production.','',
           '| Cas | Rendement | DD intraday | Gagnants | Exposition moyenne |',
           '|---|---:|---:|---:|---:|']
    for r in comparison.to_dict('records'):
        lines.append(f"| {r['label']} | {r['return_pct']:+.2f} % | {r['max_drawdown_pct']:.2f} % | {r['win_pct']:.2f} % | {100*r['average_gross_equity_ratio']:.2f} % |")
    lines+=['','Les protocoles gelés, contrôles et résultats annuels sont dans les sous-dossiers risk, models et model_replays.',
            'Le témoin à budget fixe réduit utilise risque0,75 %, poids12 % et plafond0,6×. Les deux Vol20 utilisent60séances closes, sans régime ni liquidation forcée.',
            'Les actualisations trimestrielles réservent126séances à la calibration, après purge des labels H10. Le calibrateur pool est monotone, régularisé et pondéré par date.',
            'Les filtres AUC de calibration locale sont conservés au sein de chaque paire, afin d’isoler le changement de calibration. Ils ne mesurent pas l’AUC du nouveau score pool.','']
    content='\n'.join(lines)
    (ROOT/'results.md').write_text(content,encoding='utf-8')
    target=Path('doc/backtesting/b_calibration_risque_20261205.md');target.write_text(content,encoding='utf-8')
    ledger=Path('doc/ml/experiences_done.md');marker='<!-- B_CALIBRATION_RISK_20261205 -->'
    if marker not in ledger.read_text(encoding='utf-8'):
        with ledger.open('a',encoding='utf-8') as stream:stream.write('\n'+marker+'\n\n'+content)


if __name__=='__main__':main()
