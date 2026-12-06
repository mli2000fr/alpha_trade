"""One figure from the three qualified curves in the interactive comparison."""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from ihm.components.winner_profile_comparison import comparison_data, closing_drawdowns, C_LABEL


def main():
    root=Path('artifacts/research/us_q051_c_review/20261130-v1')
    root.mkdir(parents=True,exist_ok=True)
    table,curves,_=comparison_data()
    labels=['Q051 témoin — TOP10','B seul — 29 variables, TOP10',C_LABEL]
    titles=['Q051 témoin TOP10','B seul TOP10 — 29 variables','C — Q051 TOP10, Vol25/20 corrigé']
    colors=['#315ed0','#d77c20','#138b71']
    selected=curves[labels]
    if selected.isna().any().any() or not selected.iloc[0].eq(4000.).all():
        raise ValueError('Different/missing sessions or initial capital')
    selected.to_csv(root/'q051-b-c-curves.csv',index_label='date')
    dd=closing_drawdowns(selected)
    dd.to_csv(root/'q051-b-c-closing-dd.csv',index_label='date')
    summary=table.set_index('Courbe').loc[labels]
    summary.to_csv(root/'q051-b-c-summary.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
    fig,axes=plt.subplots(2,1,figsize=(13.5,9.5),sharex=True,gridspec_kw={'height_ratios':[2.1,1]})
    for label,title,color in zip(labels,titles,colors):
        row=summary.loc[label]
        text=f"{title} : {row['Rendement (%)']:+.2f} %".replace('.',',')
        axes[0].plot(selected.index,selected[label],label=text,color=color,lw=1.8)
        axes[1].plot(dd.index,dd[label],color=color,lw=1.4)
    axes[0].set_title('Évolution du capital : Q051 témoin TOP10, B seul et C',loc='left',fontsize=17,pad=16)
    axes[0].set_ylabel('Capital valorisé ($)')
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n:,.0f}'.replace(',',' ')))
    axes[0].axhline(4000.,ls='--',color='#8593a9',lw=.8)
    axes[0].legend(loc='upper left',fontsize=10)
    axes[1].set_ylabel('DD aux clôtures (%)')
    for ax in axes:
        ax.grid(alpha=.22)
        ax.spines[['top','right']].set_visible(False)
    fig.text(.075,.047,'1er janvier 2021 – 1er octobre 2026 · capital initial 4 000 $ · aucune remise à zéro annuelle · frais inclus',fontsize=10)
    fig.text(.075,.025,'B utilise ses propres modèles Oracle annuels ; C applique sa protection à Q051 TOP10, pas à B.',fontsize=9)
    fig.text(.075,.008,'Prix corrigés, intraday partiel et repli OHLC : résultats exploratoires. Les drawdowns du graphique sont mesurés aux clôtures.',fontsize=8.8)
    fig.tight_layout(rect=(0,.075,1,1))
    fig.savefig(root/'q051-b-c.png',dpi=150)
    plt.close(fig)
    (root/'q051-b-c-validation.json').write_text(json.dumps(dict(status='PASS',
        source='Qualified interactive comparison archives',labels=labels,common_sessions=len(selected),
        start=str(selected.index[0].date()),end=str(selected.index[-1].date()),initial_equity=4000.,
        DD_frequency='daily closes for all three',B_has_different_annual_Oracle_models=True,
        C_is_applied_to_Q051_not_B=True,production_changes=False),ensure_ascii=False,indent=2),encoding='utf-8')
    print(summary[['Capital final ($)','Rendement (%)','DD sur clôtures (%)','DD intraday (%)']].to_string())
    print(str((root/'q051-b-c.png').resolve()))


if __name__=='__main__':main()
