"""Full C policy replays at 12/16bp per execution leg, native capital path.

No frozen-fill subtraction shortcut: funding, integer lots and volatility
budgets see the changed cash/equity after every actual execution.
"""
import argparse
from copy import deepcopy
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
from scripts.research import us_q051_modulated_budget_20261130 as source
from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget
from scripts.research.review_q051_c_20261130 import ROOT as REVIEW
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT = REVIEW/'cost-replays'
CASES = {'C_COST12':12, 'C_COST16':16}
BASE = source.result_path('C_VOL25_20_RECOVERY')


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(source.base.read(ROOT/'protocol.json')['files'])
        return
    old = source.base.read(replay.ROOT/'protocol.json')
    replay.verify(old['files'])
    if source.base.read(source.ROOT/'validation.json')['status'] != 'PASS':
        raise ValueError('C reference not qualified')
    sources = dict(old['files'])
    state = source.ROOT/'inputs/C_VOL25_20_RECOVERY-states.parquet'
    states = pd.read_parquet(state)
    if not states.target.isin([.20,.25]).all():
        raise ValueError('Invalid C budgets')
    for path in [Path(__file__), Path('scripts/research/q051_modulated_budget_20261130.py'),
                 state, source.ROOT/'validation.json', BASE/'report.json', BASE/'configuration.json']:
        sources[str(path)] = digest(path)
    for case in CASES:
        folder = ROOT/'variants'/case
        (folder/'inputs').mkdir(parents=True, exist_ok=True)
        for name in ['open','high','low','close','volume','sectors','actions','signals-Q051_TOP10']:
            p = replay.ROOT/'inputs'/f'{name}.parquet'
            target = folder/'inputs'/p.name
            shutil.copyfile(p,target)
            sources[str(target)] = digest(target)
        for origin, target in [(state, folder/'inputs/states.parquet'),
                               (replay.ROOT/'tapes.json', folder/'tapes.json')]:
            shutil.copyfile(origin,target)
            sources[str(target)] = digest(target)
    old.update(files=sources, cases=CASES, study='C exact full replays with aggregate execution costs12/16bp per leg',
        base_case=str(BASE), baseline_bps_per_leg=8, effective_cost_override='cost_round_trip_bps=2*per_leg',
        independent_slippage_model=False, sizing_cost_reserve_bps_unchanged=25,
        same_models_signals_market_states=True, same_SL5_open11=True,
        permanent_budget='25% normal,20% alert; C recovery priority',
        costs_affect_real_cash_and_sizing=True, fixed_fills=False,
        no_parameter_search=True, production_changes=False, independent_holdout=False,
        created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',old)
    for case in CASES:
        atomic_json(ROOT/'variants'/case/'protocol.json',old)
    atomic_json(ROOT/'progress.json',dict(status='READY',total=2,completed=0))


def run_case(case,pilot=False):
    import backtesting.winner_portfolio_budget as policies
    root = ROOT/'variants'/case
    bps = CASES[case]
    receipts = []
    native_configuration = replay.witness.configuration

    def configuration():
        cfg = native_configuration()
        if cfg.cost_round_trip_bps != 16.:
            raise ValueError('Expected original eight-bp per leg override')
        cfg.cost_round_trip_bps = float(2*bps)
        return cfg

    def budget(close,**kwargs):
        if kwargs.get('target') is not None or kwargs.get('regime') is not False or kwargs.get('daily_entry') is not True:
            raise ValueError('Unexpected replay overlays')
        states = pd.read_parquet(root/'inputs/states.parquet')
        receipts.append(dict(per_leg_bps=bps, class_name='ModulatedBudget', same_C_states=True))
        return ModulatedBudget(close,states),None

    with patch.object(replay,'ROOT',root),patch.object(replay.witness,'configuration',configuration), \
         patch.object(policies,'replay_protections',budget):
        replay.run_case('Q051_TOP10',pilot=pilot)
    folder = root/('pilot' if pilot else 'cases')/'Q051_TOP10'
    out = folder/'result'
    if receipts:
        atomic_json(out/'cost-policy-receipt.json',receipts)
    elif not (out/'cost-policy-receipt.json').exists():
        raise ValueError('Missing actual policy receipt')
    expected = deepcopy(source.base.read(BASE/'configuration.json')['portfolio'])
    expected['cost_round_trip_bps'] = float(2*bps)
    actual = source.base.read(out/'configuration.json')['portfolio']
    if pilot:
        expected['end_date'] = actual['end_date']
    if actual != expected:
        raise ValueError('Configuration changed beyond intended execution costs')
    events = pd.read_csv(out/'events.csv')
    fills = events.loc[events.event.isin(['BUY_FILL','SELL_FILL'])]
    expected_fees = (fills.quantity*fills.price*bps/10000.).sum()
    report = source.base.read(out/'report.json')
    if not np.isclose(expected_fees,report['costs'],atol=1e-6,rtol=0):
        raise ValueError('Effective fee reconciliation failed')
    a = pd.read_csv(out/'portfolio-risk-decisions.csv')
    states = pd.read_parquet(root/'inputs/states.parquet').reindex(pd.to_datetime(a.signal_date)).reset_index(drop=True)
    if not np.array_equal(a.target,states.target) or (a.final_quantity>a.native_quantity).any():
        raise ValueError('C budget differs from frozen policy')
    report.update(research_case=case,effective_bps_per_leg=bps,full_cost_replay=True,
        fixed_fills=False,finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json',report)
    with patch.object(replay,'ROOT',root):
        replay.validate_case('Q051_TOP10',pilot=pilot)
    atomic_json(folder/'cost-validation.json',dict(status='PASS',case=case,
        only_execution_cost_configuration_changed=True,per_leg_bps=bps,
        same_C_states_and_signals=True,native_cash_and_sizing_replayed=True))


def finish():
    replay.verify(source.base.read(ROOT/'protocol.json')['files'])
    rows=[]
    for case,path,bps in [('C_BASE8',BASE,8)]+[(c,ROOT/'variants'/c/'cases/Q051_TOP10/result',b) for c,b in CASES.items()]:
        r=source.base.read(path/'report.json')
        if source.base.read(path.parent/'validation.json')['status']!='PASS':
            raise ValueError('Unqualified arithmetic/price result')
        if case in CASES and source.base.read(path.parent/'cost-validation.json')['status']!='PASS':
            raise ValueError('Unqualified cost replay')
        rows.append(dict(case=case,per_leg_bps=bps,**{k:r[k] for k in ['final_equity','return_pct',
            'max_drawdown_pct','win_pct','closed_lot_trades','costs','average_gross_equity_ratio']}))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False)
    from ihm.services.backtesting_import import import_continuous_winner
    for case,bps in CASES.items():
        folder=ROOT/'variants'/case/'cases/Q051_TOP10'
        record=import_continuous_winner(folder,run_id='20261130_q051_c_costs_'+str(bps),
            label=f'C Vol25/20 — coûts {bps}pb par côté — 2021–2026',result_subdir='result')
        atomic_json(folder/'ihm.json',dict(run_id=record['run_id']))
    lines=['# Sensibilité de C aux coûts avec replays complets','',
        'Même stratégie C, mêmes données et modèles annuels,2021–1octobre2026,4000USD continus. '
        'Seul le coût forfaitaire effectif par exécution change ; il n’est pas ajouté une deuxième fois '
        'aux anciens champs de frais ou slippage. Cash, quantités entières et budget de volatilité sont rejoués.',
        '', '| Coût par côté | Capital final | Rendement | DD intraday | Gagnants |',
        '| --- | ---: | ---: | ---: | ---: |']
    for r in rows:
        lines.append(f"| {r['per_leg_bps']}pb | {r['final_equity']:.2f}USD | {r['return_pct']:+.2f}% | {r['max_drawdown_pct']:.2f}% | {r['win_pct']:.2f}% |")
    lines+=['','Ces coûts restent un forfait ; les gaps, files d’attente, limites de liquidité et impacts de marché '
        'réels ne sont pas intégralement reproduits. Période déjà étudiée, univers rétrospectif, intraday partiel. '
        'Aucune modification de production.']
    (ROOT/'results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    atomic_json(ROOT/'validation.json',dict(status='PASS',cases=list(CASES),fixed_fills=False,
        same_configuration_except_cost_override=True,production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',completed=2,total=2,cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=['prepare','case','finish','all'],required=True)
    p.add_argument('--case',choices=list(CASES))
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='case':run_case(a.case,a.pilot)
    elif a.phase=='finish':finish()
    else:
        prepare();(ROOT/'logs').mkdir(exist_ok=True)
        active=[];failed=[]
        for case in CASES:
            stream=(ROOT/'logs'/f'{case}.log').open('ab')
            child=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',
                'scripts.research.stress_q051_c_costs_20261130','--phase','case','--case',case],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((case,child,stream))
        while active:
            for item in active[:]:
                case,child,stream=item
                if child.poll() is not None:
                    active.remove(item);stream.close()
                    if child.returncode:failed.append(case)
            done=[c for c in CASES if (ROOT/'variants'/c/'cases/Q051_TOP10/cost-validation.json').exists()]
            atomic_json(ROOT/'progress.json',dict(status='REPLAYING',running=[c for c,_,_ in active],
                failed=failed,completed=len(done),total=2,updated_at_utc=datetime.now(timezone.utc).isoformat()))
            if active:time.sleep(5)
        if failed:raise ValueError('Failed cost replays: '+', '.join(failed))
        finish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True)
        atomic_json(ROOT/'progress.json',dict(status='FAILED',error=str(exc)))
        raise
