"""Audit P6, without choosing thresholds after the replay."""
from scripts.research.us_p6_kelly_20261213 import (OUT, pd, np, p3, digest, atomic_json, RULES, YEARS)
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

def report():
    both=[]
    annual=[]
    for keep,root in [(False,OUT),(True,OUT/'boundary_native')]:
        v=p3.read(root/'verified.json')
        assert v['status']=='PASS'
        for f,h in v['files'].items():assert digest(f)==h
        spec=p3.read(root/'protocol.json')
        assert all(digest(OUT/f'calibration-{y}.json')==spec['hashes'][str(y)] for y in YEARS)
        a=pd.read_csv(root/'results.csv')
        assert len(a)==110 and not a.duplicated(['case','initial','rule']).any()
        yr=pd.read_csv(root/'annual.csv')
        assert len(yr)==660
        for r in a.itertuples():
            path=root/str(r.initial)/r.case/r.rule
            d=pd.read_csv(path/'daily.csv')
            z=yr[(yr.case==r.case)&(yr.initial==r.initial)&(yr.rule==r.rule)]
            assert len(d)==1443 and len(z)==6
            assert np.isclose(r.final,d.equity.iloc[-1])
            assert np.isclose((1+z.return_pct/100).prod(),r.final/r.initial)
            assert z.trades.sum()==r.n
            if r.rule=='base' and keep:
                assert digest(path/'daily.csv')==digest(OUT/str(r.initial)/r.case/r.rule/'daily.csv')
        both.append(a.assign(retain=keep))
        annual.append(yr.assign(retain=keep))
    all_rows=pd.concat(both,ignore_index=True)
    all_rows.to_csv(OUT/'comparison.csv',index=False)
    pd.concat(annual).to_csv(OUT/'comparison_annual.csv',index=False)
    keys=['case','initial','retain']
    a=all_rows[~all_rows.rule.str.endswith(('gate','base'))].merge(all_rows[all_rows.rule=='base'],
        on=keys,suffixes=('','_base'),validate='m:1')
    a['better_return']=a.return_pct>a.return_pct_base
    a['lower_dd']=a.dd_pct>a.dd_pct_base+1.e-7
    a['both']=a.better_return&a.lower_dd
    a['target']=(a.return_pct>=250)&(a.dd_pct>=-25)
    print(a.groupby('retain')[['better_return','lower_dd','both','target']].sum())
    print(a[(a.rule=='adjusted-joint')&(a.case=='T3')][['initial','final','retain','return_pct','dd_pct','win_pct','exposure_pct','stress_pct']].round(2))
    print(a.loc[a.dd_pct>=-25,['initial','case','rule','return_pct','dd_pct']])
    print(a.insufficient.sum())
    print(pd.concat(annual).query('initial==4000 and case=="T3" and rule=="adjusted-joint"')[['year','return_pct','trades','exposure','retain']].round(2))
    a.to_csv(OUT/'paired.csv',index=False)
    s=a.groupby(['case','rule','retain']).agg(return_pct=('return_pct','median'),dd_pct=('dd_pct','median'),
          higher=('better_return','sum'),lower=('lower_dd','sum'),both=('both','sum'))
    s.to_csv(OUT/'sensitivity.csv')
    return all_rows

def plot(df):
    fig,axes=plt.subplots(2,2,figsize=(14,7.8),sharex=True,sharey='row',height_ratios=[2,1])
    fig.subplots_adjust(left=.085,right=.98,bottom=.142,top=.76,wspace=.065,hspace=.095)
    ink='#172e44'
    fig.text(.035,.936,'Kelly sous contrainte de risque   /   Effet des 44 signaux sans estimation',
             weight='bold',size=18,color=ink)
    fig.text(.036,.886,'4 000 $ au départ  •  4 janvier 2021 – 1ᵉʳ octobre 2026  •  positions valorisées aux clôtures  •  frais inclus',size=12,color='#435971')
    for j,c in enumerate(('T0','T3')):
        ax,bx=axes[:,j]
        ax.set_title(('T0   /   Espérance nette','T3   /   Espérance et risque de baisse')[j],loc='left',pad=13,fontsize=13,color=ink,weight='bold')
        for rule,keep,label,color in [('base',False,'Témoin','#183b72'),
                        ('adjusted-joint',True,'Kelly · 44 signaux conservés','#087965'),
                        ('adjusted-joint',False,'Kelly · 44 signaux écartés','#bc4b24')]:
            root=OUT/'boundary_native' if keep else OUT
            f=pd.read_csv(root/'4000'/c/rule/'daily.csv',parse_dates=['date'])
            r=df[(df.initial==4000)&(df.case==c)&(df.rule==rule)&(df.retain==keep)].iloc[0]
            text=f"{label}   {r.return_pct:+.1f} %".replace('.',',')
            ax.plot(f.date,f.equity,lw=1.55,label=text,color=color)
            bx.plot(f.date,(f.equity/np.maximum(4000,f.equity.cummax())-1)*100,lw=1.12,color=color)
        for a in (ax,bx):
            a.spines[:].set_visible(False)
            a.tick_params(length=0,pad=6,colors='#405975')
            a.grid(axis='y',color='#d9e3eb')
            a.set_xlim(pd.Timestamp('2021-01-01'),pd.Timestamp('2026-10-12'))
            a.xaxis.set_major_locator(mdates.YearLocator())
            a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.legend(loc='upper left',frameon=True,facecolor='white',edgecolor='white',fontsize=10,labelcolor='linecolor')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f} $'.replace(',',' ')))
        bx.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:.0f} %'))
    axes[0,0].set_ylabel('Capital',color=ink,labelpad=9)
    axes[1,0].set_ylabel('Repli depuis le sommet',color=ink,labelpad=9)
    fig.text(.036,.048,'Kelly recalibré au niveau du portefeuille. Un signal conservé reste soumis aux règles habituelles d’achat. Le rapport donne les DD intraday.',color='#435971',size=10)
    fig.savefig(OUT/'comparison.png',dpi=110)
    plt.close(fig)

if __name__=='__main__':plot(report())

