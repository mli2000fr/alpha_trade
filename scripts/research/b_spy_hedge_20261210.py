"""Isolated SPY hedge book. Never imported by production execution.

No reconstructed intraday SPY prices: only official daily open/close are used.
LONG native stops/selection stay unchanged. Short proceeds are blocked from
reducing LONG financing; dividends accrue ex-date, cash settles pay-date.
"""
import inspect
import math
from datetime import timedelta

import numpy as np
import pandas as pd

from backtesting.winner_intraday import ReplayBroker
from scripts.research.b_targeted_protection_20261210 import fast_deadline_runtime


def beta_panels(close, window=60, alpha=20.):
    returns=close.pct_change(fill_method=None)
    market=returns['SPY']
    variance=market.rolling(window,min_periods=window).var(ddof=1)
    ordinary=returns.rolling(window,min_periods=window).cov(market).div(variance,axis=0)
    ordinary=ordinary.where(variance.gt(1e-14),np.nan)
    # Ridge on r_stock-r_spy, centered sample-standardized SPY returns,
    # intercept unpenalized: fixed prior beta=1, fixed alpha20, no tuning.
    ridge=1+(ordinary-1)*(window-1)/(window-1+alpha)
    return ordinary,ridge


class HedgeBroker(ReplayBroker):
    """One shared cash account, separate FIFO short lots and dividend debt."""
    settings=None
    last_book=None

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        s=type(self).settings
        self.fraction=s['fraction'];self.betas=s['betas'];self.spy=s['spy']
        self.distributions=s['distributions'];self.borrow_rate=s.get('borrow_rate',.03)
        self.hedge_lots=[];self.hedge_trades=[];self.hedge_claims=[]
        self.hedge_receipts=[];self.reconciliations=[]
        self.spy_mark=None;self.day=None;self.hedge_fees=0.;self.borrow_cost=0.
        self.hedge_dividends=0.;self.hedge_dividends_paid=0.;self.observation_count=0
        self.last_financed=None;type(self).last_book=self

    @property
    def hedge_quantity(self):return sum(l['remaining'] for l in self.hedge_lots)

    def collateral(self):return sum(l['remaining']*l['entry'] for l in self.hedge_lots)

    def financing_balance(self):return self.cash-self.collateral()

    def equity(self):
        short_value=self.hedge_quantity*(self.spy_mark or 0.)
        return super().equity()-short_value-sum(c['amount'] for c in self.hedge_claims)

    def gross(self):return super().gross()+self.hedge_quantity*(self.spy_mark or 0.)

    def settle(self,day):
        super().settle(day)
        self.day=day
        if self.fraction==0:return
        row=self.spy.loc[pd.Timestamp(day)]
        self.spy_mark=float(row.open)
        if not math.isfinite(self.spy_mark) or self.spy_mark<=0:raise ValueError('Missing SPY opening')
        # Quantity is that held overnight, BEFORE today's opening rebalance.
        for r in self.distributions.loc[self.distributions.ex_date.eq(pd.Timestamp(day))].itertuples():
            value=self.hedge_quantity*float(r.amount)
            if value:
                self.hedge_claims.append(dict(amount=value,payable_date=r.pay_date.date()))
                self.hedge_dividends+=value
                self.events.append(dict(time=pd.Timestamp(day,tz='America/New_York').tz_convert('UTC'),
                    event='HEDGE_DIVIDEND_ACCRUAL',quantity=self.hedge_quantity,price=r.amount,costs=value))
        due=sum(c['amount'] for c in self.hedge_claims if c['payable_date']<=day)
        self.cash-=due;self.hedge_dividends_paid+=due
        self.hedge_claims=[c for c in self.hedge_claims if c['payable_date']>day]
        if due:self.events.append(dict(time=pd.Timestamp(day,tz='America/New_York').tz_convert('UTC'),
            event='HEDGE_DIVIDEND_PAYMENT',costs=due))

    def resolve(self,bars,*,opening):
        if self.fraction:
            from common.winner_pyramiding import regular_bounds
            start,end=regular_bounds(self.day)
            if self.now==start:self.spy_mark=float(self.spy.loc[pd.Timestamp(self.day),'open'])
            elif self.now>=end:self.spy_mark=float(self.spy.loc[pd.Timestamp(self.day),'close'])
        return super().resolve(bars,opening=opening)

    def trade_hedge(self,target,price):
        if type(target) is not int or target<0:raise ValueError('Whole positive hedge shares required')
        delta=target-self.hedge_quantity
        if not delta:return
        fee=abs(delta)*price*self.fee
        if delta>0:
            self.cash+=delta*price-fee
            self.hedge_lots.append(dict(quantity=delta,remaining=delta,entry=price,entry_time=self.now))
            event='HEDGE_SHORT_FILL'
        else:
            self.cash-=(-delta)*price+fee
            remaining=-delta
            for lot in self.hedge_lots:
                used=min(remaining,lot['remaining'])
                if not used:continue
                self.hedge_trades.append(dict(symbol='SPY',quantity=used,entry_date=lot['entry_time'],
                    exit_date=self.now,entry_price=lot['entry'],exit_price=price,
                    gross_pnl=used*(lot['entry']-price),entry_fee=used*lot['entry']*self.fee,
                    exit_fee=used*price*self.fee))
                lot['remaining']-=used;remaining-=used
                if not remaining:break
            if remaining:raise ValueError('Hedge over-cover')
            event='HEDGE_COVER_FILL'
        self.fees+=fee;self.hedge_fees+=fee
        self.events.append(dict(time=self.now,event=event,symbol='SPY',quantity=abs(delta),price=price,costs=fee))

    def rebalance_hedge(self,day,opening):
        if self.fraction==0:return
        self.now=opening
        previous=self.betas.index[self.betas.index<pd.Timestamp(day)]
        if not len(previous):raise ValueError('No causal beta history')
        known=previous[-1];betas=self.betas.loc[known]
        exposure=0.
        for p in self.positions():
            if p['symbol']=='SPY':raise ValueError('LONG SPY conflicts with isolated hedge')
            beta=float(betas[p['symbol']])
            if not math.isfinite(beta):raise ValueError('Unqualified beta '+p['symbol']+'/'+str(day))
            exposure+=p['qty']*p['mark']*beta
        desired=max(0,math.floor(max(exposure,0.)*self.fraction/self.spy_mark))
        # Added short and LONGs share the same 2x gross margin capacity.
        equity=self.equity();long_gross=super().gross();current=self.hedge_quantity
        leverage=self.engine._resolve_margin_buying_power_multiplier(equity)
        if abs(leverage-2)>1e-12:raise ValueError('Expected shared margin 2x')
        target=desired
        while target and long_gross+target*self.spy_mark > leverage*(equity-abs(target-current)*self.spy_mark*self.fee)+1e-7:
            target-=1
        self.trade_hedge(target,self.spy_mark)
        ratio=self.gross()/self.equity()
        if ratio>leverage+1e-7:raise ValueError('Opening shared gross margin breach')
        self.hedge_receipts.append(dict(date=str(day),history_end=str(known.date()),
            market_beta_dollars=exposure,fraction=self.fraction,desired_quantity=desired,
            quantity=target,price=self.spy_mark,long_gross=long_gross,hedge_gross=target*self.spy_mark,
            equity=self.equity(),gross_ratio=ratio,capped=target!=desired))

    def finance(self,day,closing):
        if self.last_financed==day:raise ValueError('Double financing')
        self.last_financed=day
        if self.fraction:self.spy_mark=float(self.spy.loc[pd.Timestamp(day),'close'])
        charge=max(-self.financing_balance(),0.)*self.engine.config.margin_interest_rate_annual/252
        self.cash-=charge;self.interest+=charge
        self.events.append(dict(time=closing,event='FINANCING',costs=charge))
        borrow=self.hedge_quantity*(self.spy_mark or 0.)*self.borrow_rate/252
        self.cash-=borrow;self.borrow_cost+=borrow
        if borrow:self.events.append(dict(time=closing,event='HEDGE_BORROW_FEE',costs=borrow))
        # Independent wealth identity, including outstanding dividend claims.
        long_gross=sum(t['quantity']*(t['exit_price']-t['entry_price']) for t in self.trades)
        long_gross+=sum(l['remaining']*(self.marks[l['symbol']]-l['entry']) for l in self.lots.values())
        hedge_gross=sum(t['gross_pnl'] for t in self.hedge_trades)
        hedge_gross+=sum(l['remaining']*(l['entry']-(self.spy_mark or 0.)) for l in self.hedge_lots)
        expected=self.engine.config.initial_equity+long_gross+hedge_gross+self.dividends-self.fees-self.interest-self.borrow_cost-self.hedge_dividends
        if not np.isclose(expected,self.equity(),atol=2e-6,rtol=0):raise ValueError('Shared book NAV mismatch '+str((day,expected,self.equity())))
        self.reconciliations.append(dict(date=str(day),equity=self.equity(),expected=expected,
            long_gross_pnl=long_gross,hedge_gross_pnl=hedge_gross,long_dividends=self.dividends,
            fees=self.fees,interest=self.interest,borrow=self.borrow_cost,hedge_dividends=self.hedge_dividends,
            dividend_payable=sum(c['amount'] for c in self.hedge_claims),long_gross=super().gross(),
            hedge_gross=self.hedge_quantity*(self.spy_mark or 0.),hedge_quantity=self.hedge_quantity))


def adapted_replay():
    import backtesting.winner_intraday as native
    source=inspect.getsource(native.run_winner_replay)
    hook='            if entry_timing_source is not None and not liquidation.blocks_entries:'
    if source.count(hook)!=1:raise ValueError('Rebalance hook changed')
    source=source.replace(hook,'            if offset==0: book.rebalance_hedge(day,opening)\n'+hook)
    start='        charge = max(-book.cash, 0.)*cfg.margin_interest_rate_annual/252'
    end="        book.events.append(dict(time=closing, event='FINANCING', costs=charge))"
    a=source.index(start);b=source.index(end,a)+len(end)
    source=source[:a]+'        book.finance(day,closing)'+source[b:]
    namespace=dict(native.__dict__,ReplayBroker=HedgeBroker,
        WinnerCampaignRuntime=fast_deadline_runtime(native.WinnerCampaignRuntime))
    exec(compile(source,'<isolated-B-SPY-hedge>','exec'),namespace)
    return namespace['run_winner_replay']
