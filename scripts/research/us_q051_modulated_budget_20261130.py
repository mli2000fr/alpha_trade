"""Three predeclared Vol25/20 replays, common corrected Q051 TOP10 inputs.

Only new-entry covariance budgets differ. Archived studies and production
modules remain unchanged; reference accounting/price checks are reused.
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

from scripts.research import us_q051_adaptive_budget_20261130 as base
from scripts.research import us_q051_price_repair_20261129 as replay
from scripts.research.q051_modulated_budget_20261130 import CASES, market_states, ModulatedBudget
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT = Path('artifacts/research/us_q051_modulated_budget/20261130-v1')
SOURCE = replay.ROOT
SPECS = {
    'A_VOL25': dict(normal=.25, protected=.25, activation='None; always25%'),
    'B_VOL25_20': dict(normal=.25, protected=.20, activation='Raw danger two closes; unchanged previous timing'),
    'C_VOL25_20_RECOVERY': dict(normal=.25, protected=.20,
        activation='Raw danger AND NOT recovery two consecutive closes; recovery priority'),
}
REFERENCES = {
    'CONTROL': 'Q051 TOP10 témoin',
    'SWITCH_TREND': 'Bascule tendance précédente, sans budget de base',
    'VOL20': 'Vol20 permanent',
    'VOL20_REGIME': 'Vol20 + régime permanents',
}


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(base.read(ROOT/'protocol.json')['files'])
        return
    if base.read(base.ROOT/'validation.json')['status'] != 'PASS':
        raise ValueError('Previous campaign not qualified')
    plan = base.read(SOURCE/'protocol.json')
    replay.verify(plan['files'])
    close = pd.read_parquet(SOURCE/'inputs/close.parquet')
    inputs = ROOT/'inputs'
    inputs.mkdir(exist_ok=True)
    sources = dict(plan['files'])
    stats = []
    for case in CASES:
        frame = market_states(close.SPY, case)
        selected = frame.loc['2020-12-31':'2026-09-30']
        if not selected.qualified.all() or not frame.target.isin([.20, .25]).all():
            raise ValueError('Missing permanent budget/qualified market state')
        for cut in ['2021-12-31', '2022-06-30', '2024-12-31', '2025-06-30']:
            pd.testing.assert_frame_equal(frame.loc[:cut], market_states(close.SPY.loc[:cut], case))
        path = inputs/f'{case}-states.parquet'
        frame.to_parquet(path)
        sources[str(path)] = digest(path)
        frame.loc[frame.transition.ne('')].to_csv(inputs/f'{case}-transitions.csv')
        stats.append(dict(case=case, protected_pct=float(100*selected.active.mean()),
            activations=int(selected.transition.eq('ON').sum()), deactivations=int(selected.transition.eq('OFF').sum())))
    original = pd.read_parquet(base.ROOT/'inputs/SWITCH_TREND-states.parquet')
    fields = ['active', 'previous_active', 'transition', 'danger_count', 'recovery_count']
    pd.testing.assert_frame_equal(pd.read_parquet(inputs/'B_VOL25_20-states.parquet')[fields], original[fields])
    corrected = pd.read_parquet(inputs/'C_VOL25_20_RECOVERY-states.parquet')
    if (corrected.activation_condition & corrected.recovery).any():
        raise ValueError('C has contradictory activation/recovery inputs')
    for case in CASES:
        root = ROOT/'variants'/case
        (root/'inputs').mkdir(parents=True, exist_ok=True)
        for name in ['open', 'high', 'low', 'close', 'volume', 'sectors', 'actions', 'signals-Q051_TOP10']:
            origin = SOURCE/'inputs'/f'{name}.parquet'
            target = root/'inputs'/origin.name
            shutil.copyfile(origin, target)
            sources[str(target)] = digest(target)
        shutil.copyfile(SOURCE/'tapes.json', root/'tapes.json')
        sources[str(root/'tapes.json')] = digest(root/'tapes.json')
    for path in [Path(__file__), Path('scripts/research/q051_modulated_budget_20261130.py'),
                 Path('tests/test_q051_modulated_budget.py'), base.ROOT/'validation.json',
                 base.ROOT/'inputs/SWITCH_TREND-states.parquet']:
        sources[str(path)] = digest(path)
    for name in REFERENCES:
        out = base.result_path(name)
        for path in [out/'report.json', out/'equity-daily.csv', out/'annual-summary.csv', out.parent/'validation.json']:
            sources[str(path)] = digest(path)
    plan.update(files=sources, study='Q051 TOP10: A Vol25, B25/20, C25/20 recovery priority', cases=list(CASES),
        rules=SPECS, market_danger='SPY close<98% SMA200 AND return20<0',
        market_recovery='SPY close>EMA20 AND return5>0, three consecutive closes for exit',
        activation_confirmations=2, decision_at='Close J, effective next session J+1',
        protected='Covariance60 portfolio budget20%; no separate SPY gate',
        normal='Covariance60 portfolio budget25%; no period without budget',
        held_positions='Unchanged SL5/open11; no forced deleveraging or liquidation',
        initial_state='Normal; continuous warmup from2019, no annual reset',
        same_models_signals=True, no_threshold_grid=True, parameters_frozen_before_replay=True,
        previous_control_reproduced_exactly=True, independent_holdout=False,
        all_years_previously_explored=True, provider_calls=0, SQL_writes=0, broker_orders=0,
        production_changes=False, created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json', plan)
    for case in CASES:
        atomic_json(ROOT/'variants'/case/'protocol.json', plan)
    pd.DataFrame(stats).to_csv(ROOT/'state-summary.csv', index=False)
    atomic_json(ROOT/'preflight.json', dict(status='PASS', causal_prefix_checks=12,
        b_timing_identical=True, c_conflicting_inputs_eliminated=True,
        permanent_budget_every_session=True, states=stats))
    atomic_json(ROOT/'progress.json', dict(status='READY', completed=0, total=len(CASES)))


def run_case(case, pilot=False):
    with patch.object(base, 'ROOT', ROOT), patch.object(base, 'LABELS', CASES), \
         patch.object(base, 'SPECS', SPECS), patch.object(base, 'market_states', market_states), \
         patch.object(base, 'AdaptiveBudget', ModulatedBudget):
        report = base.run_case(case, pilot=pilot)
    out = ROOT/'variants'/case/('pilot' if pilot else 'cases')/'Q051_TOP10'/'result'
    audit = pd.read_csv(out/'portfolio-risk-decisions.csv')
    states = pd.read_parquet(ROOT/'inputs'/f'{case}-states.parquet')
    actual = states.reindex(pd.to_datetime(audit.signal_date)).reset_index(drop=True)
    if not np.array_equal(audit.target, actual.target) or not audit.target.isin([.20, .25]).all():
        raise ValueError('Applied target differs from permanent budget protocol')
    report.update(permanent_budget=True, normal_target=.25, protected_target=SPECS[case]['protected'])
    atomic_json(out/'report.json', report)
    # Refresh accounting receipt after descriptive report metadata is saved.
    with patch.object(replay, 'ROOT', ROOT/'variants'/case):
        replay.validate_case('Q051_TOP10', pilot=pilot)
    atomic_json(out.parent/'modulation-validation.json', dict(status='PASS',
        every_applied_target_checked=True, permanent_budget=True, case=case))


def result_path(case):
    return ROOT/'variants'/case/'cases/Q051_TOP10/result' if case in CASES else base.result_path(case)


def finish():
    replay.verify(base.read(ROOT/'protocol.json')['files'])
    rows, curves, annual, windows = [], [], [], []
    states_summary = pd.read_csv(ROOT/'state-summary.csv').set_index('case')
    for case in [*CASES, *REFERENCES]:
        path = result_path(case)
        report = base.read(path/'report.json')
        if base.read(path.parent/'validation.json')['status'] != 'PASS':
            raise ValueError('Unqualified result '+case)
        if case in CASES and base.read(path.parent/'modulation-validation.json')['status'] != 'PASS':
            raise ValueError('Budget evidence missing')
        row = dict(case=case, label=CASES.get(case, REFERENCES.get(case)), **{k:report[k] for k in [
            'final_equity', 'return_pct', 'max_drawdown_pct', 'win_pct', 'closed_lot_trades',
            'average_gross_capital', 'average_gross_equity_ratio', 'costs']})
        e = pd.read_csv(path/'equity-daily.csv', index_col=0, parse_dates=True).equity
        row['closing_dd_pct'] = float(100*(e/e.cummax().clip(lower=4000.)-1).min())
        if case in CASES:
            row.update(states_summary.loc[case].to_dict())
        rows.append(row)
        curves.append(e.rename(case))
        annual.append(pd.read_csv(path/'annual-summary.csv').assign(case=case))
        for start, end, label in [('2022-03-29', '2022-07-15', 'baisse2022'),
                                  ('2024-11-26', '2025-03-03', 'baisse2024_25'),
                                  ('2025-05-06', '2025-06-30', 'reprise2025')]:
            window = e.loc[start:end]
            windows.append(dict(case=case, window=label, start=start, end=end,
                return_pct=100*(window.iloc[-1]/window.iloc[0]-1),
                local_closing_dd_pct=100*(window/window.cummax()-1).min()))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv', index=False)
    pd.concat(annual, ignore_index=True).to_csv(ROOT/'annual-comparison.csv', index=False)
    pd.DataFrame(windows).to_csv(ROOT/'period-comparison.csv', index=False)
    capital = pd.concat(curves, axis=1)
    capital.to_csv(ROOT/'capital-curves.csv')
    plot(capital, rows)
    from ihm.services.backtesting_import import import_continuous_winner
    for case in CASES:
        folder = result_path(case).parent
        record = import_continuous_winner(folder, run_id='20261130_q051_modulated_'+case.lower(),
            label=CASES[case]+' — Q051 TOP10 — 2021–2026', result_subdir='result')
        atomic_json(folder/'ihm.json', dict(run_id=record['run_id']))
    lines = ['# Q051 TOP10 avec protection permanente et modulée', '',
        '2021 au 1er octobre 2026, 4 000 USD continus, prix corrigés et modèles annuels inchangés. '
        'Trois hypothèses fixées avant les replays : A budget permanent25 %, B budget25 % réduit à20 % '
        'pendant les alertes tendance précédentes, C même budget avec priorité à la reprise pour empêcher '
        'une activation dont les conditions de sortie sont simultanément vraies.', '',
        '| Cas | Capital final | Rendement | DD intraday | Gagnants | Exposition moyenne |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:
        lines.append(f"| {r['label']} | {r['final_equity']:.2f} USD | {r['return_pct']:+.2f} % | {r['max_drawdown_pct']:.2f} % | {r['win_pct']:.2f} % | {100*r['average_gross_equity_ratio']:.2f} % |")
    lines += ['', 'Même sélection TOP10 % Oracle H10 vers TOP10 LONG per-symbol, score>0,50 et AUC≥0,50, '
        'entrée open J+1 sans confirmation, SL5 %, sans TP/trailing/renforcement, sortie open11. '
        'Risque1,25 %, poids20 %,20positions,min50USD, plafond achats1×/capacitémargin2×, frais8pb/côté '
        'et financement6,5 % annuel. Sans B4, facteurs, corrélation ou limites sectorielles.', '',
        'La covariance porte sur60séances closes. Les positions détenues ne sont pas liquidées ou redimensionnées. '
        'Une cible de volatilité ne plafonne pas le DD. Le graphique indique le DD aux clôtures, '
        'le tableau le DD intraday. Toutes les années ont déjà été étudiées : résultats exploratoires, '
        'univers rétrospectif, intraday partiel/repli OHLC, conversions simplifiées. Aucun changement de production.', '',
        'Archives : `artifacts/research/us_q051_modulated_budget/20261130-v1`. '
        'Règles exactes et empreintes : `protocol.json`. Résultats par année : `annual-comparison.csv`. '
        'Baisse et reprise : `period-comparison.csv`. Courbes : `comparison.png`.']
    content = '\n'.join(lines)+'\n'
    (ROOT/'results.md').write_text(content, encoding='utf-8')
    Path('doc/backtesting/q051_budget_module_20261130.md').write_text(content, encoding='utf-8')
    marker = '<!-- Q051_MODULATED_BUDGET_20261130 -->'
    doc = Path('doc/ml/experiences_done.md')
    if marker not in doc.read_text(encoding='utf-8'):
        with doc.open('a', encoding='utf-8') as stream:
            stream.write('\n'+marker+'\n\n'+content)
    atomic_json(ROOT/'validation.json', dict(status='PASS', cases=list(CASES),
        unchanged_sources=True, every_applied_target_checked=True, production_changes=False))
    atomic_json(ROOT/'progress.json', dict(status='COMPLETED_EXPLORATORY', completed=3, total=3, cases=rows))
    print(json.dumps(rows, ensure_ascii=False), flush=True)


def plot(capital, rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(14, 10), sharex=True, gridspec_kw={'height_ratios':[2,1]})
    for r in rows:
        curve = capital[r['case']]
        axes[0].plot(curve.index, curve, lw=1.25, label=f"{r['label']} : {r['return_pct']:+.1f} %")
        axes[1].plot(curve.index, 100*(curve/curve.cummax().clip(lower=4000.)-1), lw=1.1)
    axes[0].set_title('Q051 TOP10 — socle Vol25 et renforcement Vol20')
    axes[0].set_ylabel('Capital (USD)')
    axes[0].legend(fontsize=8)
    axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:
        ax.grid(alpha=.2)
    fig.text(.07,.015,'2021–1 octobre 2026, 4 000 USD, frais inclus. Prix corrigés ; études exploratoires sur années déjà étudiées.\nMême SL5/open11, sans liquidation à la bascule ; aucun changement de production.', fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig(ROOT/'comparison.png', dpi=140)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', choices=['prepare','case','finish','all'], required=True)
    parser.add_argument('--case', choices=list(CASES))
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.phase == 'prepare':
        prepare()
    elif args.phase == 'case':
        run_case(args.case, args.pilot)
    elif args.phase == 'finish':
        finish()
    else:
        prepare()
        (ROOT/'logs').mkdir(exist_ok=True)
        active, failures = [], []
        for case in CASES:
            stream = (ROOT/'logs'/f'{case}.log').open('ab')
            child = subprocess.Popen([sys.executable,'-X','utf8','-u','-m',
                'scripts.research.us_q051_modulated_budget_20261130','--phase','case','--case',case],
                stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((case,child,stream))
        while active:
            for item in active[:]:
                case, child, stream = item
                if child.poll() is not None:
                    active.remove(item)
                    stream.close()
                    if child.returncode:
                        failures.append(case)
            done = [c for c in CASES if (result_path(c).parent/'modulation-validation.json').exists()]
            atomic_json(ROOT/'progress.json', dict(status='REPLAYING', completed=len(done), total=3,
                running=[c for c,_,_ in active], failed=failures,
                updated_at_utc=datetime.now(timezone.utc).isoformat()))
            if active:
                time.sleep(5)
        if failures:
            raise ValueError('Failed cases: '+', '.join(failures))
        finish()


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        ROOT.mkdir(parents=True, exist_ok=True)
        atomic_json(ROOT/'progress.json', dict(status='FAILED', error=str(exc)))
        raise
