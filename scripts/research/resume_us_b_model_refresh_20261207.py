"""Resume the frozen refresh study after a replay-only PAPER binding error.

Original plan, training, weights and prediction files stay unchanged. Native
replay temporarily disables Winner for its closing reconciliation; it must use
simulation settings, rather than a live PAPER admission binding.
"""
import argparse
from dataclasses import asdict,replace
from datetime import datetime,UTC
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from scripts.research import us_b_model_refresh_20261207 as study


def simulation_config(cfg):
    if not cfg.dry_run or cfg.broker_mode!='paper':
        raise ValueError('This adapter is for an explicit PAPER simulation only')
    result=replace(cfg,paper_strategy_profile=None)
    before=asdict(cfg);after=asdict(result)
    before.pop('paper_strategy_profile');after.pop('paper_strategy_profile')
    if before!=after:raise ValueError('Economic settings changed in the replay adapter')
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['all','comparison'])
    args=parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
    from modelFactory.oracle_path.train import atomic_json,digest
    plan=study.read(study.ROOT/'plan.json');study.verify(plan)
    if args.phase=='all':
        receipt=study.ROOT/'resume-20261207.json'
        evidence=dict(original_plan_sha256=digest(study.ROOT/'plan.json'),
            adapter_sha256=digest(__file__),reason='Replay must not carry a frozen PAPER runtime binding',
            changed_settings=['paper_strategy_profile: removed in dry-run only'],
            unchanged=['models','training splits','predictions','risk','fees','SL5','open11','selection'],
            initial_failure_file='failure.json',production_changed=False)
        if receipt.exists() and study.read(receipt)!=evidence:
            raise ValueError('Resume adapter changed; create another version')
        atomic_json(receipt,evidence)
        for phase in ['comparison','current']:
            atomic_json(study.ROOT/'progress.json',dict(status='RUNNING',phase=phase,
                resume='resume-20261207.json',pid=os.getpid(),updated_at=datetime.now(UTC).isoformat()))
            module=__spec__.name if phase=='comparison' else study.__name__
            with (study.ROOT/(phase+'-resume.stdout.log')).open('ab') as out,\
                    (study.ROOT/(phase+'-resume.stderr.log')).open('ab') as err:
                subprocess.run([sys.executable,'-X','utf8','-u','-m',module,phase],check=True,
                    stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        study.verify(plan)
        atomic_json(study.ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',
            resume='resume-20261207.json',automatic_promotion=False))
        return
    from backtesting.isolation import ReadOnlyReplay
    from common import q051_paper
    import requests
    factory=q051_paper.execution_config
    def replay_config(*a,**kw):return simulation_config(replace(factory(*a,**kw),dry_run=True))
    def no_http(*a,**kw):raise RuntimeError('No provider, LLM or broker call in model refresh study')
    os.environ.pop('SSLKEYLOGFILE',None)
    with ReadOnlyReplay(study.ROOT).install(),patch.object(requests.Session,'request',no_http),\
            patch.object(q051_paper,'execution_config',replay_config):
        study.compare(plan)


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error=str(exc),phase=sys.argv[1:],observed_at=datetime.now(UTC).isoformat())
        atomic_json(study.ROOT/'resume-failure.json',failure)
        atomic_json(study.ROOT/'progress.json',failure)
        raise
