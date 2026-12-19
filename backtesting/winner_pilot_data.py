"""Read-only input adapters for the pilot. Archived prices, never archived trades."""
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

RESEARCH = Path('artifacts/research')
CACHE = RESEARCH/'us_b_allocation/20261213-v1'
DATA = RESEARCH/'us_q051_price_repair/20261129-v1/inputs'
EV = RESEARCH/'us_b_expected_value/20261212-v1'
STUDY = RESEARCH/'us_t3_p4_execution/20261213-v1'
P2_SIGNALS = RESEARCH/'us_p2_joint/20261213-v1/uncalibrated-order/signals.parquet'
P2_HASH = 'bacf87aef77dae747650225a50833dc20b4072bda18837406fb0c4b9067a735e'
SPLITS = Path('doc/ml/oracle_split_quarantine_20260930.csv')
HASHES = json.loads(Path(__file__).with_name('winner_pilot_hashes.json').read_bytes())
STEP = pd.Timedelta(minutes=5)


def checked(path, expected=None):
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != (expected or HASHES[path.as_posix()]):
        raise ValueError(f'Empreinte invalide pour {path}')
    return path


def archived_scores(use_ev, *, decay=False):
    b = pd.read_parquet(checked(DATA/'signals-B.parquet'))
    identity = ['fold_start','long_model_sha256','oracle_batch_id'] if decay else []
    b = b[['trade_date','symbol','rank','long_probability','oracle_rank',*identity]].copy()
    if not use_ev:
        return b.assign(ev=np.nan)
    frames = []
    for year in range(2021, 2027):
        source = EV/str(year)
        info = json.loads(checked(source/'done.json').read_bytes())
        if not (info['known'] < info['check_start'] and info['check_known'] < info['test_start']):
            raise ValueError(f'Chronologie de l’espérance invalide pour {year}')
        f = pd.read_parquet(checked(source/'scores.parquet', info['scores']))
        f = f.loc[f.keep_B]
        if not np.allclose(f.ev, f.prob*f.gain-(1-f.prob)*f.loss):
            raise ValueError('Espérance archivée incohérente')
        frames.append(f[['date','symbol','ev']])
    ev = pd.concat(frames).rename(columns={'date':'trade_date'})
    key = ['trade_date','symbol']
    s = pd.read_parquet(EV/'RERANK.parquet')
    merged = s[key+['rank','entry_year']].merge(ev,on=key,how='left',validate='one_to_one')
    merged = merged.merge(b.drop(columns='rank'),on=key,validate='one_to_one')
    if (len(merged)!=len(b) or len(merged)!=10492 or merged.ev.count()!=10448 or
            not merged.ev.isna().eq(merged.trade_date.dt.year!=merged.entry_year).all()):
        raise ValueError('Couverture du reclassement historique incohérente')
    return merged


class Prices:
    def __init__(self, daily):
        close = daily['close']
        if (not close.index.is_unique or not close.index.is_monotonic_increasing or
                any(not f.index.equals(close.index) or not f.columns.equals(close.columns) for f in daily.values())):
            raise ValueError('Matrices de cours non alignées')
        self.dates = close.index
        self.cols = {s:i for i,s in enumerate(close.columns)}
        self.ret = close.pct_change(fill_method=None).to_numpy()
        self.close = close.to_numpy()
        self.open = daily['open'].to_numpy()
        self.low = daily['low'].to_numpy()
        self.split = np.ones_like(self.close)
        for r in pd.read_csv(checked(SPLITS)).drop_duplicates(['symbol','event_ex_date']).itertuples():
            d = pd.Timestamp(r.event_ex_date)
            if d in self.dates and r.symbol in self.cols:
                i, k = self.dates.get_loc(d), self.cols[r.symbol]
                if i and abs(self.open[i,k]/self.close[i-1,k]*r.split_ratio-1)<.15:
                    self.split[i,k] = r.split_ratio

    def risk(self, i, symbol):
        if i < 61:
            raise ValueError('Il faut 61 séances terminées avant l’achat')
        k = self.cols[symbol]
        o,l,c,f = [x[i-61:i,k] for x in (self.open,self.low,self.close,self.split)]
        if (not np.isfinite([o,l,c,f]).all() or np.min([o,l,c,f])<=0 or (l>o).any()):
            raise ValueError(f'Historique P1 incomplet pour {symbol} avant {self.dates[i].date()}')
        def downside(a):
            return float(np.mean(np.clip(a,-.2,0.)**2)**.5)
        risks = (downside((c[1:]/c[:-1]*f[1:]-1)[-20:]), downside(o[1:]/c[:-1]*f[1:]-1),
                 downside((l/o-1)[-20:]))
        return risks[-1],float(np.mean(risks))


# Same immutable SIP sources as the original B allocation cache. Never amend it.
_TAPES = (
    'us_winner_continuous_q051_q088/20261108-v2/inputs/base/intraday',
    'us_winner_continuous_q051_q088/20261108-v2/inputs/extra-intraday',
    'us_winner_vol20_extensions/20261109-v1/inputs/intraday',
    'us_q051_feature_groups/20261116-lot1/inputs/intraday',
)


def _raw_groups(day, symbols, hashes):
    import io
    from pyarrow import parquet
    lookup = {s:s for s in symbols}
    # Preserve the frozen tape's identity rules.
    if day >= date(2026,5,7) and 'CUK' in lookup:
        lookup['CUK'] = 'CCL'
    if day >= date(2026,9,17):
        lookup.pop('TOELY', None)
    groups = {}
    for folder in _TAPES:
        path = RESEARCH/folder/(str(day)+'.parquet')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes.get(path.as_posix()):
            raise ValueError(f'Empreinte intraday invalide pour {path}')
        table = parquet.read_table(io.BytesIO(raw))
        if not len(table):
            continue
        import pyarrow as pa
        import pyarrow.compute as pc
        wanted = pc.is_in(table['symbol'], value_set=pa.array(sorted(set(lookup.values())), type=pa.string()))
        part = table.filter(wanted).to_pandas()
        for symbol, g in part.groupby('symbol', observed=True):
            if symbol in groups:
                raise ValueError(f'Doublon intraday pour {symbol} le {day}')
            groups[symbol] = g
    return {s:groups[k] for s,k in lookup.items() if k in groups}


def _archive_day(paths, hashes, prices, high, i, start, n, symbols):
    from backtesting.winner_pilot_intraday import qualify
    result = {s:paths[s] for s in symbols if s in paths}
    needed = [s for s,(fallback,_) in result.items() if fallback]
    if needed:
        groups = _raw_groups(prices.dates[i].date(), needed, hashes)
        times = pd.date_range(start, periods=n, freq=STEP)
        for s in needed:
            k = prices.cols[s]
            daily = (prices.open[i,k],prices.low[i,k],high[i,k],prices.close[i,k])
            result[s] = qualify(groups.get(s), times, daily)
    return result


def archive(args, config):
    from functools import partial
    if args.start_date < date(2021,1,1) or args.end_date > date(2026,10,1):
        raise ValueError('Archives disponibles du 01/01/2021 au 01/10/2026 inclus')
    for key, sha in json.loads(checked(CACHE/'cache.json').read_bytes()).items():
        path = Path(key.replace(chr(92),'/'))
        if path.suffix in ('.npy','.parquet') or path.name == 'tapes.json':
            checked(path, sha)
    hashes = {k.replace(chr(92),'/'): v for k,v in json.loads((DATA.parent/'tapes.json').read_bytes()).items()}
    high = pd.read_parquet(DATA/'high.parquet')
    prices = Prices({k:pd.read_parquet(DATA/(k+'.parquet')) for k in ('open','low','close')})
    if not high.index.equals(prices.dates) or list(high.columns)!=list(prices.cols):
        raise ValueError('Matrice des plus hauts non alignée')
    highs = high.to_numpy()
    scores = archived_scores(config.expected_value,decay=config.uses_p4)
    if config.uses_p2:
        raw = pd.read_parquet(checked(P2_SIGNALS, P2_HASH)).rename(columns={'date':'trade_date'})
        fields = ['early','win','tail','score']
        raw = raw[['trade_date','symbol',*fields]].rename(columns={s:'p2_'+s for s in fields})
        scores = scores.merge(raw, on=['trade_date','symbol'], how='left', validate='one_to_one')
        if (len(raw)!=len(scores) or not scores.p2_score.between(-1,1).all()
                or not scores.p2_early.isna().eq(scores.ev.isna()).all()
                or not scores.loc[scores.ev.isna(),'p2_score'].eq(0).all()):
            raise ValueError('Signaux P2 incompatibles avec les archives B')
    paths = defaultdict(dict)
    tape = np.load(CACHE/'series.npy',allow_pickle=False,mmap_mode='r')
    offset = 0
    for j,s,fb,n in pd.read_parquet(CACHE/'index.parquet').itertuples(index=False,name=None):
        paths[j][s] = (fb,tape[offset:offset+n])
        offset += n
    if offset != len(tape):
        raise ValueError('Index intraday incomplet')
    div = defaultdict(list)
    for t in pd.read_parquet(DATA/'actions.parquet').itertuples():
        div[pd.Timestamp(t.ex_date).date()].append((t.symbol,t.amount_per_share,pd.Timestamp(t.payable_date).date()))
    clock = pd.read_parquet(RESEARCH/'us_b_marginal/20261213-v1/T0/curve.parquet',columns=['timestamp'])
    sessions = []
    for j,(day,r) in enumerate(clock.groupby(clock.timestamp.dt.date)):
        if args.start_date <= day <= args.end_date:
            i = prices.dates.get_loc(pd.Timestamp(day))
            start = r.timestamp.iloc[0]-STEP
            reader = partial(_archive_day,paths[j],hashes,prices,highs,i,start,len(r))
            sessions.append((day,i,start,len(r),reader,div[day]))
    return prices, scores, sessions
