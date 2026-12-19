"""Independent event-ledger review; no use of HedgeBroker bookkeeping code."""
import json
from functools import lru_cache

import numpy as np
import pandas as pd

from scripts.research.us_b_spy_hedge_20261210 import ROOT,CASES
from scripts.research import us_q051_price_repair_20261129 as archive
from scripts.research.us_concentrated_historical_tapes import atomic_json

TAPE=None
FIELDS=None
REQUIRED={}


@lru_cache(maxsize=1500)
def qualified_marks(day):
    # Re-read frozen price evidence. Do not substitute canonical close for a
    # qualified actual5m close: the original B valuation uses the latter.
    from backtesting.winner_daily_protection import prepare_protection_day
    groups={}
    raw=TAPE.day(day.date())
    for symbol in sorted(REQUIRED.get(day,set())):
        if symbol not in raw:continue
        g=raw[symbol]
        g=g.copy();g['timestamp']=pd.to_datetime(g.timestamp,utc=True)
        groups[symbol]=g.set_index('timestamp').sort_index()
    complete,_=prepare_protection_day(day.date(),sorted(groups),groups,
        open_df=FIELDS['open'],high=FIELDS['high'],low=FIELDS['low'],close=FIELDS['close'])
    return {s:(float(g.iloc[0].open),float(g.iloc[-1].close)) for s,g in complete.items()}


def review(case,pilot=False):
    out=ROOT/('pilot' if pilot else 'cases')/case/'result';r=archive.read(out/'report.json')
    expected=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
    native=pd.read_csv(out/'events.csv');names=['BUY_FILL','SELL_FILL','HEDGE_SHORT_FILL','HEDGE_COVER_FILL','FINANCING','HEDGE_BORROW_FEE']
    events=native[native.event.isin(names)].copy();events['stamp']=pd.to_datetime(events.time,utc=True)
    events['day']=events.stamp.dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()
    # Stable original event ordering resolves equal-timestamp exits/buys/rebalance.
    events=events.sort_values('stamp',kind='stable');groups={d:g for d,g in events.groupby('day')}
    inputs=archive.ROOT/'inputs';op=pd.read_parquet(inputs/'open.parquet');cl=pd.read_parquet(inputs/'close.parquet')
    actions=pd.read_parquet(inputs/'actions.parquet');actions['ex']=pd.to_datetime(actions.ex_date)
    div=pd.read_parquet(ROOT/'inputs/dividends.parquet');divs={d:g for d,g in div.groupby('ex_date')}
    beta=pd.read_parquet(ROOT/'inputs'/('beta-RIDGE.parquet' if case.startswith('RIDGE') else 'beta-OLS.parquet'))
    rebalances={} if case=='CONTROL' else pd.read_csv(out/'hedge-rebalances.csv').set_index('date').to_dict('index')
    fraction=0 if case=='CONTROL' else .25 if case.endswith('25') else .5
    qty={};short=0;cash=4000.;claims=[];hedge_claims=[];short_lots=[];checks=[];max_error=0.;lastday=None
    financed=borrowed=fees=dividend_cost=0.
    for day,nav in expected.items():
        # Two independent dividend ledgers based on holdings before all fills.
        for a in actions.loc[actions.ex.eq(day)].to_dict('records'):
            held=qty.get(a['symbol'],0)
            if held:
                if a['ca_type']!='cash_dividend' or a['currency']!='USD':raise ValueError('Unsupported held corporate action')
                claims.append((pd.Timestamp(a['payable_date']),held*float(a['amount_per_share'])))
        for a in divs.get(day,pd.DataFrame()).itertuples():
            value=short*a.amount
            if value:hedge_claims.append((a.pay_date,value));dividend_cost+=value
        cash+=sum(amount for due,amount in claims if due<=day)
        claims=[(due,amount) for due,amount in claims if due>day]
        cash-=sum(amount for due,amount in hedge_claims if due<=day)
        hedge_claims=[(due,amount) for due,amount in hedge_claims if due>day]
        data=groups.get(day,pd.DataFrame());rebalanced=False
        price_evidence=qualified_marks(day)

        def observed(s,which):
            if s in price_evidence:return price_evidence[s][0 if which=='open' else 1]
            return float((op if which=='open' else cl).at[day,s])

        def verify_target():
            if not fraction:return
            target=rebalances[str(day.date())]
            history=beta.index[beta.index<day][-1]
            exposure=sum(q*observed(s,'open')*float(beta.at[history,s]) for s,q in qty.items() if q)
            desired=max(0,int(np.floor(max(exposure,0)*fraction/float(op.at[day,'SPY']))))
            if target['history_end']!=str(history.date()) or target['desired_quantity']!=desired:
                raise ValueError('Independent beta target mismatch '+str(day))
            if not np.isclose(exposure,target['market_beta_dollars'],atol=2e-6,rtol=0):raise ValueError('Exposure mismatch')

        # Hedge fills are the first event after all initial LONG fills. Days
        # with no hedge fill still verify target after processing all opens.
        for e in data.itertuples():
            if e.event.startswith('HEDGE_') and e.event!='HEDGE_BORROW_FEE' and not rebalanced:
                verify_target();rebalanced=True
            if e.event in ('BUY_FILL','SELL_FILL'):
                direction=1 if e.event=='BUY_FILL' else -1;q=int(e.quantity)
                qty[e.symbol]=qty.get(e.symbol,0)+direction*q
                if qty[e.symbol]<0:raise ValueError('Negative independent LONG holdings')
                cash-=direction*q*e.price+e.costs;fees+=e.costs
            elif e.event in ('HEDGE_SHORT_FILL','HEDGE_COVER_FILL'):
                q=int(e.quantity);fees+=e.costs
                if e.event=='HEDGE_SHORT_FILL':
                    short+=q;cash+=q*e.price-e.costs;short_lots.append([q,e.price])
                else:
                    short-=q;cash-=q*e.price+e.costs;remaining=q
                    for lot in short_lots:
                        used=min(lot[0],remaining);lot[0]-=used;remaining-=used
                    if remaining or short<0:raise ValueError('Independent hedge FIFO mismatch')
            elif e.event=='FINANCING':
                collateral=sum(q*p for q,p in short_lots)
                charge=max(-(cash-collateral),0)*.065/252
                if not np.isclose(charge,e.costs,atol=2e-8,rtol=0):raise ValueError('Independent financing mismatch')
                cash-=e.costs;financed+=e.costs
            elif e.event=='HEDGE_BORROW_FEE':
                charge=short*float(cl.at[day,'SPY'])*.03/252
                if not np.isclose(charge,e.costs,atol=2e-8,rtol=0):raise ValueError('Independent borrow mismatch')
                cash-=e.costs;borrowed+=e.costs
            # At first non-opening event, all official open fills are known.
            # No-fill days will instead be checked from reconstructed opening
            # positions below, before intraday exits modify the inventory.
        # Reconstruct the opening holdings separately for no-fill target days.
        if fraction and not rebalanced:
            opening_qty=dict(qty)
            for e in data.itertuples():
                if e.event in ('BUY_FILL','SELL_FILL') and e.stamp.tz_convert('America/New_York').time().isoformat()>'09:30:00':
                    opening_qty[e.symbol]-=(1 if e.event=='BUY_FILL' else -1)*int(e.quantity)
            final_qty=qty;qty=opening_qty;verify_target();qty=final_qty
        wealth=cash+sum(q*observed(s,'close') for s,q in qty.items() if q)-short*cl.at[day,'SPY']
        wealth+=sum(a for _,a in claims)-sum(a for _,a in hedge_claims)
        error=abs(wealth-nav);max_error=max(max_error,error)
        if error>2e-6:raise ValueError('Independent event NAV mismatch '+str((case,day,wealth,nav)))
        checks.append(dict(date=str(day.date()),equity=wealth,expected=nav,error=error,short=short))
        lastday=day
    for measured,name in [(fees,'costs'),(financed,'margin_interest'),(borrowed,'hedge_borrow'),(dividend_cost,'hedge_dividends')]:
        if not np.isclose(measured,r[name],atol=2e-6,rtol=0):raise ValueError('Final aggregate mismatch '+name)
    pd.DataFrame(checks).to_csv(out/'independent-event-nav.csv',index=False)
    return dict(case=case,status='PASS',daily_nav_checks=len(checks),maximum_absolute_nav_error=max_error,
        causal_targets=True,fees_financing_borrow_dividends=True,terminal_short=short)


def main():
    global TAPE,FIELDS
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true')
    p.add_argument('--cases',nargs='+',choices=CASES);a=p.parse_args()
    from common.config_loader import replay_market_registry
    TAPE=archive.Tape('B')
    FIELDS={n:pd.read_parquet(archive.ROOT/'inputs'/(n+'.parquet')) for n in ['open','high','low','close']}
    cases=['RIDGE50'] if a.pilot else a.cases or list(CASES)
    for case in cases:
        out=ROOT/('pilot' if a.pilot else 'cases')/case/'result'
        ev=pd.read_csv(out/'events.csv');ev=ev[ev.event.isin(['BUY_FILL','SELL_FILL'])].copy()
        ev['day']=pd.to_datetime(ev.time,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()
        byday={d:g for d,g in ev.groupby('day')};inventory={}
        for day in pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).index:
            rows=byday.get(day,pd.DataFrame())
            required={s for s,q in inventory.items() if q}|(set(rows.symbol) if len(rows) else set())
            REQUIRED.setdefault(day,set()).update(required)
            for row in rows.itertuples():inventory[row.symbol]=inventory.get(row.symbol,0)+(1 if row.event=='BUY_FILL' else -1)*int(row.quantity)
    with replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)):
        results=[review(case,a.pilot) for case in cases]
    filename='pilot-review.json' if a.pilot else 'partial-review.json' if a.cases else 'independent-review.json'
    atomic_json(ROOT/filename,dict(status='PASS',cases=results,production_changes=False))
    if not a.pilot and not a.cases:
        attribution=[];windows=[];peaks=[];control=pd.read_csv(ROOT/'cases/CONTROL/result/wealth-reconciliation.csv').iloc[-1]
        control_report=archive.read(ROOT/'cases/CONTROL/result/report.json')
        for case in CASES:
            out=ROOT/'cases'/case/'result';r=archive.read(out/'report.json')
            last=pd.read_csv(out/'wealth-reconciliation.csv').iloc[-1]
            own_long_change=(last.long_gross_pnl-control.long_gross_pnl)+(last.long_dividends-control.long_dividends)
            own_long_change-=(last.fees-r['hedge_fees']-control.fees)+(last.interest-control.interest)
            hedge_net=last.hedge_gross_pnl-r['hedge_fees']-last.borrow-last.hedge_dividends
            gap=r['final_equity']-control_report['final_equity']
            if not np.isclose(own_long_change+hedge_net,gap,atol=2e-6,rtol=0):raise ValueError('Economic attribution mismatch')
            attribution.append(dict(case=case,final_equity_gap=gap,changed_LONG_book_net=own_long_change,
                hedge_price_pnl=last.hedge_gross_pnl,hedge_fees=r['hedge_fees'],hedge_borrow=last.borrow,
                hedge_dividends=last.hedge_dividends,hedge_total_net=hedge_net))
            curve=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
            dd=curve/curve.cummax().clip(lower=4000)-1;trough=dd.idxmin()
            peak=curve.loc[:trough].idxmax();peak_value=max(4000.,float(curve.loc[peak]))
            recovered=curve.loc[trough:][curve.loc[trough:]>=peak_value]
            peaks.append(dict(case=case,peak_date=str(peak.date()),peak_value=peak_value,
                trough_date=str(trough.date()),trough_value=float(curve.loc[trough]),
                max_close_drawdown_pct=float(dd.min()*100),
                recovery_date=str(recovered.index[0].date()) if len(recovered) else None))
            part=curve.loc['2024-11-26':'2025-04-08']
            windows.append(dict(case=case,start=str(part.index[0].date()),end=str(part.index[-1].date()),
                opening_equity=part.iloc[0],ending_equity=part.iloc[-1],close_change_pct=100*(part.iloc[-1]/part.iloc[0]-1)))
            # Retain native annual diagnostics, but label their mixed sampling.
            annual=pd.read_csv(out/'annual-summary.csv')
            annual['drawdown_basis']='UNQUALIFIED_MIXED_5M_LONG_DAILY_SPY; use root/annual-comparison.csv for comparable close DD'
            annual.to_csv(out/'annual-summary.csv',index=False)
        pd.DataFrame(attribution).to_csv(ROOT/'capital-gap-attribution.csv',index=False)
        pd.DataFrame(windows).to_csv(ROOT/'window-comparison.csv',index=False)
        pd.DataFrame(peaks).to_csv(ROOT/'drawdown-episodes.csv',index=False)
    print(json.dumps(results),flush=True)


if __name__=='__main__':main()
