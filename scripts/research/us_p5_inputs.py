"""Passive P5 reads. No training, order endpoints, SQL writes or LLM calls."""
from datetime import timedelta
import hashlib
from http.client import HTTPSConnection
import json
from time import sleep
from urllib.parse import urlencode

import numpy as np
import pandas as pd

from scripts.research.us_p4_observe import ROOT, SELECTIONS, candidates, _build_headers
from scripts.research.us_p5_book import priority, sizes

EV = ROOT/'artifacts/research/us_b_expected_value/20261212-v1/2026/models.joblib'
SEED = ROOT/'artifacts/research/us_t3_p1_risk/20261213-v1/supplement/inputs.parquet'
EV_HASH = 'fda604201b6464f6aa7f9f6e6c899f2a2850564351f5e783107a57754f858368'
SEED_HASH = '832bbfccd3848f1089f0f61a405e4f094dffa23b86abef90e257740eb68bb54d'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap():
    if sha(SEED)!=SEED_HASH:
        raise ValueError('Référence P1 modifiée')
    g = pd.read_parquet(SEED)
    return [(r.day.date(),(r.raw_low20,r.raw_blend)) for r in g.itertuples()]


def prepare(previous, session, pilot, history, first_day):
    """Previous session only. Load the sealed slate and reproduce B inputs for EV."""
    src = candidates(SELECTIONS, previous, session.open_at_utc)
    if src is None:
        return None
    names = src['symbols']
    if not names:
        return dict(source=src,ranking=[],features={},history=len(history))
    import joblib
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.labels import load_bars
    from modelFactory.oracle_path.directional import panels
    from modelFactory.oracle_path.expected_value import INPUTS, score
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    from scripts.research.us_t3_p1_risk_20261213 import risk
    folder = SELECTIONS/src['run_id']
    doc = json.loads((folder/'selection.json').read_bytes())
    policy = doc['profile']['selection']
    keys = ('oracle_fraction','long_top_n','min_long_probability','min_long_auc','apply_anti_sl')
    if ([policy[k] for k in keys] != [.1,10,.5,.5,False]
            or doc['universe_count']!=1790 or src['model']!='model-factory-20261118172104-2f6a31'):
        raise ValueError('Profil B ou modèle changé, ne pas mélanger les cohortes')
    root = ROOT/'artifacts/models'/src['model']/'oracle_path'
    if (sha(root/'protocol.json')!=doc['protocol_sha256'] or sha(EV)!=EV_HASH
            or sha(folder/'selection.parquet')!=src['sha256']):
        raise ValueError('Empreinte invalide')
    cfg = json.loads((root/'protocol.json').read_bytes())
    data = cfg['training_config']['data']
    start = pd.Timestamp(data['training_start_date']).date()
    end = previous.session_date
    selected = pd.read_parquet(folder/'selection.parquet').set_index('symbol').loc[names]
    if not selected.oracle_rank.between(1,179).all():
        raise ValueError('Univers Oracle incohérent')
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    try:
        symbols = sorted(set(names)|set(pilot.held))
        bars = load_bars(engine,symbols,str(start),str(end))
        spy = load_benchmark_bars(engine,benchmark_symbol='SPY',start_date=str(start),end_date=str(end))
    finally:
        engine.dispose()
    calendar = nyse_sessions(start,end)
    if calendar[-1]!=pd.Timestamp(end):
        raise ValueError('Fin du calendrier incorrecte')
    returns, raw, frames = {},{},[]
    for s in symbols:
        g = bars[bars.symbol==s].sort_values('date')
        recent = g.set_index('date').reindex(calendar[-61:])
        x = recent[['open','low','close']].to_numpy(float)
        if (not np.isfinite(x).all() or x.min()<=0 or (recent.is_filled!=0).any()
                or recent.instrument_id.nunique()!=1 or recent.instrument_id.isna().any()):
            raise ValueError(f'Historique incomplet pour {s}')
        ret = x[1:,2]/x[:-1,2]-1
        if np.max(np.abs(ret))>.45:
            raise ValueError(f'Discontinuité à vérifier sur {s}')
        returns[s] = ret
        if s not in names:
            continue
        low = risk(np.column_stack((x,np.ones(61))))
        raw[s] = (float(low[-1]),float(np.mean(low)))
        f = panels(g,spy,calendar,feature_mode='compact_volatility')
        row = f[f.date==calendar[-1]].copy()
        if len(row)!=1:
            raise ValueError(f'Données B non qualifiées pour {s}')
        row['oracle_rank'] = int(selected.at[s,'oracle_rank'])
        frames.append(row)
    inputs = pd.concat(frames,ignore_index=True).set_index('symbol')[INPUTS]
    models = joblib.load(EV)
    if any(v.feature_name_!=INPUTS for v in models.values()):
        raise ValueError('Ordre des 30 variables différent')
    scored = score(models,inputs)
    scored['oracle_rank'] = inputs.oracle_rank
    scored = scored.reset_index().sort_values(['ev','oracle_rank','symbol'],ascending=[False,True,True])
    ranking = scored.symbol.tolist()
    weights = {s:lot['qty']*lot['last']/pilot.nav for s,lot in pilot.held.items()}
    ranked = priority(ranking,scored.set_index('symbol').ev.to_dict(),returns,weights)
    values = [r for d,r in history if first_day<=d<session.session_date]
    features = {s:dict(raw=raw[s],coeff=sizes(raw[s],values)) for s in names}
    return dict(source=src, ranking=ranked, features=features, history=len(values),
                predictions=scored.to_dict('records'), inputs=json.loads(inputs.to_json(orient='index',double_precision=15)),
                returns={s:x.tolist() for s,x in returns.items()}, weights=weights, ev_sha256=EV_HASH)


def pages(endpoint, **args):
    if endpoint not in ('/v2/stocks/bars','/v1/corporate-actions'):
        raise ValueError(endpoint)
    for _ in range(20):
        sleep(.33)
        conn = HTTPSConnection('data.alpaca.markets',timeout=18)
        try:
            conn.request('GET',endpoint+'?'+urlencode(args),headers=_build_headers('default'))
            res = conn.getresponse()
            if res.status!=200:
                raise RuntimeError(f'Alpaca données HTTP {res.status}')
            data = json.load(res)
        finally:
            conn.close()
        yield data
        if not data.get('next_page_token'):
            return
        args['page_token'] = data['next_page_token']
    raise RuntimeError('Pagination incomplète')


def fetch(session, symbols):
    start,end = session.open_at_utc,session.close_at_utc
    wanted = ','.join(sorted(symbols))
    bars = {s:[] for s in symbols}
    for page in pages('/v2/stocks/bars',symbols=wanted,timeframe='5Min',feed='sip',adjustment='raw',
                      asof='-',sort='asc',limit=10000,start=start.isoformat(),
                      end=(end-timedelta(seconds=1)).isoformat()):
        for s, rows in page['bars'].items():
            bars[s].extend(rows)
    events = []
    for page in pages('/v1/corporate-actions',symbols=wanted,start=str(session.session_date-timedelta(days=30)),
                      end=str(session.session_date+timedelta(days=120))):
        for kind,actions in page['corporate_actions'].items():
            for event in actions:
                when = event.get('ex_date') or event.get('effective_date') or event.get('process_date')
                if when==str(session.session_date):
                    events.append([kind,event])
    return dict(bars=bars,events=events)


def quote_grid(session, payload, held):
    """Do not use a later first print as the opening fill or invent a stop in a gap."""
    index = pd.date_range(session.open_at_utc,session.close_at_utc,freq='5min',inclusive='left')
    n = len(index)
    tape,missing = {},{}
    for s, rows in payload['bars'].items():
        x = np.full((n,3),np.nan)
        for bar in rows:
            j = index.get_loc(pd.Timestamp(bar['t']))
            o,l,h,c,v = [float(bar[k]) for k in ('o','l','h','c','v')]
            if (np.isfinite(x[j,0]) or not np.isfinite([o,l,h,c,v]).all() or min(l,v)<=0
                    or not l<=min(o,c)<=max(o,c)<=h):
                raise ValueError(f'Bougie non qualifiée {s}')
            x[j] = [o,l,c]
        if len(rows)<n:
            missing[s] = n-len(rows)
        if not np.isfinite(x[0,0]):
            if s in held or s=='SPY':
                raise ValueError(f'Ouverture SIP absente pour {s}')
            continue
        x[:,2] = pd.Series(x[:,2]).ffill().to_numpy()
        tape[s] = x
    if not (held|{'SPY'}).issubset(tape):
        raise ValueError('Cours requis absents')
    return n,tape,missing

