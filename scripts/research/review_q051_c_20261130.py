"""Frozen C vs Q051 TOP10 vs price-only SPY; descriptive robustness audit."""
import argparse
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research import us_q051_modulated_budget_20261130 as source
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT = Path('artifacts/research/us_q051_c_review/20261130-v1')
SPY = Path('artifacts/research/us_winner_q051_risk_budget/20261109-v1/charts/q051-temoin-volatilite20-regime-vs-spy-2021-2026.csv')
CASES = {'C': 'C_VOL25_20_RECOVERY', 'TEMOIN': 'CONTROL'}
LABELS = {'C': 'C — Vol25/20, bascule corrigée', 'TEMOIN': 'Q051 TOP10 témoin', 'SPY': 'SPY — achat et conservation'}


def curves():
    ROOT.mkdir(parents=True, exist_ok=True)
    if source.base.read(source.ROOT/'validation.json')['status'] != 'PASS':
        raise ValueError('Unqualified source campaign')
    result, rows, sources = [], [], {}
    for label, case in CASES.items():
        path = source.result_path(case)
        e = pd.read_csv(path/'equity-daily.csv', index_col=0, parse_dates=True).equity
        r = source.base.read(path/'report.json')
        if not np.isclose(e.iloc[-1], r['final_equity']):
            raise ValueError('Final capital mismatch')
        result.append(e.rename(label))
        for file in [path/'equity-daily.csv', path/'report.json', path/'annual-summary.csv', path/'trades.csv']:
            sources[str(file)] = digest(file)
    spy = pd.read_csv(SPY, index_col=0, parse_dates=True).SPY_hors_dividendes_frais_USD
    days = result[0].index
    if not result[1].index.equals(days) or spy.reindex(days).isna().any():
        raise ValueError('Different/missing comparison sessions')
    result.append(spy.reindex(days).rename('SPY'))
    capital = pd.concat(result, axis=1)
    capital = pd.concat([pd.DataFrame(4000., index=[pd.Timestamp('2021-01-01')], columns=capital.columns), capital])
    for label in capital:
        e = capital[label]
        rows.append(dict(case=label, label=LABELS[label], initial_equity=4000., final_equity=float(e.iloc[-1]),
            return_pct=float(100*(e.iloc[-1]/4000.-1)), closing_dd_pct=float(100*(e/e.cummax()-1).min())))
    capital.to_csv(ROOT/'capital-curves.csv', index_label='date')
    dd = 100*(capital/capital.cummax()-1)
    dd.to_csv(ROOT/'closing-dd.csv', index_label='date')
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv', index=False)
    sources[str(SPY)] = digest(SPY)
    sources[str(Path(__file__))] = digest(__file__)
    atomic_json(ROOT/'curve-validation.json', dict(status='PASS', sources=sources, same_sessions=True,
        initial_equity=4000., end='2026-10-01', DD_frequency='daily closes for all three',
        benchmark='SPY price-only, no dividends or costs; strategy execution costs included'))
    plot(capital, dd, rows)
    print(json.dumps(rows, ensure_ascii=False), flush=True)
    return capital, rows


def plot(capital, dd, rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':11})
    fig, axes = plt.subplots(2, 1, figsize=(13.5, 9.5), sharex=True, gridspec_kw={'height_ratios':[2.1,1]})
    colors = {'C':'#138b71', 'TEMOIN':'#315ed0', 'SPY':'#e1801e'}
    def pct(n):
        return f'{n:+.2f}'.replace('.',',')+' %'
    for r in rows:
        case = r['case']
        axes[0].plot(capital.index, capital[case], color=colors[case], lw=1.8,
            label=f"{LABELS[case]} : {pct(r['return_pct'])} ; DD clôtures {pct(r['closing_dd_pct'])}")
        axes[1].plot(dd.index, dd[case], color=colors[case], lw=1.45)
    axes[0].set_title('Évolution du capital : C, témoin Q051 TOP10 et SPY', loc='left', fontsize=17, pad=18)
    axes[0].set_ylabel('Capital valorisé ($)')
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda n, _: f'{n:,.0f}'.replace(',',' ')))
    axes[0].axhline(4000., color='#8593a9', lw=.8, ls='--')
    axes[0].legend(loc='upper left', fontsize=9, framealpha=.95)
    axes[1].set_ylabel('DD aux clôtures (%)')
    axes[1].axhline(0, color='#8593a9', lw=.8)
    for ax in axes:
        ax.grid(alpha=.22)
        ax.spines[['top','right']].set_visible(False)
    fig.text(.075,.035,'1er janvier 2021 – 1er octobre 2026 · 4 000 $ au départ · aucune remise à zéro annuelle',fontsize=10)
    fig.text(.075,.012,'Stratégies : mêmes modèles et sélection, SL5/open11, frais inclus, intraday partiel. SPY : hors dividendes et frais. Résultats exploratoires.',fontsize=8.8)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig(ROOT/'c-temoin-spy.png', dpi=150)
    plt.close(fig)


def audit():
    capital, rows = curves()
    annual, concentration, by_symbol = [], [], []
    for label, case in CASES.items():
        path = source.result_path(case)
        a = pd.read_csv(path/'annual-summary.csv')
        a['case'] = label
        annual.append(a)
        trades = pd.read_csv(path/'trades.csv')
        winners = trades.loc[trades.pnl>0].sort_values('pnl', ascending=False)
        symbols = trades.groupby('symbol').agg(trades=('pnl','size'), net_pnl=('pnl','sum'),
            winning_pnl=('pnl',lambda s:s.clip(lower=0).sum()), losing_pnl=('pnl',lambda s:s.clip(upper=0).sum()))
        symbols = symbols.sort_values('net_pnl', ascending=False)
        symbols.assign(case=label).reset_index().to_csv(ROOT/f'{label}-symbols.csv', index=False)
        trades.sort_values('pnl', ascending=False).head(30).to_csv(ROOT/f'{label}-best-trades.csv', index=False)
        positive_symbol = symbols.loc[symbols.net_pnl>0].net_pnl
        row = dict(case=label, closed_trades=len(trades), distinct_symbols=int(trades.symbol.nunique()),
            gross_winning_pnl=float(winners.pnl.sum()), gross_losing_pnl=float(trades.pnl.clip(upper=0).sum()),
            net_closed_pnl=float(trades.pnl.sum()), positive_years=int(a.return_pct.gt(0).sum()),
            years=len(a), worst_annual_return=float(a.return_pct.min()), best_annual_return=float(a.return_pct.max()))
        for n in [1,5,10,20]:
            row[f'best_{n}_trades_share_gross_wins_pct'] = float(100*winners.head(n).pnl.sum()/winners.pnl.sum())
            row[f'best_{n}_symbols_share_positive_symbol_net_pct'] = float(100*positive_symbol.head(n).sum()/positive_symbol.sum())
            row[f'best_{n}_trades_share_net_closed_pct'] = float(100*winners.head(n).pnl.sum()/trades.pnl.sum())
            row[f'best_{n}_symbols_share_net_closed_pct'] = float(100*symbols.head(n).net_pnl.sum()/trades.pnl.sum())
        report = source.base.read(path/'report.json')
        row['open_lots_net_contribution'] = report['final_equity']-4000.-trades.pnl.sum()+report['margin_interest']
        concentration.append(row)
    pd.concat(annual, ignore_index=True).to_csv(ROOT/'annual-comparison.csv', index=False)
    pd.DataFrame(concentration).to_csv(ROOT/'concentration.csv', index=False)
    # Pure arithmetic sensitivity, explicitly not a re-simulated strategy:
    # executions/quantities stay fixed. Separate full replays test path changes.
    costrows = []
    for label, case in CASES.items():
        path = source.result_path(case)
        events = pd.read_csv(path/'events.csv')
        fills = events.loc[events.event.isin(['BUY_FILL','SELL_FILL'])]
        turnover = float((fills.quantity*fills.price).sum())
        report = source.base.read(path/'report.json')
        if not np.isclose(turnover*.0008, report['costs']):
            raise ValueError('Effective baseline eight-bp fee mismatch')
        for extra in [0,4,8]:
            cost = turnover*extra/10000.
            costrows.append(dict(case=label, extra_bps_per_leg=extra, total_bps_per_leg=8+extra,
                turnover=turnover, incremental_costs_fixed_fills=cost,
                final_equity_fixed_fills=report['final_equity']-cost,
                return_pct_fixed_fills=100*((report['final_equity']-cost)/4000.-1),
                not_a_full_replay=True))
    pd.DataFrame(costrows).to_csv(ROOT/'cost-sensitivity-fixed-fills.csv', index=False)
    # Annual SPY returns use the same end dates and capital marking frequency.
    years = []
    for year in range(2021,2027):
        e = capital.loc[capital.index.year==year, 'SPY']
        opening = 4000. if year==2021 else float(capital.loc[capital.index.year<year,'SPY'].iloc[-1])
        years.append(dict(year=year, return_pct=100*(e.iloc[-1]/opening-1), partial_year=year==2026))
    pd.DataFrame(years).to_csv(ROOT/'spy-annual.csv', index=False)
    atomic_json(ROOT/'descriptive-validation.json',dict(status='PASS', positive_years_are_not_independent_trials=True,
        concentration_denominators_explicit=True, fixed_fill_costs_not_full_replay=True,
        no_new_model=True, no_production_change=True))
    print('ANNUAL\n'+pd.concat(annual)[['case','year','return_pct','max_drawdown_pct']].to_string(index=False),flush=True)
    print('CONCENTRATION\n'+pd.DataFrame(concentration).to_string(index=False),flush=True)
    print('FIXED FILL COSTS\n'+pd.DataFrame(costrows).to_string(index=False),flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=['curve','audit'], required=True)
    args = p.parse_args()
    curves() if args.phase=='curve' else audit()
