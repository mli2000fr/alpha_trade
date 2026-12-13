"""Evaluate the frozen forecasts independently of which stocks a portfolio could buy."""
from scripts.research.us_p6_kelly_20261213 import (OUT, LEVELS, replay, estimates, Window,
    np, pd, FEE, p3, digest, YEARS, SPLIT)
from sklearn.metrics import roc_auc_score

def actual(m):
    forecast=estimates(m)
    clock=Window(m).clock
    splits=[(r.symbol,pd.Timestamp(r.event_ex_date).date())
        for r in pd.read_csv(SPLIT).drop_duplicates(['symbol','event_ex_date']).itertuples()]
    splits+=[(s,pd.Timestamp('2026-07-13').date()) for s in ['AVB','SFBS','MNST','TOELY']]
    data=[]
    for j,(day,i,stamp,n,path,syms,ev,ranks,prices,div) in enumerate(m.days[:-10]):
        for s in syms:
            key=clock[i-1],s
            if key not in forecast or not 0<prices[s]<np.inf:continue
            if any(s==symbol and day<dt<=m.days[j+10][0] for symbol,dt in splits):continue
            px=prices[s]
            stop=round(.95*px,2)
            dividends=0.
            for age in range(11):
                d=m.days[j+age]
                if age:
                    dividends+=sum(t.amount_per_share for t in d[-1] if t.symbol==s)
                x=d[4][s][1]
                if age==10:
                    sale=x[0,0]
                    break
                hit=np.flatnonzero(x[:,1]<=stop)
                if len(hit):
                    sale=min(x[hit[0],0],stop)
                    break
            assert np.isfinite(sale) and sale>0
            net=(sale*(1-FEE)+dividends)/(px*(1+FEE))-1
            for name,(p,g,l) in zip(LEVELS,forecast[key]):
                data.append((day,day.year,s,name,p,g,l,p*g-(1-p)*l,net))
    z=pd.DataFrame(data,columns=['entry','year','symbol','level','prob','gain','loss','ev','net'])
    z.to_parquet(OUT/'outcomes.parquet',index=False)
    result=[]
    for name in LEVELS:
        for y in [0,*YEARS]:
            a=z[z.level==name]
            if y:a=a[a.year==y]
            win=a.net>0
            pos=a.ev>0
            result.append(dict(level=name,year=y,n=len(a),win=win.mean(),forecast=a.prob.mean(),
                auc=roc_auc_score(win,a.prob),brier=((win.astype(float)-a.prob)**2).mean(),
                gain=a[win].net.mean(),pred_gain=a[win].gain.mean(),
                loss=-a[~win].net.mean(),pred_loss=a[~win].loss.mean(),
                predicted=a.ev.mean(),actual=a.net.mean(),positive=int(pos.sum()),
                positive_mean=a[pos].net.mean(),negative_mean=a[~pos].net.mean()))
    df=pd.DataFrame(result)
    df.to_csv(OUT/'calibration_check.csv',index=False)
    print(df.query('year==0').round(5).to_string(index=False))
    print(df[['level','year','positive','positive_mean','negative_mean','predicted','actual']].round(4).to_string(index=False))

if __name__=='__main__':actual(replay.Market())

