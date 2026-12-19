"""Read-only audit of the nine curves actually wired into the comparison UI.

No training, replay, provider request, broker order or production edit.
Statistics are archive descriptions, not counterfactual portfolio backtests.
"""
from collections import Counter
from pathlib import Path
import json
import hashlib

import numpy as np
import pandas as pd

ROOT=Path('artifacts/research/us_q051_comparison_realism/20261129-v1')
CASES={
 'Q051_TOP5':('Q051 témoin TOP5','us_winner_continuous_q051_q088/20261108-v2/cases/Q051_050'),
 'VOL20_TOP5':('Vol20 + régime TOP5','us_winner_q051_risk_budget/20261109-v1/REGIME_VOL20'),
 'VOL20_TOP10':('Vol20 + régime TOP10','us_q051_selection_variants/20261115-v1/cases/TOP10_SCORE050'),
 'Q051_TOP10':('Q051 témoin TOP10','us_q051_classic_top10/20261115-v1/cases/TOP10'),
 'B_CONTROL':('Témoin apparié B, 24 variables','us_q051_feature_groups/20261116-lot1/variants/T0/cases/T0_SIMPLE'),
 'B':('B seul, 29 variables TOP10','us_q051_feature_groups/20261116-lot1/variants/B/cases/B_SIMPLE'),
 'B_ANTI':('B + anti-SL TOP10','us_q051_b_early_sl/20261116-v1/cases/SL10'),
 'CEILING_WAIT2':('Q051 TOP10 plafond, attente 2 séances','us_q051_entry_ceiling/20261127-v1/cases/CAP_WAIT2')}


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def price_basis_audit():
    reference=Path('artifacts/research/us_q051_feature_groups/20261116-lot1/inputs/open.parquet')
    canonical=pd.read_parquet(reference);issues=[];summary=[]
    for case,(_,path) in CASES.items():
        trades=pd.read_csv(Path('artifacts/research')/path/'result/trades.csv')
        for i,t in trades.iterrows():
            en=pd.Timestamp(t.entry_date).tz_convert('America/New_York');ex=pd.Timestamp(t.exit_date).tz_convert('America/New_York')
            if t.symbol not in canonical or (en.hour,en.minute)!=(9,30) or (ex.hour,ex.minute)!=(9,30):continue
            ep=canonical.at[en.tz_localize(None).normalize(),t.symbol];xp=canonical.at[ex.tz_localize(None).normalize(),t.symbol]
            if not (np.isfinite(ep) and np.isfinite(xp) and ep>0 and xp>0):continue
            er=t.entry_price/ep;xr=t.exit_price/xp
            if max(er/xr,xr/er)>1.8:
                issues.append(dict(case=case,trade=i,symbol=t.symbol,entry=str(en.date()),exit=str(ex.date()),
                    recorded_entry=t.entry_price,recorded_exit=t.exit_price,canonical_entry=ep,canonical_exit=xp,
                    entry_basis_ratio=er,exit_basis_ratio=xr,recorded_pnl=t.pnl,recorded_return_pct=100*t.return_pct,
                    canonical_open_price_return_pct=100*(xp/ep-1),recorded_quantity=t.quantity,
                    verdict='INCOMPATIBLE_OPEN_PRICE_SCALE; not a corrected portfolio result'))
        found=[i for i in issues if i['case']==case]
        summary.append(dict(case=case,identified_mixed_basis_open_trades=len(found),symbols=sorted(set(i['symbol'] for i in found)),
            recorded_pnl_in_these_trades=sum(i['recorded_pnl'] for i in found),
            scope='Opening-to-opening endpoints only; not whole-corpus certification'))
    pd.DataFrame(issues).to_csv(ROOT/'mixed-price-basis-trades.csv',index=False)
    result=dict(status='MATERIAL_PRICE_BASIS_ANOMALIES_FOUND',cases=summary,canonical_price_file=str(reference),canonical_sha256=sha(reference),
        source_quality='Existing B observed holding-window audit; not whole-corpus certification')
    (ROOT/'price-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    return result


def static_cost_sensitivity():
    rows=[]
    for case,(_,path) in CASES.items():
        t=pd.read_csv(Path('artifacts/research')/path/'result/trades.csv')
        turnover=t.quantity*(t.entry_price+t.exit_price)
        for bps in [8,16,24,40]:
            pnl=t.pnl-turnover*(bps-8)/10000
            rows.append(dict(case=case,bps_per_side=bps,closed_pnl_fixed_trades=float(pnl.sum()),
                profit_factor=float(pnl[pnl>0].sum()/-pnl[pnl<0].sum()),win_pct=float(100*(pnl>0).mean())))
    pd.DataFrame(rows).to_csv(ROOT/'cost-sensitivity-fixed-trades.csv',index=False)


def curve_metrics(curve):
    curve=curve.copy();curve.loc[pd.Timestamp('2021-01-01')]=4000.;curve=curve.sort_index()
    if curve.isna().any() or curve.index.duplicated().any():raise ValueError('Invalid daily curve')
    ret=curve.pct_change().dropna();dd=curve/curve.cummax()-1
    longest=0;last_peak=curve.index[0];peak=4000.
    for date,value in curve.items():
        if value>=peak-1e-9:peak=max(peak,value);last_peak=date
        else:longest=max(longest,(date-last_peak).days)
    years=(curve.index[-1]-curve.index[0]).days/365.25
    months=curve.resample('ME').last();months=pd.concat([pd.Series([4000.],index=[pd.Timestamp('2020-12-31')]),months])
    annual={};opening=4000.
    for year,part in curve.groupby(curve.index.year):
        annual[str(year)]=100*(part.iloc[-1]/opening-1);opening=part.iloc[-1]
    return dict(cagr_pct=100*((curve.iloc[-1]/4000.)**(1/years)-1),
        daily_dd_pct=100*dd.min(),daily_vol_annual_pct=100*ret.std(ddof=1)*np.sqrt(252),
        worst_day_pct=100*ret.min(),worst_month_pct=100*months.pct_change().min(),
        longest_underwater_calendar_days=longest,annual_returns=annual)


def main():
    ROOT.mkdir(parents=True,exist_ok=True);rows=[];detail={};sources={}
    for case,(label,path) in CASES.items():
        root=Path('artifacts/research')/path;out=root/'result'
        paths=[out/'report.json',out/'trades.csv',out/'events.csv',out/'equity-daily.csv',out/'configuration.json']
        for p in paths:sources[str(p)]=sha(p)
        report=json.loads(paths[0].read_text());trades=pd.read_csv(paths[1]);events=pd.read_csv(paths[2])
        eq=pd.read_csv(paths[3],index_col=0,parse_dates=True).iloc[:,0].astype(float)
        if not np.isclose(eq.iloc[-1],report['final_equity'],rtol=0,atol=1e-6):raise ValueError('Curve mismatch')
        if len(trades)!=report['closed_lot_trades']:raise ValueError('Trade count mismatch')
        pnl=(trades.exit_price-trades.entry_price)*trades.quantity-trades.entry_fees-trades.exit_fees+trades.dividends
        if not np.allclose(pnl,trades.pnl,rtol=0,atol=1e-6):raise ValueError('PnL mismatch')
        fees=events.loc[events.event.isin(['BUY_FILL','SELL_FILL']),'costs'].sum()
        if not np.isclose(fees,report['costs'],rtol=0,atol=1e-6):raise ValueError('Fee mismatch')
        metrics=curve_metrics(eq);positive=trades.loc[trades.pnl.gt(0),'pnl'];negative=trades.loc[trades.pnl.lt(0),'pnl']
        fallback=trades.execution_resolution.fillna('').eq('DAILY_OHLC')
        same=pd.to_datetime(trades.entry_date,utc=True).dt.tz_convert('America/New_York').dt.date.eq(
            pd.to_datetime(trades.exit_date,utc=True).dt.tz_convert('America/New_York').dt.date)
        pre_june=same&pd.to_datetime(trades.entry_date,utc=True).lt(pd.Timestamp('2026-06-04',tz='UTC'))
        buys=events[events.event.eq('BUY_FILL')].copy()
        row=dict(case=case,label=label,return_pct=report['return_pct'],intraday_dd_pct=report['max_drawdown_pct'],
            win_pct=report['win_pct'],trades=len(trades),unique_traded_symbols=trades.symbol.nunique(),
            profit_factor=positive.sum()/abs(negative.sum()),payoff_ratio=positive.mean()/abs(negative.mean()),
            average_exposure_pct=100*report['average_gross_equity_ratio'],costs=report['costs'],
            daily_fallback_exit_count=int(fallback.sum()),daily_fallback_exit_pct=100*fallback.mean(),
            reported_fallback_symbol_sessions=report['protection_resolution']['fallback_symbol_sessions'],
            day_trade_count=int(same.sum()),day_trades_before_20260604=int(pre_june.sum()),
            top5_wins_share_gross_positive_pnl_pct=100*positive.nlargest(5).sum()/positive.sum(),
            stop_gap_count=int(trades.exit_reason.eq('STOP_GAP').sum()),
            worst_trade_pct=float(100*trades.return_pct.min()),
            intraday_entry_count=int(buys.price_source.eq('OBSERVED_5M_OPEN').sum()),
            mean_entry_notional=float((buys.price*buys.quantity).mean()),
            **metrics)
        annual=row.pop('annual_returns')
        rows.append(row)
        detail[case]=dict(root=str(root),status=report['status'],full_live_parity=report.get('full_live_parity'),
            strict_pit=report.get('strict_pit'),annual_returns=annual,
            coverage_reasons=dict(Counter(r['reason'] for r in report.get('coverage_gaps',[]))),
            close_reason_counts=trades.exit_reason.value_counts().to_dict(),
            top10_net_symbol_pnl=trades.groupby('symbol').pnl.sum().nlargest(10).to_dict(),
            loss_2022=annual.get('2022'))
    spy_root=Path('artifacts/research/us_winner_q051_risk_budget/20261109-v1')
    sr=json.loads((spy_root/'spy-benchmark.json').read_text())
    sc=pd.read_csv(spy_root/'charts/q051-temoin-volatilite20-regime-vs-spy-2021-2026.csv',index_col=0,parse_dates=True)['SPY_hors_dividendes_frais_USD']
    sm=curve_metrics(sc);annual=sm.pop('annual_returns')
    rows.append(dict(case='SPY',label='SPY cours seuls',return_pct=sr['return_pct'],**sm))
    detail['SPY']=dict(annual_returns=annual,dividends=False,fees=False)
    table=pd.DataFrame(rows);table.to_csv(ROOT/'metrics.csv',index=False)
    annual=pd.DataFrame({k:v['annual_returns'] for k,v in detail.items()});annual.to_csv(ROOT/'annual-returns.csv')
    for path in [spy_root/'spy-benchmark.json',spy_root/'charts/q051-temoin-volatilite20-regime-vs-spy-2021-2026.csv',
            Path('ihm/components/winner_profile_comparison.py'),Path(__file__)]:sources[str(path)]=sha(path)
    price=price_basis_audit();static_cost_sensitivity()
    (ROOT/'audit.json').write_text(json.dumps(dict(status='ACCOUNTING_RECONCILED_BUT_MATERIAL_PRICE_ANOMALIES',cases=detail,sources=sources,
        price_basis_findings=price,
        scope='Nine curves wired in the comparison UI; new window60 studies are outside this popup',
        limitations='No new holdout, no cost-stress replay, no broker/PIT certification; daily risk statistics on closes',
        production_changes=False),indent=2,ensure_ascii=False),encoding='utf-8')
    print(table[['case','return_pct','daily_dd_pct','cagr_pct','average_exposure_pct','daily_fallback_exit_pct',
        'profit_factor','top5_wins_share_gross_positive_pnl_pct','longest_underwater_calendar_days','day_trade_count','intraday_entry_count']].round(2).to_string(index=False))
    print('ANNUAL',annual.round(2).to_json())


if __name__=='__main__':main()
