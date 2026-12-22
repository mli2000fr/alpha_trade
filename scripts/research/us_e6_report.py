"""E6 diagnostics on the same candidate and portfolio histories."""
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,UTC
import json

import numpy as np
import pandas as pd

from scripts.research.us_e6_replay import OUT,DOC,PLAN,ROOT,BATCH,CAPITALS,FEES,RULES,Market,signal_sets,digest,action_symbol
from scripts.research.us_e6_prices import IV,SCHEDULE
from scripts.research.us_long_replay_audit import AUDIT


def export(frame,name):
    frame.to_csv(DOC/f"{name}.csv",index=False,sep=";",decimal=",",float_format="%.8f")


def one_signal(market,day,s,bp):
    j=market.sessions.index(day)
    if j+10>=len(market.sessions) or s not in market.session[day][1]:
        return np.nan,"MISSING_ENTRY"
    entry=float(market.session[day][1][s][0,0]);stop=round(.95*entry,2)
    dividends=0.
    reason="HORIZON_OPEN"
    for k,d in enumerate(market.sessions[j:j+11]):
        if k:
            dividends+=sum(amount for sym,amount,_ in market.dividends[d] if sym==s)
            event=next((e for e in market.actions[d] if action_symbol(e)==s),None)
            if event:
                if event["kind"]=="cash_mergers":
                    exit_price=float(event["rate"]);reason="CASH_MERGER";break
                return np.nan,"CORPORATE_EVENT"
        tape=market.session[d][1].get(s)
        if tape is None:
            return np.nan,"MISSING_PATH"
        if k==10:
            exit_price=float(tape[0,0])
            break
        hits=np.flatnonzero(tape[:,1]<=stop)
        if len(hits):
            h=hits[0];exit_price=min(float(tape[h,0]),stop)
            reason="STOP_GAP" if tape[h,0]<=stop else "STOP"
            break
    fee=bp/10000
    return (exit_price*(1-fee)+dividends-entry*(1+fee))/(entry*(1+fee)),reason


def signal_diagnostic(market):
    b,i,common,signal=signal_sets()
    rows=[]
    for d in sorted(common):
        bs=set(b.get(d,[]));ivs=set(i.get(d,[]))
        for symbol in sorted(bs|ivs):
            group="both" if symbol in bs&ivs else "B29_only" if symbol in bs else "IV_only"
            for bp in FEES:
                v,reason=one_signal(market,d,symbol,bp)
                rows.append(dict(date=d,symbol=symbol,group=group,bp=bp,net=v,reason=reason))
    frame=pd.DataFrame(rows)
    export(frame,"signaux_resultats")
    def metrics(g):
        return dict(n=len(g),valid=g.net.count(),net=100*g.net.mean(),
                    win_pct=100*g.net.dropna().gt(0).mean(),gain15=g.net.ge(.15).sum(),
                    stops=g.reason.str.startswith("STOP").sum())
    rows=[dict(bp=bp,group=g,**metrics(t)) for (bp,g),t in frame.groupby(["bp","group"])]
    export(pd.DataFrame(rows),"signaux_synthese")
    export(signal,"signaux_communs")
    # Cross-membership in the full IV eligible pool rather than the top20.
    p=pd.read_parquet(OUT/"b29_pool.parquet")
    p=p[p.selected].copy()
    from scripts.research.us_e5_iv_spread import calendar
    dates,_=calendar()
    p["date"]=p.date.map(dict(zip(dates[:-1],dates[1:])))
    p=p[p.date.isin(common)]
    x=p.merge(pd.read_parquet(IV),on=["date","symbol"],how="left",validate="1:1")
    export(x[["date","symbol","rank","long_probability","long_auc","oracle_rank","iv3","dip_iv","dip_iv_rank"]],
           "B29_dans_univers_IV")
    return frame


def ledger_check(market,port,orders,nav):
    rows=[]
    for (rule,bp),record in port.query("capital==4000").groupby(["rule","bp"]):
        g=orders[(orders.rule==rule)&(orders.bp==bp)]
        number=2 if rule=="sleeves_50_50" else 1
        cash=[4000./number]*number
        claims=[[] for _ in range(number)]
        holdings=[Counter() for _ in range(number)]
        prev=[{} for _ in range(number)]
        fees=interest=0.
        errors=[]
        by_day={key:h for key,h in g.groupby(["sleeve","day"])}
        for day in market.sessions:
            total=0.
            _,tape,_=market.session[day]
            for k in range(number):
                for s,amount,pay in market.dividends[day]:
                    if holdings[k][s]:
                        claims[k].append((pay,holdings[k][s]*amount))
                cash[k]+=sum(v for d,v in claims[k] if d<=day.date())
                claims[k]=[(d,v) for d,v in claims[k] if d>day.date()]
                for o in by_day.get((k,str(day.date())),pd.DataFrame()).itertuples():
                    qty=o.qty if o.side=="buy" else -o.qty
                    fee=o.qty*o.price*bp/10000
                    cash[k]-=qty*o.price+fee
                    fees+=fee
                    holdings[k][o.symbol]+=qty
                    assert holdings[k][o.symbol]>=0 and holdings[k][o.symbol]==int(holdings[k][o.symbol])
                    if not holdings[k][o.symbol]:
                        del holdings[k][o.symbol]
                    assert len(holdings[k])<=5
                charge=max(-cash[k],0)*.065/252
                cash[k]-=charge
                interest+=charge
                for s in holdings[k]:
                    if s in tape:
                        prev[k][s]=tape[s][-1,2]
                total+=cash[k]+sum(v for d,v in claims[k])+sum(q*prev[k][s] for s,q in holdings[k].items())
            errors.append(abs(total-nav.at[str(day.date()),f"{rule}_4000_{bp}"]))
        assert max(errors)<1e-6 and abs(fees-record.fees.iat[0])<1e-6 and abs(interest-record.interest.iat[0])<1e-6,(rule,bp,max(errors))
        rows.append(dict(rule=rule,bp=bp,sessions=len(errors),max_error_usd=max(errors),fees=fees,interest=interest))
    export(pd.DataFrame(rows),"rapprochement")


def bootstrap(values,block,draws=5000):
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
    p=(1+(null>=stat).sum(axis=0))/(1+draws)
    order=np.argsort(p);holm=np.zeros_like(p)
    holm[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    center=np.where(stat < -np.sqrt(2*np.log(np.log(n))),stat,0)
    maximum=np.maximum(0,(null+center).max(axis=1))
    spa=(1+(maximum>=max(0,stat.max())).sum())/(1+draws)
    low,high=np.quantile(sample,[.025,.975],axis=0)
    return dict(mean_bp=mean,low=low,high=high,p_one_sided=p,p_holm=holm,spa_global=spa)


def report():
    market=Market()
    nav=pd.read_csv(OUT/"equity.csv",index_col="date")
    port=pd.read_csv(OUT/"portfolios.csv")
    orders=pd.read_csv(OUT/"orders.csv")
    signal_diagnostic(market)
    ledger_check(market,port,orders,nav)
    export(port,"portefeuilles")
    export(pd.read_csv(OUT/"fusion_sensitivity.csv"),"sensibilite_fusion")
    ret=nav.copy()
    for col in nav:
        k=int(col.split("_")[-2]);ret[col]=nav[col]/nav[col].shift(fill_value=k)-1
    corr=[];monthly=[]
    for bp in FEES:
        a,b=ret[f"B29_4000_{bp}"],ret[f"IV_4000_{bp}"]
        corr.append(dict(bp=bp,sessions=len(a),correlation=a.corr(b),both_down=(a.lt(0)&b.lt(0)).sum(),
                         B29_down=a.lt(0).sum(),IV_down=b.lt(0).sum(),
                         downside_corr=a.clip(upper=0).corr(b.clip(upper=0)),
                         opposite_sign=(a.mul(b)<0).sum()))
        for rule in RULES:
            for month,g in ret[f"{rule}_4000_{bp}"].groupby(pd.to_datetime(ret.index).month):
                monthly.append(dict(rule=rule,bp=bp,month=month,ret=100*((1+g).prod()-1),days=len(g)))
    export(pd.DataFrame(corr),"correlation")
    export(pd.DataFrame(monthly),"mensuel")
    comps=[(r,base,bp) for r in ["fusion","sleeves_50_50"] for base in ["B29","IV"] for bp in FEES]
    values=np.column_stack([10000*(ret[f"{r}_4000_{bp}"]-ret[f"{base}_4000_{bp}"])
                            for r,base,bp in comps])
    export(pd.concat([pd.DataFrame(dict(rule=[r for r,b,bp in comps],base=[b for r,b,bp in comps],
                                       bp=[bp for r,b,bp in comps],block=k,**bootstrap(values,k)))
                      for k in (5,10,20)]),"incertitude")
    main=nav[[f"{r}_4000_{bp}" for r in RULES for bp in FEES]].copy()
    export(main.reset_index(),"valorisations")
    archive=pd.read_parquet(OUT/"archived_predictions.parquet")
    oracle=pd.read_parquet(OUT/"oracle_scores.parquet")
    joined=archive.merge(oracle,on=["date","symbol"],suffixes=("_archive","_replay"),validate="one_to_one")
    assert joined.model_sha256_archive.eq(joined.model_sha256_replay).all()
    z=archive.merge(pd.read_parquet(OUT/"b29_pool.parquet"),on=["date","symbol"],
                    suffixes=("_archive","_replay"),validate="one_to_one")
    z=z[z.long_probability_archive.notna()&z.long_probability_replay.notna()]
    assert z.long_model_sha256_archive.eq(z.long_model_sha256_replay).all()
    export(pd.DataFrame([dict(source="Oracle",n=len(joined),dates=joined.date.nunique(),
                             mean_abs_error=(joined.proba_extreme_archive-joined.proba_extreme_replay).abs().mean(),
                             max_abs_error=(joined.proba_extreme_archive-joined.proba_extreme_replay).abs().max()),
                         dict(source="B29",n=len(z),dates=z.date.nunique(),
                             mean_abs_error=(z.long_probability_archive-z.long_probability_replay).abs().mean(),
                             max_abs_error=(z.long_probability_archive-z.long_probability_replay).abs().max())]),
           "comparaison_archives")
    files=[*Path("scripts/research").glob("us_e6_*.py"),ROOT/"protocol.json",ROOT/"feature_profile.json",
           ROOT/"directional/manifest.json",ROOT/"folds/2026-01-08/done.json",IV,
           AUDIT/"bars.parquet",AUDIT/"runs.parquet",
           *OUT.glob("*.parquet"),*OUT.glob("*.csv"),*OUT.glob("*.json"),*OUT.glob("intraday/*.parquet"),*DOC.glob("*.csv")]
    spec=dict(created_utc=datetime.now(UTC).isoformat(),plan=PLAN,sha256={p.as_posix():digest(p) for p in files})
    (DOC/"manifest.json").write_text(json.dumps(spec,indent=2))
    print(pd.DataFrame(corr).to_string(index=False),flush=True)

if __name__=="__main__":
    report()
