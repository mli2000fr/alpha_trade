"""Étape 1 du protocole doc/backtesting/protocole_b_chevauchement_labels_20261215.md.

Réentraîne les modèles LONG par titre B29 sur les pools Oracle gelés du lot
us_q051_feature_groups/20261116-lot1. Aucun appel fournisseur, SQL, LLM ou
broker ; aucun modèle publié. À lancer depuis la racine qui contient
artifacts/research, par chemin de fichier :

    python <dépôt>/scripts/research/us_b_overlap_training_20261215.py --phase run --workers 5
"""
import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import pandas as pd
import requests

from scripts.research import us_q051_feature_groups_20261116 as base
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest

FG = base.ROOT
ROOT = Path('artifacts/research/us_b_overlap_training/20261215-v1')
VARIANTS = ['CONTROL', 'N10', 'LEAF200', 'ABSNET']
COLUMNS = ['date', 'symbol', 'long_probability', 'long_model_sha256', 'long_auc', 'long_auc_available_date',
           'long_auc_source', 'long_auc_model_sha256']


def logit(p):
    return np.log(p/(1-p)).reshape(-1, 1)


def fit_pair(fit, cal, cols, seed, position):
    """Same rows, clipping, calibrator and eligibility for the four variants."""
    from lightgbm import LGBMClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from modelFactory.oracle_path.directional_metrics import classification_metrics
    from modelFactory.oracle_path.named_prediction import predict_proba

    lo, hi = fit[cols].quantile(.01), fit[cols].quantile(.99)

    def clean(frame):
        return frame[cols].replace([np.inf, -np.inf], np.nan).clip(lo, hi, axis=1)

    def learner(leaf):
        return make_pipeline(SimpleImputer(strategy='median', keep_empty_features=True).set_output(transform='pandas'),
                             LGBMClassifier(n_estimators=120, max_depth=3, num_leaves=7, learning_rate=.03,
                                            min_child_samples=leaf, reg_alpha=1., reg_lambda=10., verbosity=-1,
                                            n_jobs=1, random_state=seed))

    x, y = clean(fit), fit.long.astype(int)
    weight = np.abs(fit.net.to_numpy(float))
    weight = np.minimum(weight, np.quantile(weight, .99))
    weight = weight/weight.mean()
    phase = position.reindex(fit.date).to_numpy() % 10
    members = {'CONTROL': [learner(60).fit(x, y)], 'LEAF200': [learner(200).fit(x, y)],
               'ABSNET': [learner(60).fit(x, y, lgbmclassifier__sample_weight=weight)],
               # A phase holding one class cannot train; at least five phases are required.
               'N10': [learner(6).fit(x[phase == k], y[phase == k]) for k in range(10) if y[phase == k].nunique() == 2]}
    result = {}
    for variant, models in members.items():
        if variant == 'N10' and len(models) < 5:
            result[variant] = 'FEWER_THAN_FIVE_PHASES'
            continue

        def raw(frame, models=models):
            values = clean(frame)
            return np.clip(np.mean([predict_proba(m, values, cols)[:, 1] for m in models], axis=0), 1e-6, 1-1e-6)

        cp = raw(cal)
        if np.std(cp) <= 1e-6:
            result[variant] = 'CONSTANT_CALIBRATION'
            continue
        calibrator = LogisticRegression(C=1., random_state=seed).fit(logit(cp), cal.long.astype(int))

        def probability(frame, raw=raw, calibrator=calibrator):
            return calibrator.predict_proba(logit(raw(frame)))[:, 1]

        result[variant] = (probability, classification_metrics(cal.long, probability(cal))['auc'], len(models))
    return result


def worker(key):
    from common.config_loader import replay_market_registry
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional as d
    plan = base.read(FG/'protocol.json')
    task = next(t for t in plan['tasks'] if t['key'] == key)
    folder = ROOT/'jobs'/key
    folder.mkdir(parents=True, exist_ok=True)
    if (folder/'done.json').exists():
        return
    try:
        for name in [task['source'], *task['future']]:
            if digest(Path(name)) != plan['sources'][name]:
                raise ValueError('Changed input '+name)
        year = task['year']
        item = plan['models'][str(year)]
        end = pd.Timestamp(min(plan['end'], f'{year}-12-31'))
        pieces = [pd.read_parquet(task['source'])]
        for path in task['future']:
            f = pd.read_parquet(path)
            pieces.append(f[f.date.gt(pd.Timestamp(item['training_end'])) & f.date.le(end)])
        bars = pd.concat(pieces, ignore_index=True)
        bars = base.repair_bars(bars[bars.symbol.isin(task['symbols']) & bars.date.le(end)])
        benchmark = pd.read_parquet(item['benchmark'])
        original = base.read(base.ORIGINAL/'protocol.json')
        following = (Path(original['models'][str(year+1)]['benchmark']) if year < 2026
                     else base.FEATURE_2026/'directional/benchmark.parquet')
        newer = pd.read_parquet(following)
        benchmark = pd.concat([benchmark, newer[newer.date.gt(benchmark.date.max())]], ignore_index=True)
        if benchmark.date.duplicated().any():
            raise ValueError('Duplicate benchmark')
        pool = pd.read_parquet(FG/'years'/str(year)/'pool.parquet')
        registry = load_security_discontinuities()
        # The archived B cohort is the common eligibility: the original lot also
        # dropped pairs whose T0 or A calibration was constant.
        frozen = {(r['symbol'], r['model_year']) for r in base.read(FG/'jobs'/key/'models.json')['models']
                  if r['variant'] == 'B'}
        cols = [*d.INPUTS, *base.GROUPS['B']]
        rows = {v: [] for v in VARIANTS}
        labels, abstained, pairs = [], [], 0
        with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)), \
                patch.object(requests.Session, 'request', base.no_http):
            calendar = nyse_sessions(pd.Timestamp(item['training_start']).date(), end.date())
            position = pd.Series(np.arange(len(calendar)), index=pd.DatetimeIndex(calendar))
            for n, (symbol, g) in enumerate(bars.groupby('symbol')):
                atomic_json(folder/'progress.json', dict(status='TRAINING', symbol=symbol, completed=n,
                                                         total=len(task['symbols'])))
                f = base.common_panel(g, benchmark, calendar)
                targets = d.labels(g, calendar, d.Settings(horizon_sessions=10), registry.get(symbol, ()),
                                   include_net=True)
                panel = f.merge(targets, on='date', how='left', validate='one_to_one')
                wanted = pool[pool.symbol.eq(symbol)][['date', 'symbol']].merge(f, on=['date', 'symbol'],
                                                                              validate='one_to_one')
                for model_year, a in wanted.groupby(wanted.date.dt.year):
                    if (symbol, int(model_year)) not in frozen:
                        continue
                    fit, cal = d.split(panel, int(model_year), 'long')
                    if (not fit.available.lt(pd.Timestamp(model_year-1, 1, 1)).all()
                            or not cal.available.lt(pd.Timestamp(model_year, 1, 1)).all()):
                        raise ValueError('Future label in fit or calibration')
                    available = str(cal.available.max().date())
                    if not a.date.gt(pd.Timestamp(available)).all():
                        raise ValueError('Future fitted model')
                    pairs += 1
                    for variant, value in fit_pair(fit, cal, cols, item['seed'], position).items():
                        if isinstance(value, str):
                            abstained.append(dict(symbol=symbol, year=int(model_year), variant=variant, reason=value))
                            continue
                        probability, auc, members = value
                        identity = hashlib.sha256(f'{variant}|{symbol}|{model_year}'.encode()).hexdigest()
                        p = a[['date', 'symbol']].copy()
                        p['long_probability'] = probability(a)
                        p['long_model_sha256'] = identity
                        p['long_auc'] = auc
                        p['long_auc_available_date'] = available
                        p['long_auc_source'] = 'calibration'
                        p['long_auc_model_sha256'] = identity
                        rows[variant].append(p)
                labels.append(panel[panel.date.isin(wanted.date)][['date', 'symbol', 'available', 'long', 'net']])
        outputs = {}
        for variant, parts in rows.items():
            frame = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLUMNS)
            frame.to_parquet(folder/(variant+'.parquet'), index=False)
            outputs[variant+'.parquet'] = digest(folder/(variant+'.parquet'))
        pd.concat(labels, ignore_index=True).to_parquet(folder/'labels.parquet', index=False)
        outputs['labels.parquet'] = digest(folder/'labels.parquet')
        # Witness identity against the archived B probabilities, before anything is trusted.
        old = pd.read_parquet(FG/'jobs'/key/'B-probabilities.parquet')
        new = pd.read_parquet(folder/'CONTROL.parquet')
        both = old.merge(new, on=['date', 'symbol'], how='outer', suffixes=('_old', '_new'), indicator=True)
        gap = 0.
        if len(both):
            gap = float(max((both.long_probability_old-both.long_probability_new).abs().max(),
                            (both.long_auc_old-both.long_auc_new).abs().max()))
        if not both._merge.eq('both').all() or not gap <= 2e-8:
            raise ValueError(f'CONTROL identity failed: rows {both._merge.value_counts().to_dict()} gap {gap}')
        atomic_json(folder/'done.json', dict(status='PASS', outputs=outputs, pairs=pairs, identity_rows=len(both),
                                             identity_gap=gap, abstained=abstained))
        atomic_json(folder/'progress.json', dict(status='COMPLETED'))
    except BaseException as exc:
        atomic_json(folder/'progress.json', dict(status='FAILED', error_type=type(exc).__name__, error=str(exc)))
        raise


def run(workers, keys=None):
    plan = base.read(FG/'protocol.json')
    todo = [t['key'] for t in plan['tasks'] if (keys is None or t['key'] in keys)
            and not (ROOT/'jobs'/t['key']/'done.json').exists()]
    total = len(todo)
    (ROOT/'logs').mkdir(parents=True, exist_ok=True)
    active = []
    while todo or active:
        while todo and len(active) < workers:
            key = todo.pop(0)
            log = (ROOT/'logs'/(key+'.log')).open('ab')
            active.append((key, subprocess.Popen([sys.executable, '-X', 'utf8', '-u', str(Path(__file__).resolve()),
                                                  '--phase', 'worker', '--key', key], stdout=log, stderr=log), log))
        for entry in active[:]:
            key, process, log = entry
            if process.poll() is None:
                continue
            log.close()
            active.remove(entry)
            if process.returncode:
                for _, other, stream in active:
                    other.terminate()
                    stream.close()
                raise RuntimeError('Worker failed: '+key)
        atomic_json(ROOT/'progress.json', dict(status='TRAINING', remaining=len(todo)+len(active), total=total,
                                               updated_at_utc=datetime.now(timezone.utc).isoformat()))
        time.sleep(2)
    atomic_json(ROOT/'progress.json', dict(status='TRAINED', total=total))


def assemble():
    from backtesting.per_symbol_selection import PerSymbolSelection, select_per_symbol
    plan = base.read(FG/'protocol.json')
    labels = []
    for variant in VARIANTS:
        signals, rankings = [], []
        for year in range(2021, 2027):
            parts = []
            for task in (t for t in plan['tasks'] if t['year'] == year):
                folder = ROOT/'jobs'/task['key']
                for file, expected in base.read(folder/'done.json')['outputs'].items():
                    if digest(folder/file) != expected:
                        raise ValueError('Changed training output')
                parts.append(pd.read_parquet(folder/(variant+'.parquet')))
                if variant == 'CONTROL':
                    labels.append(pd.read_parquet(folder/'labels.parquet'))
            scores = pd.read_parquet(FG/'years'/str(year)/'oracle.parquet')
            ranking = scores.merge(pd.concat(parts, ignore_index=True), on=['date', 'symbol'], how='left',
                                   validate='one_to_one')
            ranking['short_probability'] = np.nan
            selected = select_per_symbol(ranking, PerSymbolSelection(oracle_top_n=179, long_top_n=10, allow_short=False,
                                                                     min_long_probability=.5, min_long_auc=.5))
            selected['entry_year'] = year
            rankings.append(selected[selected.oracle_rank.le(179)])
            signals.append(selected[selected.selected])
        folder = ROOT/'variants'/variant
        folder.mkdir(parents=True, exist_ok=True)
        chosen = pd.concat(signals, ignore_index=True)
        chosen.to_parquet(folder/'signals.parquet', index=False)
        pd.concat(rankings, ignore_index=True).to_parquet(folder/'pool.parquet', index=False)
        if variant == 'CONTROL':
            old = pd.read_parquet(FG/'variants/B/signals.parquet')
            a = old[['trade_date', 'symbol', 'rank']].astype({'rank': int}).sort_values(['trade_date', 'symbol'])
            b = chosen.rename(columns={'date': 'trade_date'})[['trade_date', 'symbol', 'rank']].astype(
                {'rank': int}).sort_values(['trade_date', 'symbol'])
            if not a.reset_index(drop=True).equals(b.reset_index(drop=True)):
                raise ValueError('CONTROL selection differs from archived B signals')
    pd.concat(labels, ignore_index=True).drop_duplicates(['date', 'symbol']).to_parquet(ROOT/'labels.parquet', index=False)
    atomic_json(ROOT/'selection-validation.json', dict(status='PASS', control_selection_identical=True))


def analyse():
    labels = pd.read_parquet(ROOT/'labels.parquet')[['date', 'symbol', 'net', 'long']]
    pools = {}
    for variant in VARIANTS:
        pool = pd.read_parquet(ROOT/'variants'/variant/'pool.parquet').merge(labels, on=['date', 'symbol'], how='left')
        pools[variant] = pool[pool.net.notna()]
    days = np.sort(pools['CONTROL'].date.unique())
    block = pd.Series(np.arange(len(days))//10, index=days)
    rng = np.random.default_rng(20261215)
    draws = rng.integers(0, block.max()+1, size=(5000, block.max()+1))

    def sums(pool):
        chosen = pool[pool.selected]
        g = chosen.groupby(block.reindex(chosen.date).to_numpy()).net.agg(['sum', 'count'])
        return g.reindex(range(block.max()+1), fill_value=0).to_numpy()

    def ic(pool):
        scored = pool[pool.long_probability.notna()]
        daily = scored.groupby('date').filter(lambda x: len(x) >= 20).groupby('date').apply(
            lambda x: x.long_probability.rank().corr(x.net.rank()), include_groups=False)
        return float(daily.mean())

    control = sums(pools['CONTROL'])
    report = []
    for variant in VARIANTS:
        pool = pools[variant]
        chosen = pool[pool.selected]
        current = sums(pool)
        row = dict(variante=variant, signaux=len(chosen), gain_net_moyen=100*chosen.net.mean(),
                   gagnants=100*chosen.long.mean(), ic_pool=ic(pool), titres=chosen.symbol.nunique())
        crisis = chosen[(chosen.date >= '2024-11-26') & (chosen.date <= '2025-04-07')]
        row.update(crise_signaux=len(crisis), crise_net=100*crisis.net.mean(), crise_gagnants=100*crisis.long.mean())
        yearly = 100*chosen.groupby(chosen.date.dt.year).net.mean()
        row.update({f'net_{int(y)}': float(v) for y, v in yearly.items()})
        if variant != 'CONTROL':
            base_row = report[0]
            a, b = current[draws].sum(axis=1), control[draws].sum(axis=1)
            diff = 100*(a[:, 0]/a[:, 1]-b[:, 0]/b[:, 1])
            years = [row[k]-base_row[k] for k in row if k.startswith('net_2') and k != 'net_2020']
            common = chosen.merge(pools['CONTROL'][pools['CONTROL'].selected][['date', 'symbol']], on=['date', 'symbol'])
            row.update(ecart=row['gain_net_moyen']-base_row['gain_net_moyen'], borne_basse_983=float(np.quantile(diff, .017)),
                       part_tirages_positifs=float((diff > 0).mean()), annees_favorables=int(sum(v > 0 for v in years)),
                       ratio_signaux=len(chosen)/base_row['signaux'], signaux_communs=len(common))
            row.update(c1=bool(row['borne_basse_983'] > 0), c2=bool(row['annees_favorables'] >= 4),
                       c3=bool(row['ratio_signaux'] >= .8), c4=bool(row['ic_pool'] >= base_row['ic_pool']))
            row['admise'] = bool(row['c1'] and row['c2'] and row['c3'] and row['c4'])
        report.append(row)
    frame = pd.DataFrame(report)
    frame.to_csv(ROOT/'etape1.csv', index=False, sep=';', decimal=',', encoding='utf-8-sig')
    atomic_json(ROOT/'etape1.json', report)
    pd.set_option('display.width', 250)
    print(frame.set_index('variante').T.round(4).to_string())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', choices=['worker', 'run', 'assemble', 'analyse'], required=True)
    parser.add_argument('--key')
    parser.add_argument('--keys', nargs='*')
    parser.add_argument('--workers', type=int, default=5)
    args = parser.parse_args()
    if args.phase == 'worker':
        worker(args.key)
    elif args.phase == 'run':
        run(args.workers, args.keys)
    elif args.phase == 'assemble':
        assemble()
    else:
        analyse()
