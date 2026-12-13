"""Reconcile archived samples, price scale, and independent qualification support."""
import numpy as np
import pandas as pd
from scripts.research.us_b_scores_20261212 import ROOT, SOURCE, KEY, archive, atomic_json, digest


def main():
    cases = pd.read_parquet(ROOT/'paired.parquet')
    job_spec = archive.read(archive.ANTI/'protocol.json')
    model_spec = archive.read(SOURCE/'protocol.json')
    checks = []
    ratios = []
    for year in range(2021,2027):
        half = pd.Timestamp(year-1,7,1)
        parts, votes = [], []
        test = cases[cases.date.dt.year.eq(year)].copy()
        for task in job_spec['tasks']:
            if task['year']!=year:
                continue
            path = archive.ANTI/'jobs'/task['key']/'testing.parquet'
            if digest(path)!=archive.read(path.parent/'done.json')['outputs'][path.name]:
                raise ValueError(path)
            parts.append(pd.read_parquet(path,columns=KEY+['entry_open','entry_low','return_5d','return_10d','return_20d']))
        for task in model_spec['tasks']:
            if task['year']!=year:
                continue
            path = SOURCE/'jobs'/task['key']/'calibration.parquet'
            if digest(path)!=archive.read(path.parent/'done.json')['outputs'][path.name]:
                raise ValueError(path)
            x = pd.read_parquet(path)
            if not x.empty:
                votes.append(x.loc[x.vintage.eq(f'A:{year}')&x.date.ge(half)])
        sample = pd.concat(votes)
        if sample.duplicated(KEY).any() or sample.available.max()>=test.date.min():
            raise ValueError('Invalid qualification observation')
        counts = sample.groupby('symbol').y.agg(['size','sum'])
        chosen = test[test.keep_MONO].copy()
        n = chosen.symbol.map(counts['size']).fillna(0)
        win = chosen.symbol.map(counts['sum']).fillna(0)
        reason = np.select([n.lt(20),win.lt(5)|(n-win).lt(5),chosen.independent_auc.isna(),
            chosen.independent_auc.lt(.5)],['too_few','class_support','constant','low_auc'],'pass')
        if not (chosen.keep_QUAL==(reason=='pass')).all():
            raise ValueError('Independent support mismatch')
        checks.append(pd.Series(reason).value_counts().rename(year))
        merged = test.merge(pd.concat(parts),on=KEY,validate='1:1')
        if len(merged)!=len(test):
            raise ValueError('Unmatched features')
        ratios.append(merged)
    stats = pd.DataFrame(checks).fillna(0).astype(int)
    stats.to_csv(ROOT/'eligibility.csv')
    print(stats.sum().to_dict())
    frame = pd.concat(ratios,ignore_index=True)
    results = []
    for field in ('open','low','close'):
        p = pd.read_parquet(archive.ROOT/'inputs'/f'{field}.parquet')
        i,j = p.index.get_indexer(frame.date),p.columns.get_indexer(frame.symbol)
        if min(i.min(),j.min())<0:
            raise ValueError('Unknown price')
        for lookback in ([5,10,20] if field=='close' else [-1]):
            key = f'return_{lookback}d' if field=='close' else 'entry_'+field
            expected = p.to_numpy()[i-lookback,j]
            if field=='close':
                expected = p.to_numpy()[i,j]/expected-1
                gap = (frame[key]-expected).abs()
            else:
                gap = (frame[key]/expected-1).abs()
            match = gap.gt(.01)
            results.append(dict(field=key,compared=int(gap.notna().sum()),over_1pct=int(match.sum()),
                over_5pct=int(gap.gt(.05).sum()),symbols=int(frame.loc[match,'symbol'].nunique()),
                selected_B=int((match&frame.keep_B).sum())))
            if match.any():
                frame.loc[match,KEY+[key,'keep_B']].assign(reference=expected[match]).to_csv(
                    ROOT/f'check-{key}.csv',index=False)
    print(results)
    atomic_json(ROOT/'features-check.json',dict(rows=len(frame),comparisons=results,
        warning='Return features use adjusted close while replay prices are execution prices. Differences are flags, not automatic errors.'))

if __name__=='__main__':
    main()
