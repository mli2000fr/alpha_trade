"""E5 report: qualify fixed triples, compare IV+dip against spread level and change."""
from pathlib import Path
from datetime import datetime,UTC
import json

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scripts.research.us_e5_iv_spread import OUT,DOC,PLAN,PAIR,AUDIT,calendar,digest
from service.long_us.detector import rank


def export(frame,name):
    frame.to_csv(DOC/f"{name}.csv",index=False,sep=";",decimal=",",float_format="%.8f")


def qualifies(pairs,meta,raw):
    legs=pd.concat([pairs.assign(contract=pairs.call,side="CALL"),pairs.assign(contract=pairs.put,side="PUT")],
                   ignore_index=True)
    keys=["contract","session","run_id"]
    legs=legs[["symbol","expiry","strike","side","contract","session","run_id","deadline"]].drop_duplicates()
    assert not legs.duplicated(keys).any()
    legs=legs.merge(meta,on=["contract","session"],how="left",validate="many_to_one")
    raw=raw.rename(columns={c:"raw_"+c for c in raw.columns if c not in ["contract","run_id"]})
    raw=raw.sort_values(["raw_t","raw_id"]).drop_duplicates(["contract","run_id"],keep="last")
    legs=legs.merge(raw,on=["contract","run_id"],how="left",validate="many_to_one")
    valid_raw=(legs.raw_t.lt(legs.deadline)&legs.raw_root.eq(legs.symbol)&legs.raw_symbol.eq(legs.symbol)
               &pd.to_datetime(legs.raw_expiry).eq(legs.expiry)&pd.to_numeric(legs.raw_strike).eq(legs.strike)
               &legs.raw_side.str.upper().eq(legs.side)&pd.to_numeric(legs.raw_multiplier).eq(100)
               &pd.to_numeric(legs.raw_size).eq(100)&legs.raw_style.eq("american")
               &legs.raw_contract_status.eq("active")&legs.raw_deliverables.eq("[]"))
    legs["qualified"]=legs.standard|valid_raw
    legs["method"]=np.where(legs.standard,"CATALOGUE",np.where(valid_raw,"RAW_SAME_RUN","UNQUALIFIED"))
    adj=pd.read_parquet(OUT/"adjustments.parquet")
    adj["basis"]=pd.to_datetime(adj.effective).fillna(pd.to_datetime(adj.published)).dt.normalize()
    events=pd.concat([adj.assign(root=adj.old_root),adj.assign(root=adj.new_root)]).dropna(subset=["root"])
    related=legs.reset_index(names="leg").merge(events[["root","basis","t"]],left_on="symbol",right_on="root",how="inner")
    ambiguous=related.t.lt(related.deadline)&related.basis.ge(related.session-pd.Timedelta(days=90))&related.basis.le(related.expiry)
    blocked=related.loc[ambiguous,"leg"].unique()
    legs.loc[blocked,"qualified"]=False
    legs.loc[blocked,"method"]="OCC_GUARD"
    return legs


def filter_pairs():
    frame=pd.read_parquet(OUT/"candidates.parquet")
    cal=pd.read_csv(OUT/"calendar.csv",parse_dates=["date"])
    pairs=pd.read_parquet(OUT/"pairs_quote.parquet")
    potential=pd.read_parquet(OUT/"potential_triples.parquet")
    meta=pd.read_parquet(OUT/"metadata_qualified.parquet")
    raw=pd.read_parquet(OUT/"metadata_raw_recovered.parquet")
    legs=qualifies(pairs,meta,raw)
    legs.to_parquet(OUT/"legs_qualified.parquet",index=False)
    qualified=potential.copy()
    for day,run in [("session","run_id"),("session_prev","run_id_prev"),("session_first","run_id_first")]:
        for side in ["call","put"]:
            q=legs.loc[legs.qualified,["contract","session","run_id"]].rename(columns={"contract":side,"session":day,"run_id":run})
            qualified=qualified.merge(q,on=[side,day,run],validate="many_to_one")
    qualified.to_parquet(OUT/"triples_qualified.parquet",index=False)
    score=qualified.groupby(["date","symbol"]).agg(pairs=("change","size"),change=("change","mean"),
                        level=("level","mean"),pair_iv=("pair_iv","mean")).reset_index()
    common=frame.merge(score,on=["date","symbol"],validate="one_to_one")
    common=common.dropna(subset=["sector","relative"])
    cal["potential"]=cal.date.map(potential.groupby("date").symbol.nunique()).fillna(0).astype(int)
    cal["qualified"]=cal.date.map(score.groupby("date").symbol.nunique()).fillna(0).astype(int)
    cal["common"]=cal.date.map(common.groupby("date").symbol.nunique()).fillna(0).astype(int)
    cal["status_e5"]=np.where(cal.common.ge(50),"MESURE","ABSTENTION_COUVERTURE")
    common=common[common.date.isin(cal.loc[cal.common.ge(50),"date"])].sort_values(["date","symbol"])
    return common,cal,legs,qualified


def matches(frame):
    rows=[]
    for (date,sector),g in frame.groupby(["date","sector"],observed=True):
        low=g[~g.high_change].sort_values("symbol")
        high=g[g.high_change].sort_values("symbol")
        if min(len(low),len(high))==0:
            continue
        dip=np.abs(low.relative.to_numpy()[:,None]-high.relative.to_numpy()[None,:])
        iv=np.abs(low.pair_iv.to_numpy()[:,None]-high.pair_iv.to_numpy()[None,:])
        allowed=(dip<=.005)&(iv<=.03)
        i,j=linear_sum_assignment(np.where(allowed,dip/.005+iv/.03,1e6))
        for a,b in zip(i,j):
            if allowed[a,b]:
                x,y=low.iloc[a],high.iloc[b]
                rows.append(dict(date=date,sector=sector,low=x.symbol,high=y.symbol,
                                 change_diff=y.change-x.change,dip_diff=y.relative-x.relative,
                                 iv_diff=y.pair_iv-x.pair_iv,net3_low=x.net3,net3_high=y.net3,
                                 net10_low=x.net10,net10_high=y.net10,
                                 delta3=y.net3-x.net3,delta10=y.net10-x.net10))
    return pd.DataFrame(rows)


def bootstrap(daily,cal,columns,block=10,draws=5000):
    x=daily.set_index("date").reindex(cal)[columns].to_numpy()
    n=len(x); rng=np.random.default_rng(20261222)
    s=np.zeros((draws,len(columns))); count=np.zeros_like(s); idx=rng.integers(n,size=draws)
    for i in range(n):
        if i:
            idx=np.where(rng.random(draws)<1/block,rng.integers(n,size=draws),(idx+1)%n)
        v=x[idx]
        s+=np.nan_to_num(v,nan=0.)
        count+=np.isfinite(v)
    sample=np.divide(s,count,out=np.full_like(s,np.nan),where=count>0)
    low,high=np.nanquantile(sample,[.025,.975],axis=0)
    return pd.DataFrame(dict(block=block,metric=columns,mean=np.nanmean(x,axis=0),low=low,high=high))


def report():
    DOC.mkdir(parents=True,exist_ok=True)
    common,cal,legs,qualified=filter_pairs()
    export(cal,"couverture")
    export(legs.groupby("method").size().reset_index(name="n"),"metadata")
    results=[]
    for day,g in common.groupby("date"):
        g=g.copy()
        g["base"]=(rank(-g.iv3)+rank(-g.ret5))/2
        g["change_score"]=(rank(-g.iv3)+rank(-g.ret5)+rank(g.change))/3
        g["level_score"]=(rank(-g.iv3)+rank(-g.ret5)+rank(g.level))/3
        g["high_change"]=g.change.gt(g.change.median())
        for arm in ["base","change_score","level_score","universe"]:
            if arm=="universe":
                selected=g
            else:
                selected=g.sort_values([arm,"symbol"],ascending=[False,True]).head(20)
            results.append(dict(date=day,arm=arm,n=len(selected),valid=selected.net10.count(),
                                net10=selected.net10.mean(),net3=selected.net3.mean(),
                                win10=selected.net10.dropna().gt(0).mean(),pairs=selected.pairs.mean(),
                                gain5=selected.net10.dropna().ge(.05).mean(),
                                loss5=selected.net10.dropna().le(-.05).mean(),
                                members=" ".join(selected.symbol)))
        common.loc[g.index,"high_change"]=g.high_change
    result=pd.DataFrame(results)
    export(result,"paniers")
    daily=result.pivot(index="date",columns="arm",values=["net3","net10"])
    table=pd.DataFrame({"date":daily.index})
    for h in ["net3","net10"]:
        for arm in ["change_score","level_score"]:
            table[h+"_"+arm]=daily[h][arm].values-daily[h]["base"].values
    export(table,"ecarts_quotidiens")
    summary=result.groupby("arm").agg(dates=("date","size"),n=("n","sum"),valid=("valid","sum"),
                           net10=("net10","mean"),net3=("net3","mean"),win10=("win10","mean"),
                           gain5=("gain5","mean"),loss5=("loss5","mean")).reset_index()
    export(summary,"synthese")
    export(pd.concat([bootstrap(table,cal.date,["net10_change_score","net10_level_score","net3_change_score"],b)
                      for b in (5,10,20)]),"incertitude")
    monthly=result.assign(month=result.date.dt.month).groupby(["month","arm"]).agg(dates=("date","size"),
                          net10=("net10","mean"),net3=("net3","mean")).reset_index()
    export(monthly,"mensuel")
    # Calendar-based offsets keep the ten-session windows disjoint.
    metrics=["net10_change_score","net10_level_score","net3_change_score"]
    lookup={d:i for i,d in enumerate(cal.date)}
    complete=result.assign(ok=result.n.eq(result.valid)).query("arm!='universe'").groupby("date").ok.all()
    members=result.pivot(index="date",columns="arm",values="members")
    checks=[]
    for arm in ["change_score","level_score"]:
        overlap=[len(set(a.split())&set(b.split())) for a,b in zip(members.base,members[arm])]
        checks.append(dict(arm=arm,common_buys=sum(overlap),different_dates=sum(n<20 for n in overlap)))
    export(pd.DataFrame(checks),"achats_communs")
    cuts=[("dates_completes",table[table.date.map(complete)]),
          ("hors_octobre",table[table.date.dt.month.ne(10)])]
    cuts.extend((f"decalage_{i}",table[table.date.map(lookup).mod(10).eq(i)]) for i in range(10))
    export(pd.DataFrame([dict(sample=name,n=len(g),**g[metrics].mean().to_dict()) for name,g in cuts]),
           "sensibilite")
    common["high_change"]=common.high_change.astype(bool)
    pairs=matches(common)
    export(pairs,"appariement")
    valid=pairs.dropna(subset=["delta10"])
    matched=valid.groupby("date")[["delta3","delta10","change_diff","dip_diff","iv_diff"]].mean().reset_index()
    matched["pairs"]=matched.date.map(valid.groupby("date").size())
    export(matched,"appariement_quotidien")
    export(pd.concat([bootstrap(matched,cal.date,["delta3","delta10"],b) for b in (5,10,20)]),"appariement_incertitude")
    common.to_parquet(OUT/"panel.parquet",index=False)
    files=[Path("scripts/research/us_e5_iv_spread.py"),Path("scripts/research/us_e5_extract.py"),
           Path("scripts/research/us_e5_metadata_extract.py"),Path("scripts/research/us_e5_report.py"),
           Path("scripts/research/us_long_replay_audit.py"),Path("scripts/research/us_e4_rebound.py"),
           *[AUDIT/f"{k}.parquet" for k in ("runs","bars","borrow","sector","macro","snap","opening","events","fund")],
           *OUT.glob("*.parquet"),*OUT.glob("*.csv"),*DOC.glob("*.csv")]
    spec=dict(created_utc=datetime.now(UTC).isoformat(),plan=PLAN,
              sha256={p.as_posix():digest(p) for p in files})
    (DOC/"manifest.json").write_text(json.dumps(spec,indent=2))
    print("qualified triples",len(qualified), "qualified days",cal.common.ge(50).sum(), "common rows",len(common),flush=True)
    print(summary.to_string(index=False),flush=True)
    print("matched pairs",len(pairs),len(valid),"dates",len(matched),flush=True)
    print(matched.mean(numeric_only=True).to_string(),flush=True)


if __name__=="__main__":
    report()
