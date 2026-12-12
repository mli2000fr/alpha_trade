"""Rebuild cash plus claims from the trade ledger and check the risk experiment."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path('artifacts/research/us_b_qualification/20261212-v1')
DATA = Path('artifacts/research/us_q051_price_repair/20261129-v1/inputs')


def check(path):
    protocol = json.loads((path/'protocol.json').read_text(encoding='utf-8'))
    initial = protocol['config']['initial_equity']
    capital = pd.read_csv(path/'daily.csv',index_col=0,parse_dates=True).equity
    clock = pd.read_parquet(path/'curve.parquet').set_index('timestamp')
    marks = clock.groupby(clock.index.date).last()
    events = pd.read_csv(path/'events.csv')
    fills = events[events.event.isin(['BUY_FILL','SELL_FILL'])].copy()
    fills['day'] = pd.to_datetime(fills.time,utc=True).dt.tz_localize(None).dt.normalize()
    fills['change'] = fills.quantity.where(fills.event.eq('BUY_FILL'),-fills.quantity)
    held = fills.groupby(['day','symbol']).change.sum().unstack(fill_value=0).reindex(
        capital.index,fill_value=0).cumsum()
    if held.min().min()<0 or held.gt(0).sum(axis=1).max()>protocol['config']['max_positions']:
        raise ValueError('Inventory')
    cost = fills.price*fills.quantity*.0008
    if not np.allclose(fills.costs,cost,atol=1e-8,rtol=0):
        raise ValueError('Unexpected costs')
    daily = (-fills.change*fills.price-cost).groupby(fills.day).sum().reindex(capital.index,fill_value=0.)
    actions = pd.read_parquet(DATA/'actions.parquet')
    income = 0.
    for row in actions.itertuples():
        day = pd.Timestamp(row.ex_date)
        if day not in held.index or row.symbol not in held:
            continue
        idx = held.index.get_loc(day)
        shares = held.iloc[idx-1][row.symbol] if idx else 0
        if shares:
            if row.ca_type!='cash_dividend' or row.currency!='USD':
                raise ValueError('Unrecognized entitlement')
            daily.loc[day] += float(row.amount_per_share)*shares
            income += float(row.amount_per_share)*shares
    # Claims are included at ex-date in equity, actual interest comes from the ledger.
    interest = events.loc[events.event.eq('FINANCING'),'costs'].to_numpy()
    cash = initial+(daily-interest).cumsum()
    error = (capital-cash-marks.gross.to_numpy()).abs()
    if error.max()>1e-6:
        raise ValueError((path,str(error.idxmax()),error.max()))
    out = dict(case=path.name,sessions=len(capital),error_usd=float(error.max()),dividends=float(income),
        fees=float(cost.sum()),interest=float(interest.sum()),latest_positions=int(held.iloc[-1].gt(0).sum()))
    if (path/'risk-decisions.json').is_file():
        journal = json.loads((path/'risk-decisions.json').read_text(encoding='utf-8'))['rows']
        changes = pd.read_parquet(DATA/'close.parquet').pct_change(fill_method=None)
        if len(journal)!=len(capital):
            raise ValueError('Missing volatility observations')
        episodes = executions = lots = 0
        for date,r in zip(capital.index,journal):
            prior = pd.Timestamp(r['day'])
            if pd.Timestamp(r['next_open']).date()!=date.date() or prior>=date:
                raise ValueError('Chronology')
            if prior in capital.index and abs(capital.at[prior]-r['nav'])>1e-6:
                raise ValueError('Incorrect sizing base')
            if prior in held.index:
                inventory = held.loc[prior]
                if inventory[inventory>0].to_dict()!={p['symbol']:p['qty'] for p in r['positions']}:
                    raise ValueError('Incorrect risk inventory')
            weights = pd.Series({p['symbol']:p['qty']*p['mark']/r['nav'] for p in r['positions']},dtype=float)
            vol = (changes.loc[:prior,weights.index].tail(60)@weights).std()*np.sqrt(252) if len(weights) else 0.
            if not np.isfinite(vol) or abs(vol-r['vol'])>1e-8 or bool(r['proposed'])!=(vol>.30):
                raise ValueError('Independent volatility check failed')
            episodes += bool(r['proposed'])
            executions += bool(r['executed'])
            lots += len(r['executed'])
            for name,qty in r['executed'].items():
                if path.name!='BAND' or qty!=r['proposed'][name]:
                    raise ValueError('Unexpected reduction')
                at_open = fills[fills.symbol.eq(name)&fills.day.eq(date)&fills.event.eq('SELL_FILL')]
                if not ((at_open.quantity==qty)&pd.to_datetime(at_open.time,utc=True).eq(pd.Timestamp(r['next_open']))).any():
                    raise ValueError('Missing sell receipt')
        out.update(over_30=episodes,executions=executions,lots=lots)
    (path/'balance-check.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    return out


if __name__=='__main__':
    for file in ROOT.glob('*/validated.json'):
        print(check(file.parent))
