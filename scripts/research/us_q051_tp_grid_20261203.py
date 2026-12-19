"""Five frozen profiles x TP none/30/40/50, complete isolated economic replays."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict, replace
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest

ROOT = Path('artifacts/research/us_q051_tp_grid/20261203-v1')
SOURCE = replay.ROOT
C_ROOT = Path('artifacts/research/us_q051_modulated_budget/20261130-v1')
C_STATES = C_ROOT/'inputs/C_VOL25_20_RECOVERY-states.parquet'
CASES = ['Q051_TOP10', 'B', 'B_ANTI', 'VOL20_TOP10', 'C']
LABELS = {'Q051_TOP10': 'Q051 témoin TOP10', 'B': 'B seul TOP10',
          'B_ANTI': 'B + anti-SL TOP10', 'VOL20_TOP10': 'Vol20 + régime TOP10',
          'C': 'C — Vol25/20 TOP10'}
TPS = [None, .30, .40, .50]


def key(case, tp):
    return case + ('_NO_TP' if tp is None else '_TP'+str(round(tp*100)))


def source_case(case):
    return 'Q051_TOP10' if case == 'C' else case


def reference(case):
    return (C_ROOT/'variants/C_VOL25_20_RECOVERY/cases/Q051_TOP10/result' if case == 'C'
            else SOURCE/'cases'/case/'result')


def output(case, tp):
    return ROOT/'variants'/key(case, tp)/'cases'/source_case(case)/'result'


def prepare():
    if (ROOT/'protocol.json').exists():
        replay.verify(replay.read(ROOT/'protocol.json')['files'])
        return
    ROOT.mkdir(parents=True, exist_ok=True)
    old = replay.read(SOURCE/'protocol.json')
    replay.verify(old['files'])
    if replay.read(SOURCE/'validation.json')['status'] != 'PASS':
        raise ValueError('Corrected baseline not qualified')
    files = dict(old['files'])
    files[str(C_STATES)] = digest(C_STATES)
    files[str(Path(__file__))] = digest(Path(__file__))
    files[str(Path('scripts/research/q051_modulated_budget_20261130.py'))] = digest(Path('scripts/research/q051_modulated_budget_20261130.py'))
    for case in CASES:
        origin = reference(case)
        if replay.read(origin.parent/'validation.json')['status'] != 'PASS':
            raise ValueError('Reference accounting/price validation missing: '+case)
        for name in ['configuration.json', 'report.json', 'trades.csv', 'equity-daily.csv', 'events.csv']:
            files[str(origin/name)] = digest(origin/name)
        for tp in TPS:
            root = ROOT/'variants'/key(case, tp)
            (root/'inputs').mkdir(parents=True, exist_ok=True)
            for name in ['open', 'high', 'low', 'close', 'volume', 'sectors', 'actions',
                         'signals-'+source_case(case)]:
                src = SOURCE/'inputs'/(name+'.parquet'); target = root/'inputs'/src.name
                shutil.copyfile(src, target)
                files[str(target)] = digest(target)
            shutil.copyfile(SOURCE/'tapes.json', root/'tapes.json')
            files[str(root/'tapes.json')] = digest(root/'tapes.json')
    plan = {**old, 'files': files, 'study': 'Five corrected profiles, fixed TP30/40/50 versus no TP',
            'profiles': CASES, 'take_profit_fractions': TPS, 'total_replays': 20,
            'sole_parameter_change': 'exec_config.winner_pyramiding.take_profit_pct',
            'collision_policy': 'Native adverse STOP first if both SL/TP touch same 5m or fallback daily bar; TP gaps capped at limit',
            'capital': 'Fully replay cash, sizing, financing, subsequent entry admissions; no clipping historical winning returns',
            'source_references': {c: str(reference(c)) for c in CASES},
            'same_models_signals': True, 'new_training': False, 'independent_holdout': False,
            'all_years_previously_explored': True, 'production_changes': False,
            'created_at_utc': datetime.now(timezone.utc).isoformat()}
    atomic_json(ROOT/'protocol.json', plan)
    for case in CASES:
        for tp in TPS:
            atomic_json(ROOT/'variants'/key(case, tp)/'protocol.json', plan)
    atomic_json(ROOT/'progress.json', dict(status='READY', completed=0, total=20))


def run_case(case, tp):
    import backtesting.winner_portfolio_budget as policies
    root = ROOT/'variants'/key(case, tp)
    out = output(case, tp)
    proof = out.parent/'tp-validation.json'
    if proof.exists():
        if replay.read(proof)['status'] != 'PASS':
            raise ValueError('Previous validation failed')
        return
    if tp is not None:
        control = output(case, None).parent/'tp-validation.json'
        if not control.exists() or replay.read(control)['status'] != 'PASS':
            raise ValueError('Identity control must complete before TP variants')
    original_config = replay.witness.configuration

    def configuration():
        cfg = original_config()
        cfg.exec_config = replace(cfg.exec_config, winner_pyramiding=replace(
            cfg.exec_config.winner_pyramiding, take_profit_pct=tp))
        return cfg

    receipts = []

    def c_overlay(close, **kwargs):
        from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget, market_states
        if kwargs != dict(daily_entry=True, target=None, regime=False):
            raise ValueError('Unexpected C baseline overlay')
        states = pd.read_parquet(C_STATES)
        pd.testing.assert_frame_equal(states, market_states(close.SPY, 'C_VOL25_20_RECOVERY'))
        receipts.append(dict(case='C', states_sha256=digest(C_STATES)))
        return ModulatedBudget(close, states), None

    with ExitStack() as stack:
        stack.enter_context(patch.object(replay, 'ROOT', root))
        stack.enter_context(patch.object(replay.witness, 'configuration', configuration))
        if case == 'C':
            stack.enter_context(patch.object(policies, 'replay_protections', c_overlay))
        replay.run_case(source_case(case))
    expected = replay.read(reference(case)/'configuration.json')['portfolio']
    expected['exec_config']['winner_pyramiding']['take_profit_pct'] = tp
    if replay.read(out/'configuration.json')['portfolio'] != expected:
        raise ValueError('Unexpected configuration delta outside TP: '+key(case, tp))
    if case == 'C':
        if not receipts:
            raise ValueError('Missing C overlay application')
        audit = pd.read_csv(out/'portfolio-risk-decisions.csv')
        states = pd.read_parquet(C_STATES).reindex(pd.to_datetime(audit.signal_date)).reset_index(drop=True)
        if not np.array_equal(audit.target, states.target):
            raise ValueError('C target changed')
    trades = pd.read_csv(out/'trades.csv')
    exits = trades.loc[trades.exit_reason.str.startswith('TP')]
    if tp is None:
        if len(exits):
            raise ValueError('No-TP control generated TP exit')
        for name in ['equity-daily.csv', 'trades.csv', 'events.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(out/name), pd.read_csv(reference(case)/name), check_exact=True)
    else:
        if len(exits) and not np.allclose(exits.exit_price, (exits.entry_price*(1+tp)).round(2), rtol=0, atol=1e-8):
            raise ValueError('TP fill differs from native rounded price limit')
        curve = pd.read_csv(out/'equity-daily.csv', index_col=0, parse_dates=True)
        control = pd.read_csv(output(case, None)/'equity-daily.csv', index_col=0, parse_dates=True)
        if len(exits):
            first = pd.to_datetime(exits.exit_date, utc=True).min().tz_convert('America/New_York').tz_localize(None).normalize()
            pd.testing.assert_frame_equal(curve.loc[curve.index < first], control.loc[control.index < first], check_exact=True)
        else:
            pd.testing.assert_frame_equal(curve, control, check_exact=True)
    report = replay.read(out/'report.json')
    report.update(profile=case, take_profit_pct=tp, source_reference=str(reference(case)),
                  sole_parameter_change='winner_pyramiding.take_profit_pct',
                  tp_exits=len(exits), exit_reasons=trades.exit_reason.value_counts().to_dict(),
                  finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json', report)
    # Refresh the report hash in the inherited accounting and price receipt.
    with patch.object(replay, 'ROOT', root):
        replay.validate_case(source_case(case))
    atomic_json(proof, dict(status='PASS', identity_control_exact=tp is None,
        sole_configuration_delta='take_profit_pct', configuration_matches_reference=True,
        unchanged_before_first_tp=True, tp_limits_checked=True, C_states_unchanged=case == 'C',
        trade_count=len(trades), tp_exits=len(exits), production_changes=False))


def finish():
    replay.verify(replay.read(ROOT/'protocol.json')['files'])
    rows = []
    for case in CASES:
        for tp in TPS:
            out = output(case, tp)
            if replay.read(out.parent/'tp-validation.json')['status'] != 'PASS':
                raise ValueError('Unqualified result: '+str(out))
            r = replay.read(out/'report.json')
            curve = pd.read_csv(out/'equity-daily.csv', index_col=0, parse_dates=True).equity
            row = dict(profile=case, label=LABELS[case], tp_pct=None if tp is None else round(tp*100),
                **{k: r.get(k) for k in ['final_equity', 'return_pct', 'max_drawdown_pct', 'win_pct',
                    'closed_lot_trades', 'average_gross_capital', 'average_gross_equity_ratio',
                    'average_winning_pnl', 'average_losing_pnl', 'costs', 'tp_exits']},
                closing_dd_pct=float(100*(curve/curve.cummax().clip(lower=4000.)-1).min()))
            baseline = next((x for x in rows if x['profile'] == case and x['tp_pct'] is None), row)
            row['return_delta_points'] = row['return_pct']-baseline['return_pct']
            row['dd_delta_points'] = row['max_drawdown_pct']-baseline['max_drawdown_pct']
            rows.append(row)
    atomic_json(ROOT/'comparison.json', dict(status='COMPLETED_EXPLORATORY', rows=rows,
        five_controls_exact=True, full_economic_replays=20, new_TP_variants=15,
        limits=['Same retrospective universes, incomplete native 5m coverage/daily fallback and simplified corporate actions as references.',
                'TP limit fills simulated; not guaranteed live execution.', 'Previously examined years; no independent holdout.']))
    plot()
    from ihm.services.backtesting_import import import_continuous_winner
    for case in CASES:
        for tp in TPS:
            if tp is None:
                continue
            folder = output(case, tp).parent
            name = key(case, tp).lower()
            plan = replay.read(folder/'protocol.json')
            plan['replay_command'] = [sys.executable, '-X', 'utf8', '-u', '-m',
                'scripts.research.us_q051_tp_grid_20261203', '--phase', 'case', '--case', case, '--tp', str(round(tp*100))]
            atomic_json(folder/'protocol.json', plan)
            record = import_continuous_winner(folder, run_id='20261203_tp_grid_'+name,
                label=LABELS[case]+f' — TP{round(tp*100)} / SL5 / open11 — 2021–2026', result_subdir='result')
            atomic_json(folder/'ihm.json', dict(run_id=record['run_id']))
    atomic_json(ROOT/'validation.json', dict(status='PASS', identity_controls=5, tp_variants=15,
        identical_before_first_tp=True, sole_configuration_delta='take_profit_pct',
        accounting_and_price_checks=True, production_changes=False))
    atomic_json(ROOT/'progress.json', dict(status='COMPLETED_EXPLORATORY', completed=20, total=20))
    print(json.dumps(rows, ensure_ascii=False), flush=True)


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(5, 2, figsize=(17, 20), sharex=True)
    colors = ['#34495e', '#2274a5', '#16a085', '#d48520']
    for i, case in enumerate(CASES):
        for tp, color in zip(TPS, colors):
            e = pd.read_csv(output(case, tp)/'equity-daily.csv', index_col=0, parse_dates=True).equity
            label = 'Sans TP' if tp is None else f'TP {round(tp*100)} %'
            axes[i, 0].plot(e.index, e, label=label, color=color, lw=1.1)
            axes[i, 1].plot(e.index, 100*(e/e.cummax().clip(lower=4000.)-1), color=color, lw=1)
        axes[i, 0].set_title(LABELS[case]); axes[i, 1].set_title('Drawdown aux clôtures')
        axes[i, 0].set_ylabel('Capital ($)'); axes[i, 1].set_ylabel('DD (%)')
        axes[i, 0].legend(fontsize=9, ncol=4)
        for ax in axes[i]:
            ax.grid(alpha=.2)
    fig.suptitle('TP30 / TP40 / TP50 face aux références sans TP', fontsize=17)
    fig.text(.06, .012, '2021–1 octobre 2026 · 4 000 $ continus · SL5 / open11 · frais inclus · prix corrigés\nReplays exploratoires : intraday partiel, repli OHLC, univers rétrospectifs. Aucun changement de production.', fontsize=10)
    fig.tight_layout(rect=(0, .04, 1, .98)); fig.savefig(ROOT/'comparison.png', dpi=130); plt.close(fig)


def all_cases(workers):
    prepare()
    pending = [(c, t) for t in TPS for c in CASES if not (output(c, t).parent/'tp-validation.json').exists()]
    active, failures = [], []
    (ROOT/'logs').mkdir(exist_ok=True)
    while pending or active:
        for job in pending[:]:
            if len(active) >= workers:
                break
            case, tp = job
            if tp is not None and not (output(case, None).parent/'tp-validation.json').exists():
                continue
            if any(c == case and t is None for c, t in failures):
                continue
            log = (ROOT/'logs'/(key(case, tp)+'.log')).open('ab')
            env = dict(os.environ, OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
            cmd = [sys.executable, '-X', 'utf8', '-u', '-m', 'scripts.research.us_q051_tp_grid_20261203',
                   '--phase', 'case', '--case', case, '--tp', 'none' if tp is None else str(round(tp*100))]
            proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            active.append((case, tp, proc, log)); pending.remove(job)
        for item in active[:]:
            case, tp, proc, log = item
            if proc.poll() is not None:
                active.remove(item); log.close()
                if proc.returncode:
                    failures.append((case, tp))
        complete = [key(c, t) for c in CASES for t in TPS if (output(c, t).parent/'tp-validation.json').exists()]
        atomic_json(ROOT/'progress.json', dict(status='REPLAYING', completed=len(complete), total=20,
            running=[dict(case=c, tp_pct=None if t is None else round(t*100), pid=p.pid) for c, t, p, _ in active],
            pending=[key(c, t) for c, t in pending], failed=[key(c, t) for c, t in failures],
            updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if not active and pending:
            raise ValueError('Pending variants blocked by failed identity controls: '+str(failures))
        if active:
            time.sleep(5)
    if failures:
        raise ValueError('Failed replays: '+str(failures))
    finish()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=['prepare', 'case', 'finish', 'all'], required=True)
    p.add_argument('--case', choices=CASES); p.add_argument('--tp', choices=['none', '30', '40', '50'])
    p.add_argument('--workers', type=int, default=2); a = p.parse_args()
    if a.phase == 'prepare':
        prepare()
    elif a.phase == 'case':
        run_case(a.case, None if a.tp == 'none' else int(a.tp)/100)
    elif a.phase == 'finish':
        finish()
    else:
        all_cases(a.workers)


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        if ROOT.exists():
            atomic_json(ROOT/'last-error.json', dict(type=type(exc).__name__, error=str(exc),
                time=datetime.now(timezone.utc).isoformat()))
        raise
