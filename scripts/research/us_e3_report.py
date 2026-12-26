"""E3 diagnostics and independent order/equity reconciliation."""
from collections import Counter, defaultdict
from pathlib import Path
import json

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research.us_e3_tails import OUT,DOC,ARMS,PRICE_FEATURES,SCORE_FEATURES,EVENT_FEATURES,KEY,seal,digest
from scripts.research.us_e3_portfolio import E1,RULES,FEES
from scripts.research.us_e1_inputs import data


def export(frame,name):
    frame.to_csv(DOC/f"{name}.csv",index=False,sep=";",decimal=",",float_format="%.8f")


def pinball(observed,predicted,alpha):
    residual=observed-predicted
    return np.maximum(alpha*residual,(alpha-1)*residual)


def scores(g):
    gap=g.category.eq(0)
    tail=g.category.eq(3)
    h=g[gap]
    return dict(n=len(g),gap_n=gap.sum(),tail_n=tail.sum(),
                gap_actual=gap.mean(),gap_pred=g.p_gap.mean(),tail_actual=tail.mean(),tail_pred=g.p_tail.mean(),
                gap_brier=((g.p_gap-gap)**2).mean(),tail_brier=((g.p_tail-tail)**2).mean(),
                gap_auc=roc_auc_score(gap,g.p_gap),tail_auc=roc_auc_score(tail,g.p_tail),
                severity_actual_bp=10000*h.severity.mean(),severity_pred_bp=10000*h.severity_mean.mean(),
                severity_mae_bp=10000*(h.severity-h.severity_mean).abs().mean(),
                pin50_bp=10000*pinball(h.severity,h.q50,.5).mean(),
                pin90_bp=10000*pinball(h.severity,h.q90,.9).mean(),
                q50_coverage=(h.severity<=h.q50).mean(),q90_coverage=(h.severity<=h.q90).mean(),
                gap_cost_actual_bp=10000*g.severity.fillna(0).mean(),
                gap_cost_pred_bp=10000*(g.p_gap*g.severity_mean).mean(),
                net_actual_bp=10000*g.net.mean(),ev_new_bp=10000*g.ev_new.mean(),
                ev_rmse_bp=10000*np.sqrt(((g.ev_new-g.net)**2).mean()),
                ev_ref_rmse_bp=10000*np.sqrt(((g.ev-g.net)**2).mean()))


def calibration(frame):
    rows=[]
    for arm,g in frame.groupby("arm"):
        for event,idx in [("gap",0),("tail",3)]:
            prob=g["p_"+event]
            # Ties are retained, so constant predictions may form fewer groups.
            bins=pd.qcut(prob,10,duplicates="drop")
            for label,h in g.groupby(bins,observed=True):
                rows.append(dict(arm=arm,event=event,bin=str(label),n=len(h),
                                 predicted=h["p_"+event].mean(),observed=h.category.eq(idx).mean()))
    return rows


def stationary(values,block=20,draws=5000):
    """Paired stationary bootstrap of daily differences across all variants and fees."""
    rng=np.random.default_rng(20261222)
    n=len(values)
    sample=np.zeros((draws,values.shape[1]))
    idx=rng.integers(n,size=draws)
    for i in range(n):
        if i:
            idx=np.where(rng.random(draws)<1/block,rng.integers(n,size=draws),(idx+1)%n)
        sample+=values[idx]
    sample/=n
    mean=values.mean(axis=0)
    se=sample.std(axis=0,ddof=1)
    stat=mean/se
    null=(sample-mean)/se
    center=np.where(stat < -np.sqrt(2*np.log(np.log(n))),stat,0)
    spa=(1+(np.maximum(0,(null+center).max(axis=1))>=max(0,stat.max())).sum())/(1+draws)
    p=(1+(null>=stat).sum(axis=0))/(1+draws)
    order=np.argsort(p)
    holm=np.zeros_like(p)
    holm[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    low,high=np.quantile(sample,[.025,.975],axis=0)
    return dict(mean_bp=mean,low=low,high=high,p_one_sided=p,p_holm=holm,spa_global=spa)


def reconcile(nav,orders):
    tape=np.load(E1/"tapes.npy",allow_pickle=False,mmap_mode="r")
    index=pd.read_parquet(E1/"index.parquet")
    marks=dict(zip(zip(index.idx,index.symbol),tape[index["size"].cumsum()-1,2]))
    div=defaultdict(list)
    for r in pd.read_parquet(data.DATA/"actions.parquet").itertuples():
        div[str(pd.Timestamp(r.ex_date).date())].append((r.symbol,r.amount_per_share))
    summaries=[]
    for (rule,bp),g in orders.groupby(["rule","bp"]):
        cash=4000.
        held=Counter()
        by_day=dict(tuple(g.groupby("day")))
        errors=[]
        fees=0.
        for j,(day,v) in enumerate(nav[f"{rule}_4000_{bp}"].items()):
            for s,amount in div[day]:
                cash+=held[s]*amount
            if day in by_day:
                for o in by_day[day].itertuples():
                    qty=o.qty if o.side=="buy" else -o.qty
                    fee=abs(qty)*o.price*bp/10000
                    cash-=qty*o.price+fee
                    fees+=fee
                    held[o.symbol]+=qty
                    assert held[o.symbol]>=0 and held[o.symbol]==int(held[o.symbol])
                    if not held[o.symbol]:
                        del held[o.symbol]
                    assert len(held)<=5
            errors.append(abs(cash+sum(qty*marks[j,s] for s,qty in held.items())-v))
        assert max(errors)<1e-6,(rule,bp,max(errors))
        summaries.append(dict(rule=rule,bp=bp,observations=len(errors),max_error_usd=max(errors),fees=fees))
    export(pd.DataFrame(summaries),"rapprochement")


def report():
    seal()
    DOC.mkdir(parents=True,exist_ok=True)
    preds=pd.read_parquet(OUT/"predictions.parquet")
    panel=pd.read_parquet(OUT/"panel.parquet")
    observed=preds[preds.net.notna()].copy()
    populations={"pool":observed,"B29":observed[observed.selected],
                 "pool_EV":observed[observed.ev.notna()],
                 "B29_EV":observed[observed.selected & observed.ev.notna()]}
    summary, annual, calibrations = [],[],[]
    for name,g in populations.items():
        for arm,h in g.groupby("arm"):
            summary.append(dict(population=name,arm=arm,**scores(h)))
            for year,z in h.groupby(h.date.dt.year):
                annual.append(dict(population=name,arm=arm,year=year,**scores(z)))
        if name in ("pool","B29"):
            calibrations.extend(dict(population=name,**r) for r in calibration(g))
    export(pd.DataFrame(summary),"scores")
    export(pd.DataFrame(annual),"calibration_annuelle")
    export(pd.DataFrame(calibrations),"calibration_deciles")
    coverage=[]
    for name,g in [("pool",panel),("B29",panel[panel.selected])]:
        for year,h in g.groupby(g.date.dt.year):
            for feature in PRICE_FEATURES+SCORE_FEATURES+EVENT_FEATURES:
                coverage.append(dict(population=name,year=year,feature=feature,n=len(h),coverage=h[feature].notna().mean()))
    export(pd.DataFrame(coverage),"couverture")
    port=pd.read_csv(OUT/"portfolios.csv")
    nav=pd.read_csv(OUT/"equity.csv",index_col="date")
    orders=pd.read_csv(OUT/"orders.csv")
    reconcile(nav,orders)
    export(port,"portefeuilles")
    ret=nav/nav.shift()-1
    prior=pd.Series([pd.NaT,*pd.to_datetime(nav.index[:-1])],index=nav.index)
    # A trading day belongs to the test when its decision date is in 2022 or later.
    mask=prior.ge(pd.Timestamp("2022-01-01")).to_numpy()
    results=[]
    for bp in FEES:
        names=[f"{rule}_4000_{bp}" for rule in RULES]
        for year,g in ret[names].loc[mask].groupby(pd.to_datetime(nav.index[mask]).year):
            for rule,col in zip(RULES,names):
                results.append(dict(bp=bp,year=year,rule=rule,ret=100*((1+g[col]).prod()-1),
                                    mean_bp=10000*g[col].mean()))
    export(pd.DataFrame(results),"portefeuilles_annuels")
    comparisons=[(rule,bp) for rule in ARMS for bp in FEES]
    diff=np.column_stack([10000*(ret[f"{rule}_4000_{bp}"]-ret[f"reference_4000_{bp}"])[mask]
                          for rule,bp in comparisons])
    for (rule,bp),col in zip(comparisons,diff.T):
        assert np.isclose(col.mean(),port.query("rule==@rule and capital==4000 and bp==@bp").mean_bp.iat[0]-
                          port.query("rule=='reference' and capital==4000 and bp==@bp").mean_bp.iat[0])
    export(pd.concat([pd.DataFrame(dict(rule=[r for r,bp in comparisons],bp=[bp for r,bp in comparisons],
                                        block=b,**stationary(diff,b))) for b in (10,20,40)]),"incertitude")
    o=orders.loc[orders.reason.eq("OPEN")].copy()
    o["date"]=o.day.map(prior)
    # J is the prior session, including Jan boundaries.
    o=o[o.date.ge(pd.Timestamp("2022-01-01"))]
    lab=panel[KEY+["net","category"]]
    o=o.merge(lab,on=KEY,how="left",validate="many_to_one")
    assert len(o)==port.query("capital==4000").buys_test.sum()
    capture=[]
    for bp in FEES:
        ref=o.query("bp==@bp and rule=='reference'")
        ref_big=set(map(tuple,ref.loc[ref.category.eq(3),KEY].to_numpy()))
        for rule,g in o.query("bp==@bp").groupby("rule"):
            big=set(map(tuple,g.loc[g.category.eq(3),KEY].to_numpy()))
            capture.append(dict(rule=rule,bp=bp,buys=len(g),qualified=g.net.count(),
                                label_gaps=g.category.eq(0).sum(),label_tail=len(big),
                                retained=len(ref_big&big),lost=len(ref_big-big),added=len(big-ref_big)))
    export(pd.DataFrame(capture),"capture")
    spec=json.loads((OUT/"protocol.json").read_bytes())
    spec["results_sha256"]={p.as_posix():digest(p) for p in [Path("scripts/research/us_e3_report.py"),
                             *OUT.glob("*.csv"),*OUT.glob("*.parquet"),*DOC.glob("*.csv")]}
    (DOC/"manifest.json").write_text(json.dumps(spec,indent=2))


if __name__=="__main__":
    report()
