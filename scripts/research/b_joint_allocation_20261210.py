"""Research-only simultaneous allocation. No modification of production admission.

Each opening: dry native approvals against one unchanged account snapshot,
one scalar for the entire eligible basket, floors/minimum notionals, then
unchanged native admission with per-symbol maximum quantities. No refill.
"""
from contextlib import contextmanager
import math
from unittest.mock import patch

import numpy as np
import pandas as pd


def solve(returns, *, prior_day, positions, pending, candidates, equity,
          available_buying_power, gross_cap, target, fee, minimum_notional,
          lookback=60):
    if not candidates:return dict(scale=0.,quantities={},reason='NO_NATIVE_CANDIDATES',target=target)
    if (not math.isfinite(equity) or equity<=0 or not 0<target<=1 or not 0<gross_cap<=2
            or not math.isfinite(fee) or fee<0):raise ValueError('Invalid joint budget')
    proposals={c['symbol']:int(c['quantity']) for c in candidates}
    if len(proposals)!=len(candidates) or any(q<=0 for q in proposals.values()):raise ValueError('Duplicate/nonpositive proposal')
    prices={c['symbol']:float(c['price']) for c in candidates}
    if any(not math.isfinite(p) or p<=0 for p in prices.values()):raise ValueError('Invalid opening')
    held={s:0. for s in proposals}
    for p in positions:
        if p['side'] not in ('long','buy'):raise ValueError('LONG-only joint budget')
        held[p['symbol']]=held.get(p['symbol'],0.)+float(p['quantity'])*float(p['mark'])
    for p in pending:
        if p['side'] not in ('long','buy'):raise ValueError('LONG-only pending budget')
        held[p['symbol']]=held.get(p['symbol'],0.)+float(p['notional'])
    names=sorted(held);day=pd.Timestamp(prior_day)
    history=returns.loc[:day,names].tail(lookback).astype(float)
    if len(history)!=lookback or history.index[-1]!=day or not np.isfinite(history.to_numpy()).all():
        raise ValueError('Need complete prior-session returns for entire basket')
    cov=history.cov().to_numpy()*252
    if not np.isfinite(cov).all() or np.linalg.eigvalsh(cov).min() < -1e-10:raise ValueError('Invalid joint covariance')
    full_notional=sum(proposals[s]*prices[s] for s in proposals)
    # Reserve fees at the FULL proposal, so actual filled fees cannot exceed
    # this known bound. Existing position marks remain the native snapshot.
    risk_equity=equity-fee*full_notional
    if risk_equity<=0:raise ValueError('Fees exceed equity')
    w=np.array([held[s]/risk_equity for s in names])
    v=np.array([proposals.get(s,0)*prices.get(s,0)/risk_equity for s in names])
    current=max(float(w@cov@w),0.)
    gross_room=max(gross_cap*risk_equity-sum(held.values()),0.)
    cash_room=max(float(available_buying_power),0.)
    scale=min(1.,gross_room/full_notional,cash_room/(full_notional*(1+2*fee)))
    if current>=target**2:
        scale=0.;reason='EXISTING_RISK_AT_OR_ABOVE_BUDGET'
    else:
        full=w+scale*v
        if float(full@cov@full)>target**2:
            a=max(float(v@cov@v),0.);b=2*float(v@cov@w);c=current-target**2
            root=(-b+math.sqrt(max(b*b-4*a*c,0.)))/(2*a) if a>1e-18 else (-c/b if b>0 else scale)
            scale=max(0.,min(scale,root))
        reason='COMMON_BASKET_SCALE'
    continuous=scale
    def rounded(value):
        q={s:int(math.floor(value*n)) for s,n in proposals.items()}
        return {s:(n if n*prices[s]>=minimum_notional-1e-10 else 0) for s,n in q.items()}
    # Flooring/removing a small diversifier can INCREASE risk with negative
    # covariances. Walk down scalar breakpoints until the integer basket fits.
    steps=0
    while True:
        quantities=rounded(scale)
        after=w+np.array([quantities.get(s,0)*prices.get(s,0)/risk_equity for s in names])
        forecast=math.sqrt(max(float(after@cov@after),0.))
        if not any(quantities.values()) or forecast<=target+1e-10:break
        thresholds=[quantities[s]/proposals[s] for s in proposals if quantities[s]>0]
        boundary=max(thresholds)
        # A fixed epsilon is larger than rounded()'s numeric tolerance.
        scale=max(0.,min(scale,boundary)-1e-12)
        steps+=1
        if steps>sum(proposals.values())+1:raise ValueError('Integer scale failed to converge')
    return dict(scale=scale,continuous_scale=continuous,quantities=quantities,reason=reason,
        target=target,current_vol=math.sqrt(current),approved_vol=forecast,
        risk_equity=risk_equity,equity=equity,fee_reserve=equity-risk_equity,
        prior_day=str(day.date()),history_start=str(history.index[0].date()),history_end=str(history.index[-1].date()),
        gross_room=gross_room,cash_room=cash_room,integer_adjustment_steps=steps)


class JointAllocation:
    def __init__(self,close,states):
        self.returns=close.pct_change(fill_method=None);self.states=states
        self.phase='IDLE';self.context=None;self.candidates={};self.planned={}
        self.days=[];self.plans=[];self.receipts=[];self.day=None

    def wrap(self,native):
        def approve(state,version,proposed,snapshot,now,*,context):
            result=native(state,version,proposed,snapshot,now,context=context)
            if self.phase=='PROBE':
                if self.context is None:self.context=context
                else:
                    for field in ['equity','available_buying_power','positions','pending_entries']:
                        if context[field]!=self.context[field]:raise ValueError('Probe changed account snapshot')
                q=min(int(proposed),int(result['max_quantity']))
                if q>0:
                    self.candidates[state['symbol']]=dict(symbol=state['symbol'],quantity=q,
                        price=float(snapshot['daily_open']),rank=int(state['target'].get('selection_rank') or 1))
                return result
            if self.phase!='EXECUTE':raise ValueError('Joint approval outside daily batch')
            if pd.Timestamp(now).date()!=pd.Timestamp(self.day).date():raise ValueError('Joint plan date mismatch')
            planned=int(self.planned.get(state['symbol'],0));native_quantity=int(result['max_quantity'])
            reduced=native(state,version,min(proposed,planned),snapshot,now,context=context)
            if reduced['max_quantity']>min(planned,native_quantity):raise ValueError('Joint approval enlarged native size')
            self.receipts.append(dict(time=str(now),symbol=state['symbol'],planned_quantity=planned,
                actual_native_quantity=native_quantity,final_quantity=int(reduced['max_quantity'])))
            return reduced
        return approve

    def plan(self,signal_day,opening,book):
        self.planned={};day=pd.Timestamp(signal_day)
        row=self.states.loc[day]
        if not bool(row.qualified):raise ValueError('Unqualified prior C state')
        candidates=sorted(self.candidates.values(),key=lambda c:(c['rank'],c['symbol']))
        if self.context is None:
            self.days.append(dict(time=str(opening),signal_date=str(signal_day),target=float(row.target),
                candidates=0,reason='NO_NATIVE_CANDIDATES',scale=0.));return
        ctx=self.context;cfg=ctx['risk_config']
        existing={p['symbol'] for p in ctx['positions']}|{p['symbol'] for p in ctx['pending_entries']}
        slots=max(int(cfg.max_positions)-len(existing),0)
        long_limit=getattr(cfg,'max_long_positions',None)
        if long_limit is not None:slots=min(slots,max(int(long_limit)-len(existing),0))
        eligible=candidates[:slots]
        try:
            decision=solve(self.returns,prior_day=day,positions=ctx['positions'],pending=ctx['pending_entries'],
                candidates=eligible,equity=float(ctx['equity']),available_buying_power=float(ctx['available_buying_power']),
                gross_cap=float(cfg.max_gross_exposure),target=float(row.target),fee=float(book.fee),
                minimum_notional=float(cfg.effective_min_notional))
        except ValueError as exc:
            decision=dict(scale=0.,quantities={},reason='UNQUALIFIED_JOINT_HISTORY',error=str(exc))
        self.planned=decision['quantities']
        self.days.append(dict(time=str(opening),signal_date=str(signal_day),active=bool(row.active),
            candidates=len(candidates),slots=slots,**{k:v for k,v in decision.items() if k!='quantities'}))
        selected={c['symbol'] for c in eligible}
        for c in candidates:
            self.plans.append(dict(time=str(opening),signal_date=str(signal_day),**c,
                slot_eligible=c['symbol'] in selected,scale=decision['scale'],
                planned_quantity=self.planned.get(c['symbol'],0),target=float(row.target)))

    @contextmanager
    def installed(self):
        import backtesting.winner_daily_entry as daily
        native=daily.enter_daily_candidates;policy=self
        def enter(rows,**kwargs):
            if kwargs.get('_scheduled') is not None:raise ValueError('Joint experiment only supports daily opens')
            book=kwargs['book'];store=kwargs['store'];native_check=kwargs['recheck']
            before=(book.cash,len(book.orders),len(book.events),len(book.trades),len(store.records))
            policy.phase='PROBE';policy.context=None;policy.candidates={};policy.day=kwargs['opening']
            def probe(*args,**kw):
                native_check(*args,**kw)
                raise ValueError('RESEARCH_JOINT_DRY_APPROVAL_NO_ORDER')
            trial={**kwargs,'recheck':probe,'audit':[],'coverage':set()}
            try:
                native(rows,**trial)
                after=(book.cash,len(book.orders),len(book.events),len(book.trades),len(store.records))
                if before!=after:raise ValueError('Probe mutated native portfolio')
                policy.plan(kwargs['signal_day'],kwargs['opening'],book)
                policy.phase='EXECUTE'
                return native(rows,**kwargs)
            finally:policy.phase='IDLE'
        with patch.object(daily,'enter_daily_candidates',enter):yield
