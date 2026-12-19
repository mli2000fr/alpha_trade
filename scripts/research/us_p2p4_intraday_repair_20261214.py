"""Paired offline P2-P4 comparison on the same frozen inputs, without SQL or broker."""
import argparse
from contextlib import nullcontext
from dataclasses import asdict
import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from backtesting.winner_campaign_replay import build_parser, run
from backtesting.winner_pilot_book import ARCHIVE, PilotSettings
from ihm.services.backtesting_runner import BacktestRunOptions, build_backtesting_command


def replay(root, legacy):
    folder = root / ('before' if legacy else 'after')
    opts = BacktestRunOptions(
        start='2021-01-01', end='2026-10-01', equity=4000., ml_mode='off',
        winner_enabled=True, winner_symbol_source='model-universe',
        winner_pilot_settings=asdict(PilotSettings(sizing='P2-P4')), winner_top_n=179,
        winner_per_symbol_long_enabled=True, winner_per_symbol_top_long=10,
        winner_per_symbol_min_long_probability=.5, winner_per_symbol_min_long_auc=.5,
        winner_cost_per_leg_bps=8., winner_research_assumptions=True,
        winner_daily_entry_enabled=True, winner_factor_model=False,
        winner_drawdown_controller_enabled=False, winner_options_filter_enabled=False,
        winner_min_oracle_coverage=.93, oracle_batch_id=ARCHIVE, max_positions=5,
        account_type='margin', margin_interest_rate=.065, output_dir=str(folder))
    args = build_parser().parse_args(build_backtesting_command('run',opts)[4:])

    def original(paths, hashes, prices, high, i, start, n, symbols):
        return paths  # Frozen cache, including daily-only substitutions.

    with patch('backtesting.winner_pilot_data._archive_day', original) if legacy else nullcontext():
        report = run(args)
    print(folder, report['final_equity'], report['max_drawdown_pct'], flush=True)


def compare(root):
    curves, annual, trades = {}, [], []
    for case, label in [('before','Avant'), ('after','Après')]:
        folder = root / case
        report = json.loads((folder/'report.json').read_bytes())
        curve = pd.read_csv(folder/'equity-daily.csv',index_col=0,parse_dates=True).equity
        assert len(curve) == 1443 and abs(curve.iloc[-1]-report['final_equity']) < .00001
        curves[label] = curve
        y = pd.read_csv(folder/'annual-summary.csv')
        annual.append(y.assign(variante=label))
        trades.append(pd.read_csv(folder/'trades.csv'))
        print(label, 'DD clôture', (curve/curve.cummax().clip(lower=4000)-1).min())
    paired = trades[0].merge(trades[1], on=['symbol','entry_date'], how='outer',
                             suffixes=('_avant','_apres'), indicator=True, validate='1:1')
    daily = pd.DataFrame(curves)
    assert not daily.isna().any().any()
    daily['Écart en dollars'] = daily['Après']-daily['Avant']
    for name, data in [('transactions',paired), ('annuel',pd.concat(annual).sort_values('year')),
                       ('capital',daily.rename_axis('date').reset_index())]:
        data.to_csv(root/(name+'.csv'),encoding='utf-8-sig',decimal=',',sep=';',index=False)
    print('Écart aux clôtures',daily.iloc[:,2].agg(['min','max']))
    chart(root,daily)


def chart(root,daily):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    fig,(a,b) = plt.subplots(2,1,figsize=(11,6),sharex=True,height_ratios=[2.5,1])
    fig.subplots_adjust(left=.1,right=.965,top=.81,bottom=.15,hspace=.34)
    fig.text(.10,.92,'P2 brut + P4   |   Effet de la correction intraday',weight='bold',size=17,color='#162a42')
    fig.text(.10,.865,'Du 1ᵉʳ janvier 2021 au 1ᵉʳ octobre 2026   •   4 000 $ au départ   •   Capital à la clôture',color='#435873')
    for s, style, color, lw in [('Avant','-','#25438e',2.4),('Après','--','#ed8d19',1.45)]:
        a.plot(daily.index,daily[s],style,color=color,lw=lw,label=f'{s}   {daily[s].iloc[-1]:,.2f} $'.replace(',',' ').replace('.',','))
    a.legend(loc='upper left',frameon=False)
    delta = daily.iloc[:,2]
    b.plot(daily.index,delta,color='#00796b',lw=1.)
    b.axhline(0,color='#536781',lw=.8)
    b.set_title('Écart de capital en dollars, après moins avant',loc='left',size=11,weight='bold')
    for ax in (a,b):
        ax.margins(x=.003)
        ax.grid(axis='y',color='#dbe4ed')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=6,colors='#40536c')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,i:f'{v:,.0f} $'.replace(',',' ')))
    b.xaxis.set_major_locator(mdates.YearLocator())
    b.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    fig.text(.1,.032,'Simulation historique • Mêmes modèles, frais et règles de sélection • Couverture intraday encore partielle',size=9,color='#435873')
    fig.savefig(root/'comparaison.png',dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--compare-only',action='store_true')
    args = parser.parse_args()
    if not args.compare_only:
        args.folder.mkdir(parents=True,exist_ok=False)
        replay(args.folder,True)
        replay(args.folder,False)
    compare(args.folder)

