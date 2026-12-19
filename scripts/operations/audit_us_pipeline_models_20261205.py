"""Read frozen Oracle/directional archives; never train, change SQL or call a broker."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


ROOT = Path('artifacts/models/model-factory-20261118172104-2f6a31/oracle_path')
OUT = Path('artifacts/operations/us_pipeline_audit_20261205')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def metrics(frame):
    y = frame.label.to_numpy(float)
    p = frame.probability.to_numpy(float)
    return dict(rows=len(frame), symbols=int(frame.symbol.nunique()),
                dates=int(frame.date.nunique()), observed_profitable_rate=float(y.mean()),
                mean_predicted_probability=float(p.mean()),
                auc=float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else None,
                brier=float(np.mean((p-y)**2)),
                base_rate_brier=float(y.mean()*(1-y.mean())))


def actionability(oracle):
    """Change only the measurement origin, from J close to observable J+1 open."""
    bench = pd.read_parquet(ROOT/'directional/benchmark.parquet', columns=['date'])
    calendar = pd.DatetimeIndex(bench.date).sort_values().unique()
    start, end = oracle.date.min(), oracle.date.max()+pd.Timedelta(days=24)
    calendar = calendar[(calendar >= start) & (calendar <= end)]
    frames = []
    for path in sorted((ROOT/'chunks').glob('*/bars.parquet')):
        bars = pd.read_parquet(path, filters=[('date', '>=', start), ('date', '<=', end)],
                               columns=['date', 'symbol', 'open', 'high', 'low', 'close', 'adj_close'])
        for symbol, group in bars.groupby('symbol'):
            if symbol not in set(oracle.symbol):
                continue
            a = group.set_index('date').reindex(calendar)
            factor = a.adj_close.fillna(a.close)/a.close
            window = np.lib.stride_tricks.sliding_window_view
            high = window((a.high*factor).to_numpy(float), 11)[:, 1:]
            low = window((a.low*factor).to_numpy(float), 11)[:, 1:]
            op = window((a.open*factor).to_numpy(float), 11)[:, 1]
            close = window((a.close*factor).to_numpy(float), 11)[:, 0]
            up = np.maximum(0, high.max(axis=1)/close-1)
            down = np.maximum(0, 1-low.min(axis=1)/close)
            amplitude = np.maximum(up, down)
            post = np.maximum(high.max(axis=1)/op-1, 1-low.min(axis=1)/op)
            peak_day = np.where(up >= down, high.argmax(axis=1)+1, low.argmin(axis=1)+1)
            frames.append(pd.DataFrame(dict(date=calendar[:-10], symbol=symbol, rebuilt_amplitude=amplitude,
                                           post_open_amplitude=post, gap=op/close-1, extreme_session=peak_day)))
    merged = oracle.merge(pd.concat(frames, ignore_index=True), on=['date', 'symbol'], validate='one_to_one')
    good = merged.dropna(subset=['path_amplitude', 'rebuilt_amplitude', 'post_open_amplitude', 'gap']).copy()
    delta = (good.path_amplitude-good.rebuilt_amplitude).abs()
    if not delta.le(1e-8).all():
        raise ValueError('Rebuilt frozen price origin does not match archived path amplitude')
    return dict(rows=len(good), original_pool=len(oracle),
                mean_amplitude_from_J_close_pct=100*float(good.path_amplitude.mean()),
                mean_amplitude_from_J1_open_pct=100*float(good.post_open_amplitude.mean()),
                mean_absolute_overnight_gap_pct=100*float(good.gap.abs().mean()),
                share_gap_at_least_half_original_amplitude=float((good.gap.abs() >= .5*good.path_amplitude).mean()),
                share_extreme_in_first_session=float(good.extreme_session.eq(1).mean()),
                limits='Ex post diagnostic, not capturable PnL. Future high/low chronology within daily bars is unknown; SL and costs are not applied here.')


def main():
    manifest_path = ROOT/'directional/manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    records = [r for r in manifest['models'] if r['year'] == 2026 and r['side'] == 'long']
    aucs = {r['symbol']: r['metrics']['calibration']['auc'] for r in records}
    model_hashes = {r['symbol']: r['sha256'] for r in records}
    parts = []
    for r in manifest['oos_files']:
        path = ROOT/r['path']
        if sha(path) != r['sha256']:
            raise ValueError(f'Changed archive: {path}')
        a = pd.read_parquet(path, filters=[('model_year', '==', 2026), ('side', '==', 'long')])
        if not a.empty:
            parts.append(a)
    long = pd.concat(parts, ignore_index=True)
    assert not long.duplicated(['date', 'symbol']).any()
    assert long.model_sha256.eq(long.symbol.map(model_hashes)).all()
    oracle_path = ROOT/'oof_predictions.parquet'
    oracle = pd.read_parquet(oracle_path, columns=['date', 'symbol', 'proba_path_extreme', 'fold_start', 'path_amplitude'])
    oracle = oracle.loc[oracle.date.dt.year.eq(2026)].copy()
    assert not oracle.duplicated(['date', 'symbol']).any()
    oracle = oracle.sort_values(['date', 'proba_path_extreme', 'symbol'], ascending=[True, False, True])
    oracle['oracle_rank'] = oracle.groupby('date').cumcount()+1
    oracle = oracle.loc[oracle.oracle_rank.le(179)].copy()
    merged = oracle.merge(long, on=['date', 'symbol'], how='left', validate='one_to_one', indicator=True)
    complete = merged.loc[merged['_merge'].eq('both')].copy()
    complete['calibration_auc'] = complete.symbol.map(aucs)
    ranked = complete.sort_values(['date', 'probability', 'oracle_rank', 'symbol'],
                                  ascending=[True, False, True, True]).copy()
    ranked['long_rank'] = ranked.groupby('date').cumcount()+1
    chosen = ranked.loc[ranked.long_rank.le(10) & ranked.probability.gt(.5)
                        & ranked.calibration_auc.ge(.5)].copy()
    # One common date phase per 11 sessions: labels from successive sampled dates do not overlap.
    dates = sorted(complete.date.unique())
    independent_dates = set(dates[::11])
    buckets = []
    complete['bucket'] = pd.cut(complete.probability, [0, .5, .6, .7, .8, .9, 1], include_lowest=True)
    for bucket, group in complete.groupby('bucket', observed=True):
        buckets.append(dict(bucket=str(bucket), **metrics(group)))
    output = dict(
        scope='Descriptive complete-case 2026 out-of-training labels inside archived causal Oracle OOF TOP179; no GPT, risk, actual fills, or portfolio replay',
        target='Net profit at SL5 or open11, entry open J+1, fixed archived fee per leg; not simply positive close H10',
        model_batch_id=ROOT.parent.name,
        first_date=str(complete.date.min().date()), last_date=str(complete.date.max().date()),
        oracle_pool_rows=len(merged), evaluable_rows=len(complete),
        missing_directional_rows=len(merged)-len(complete),
        all_2026_directional=metrics(long), oracle_top179=metrics(complete),
        evaluable_pool_top10_proxy_score_gt05_auc_ge05=metrics(chosen),
        nonoverlap_common_phase=dict(oracle=metrics(complete.loc[complete.date.isin(independent_dates)]),
                                    selected=metrics(chosen.loc[chosen.date.isin(independent_dates)])),
        calibration_buckets=buckets,
        per_symbol_auc_median=dict(calibration=float(np.median([r['metrics']['calibration']['auc'] for r in records])),
                                   oos=float(np.median([r['metrics']['oos']['auc'] for r in records]))),
        limitations=['Same 2026 previously explored: not a fresh research holdout.',
                     'Conditional pool and selected rows are candidate signals, not executed portfolio trades.',
                     'Complete-case ranking: excluded rows have no archived evaluable directional outcome; unknown scores could have occupied a TOP10 slot. This proxy is not an exact replay of all historical candidate selections.',
                     'Pooled AUC includes cross-symbol differences; probabilities are independently calibrated per symbol.',
                     'Daily labels overlap H10; the sampled common phase has few independent time blocks.',
                     'Missing labels/model coverage and static current universe may bias the observable sample.',
                     'No selection based on this newly measured 2026 outcome is validated by these numbers.'],
        inputs=dict(manifest_sha256=sha(manifest_path), oracle_oof_sha256=sha(oracle_path),
                    directional_files_hash_verified=len(manifest['oos_files'])))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'conditional_directional_audit.json').write_text(json.dumps(output, indent=2), encoding='utf-8')
    chosen[['date', 'symbol', 'probability', 'label', 'oracle_rank', 'long_rank', 'calibration_auc']].to_csv(
        OUT/'conditional_selected_signals.csv', index=False)
    import joblib
    slopes = [float(joblib.load(ROOT/r['file'])['calibrator'].coef_[0][0]) for r in records]
    calibration = dict(models=len(slopes), negative_sigmoid_slope=sum(v<0 for v in slopes),
                       nonnegative_sigmoid_slope=sum(v>=0 for v in slopes), min=min(slopes), max=max(slopes),
                       interpretation='A negative slope reverses the raw classifier ranking; it is not inherently an error, but its stability requires separate out-of-time evidence.')
    (OUT/'sigmoid_slopes.json').write_text(json.dumps(calibration, indent=2), encoding='utf-8')
    movement = actionability(oracle)
    (OUT/'oracle_entry_origin.json').write_text(json.dumps(movement, indent=2), encoding='utf-8')
    print(json.dumps(dict(first_date=output['first_date'],last_date=output['last_date'],
                         oracle=output['oracle_top179'],evaluable_top10=metrics(chosen),sigmoids=calibration,
                         entry_origin=movement),indent=2))


if __name__ == '__main__':
    main()
