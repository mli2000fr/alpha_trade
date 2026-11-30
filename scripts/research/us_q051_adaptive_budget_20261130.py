"""Three predeclared protective policies against corrected-price Q051 TOP10.

Annual models/signals/price archives are immutable. Four actual economic
replays, including an identity control. No SQL, provider calls or broker orders.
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
from scripts.research.q051_adaptive_budget_20261130 import CASES, market_states, AdaptiveBudget
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT = Path('artifacts/research/us_q051_adaptive_budget/20261130-v1')
SOURCE = replay.ROOT
LABELS = {'CONTROL': 'Q051 TOP10 témoin recalculé', **CASES,
    'VOL20': 'Vol20 permanent, sans régime', 'VOL20_REGIME': 'Vol20 + régime permanents'}
RUNS = ['CONTROL', *CASES]
SPECS = {
    'VOL30': dict(target=.30, signal='Always qualified', recovery='Not applicable'),
    'SWITCH_VOL': dict(target=.20, signal='SPY annualized std20 >25%, two consecutive closes',
        recovery='SPY annualized std20 <20%, three consecutive closes'),
    'SWITCH_TREND': dict(target=.20, signal='SPY close <98% SMA200 AND return20<0, two consecutive closes',
        recovery='SPY close >EMA20 AND return5>0, three consecutive closes'),
}


def read(path):
    return replay.read(path)


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (ROOT/'protocol.json').exists():
        replay.verify(read(ROOT/'protocol.json')['files'])
        return
    if read(SOURCE/'validation.json')['status'] != 'PASS':
        raise ValueError('Corrected references not qualified')
    old = read(SOURCE/'protocol.json')
    replay.verify(old['files'])
    close = pd.read_parquet(SOURCE/'inputs/close.parquet')
    inputs = ROOT/'inputs'
    inputs.mkdir(exist_ok=True)
    sources = dict(old['files'])
    for case in CASES:
        states = market_states(close.SPY, case)
        if not states.loc['2020-12-31':'2026-09-30'].qualified.all():
            raise ValueError('Market warmup insufficient')
        for cut in ['2021-12-31', '2022-06-30', '2024-12-31', '2025-06-30']:
            pd.testing.assert_frame_equal(states.loc[:cut], market_states(close.SPY.loc[:cut], case))
        path = inputs/f'{case}-states.parquet'
        states.to_parquet(path)
        sources[str(path)] = digest(path)
    for path in [Path(__file__), Path('scripts/research/q051_adaptive_budget_20261130.py'),
                 Path('tests/test_q051_adaptive_budget.py'), SOURCE/'validation.json']:
        sources[str(path)] = digest(path)
    # Separate small run directories. Frozen parquet files are copied without
    # any rewriting; intraday tapes stay at their existing read-only locations.
    for case in RUNS:
        root = ROOT/'variants'/case
        (root/'inputs').mkdir(parents=True, exist_ok=True)
        for name in ['open', 'high', 'low', 'close', 'volume', 'sectors', 'actions', 'signals-Q051_TOP10']:
            origin = SOURCE/'inputs'/f'{name}.parquet'
            target = root/'inputs'/origin.name
            shutil.copyfile(origin, target)
            sources[str(target)] = digest(target)
        shutil.copyfile(SOURCE/'tapes.json', root/'tapes.json')
        sources[str(root/'tapes.json')] = digest(root/'tapes.json')
    plan = {**old, 'files': sources, 'study': 'Q051 TOP10: three fixed risk budgets and identity control',
        'cases': RUNS, 'rules': SPECS, 'parameters_frozen_before_replay': True,
        'no_threshold_grid': True, 'decision_at': 'Close J, effective opening J+1',
        'held_positions': 'Unchanged SL5 and open11; no forced liquidation or new stop',
        'unprotected': 'Native Q051 sizing, no vol budget or SPY entry gate',
        'protected': 'Only covariance60 portfolio target20%; no additional SMA200 entry gate',
        'other_risk': 'Unchanged 1.25%/entry,20%/symbol,20 positions,min50USD,buy cap1x,margin capacity2x',
        'same_models_signals': True, 'initial_state': 'OFF; causal warmup from2019, no annual reset',
        'all_years_previously_explored': True, 'independent_holdout': False,
        'created_at_utc': datetime.now(timezone.utc).isoformat()}
    atomic_json(ROOT/'protocol.json', plan)
    for case in RUNS:
        atomic_json(ROOT/'variants'/case/'protocol.json', plan)
    atomic_json(ROOT/'preflight.json', dict(status='PASS', prefix_checks=12,
        unchanged_sources=True, no_provider_calls=True, no_SQL=True, production_changes=False))
    atomic_json(ROOT/'progress.json', dict(status='READY', total=len(RUNS), completed=0))


def run_case(case, pilot=False):
    import backtesting.winner_portfolio_budget as policies
    root = ROOT/'variants'/case
    receipts = []
    native = policies.replay_protections

    def build(close, **kwargs):
        if kwargs.get('target') is not None or kwargs.get('regime') is not False or kwargs.get('daily_entry') is not True:
            raise ValueError('Unexpected baseline overlays')
        if case == 'CONTROL':
            receipts.append(dict(control=True))
            return native(close, **kwargs)
        states = pd.read_parquet(ROOT/'inputs'/f'{case}-states.parquet')
        pd.testing.assert_frame_equal(states, market_states(close.SPY, case))
        receipts.append(dict(case=case, policy='AdaptiveBudget', gate=None))
        return AdaptiveBudget(close, states), None

    with patch.object(replay, 'ROOT', root), patch.object(policies, 'replay_protections', build):
        replay.run_case('Q051_TOP10', pilot=pilot)
    out = root/('pilot' if pilot else 'cases')/'Q051_TOP10'/'result'
    if receipts:
        atomic_json(out/'overlay-receipt.json', receipts)
    elif not (out/'overlay-receipt.json').exists():
        raise ValueError('Missing applied policy evidence')
    report = read(out/'report.json')
    report.update(research_case=case, label=LABELS[case], adaptive_policy=SPECS.get(case),
        finished_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(out/'report.json', report)
    with patch.object(replay, 'ROOT', root):
        replay.validate_case('Q051_TOP10', pilot=pilot)
    if not pilot:
        expected = deepcopy(read(SOURCE/'cases/Q051_TOP10/result/configuration.json')['portfolio'])
        if read(out/'configuration.json')['portfolio'] != expected:
            raise ValueError('Base configuration changed')
        if case == 'CONTROL':
            for name in ['equity-daily.csv', 'trades.csv', 'events.csv']:
                pd.testing.assert_frame_equal(pd.read_csv(out/name), pd.read_csv(SOURCE/'cases/Q051_TOP10/result'/name))
        else:
            audit = pd.read_csv(out/'portfolio-risk-decisions.csv')
            if (audit.final_quantity > audit.native_quantity).any():
                raise ValueError('Overlay enlarged position')
            times = pd.to_datetime(audit.time, utc=True).dt.tz_convert('America/New_York').dt.date
            if not (pd.to_datetime(audit.signal_date).dt.date < times).all():
                raise ValueError('Signal used on same session')
            used = audit.covariance_end.notna()
            if not (pd.to_datetime(audit.loc[used, 'covariance_end']) <= pd.to_datetime(audit.loc[used, 'signal_date'])).all():
                raise ValueError('Future covariance')
            states = pd.read_parquet(ROOT/'inputs'/f'{case}-states.parquet')
            actual = states.reindex(pd.to_datetime(audit.signal_date)).reset_index(drop=True)
            if not np.array_equal(audit.active, actual.active):
                raise ValueError('Applied state differs from frozen market state')
        atomic_json(out.parent/'overlay-validation.json', dict(status='PASS', case=case,
            native_control_identical=case == 'CONTROL', same_base_configuration=True,
            prior_session_only=True, no_position_enlargement=True, no_forced_liquidation=True))
    return report


def result_path(case):
    if case == 'VOL20':
        return Path('artifacts/research/us_q051_vol20_only/20261129-v1/cases/Q051_TOP10/result')
    if case == 'VOL20_REGIME':
        return SOURCE/'cases/VOL20_TOP10/result'
    return ROOT/'variants'/case/'cases/Q051_TOP10/result'


def finish():
    rows, curves, annual, episodes = [], [], [], []
    for case in [*RUNS, 'VOL20', 'VOL20_REGIME']:
        out = result_path(case)
        report = read(out/'report.json')
        if read(out.parent/'validation.json')['status'] != 'PASS':
            raise ValueError('Accounting/price check failed')
        row = dict(case=case, label=LABELS[case], **{k: report.get(k) for k in [
            'final_equity', 'return_pct', 'max_drawdown_pct', 'win_pct', 'closed_lot_trades',
            'average_gross_equity_ratio', 'average_gross_capital', 'costs']})
        equity = pd.read_csv(out/'equity-daily.csv', index_col=0, parse_dates=True).equity
        row['closing_max_dd_pct'] = float(100 * (equity / equity.cummax().clip(lower=4000.) - 1).min())
        curves.append(equity.rename(case))
        a = pd.read_csv(out/'annual-summary.csv').assign(case=case)
        annual.append(a)
        for start, end, label in [('2022-06-01', '2022-12-30', 'mi-fin2022'),
                                  ('2025-01-01', '2025-06-30', 'debut-mi2025'),
                                  ('2025-07-01', '2026-10-01', 'reprise2025-2026')]:
            window = equity.loc[start:end]
            opening = equity.loc[equity.index < pd.Timestamp(start)].iloc[-1]
            path = pd.concat([pd.Series([opening]), window.reset_index(drop=True)])
            episodes.append(dict(case=case, window=label, start=start, end=end,
                return_pct=100 * (window.iloc[-1]/opening-1),
                window_closing_dd_pct=100 * (path/path.cummax()-1).min()))
        if case in CASES:
            states = pd.read_parquet(ROOT/'inputs'/f'{case}-states.parquet').loc['2020-12-31':'2026-09-30']
            row.update(active_pct=100 * states.active.mean(), on_events=int(states.transition.eq('ON').sum()),
                       off_events=int(states.transition.eq('OFF').sum()))
            states.loc[states.transition.ne('')].to_csv(ROOT/f'{case}-transitions.csv')
        rows.append(row)
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv', index=False)
    pd.concat(annual, ignore_index=True).to_csv(ROOT/'annual-comparison.csv', index=False)
    pd.DataFrame(episodes).to_csv(ROOT/'difficult-periods.csv', index=False)
    capital = pd.concat(curves, axis=1)
    capital.to_csv(ROOT/'capital-curves.csv')
    # History registration is serialized here, after all economic checks.
    from ihm.services.backtesting_import import import_continuous_winner
    for case in RUNS:
        folder = result_path(case).parent
        record = import_continuous_winner(folder, run_id='20261130_q051_adaptive_'+case.lower(),
            label=LABELS[case]+' — Q051 TOP10 — prix corrigés — 2021–2026', result_subdir='result')
        atomic_json(folder/'ihm.json', dict(run_id=record['run_id']))
    plot(capital, rows)
    lines = ['# Protection adaptative de Q051 TOP10', '',
        '2021 au 1er octobre 2026, 4000 USD continus, prix corrigés et modèles annuels conservés. '
        'Trois règles fixées avant le replay, avec reproduction exacte du témoin. '
        'La protection réduit uniquement les nouveaux achats. Les positions détenues gardent SL5 et sortie open11.', '',
        '| Variante | Capital final | Rendement | DD intraday | Taux gagnant | Exposition moyenne |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:
        lines.append(f"| {r['label']} | {r['final_equity']:.2f} $ | {r['return_pct']:+.2f} % | {r['max_drawdown_pct']:.2f} % | {r['win_pct']:.2f} % | {100*r['average_gross_equity_ratio']:.2f} % |")
    lines += ['', '## Règles et limites', '',
        'Vol30 permanent : covariance des 60 dernières séances, cible annualisée 30 %. '
        'Bascule volatilité : activation après deux clôtures avec volatilité SPY20 annualisée >25 %, '
        'désactivation après trois clôtures <20 %. '
        'Bascule tendance : activation après deux clôtures SPY sous98 % SMA200 et rendement20 négatif ; '
        'désactivation après trois clôtures au-dessus EMA20 et rendement5 positif. '
        'Pendant chaque bascule : cible portefeuille20 %, sans filtre SMA200 additionnel. '
        'Clôture J utilisée à J+1. Aucun choix rétrospectif entre les règles.', '',
        'Seules ces tailles changent : mêmes candidats TOP10 % Oracle H10 vers TOP10 LONG per-symbol, '
        'score>0,50, AUC≥0,50 ; entrée ouverture J+1 sans confirmation ; SL5 %, sans TP ni trailing ; '
        'sortie open11 ; risque1,25 %, poids20 %,20positions,min50 USD, plafond achats1×/capacitémargin2×. '
        'Sans B4, facteurs, corrélation ou limites sectorielles. Frais8pb/côté et financement6,5 % annuel.', '',
        'Le tableau donne le DD intraday ; les courbes de DD sont aux clôtures. '
        'Les épisodes ciblés et les résultats annuels sont conservés séparément. '
        'La cible de volatilité ne garantit ni un DD maximal ni un rendement. '
        'Toutes les années ont déjà été explorées : aucun holdout indépendant. '
        'Univers rétrospectif, unités de prix ajustées et conversions simplifiées, intraday partiel avec repli OHLC. '
        'Aucun changement de production, SQL, fournisseur, LLM ou ordre broker.', '',
        'Archives : `artifacts/research/us_q051_adaptive_budget/20261130-v1`. '
        'Protocole complet : `protocol.json`. Calendriers ON/OFF : `*-transitions.csv`. '
        'Résultats par année : `annual-comparison.csv`. Épisodes : `difficult-periods.csv`.']
    content = '\n'.join(lines) + '\n'
    (ROOT/'results.md').write_text(content, encoding='utf-8')
    Path('doc/backtesting/q051_protection_adaptative_20261130.md').write_text(content, encoding='utf-8')
    marker = '<!-- Q051_ADAPTIVE_BUDGET_20261130 -->'
    path = Path('doc/ml/experiences_done.md')
    if marker not in path.read_text(encoding='utf-8'):
        with path.open('a', encoding='utf-8') as stream:
            stream.write('\n'+marker+'\n\n'+content)
    atomic_json(ROOT/'validation.json', dict(status='PASS', cases=RUNS, control_identical=True,
        causal_prefix_checks=12, same_prices_models_signals=True, production_changes=False))
    atomic_json(ROOT/'progress.json', dict(status='COMPLETED_EXPLORATORY', completed=len(RUNS), total=len(RUNS), cases=rows))
    print(json.dumps(rows, ensure_ascii=False), flush=True)


def plot(capital, rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, (ax, dd) = plt.subplots(2, 1, figsize=(13, 9), sharex=True, gridspec_kw={'height_ratios': [2, 1]})
    for row in rows:
        curve = capital[row['case']]
        ax.plot(curve.index, curve, label=f"{row['label']} : {row['return_pct']:+.1f} %", linewidth=1.3)
        dd.plot(curve.index, 100*(curve/curve.cummax().clip(lower=4000.)-1), linewidth=1.1)
    ax.set_title('Q051 TOP10 — protection permanente ou adaptative')
    ax.set_ylabel('Capital ($)')
    ax.legend(fontsize=8)
    dd.set_ylabel('DD aux clôtures (%)')
    ax.grid(alpha=.2)
    dd.grid(alpha=.2)
    fig.text(.07, .01, '2021–1 octobre 2026, capital 4 000 $, frais inclus, prix corrigés. Recherche exploratoire ; exécution simplifiée.', fontsize=9)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(ROOT/'comparison.png', dpi=150)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=['prepare', 'case', 'finish', 'all'], required=True)
    p.add_argument('--case', choices=RUNS)
    p.add_argument('--pilot', action='store_true')
    p.add_argument('--workers', type=int, default=3)
    args = p.parse_args()
    if args.phase == 'prepare':
        prepare()
    elif args.phase == 'case':
        run_case(args.case, args.pilot)
    elif args.phase == 'finish':
        finish()
    else:
        prepare()
        pending = list(RUNS)
        active, failed = [], []
        (ROOT/'logs').mkdir(exist_ok=True)
        while pending or active:
            while pending and len(active) < max(1, min(args.workers, 4)):
                case = pending.pop(0)
                stream = (ROOT/'logs'/f'{case}.log').open('ab')
                process = subprocess.Popen([sys.executable, '-X', 'utf8', '-u', '-m',
                    'scripts.research.us_q051_adaptive_budget_20261130', '--phase', 'case', '--case', case],
                    stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                active.append((case, process, stream))
            for item in active[:]:
                case, process, stream = item
                if process.poll() is not None:
                    stream.close()
                    active.remove(item)
                    if process.returncode:
                        failed.append(case)
            done = [c for c in RUNS if (result_path(c).parent/'overlay-validation.json').exists()]
            atomic_json(ROOT/'progress.json', dict(status='REPLAYING', completed=len(done), total=len(RUNS),
                running=[c for c, _, _ in active], pending=pending, failed=failed, updated_at_utc=datetime.now(timezone.utc).isoformat()))
            if active:
                time.sleep(5)
        if failed:
            raise ValueError('Failed replays: '+', '.join(failed))
        finish()


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        ROOT.mkdir(parents=True, exist_ok=True)
        atomic_json(ROOT/'progress.json', dict(status='FAILED', error=str(exc)))
        raise
