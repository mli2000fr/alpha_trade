"""Read-only attribution of archived B versus B+C; no new fit or replay."""
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research import us_b_c_budget_20261130 as source
from scripts.research import us_q051_price_repair_20261129 as prices
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_b_c_gap_audit/20261210-v1')


def load(case):
    out=source.result_path(case)
    report=source.replay.read(out/'report.json')
    e=pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity
    trades=pd.read_csv(out/'trades.csv');trades['entry_date']=pd.to_datetime(trades.entry_date,utc=True)
    trades['exit_date']=pd.to_datetime(trades.exit_date,utc=True)
    if trades.duplicated(['symbol','entry_date']).any():raise ValueError('Partial or duplicate campaign')
    events=pd.read_csv(out/'events.csv');buys=events[events.event.eq('BUY_FILL')].copy()
    buys['entry_date']=pd.to_datetime(buys.time,utc=True)
    if buys.duplicated(['symbol','entry_date']).any():raise ValueError('Duplicate entry')
    return out,report,e,trades,buys


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    b=load('B_CONTROL');c=load('B_C');out_b,r_b,e_b,t_b,buy_b=b;out_c,r_c,e_c,t_c,buy_c=c
    if not e_b.index.equals(e_c.index):raise ValueError('Unequal calendars')
    different=~np.isclose(e_b,e_c,rtol=0,atol=1e-8)
    first=e_b.index[different][0]
    audit=pd.read_csv(out_c/'portfolio-risk-decisions.csv')
    positive=audit[audit.native_quantity.gt(0)].copy()
    changed=positive[positive.final_quantity.lt(positive.native_quantity)]
    counts=dict(native_positive_checks=len(positive),unchanged=int(positive.final_quantity.eq(positive.native_quantity).sum()),
        reduced_nonzero=int((positive.final_quantity.gt(0)&positive.final_quantity.lt(positive.native_quantity)).sum()),
        reduced_to_zero=int(positive.final_quantity.eq(0).sum()),
        changed_while_normal=int((~changed.active).sum()),changed_while_protected=int(changed.active.sum()))
    pd.crosstab(positive.active,positive.reason).to_csv(ROOT/'decision-reasons.csv')
    first_audit=audit[pd.to_datetime(audit.time,utc=True).dt.date==first.date()]
    first_audit.to_csv(ROOT/'first-day-sizing.csv',index=False)
    paired=t_b.merge(t_c,on=['symbol','entry_date'],how='outer',suffixes=('_b','_c'),indicator=True,validate='one_to_one')
    common=paired[paired._merge.eq('both')]
    # SL5/open11 on a matched actual fill must not be changed by entry sizing.
    exit_mismatches=common[common.exit_date_b.ne(common.exit_date_c)|~np.isclose(common.exit_price_b,common.exit_price_c,atol=1e-8,rtol=0)]
    if len(exit_mismatches):
        exit_mismatches.to_csv(ROOT/'exit-mismatches.csv',index=False)
        raise ValueError('Matched entry has changed exit; investigate before attribution')
    if not np.allclose(common.entry_price_b,common.entry_price_c,atol=1e-8,rtol=0):raise ValueError('Matched entry has changed price')
    key=['symbol','entry_date']
    # Distinguish an entry missing entirely from a matched buy not yet closed.
    opportunity=t_b.merge(buy_c[key+['quantity']],on=key,how='left',suffixes=('','_c'),validate='one_to_one')
    missing=opportunity[opportunity.quantity_c.isna()]
    opportunity.to_csv(ROOT/'baseline-opportunities.csv',index=False)
    top=opportunity.nlargest(12,'pnl')[key+['exit_date','quantity','entry_price','exit_price','pnl','return_pct','quantity_c']]
    top.to_csv(ROOT/'largest-baseline-winners.csv',index=False)
    realised=dict(common_campaigns=len(common),baseline_only_closed=int(paired._merge.eq('left_only').sum()),
        protected_only_closed=int(paired._merge.eq('right_only').sum()),
        common_size_pnl_delta=float((common.pnl_c-common.pnl_b).sum()),
        baseline_only_pnl=float(paired.loc[paired._merge.eq('left_only'),'pnl_b'].sum()),
        protected_only_pnl=float(paired.loc[paired._merge.eq('right_only'),'pnl_c'].sum()),
        realised_total_delta=float(t_c.pnl.sum()-t_b.pnl.sum()))
    if not np.isclose(realised['common_size_pnl_delta']-realised['baseline_only_pnl']+realised['protected_only_pnl'],realised['realised_total_delta'],atol=1e-7):
        raise ValueError('Realised decomposition mismatch')
    gap=float(r_c['final_equity']-r_b['final_equity'])
    realised['remaining_open_positions_fees_financing_delta']=gap-realised['realised_total_delta']
    states=pd.read_parquet(source.ROOT/'variants/B_C/inputs/states.parquet')
    applicable=states.loc['2020-12-31':'2026-09-30']
    # Simple historical input-risk diagnostic. Never use forward realised risk
    # as a reason the prior entry budget should have predicted returns.
    close=pd.read_parquet(prices.ROOT/'inputs/close.parquet')
    volatility=close.pct_change(fill_method=None).rolling(60,min_periods=60).std()*np.sqrt(252)
    selected_risk={}
    for label,file in [('B','signals-B.parquet'),('Q051','signals-Q051_TOP10.parquet')]:
        s=pd.read_parquet(prices.ROOT/'inputs'/file)
        s=s[s.selected.astype(bool)].copy()
        indices=volatility.index.get_indexer(pd.to_datetime(s.trade_date));columns=volatility.columns.get_indexer(s.symbol)
        if (indices<0).any() or (columns<0).any():raise ValueError('Unknown signal')
        values=volatility.to_numpy()[indices,columns];qualified=values[np.isfinite(values)]
        selected_risk[label]=dict(rows=len(s),qualified=len(qualified),mean_annual_vol=float(qualified.mean()),
            median_annual_vol=float(np.median(qualified)))
    annual=pd.read_csv(source.ROOT/'annual-comparison.csv')
    annual.pivot(index='year',columns='case',values='return_pct').to_csv(ROOT/'annual-returns.csv')
    gaps=pd.DataFrame({'B':e_b,'B_C':e_c});gaps['difference']=gaps.B_C-gaps.B
    gaps.to_csv(ROOT/'capital-gap.csv')
    result=dict(status='PASS',first_daily_difference=str(first.date()),
        first_daily_equity=dict(B=float(e_b.loc[first]),B_C=float(e_c.loc[first])),
        entry_checks=counts,normal_pct=float(100*(~applicable.active).mean()),
        protected_pct=float(100*applicable.active.mean()),
        closed_counts=dict(B=len(t_b),B_C=len(t_c)),buy_counts=dict(B=len(buy_b),B_C=len(buy_c)),
        missing_baseline_entries=dict(count=len(missing),winners=int(missing.pnl.gt(0).sum()),losers=int(missing.pnl.lt(0).sum()),
            baseline_pnl_sum=float(missing.pnl.sum()),warning='Diagnostic at baseline quantities; not an executable add-back to protected capital'),
        matched_campaign_prices_exits_identical=True,realised_decomposition=realised,
        final_capital_gap=gap,selected_signal_historical_volatility=selected_risk,
        no_new_simulation=True,provider_calls=0,SQL_writes=0,broker_orders=0,production_changes=False,
        sources={str(p):digest(p) for p in [out_b/'report.json',out_c/'report.json',out_b/'trades.csv',out_c/'trades.csv',
            out_c/'portfolio-risk-decisions.csv',Path(__file__)]})
    atomic_json(ROOT/'audit.json',result)
    print(json.dumps(result,ensure_ascii=False),flush=True)
    print(top.to_string(index=False),flush=True)
    print(annual.pivot(index='year',columns='case',values='return_pct').round(2).to_string(),flush=True)


if __name__=='__main__':main()
