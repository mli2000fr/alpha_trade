"""Research-only Ledoit-Wolf candidate budget; production files are untouched."""
import math
import numpy as np
import pandas as pd
from sklearn.covariance import ledoit_wolf


def portfolio_limit(returns, *, prior_day, positions, pending, symbol, price, equity,
                    proposed, target=.20, lookback=60):
    if not (math.isfinite(equity) and equity>0 and math.isfinite(price) and price>0
            and math.isfinite(target) and target>0 and proposed>=0):
        raise ValueError('Invalid portfolio budget inputs')
    weights={symbol:0.}
    for row in positions:
        if row['side'] not in ('long','buy'):raise ValueError('LONG-only study')
        value=float(row['quantity'])*float(row['mark'])
        if not math.isfinite(value) or value<=0:raise ValueError('Invalid held notional')
        weights[row['symbol']]=weights.get(row['symbol'],0.)+value/equity
    for row in pending:
        if row['side'] not in ('long','buy'):raise ValueError('LONG-only pending')
        value=float(row['notional'])
        if not math.isfinite(value) or value<=0:raise ValueError('Invalid pending notional')
        weights[row['symbol']]=weights.get(row['symbol'],0.)+value/equity
    names=sorted(weights);day=pd.Timestamp(prior_day)
    if not set(names)<=set(returns):raise ValueError('Missing exposure history')
    history=returns.loc[:day,names].tail(lookback).astype(float)
    if (len(history)!=lookback or history.index[-1]!=day
            or not np.isfinite(history.to_numpy()).all()):
        raise ValueError('Need complete prior-session returns')
    covariance,shrinkage=ledoit_wolf(history.to_numpy(),assume_centered=False)
    # Native pandas covariance uses ddof=1, whereas sklearn uses ddof=0.
    covariance=covariance*(lookback/(lookback-1))*252.
    if not np.isfinite(covariance).all() or np.linalg.eigvalsh(covariance).min() < -1e-10:
        raise ValueError('Invalid stabilized covariance')
    w=np.array([weights[n] for n in names]);j=names.index(symbol)
    current=max(float(w@covariance@w),0.)
    full=w.copy();full[j]+=proposed*price/equity
    predicted=max(float(full@covariance@full),0.)
    if current>=target*target:
        quantity=0;reason='EXISTING_RISK_AT_OR_ABOVE_BUDGET'
    elif predicted<=target*target:
        quantity=proposed;reason='WITHIN_BUDGET'
    else:
        a=max(float(covariance[j,j]),0.);b=2.*float(covariance[j]@w);c=current-target*target
        limit=(-c/b if b>0 else proposed*price/equity) if a<=1e-18 else (
            -b+math.sqrt(max(b*b-4*a*c,0.)))/(2*a)
        quantity=min(proposed,max(0,math.floor(max(limit,0.)*equity/price)))
        reason='CANDIDATE_REDUCED_TO_PORTFOLIO_VOL_BUDGET'
    after=w.copy();after[j]+=quantity*price/equity
    forecast=math.sqrt(max(float(after@covariance@after),0.))
    if quantity and forecast>target+1e-10:raise ValueError('Budget exceeded')
    return dict(quantity=quantity,reason=reason,prior_day=str(day.date()),
                history_start=str(history.index[0].date()),history_end=str(history.index[-1].date()),
                lookback=lookback,target=target,current_vol=math.sqrt(current),
                proposed_vol=math.sqrt(predicted),approved_vol=forecast,
                covariance_estimator='ledoit_wolf_scaled_identity',shrinkage=float(shrinkage))
