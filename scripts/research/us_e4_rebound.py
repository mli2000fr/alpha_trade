"""E4, matched reversal speed in the independent LONG detector, offline."""
from datetime import datetime, UTC
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from scripts.research.us_long_replay_audit import AUDIT, load
from service.long_us.data import BREAKS, cutoff
from service.long_us.detector import detect, latest, rank
from service.long_us.monitor import outcomes, COST_PCT

OUT = Path("artifacts/research/us_e4_rebound/20261222-v1")
DOC = Path("doc/backtesting/us_e4_rebound_20261222")
PLAN = dict(
    period=["2026-09-21","2026-12-03"], cutoff="13 UTC, frozen previous LONG audit",
    features="21 consecutive closes (20 daily returns), 20 positive volumes; latest decision-qualified raw prices; "
             "known breaks excluded; no extrapolation; price date identical to original detector",
    population="original IV-qualified LONG candidates with sector, vol20 and negative relative five-session return",
    rotation="mean daily share volume / reported shares known by the decision; coverage upper bound only "
             "if fewer than original detector minimum of 50 common titles/day; fresh basis <=200d and filing <=150d, "
             "valid filing lag 0..120d; confirmed completed SEC derived cap observations counted separately",
    matching="daily median vol20 on the full common population, negative relative dip; "
             "within day, sector, relative dip tertile, IV level tertile; minimum two in each arm, "
             "weight by smaller group count, every qualified date equal",
    horizons="open of entry to close third session; close third to close tenth; gross intervals, "
             "subtract 0.20 percentage points once for standalone exit comparisons",
    primary="high-minus-low volatility in early and late return, compare log-return per session; "
            "early positive, difference early minus late positive for faster reversal; "
            "stable subperiods and block confidence intervals required for proposed horizon rule",
    reference="IV + dip on identical common universe, rerank top 20; no portfolio or stop replay",
    inference="5000 stationary bootstrap draws on sequential exchange sessions, block 10 (5/20 sensitivity), "
              "seed 20261222; equal-weight dates, missing match dates not zeros")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def seal():
    files=[Path("scripts/research/us_e4_rebound.py"), Path("scripts/research/us_long_replay_audit.py"),
           Path("service/long_us/data.py"),Path("service/long_us/detector.py"),Path("service/long_us/monitor.py"),
           *[AUDIT/f"{k}.parquet" for k in ("runs","bars","borrow","sector","macro","snap","opening","events","fund")],
           OUT/"reported_shares.parquet",OUT/"derived_shares.parquet"]
    spec=dict(plan=PLAN,sha256={p.as_posix():digest(p) for p in files})
    path=OUT/"protocol.json"
    if path.exists():
        previous=json.loads(path.read_bytes())
        previous.pop("utc")
        assert previous==json.loads(json.dumps(spec))
    else:
        path.write_text(json.dumps(dict(utc=datetime.now(UTC).isoformat(),**spec),indent=2))


def qualified_shares():
    a=pd.read_parquet(OUT/"reported_shares.parquet")
    b=pd.read_parquet(OUT/"derived_shares.parquet")
    for x in (a,b):
        for col in ["d","basis"]:
            x[col]=pd.to_datetime(x[col])
    lag=(a.d-a.basis).dt.days
    a=a[a.form.isin(["10-Q","10-K","10-Q/A","10-K/A"])&lag.between(0,120)
        &a.accession_number.notna()&a.shares.gt(0)].copy()
    b["filing"]=pd.to_datetime(b.source_trade_date)
    b["source_available_date"]=pd.to_datetime(b.source_available_date)
    b["t"]=b[["t","finished_at"]].max(axis=1)
    lag=(b.filing-b.basis).dt.days
    b=b[b.status.isin(["COMPLETED","COMPLETED_WITH_WARNINGS"])&b.finished_at.notna()
        &lag.between(0,120)&b.accession_number.notna()&b.shares.gt(0)].copy()
    return a,b


def available_shares(day,rows,events,derived=False):
    filing=rows.filing if derived else rows.d
    ok=(rows.t<cutoff(day))&(rows.d<day)&((day-rows.basis).dt.days.between(0,200))
    ok &= (day-filing).dt.days.between(0,150)
    if derived:
        ok &= rows.source_available_date.le(day)
    q=rows[ok].sort_values(["basis","t","id"]).drop_duplicates("symbol",keep="last").set_index("symbol")
    broken=events[(events.t<cutoff(day))&(events.d<day)].groupby("symbol").d.max()
    q=q[~broken.reindex(q.index).gt(q.basis)]
    return q


def extend_vol(day,prior,frame,bars,events):
    """Match the original detector price date; require full 20-session return history."""
    rows=latest(bars[bars.d.isin(prior)&bars.t.lt(cutoff(day))],["symbol","d"])
    broken=events[(events.t<cutoff(day))&(events.d<=day)].groupby("symbol").d.max()
    res=[]
    for price_day,g in frame.groupby("price_day"):
        days=prior[prior<=price_day][-21:]
        assert len(days)==21 and days[-1]==price_day
        b=rows[rows.symbol.isin(g.index)&rows.d.isin(days)]
        c=b.pivot(index="symbol",columns="d",values="c").reindex(index=g.index,columns=days)
        v=b.pivot(index="symbol",columns="d",values="v").reindex(index=g.index,columns=days)
        ok=c.gt(0).all(axis=1)&v.gt(0).all(axis=1)&~broken.reindex(g.index).ge(days[0])
        ret=c.pct_change(axis=1,fill_method=None)
        vol=ret.std(axis=1,ddof=1).where(ok)
        res.append(pd.DataFrame({"vol20":vol,"volume20":v.iloc[:,1:].mean(axis=1).where(ok)}))
    return frame.join(pd.concat(res)) if res else frame.assign(vol20=np.nan,volume20=np.nan)


def future(scores,days,bars,events):
    """Same full-ten-session qualification as the detector, plus two return intervals."""
    standard=outcomes(scores,days,bars,events)
    rows=latest(bars[bars.d.isin(days)],["symbol","d"])
    close=rows.pivot(index="symbol",columns="d",values="c").reindex(index=scores.index,columns=days)
    valid=standard.net_pct.notna()
    early=(close.iloc[:,2]/standard.entry-1).where(valid)
    late=(close.iloc[:,-1]/close.iloc[:,2]-1).where(valid)
    h10=standard.net_pct/100
    np.testing.assert_allclose(((1+early)*(1+late)-1-COST_PCT/100)[valid],h10[valid],atol=1e-12)
    return pd.DataFrame(dict(early=early,late=late,net3=early-COST_PCT/100,net10=h10,
                             speed3=np.log1p(early)/3,speed7=np.log1p(late)/7))


def build():
    raw=load()
    dates=mcal.get_calendar("NYSE").schedule("2026-08-03","2026-12-16").index
    bars=raw["bars"]
    events=raw["events"][raw["events"].kind.isin(BREAKS)]
    a,b=qualified_shares()
    coverage,frames=[],[]
    for i in range(dates.get_loc("2026-09-21"),len(dates)-9):
        day=dates[i]
        prior=dates[i-13:i]
        window=dates[i:i+10]
        frame,rep=detect(day,prior,{
            "bars":bars[bars.d.isin(prior)],"events":events[events.d.between(prior[0],day)],
            "iv":raw["iv"][raw["iv"].d.isin(prior[-3:])],
            "borrow":raw["borrow"][raw["borrow"].t.between(day-pd.Timedelta(days=7),day,inclusive="left")],
            "sector":raw["sector"][raw["sector"].d.between(day-pd.Timedelta(days=30),day,inclusive="left")&raw["sector"].sector.notna()],
            "macro":raw["macro"][raw["macro"].d.between(day-pd.Timedelta(days=30),day,inclusive="left")&raw["macro"].k.eq("TREASURY_CMT_NOMINAL_10Y")],
            "opening":raw["opening"][raw["opening"].d.eq(prior[-1])],
            "fund":raw["fund"][raw["fund"].d.between(day-pd.Timedelta(days=580),day,inclusive="left")]
        })
        report=dict(date=day,original=len(frame),eligible=rep["eligible"],status=rep["status"])
        coverage.append(report)
        if frame.empty:
            continue
        frame=extend_vol(day,dates[i-23:i],frame,bars,events)
        frame["relative"]=frame.ret5-frame.sector5
        common=frame.dropna(subset=["sector","relative","vol20"]).copy()
        report["vol20"]=frame.vol20.count()
        report["common"]=len(common)
        reported=available_shares(day,a,events)
        derived=available_shares(day,b,events,derived=True)
        for label,q in [("report",reported),("derived",derived)]:
            report[label+"_any"]=len(common.index.intersection(q.index))
            report[label+"_dip"]=len(common[common.relative.lt(0)].index.intersection(q.index))
        report["reported_or_derived"]=len(common.index.intersection(reported.index.union(derived.index)))
        if len(common)<50:
            continue
        common["highvol"]=common.vol20.gt(common.vol20.median())
        common["report_shares"]=reported.shares.reindex(common.index)
        common["derived_shares"]=derived.shares.reindex(common.index)
        # Match only after forming the daily median on the full eligible universe.
        common=common[common.relative.lt(0)].sort_index().copy()
        report["dip"]=len(common)
        if len(common)<50:
            continue
        common["base_score"]=(rank(-common.iv3)+rank(-common.ret5))/2
        common["base"]=common.base_score.rank(ascending=False,method="first").le(20)
        common["dip_rank"]=common.relative.rank(pct=True)
        common["iv_rank"]=common.iv3.rank(pct=True)
        common["dip_bin"]=np.minimum(2,np.floor(common.dip_rank*3)).astype(int)
        common["iv_bin"]=np.minimum(2,np.floor(common.iv_rank*3)).astype(int)
        common=common.join(future(common,window,bars,events))
        common["date"]=day
        frames.append(common.reset_index(names="symbol"))
    cov=pd.DataFrame(coverage)
    result=pd.concat(frames,ignore_index=True)
    cov.to_csv(OUT/"coverage.csv",index=False)
    result.to_parquet(OUT/"panel.parquet",index=False)
    assert not result.duplicated(["date","symbol"]).any()
    print(cov[["date","original","common","dip","report_dip","derived_dip"]].to_string(index=False),flush=True)
    return result,cov


def matched(frame):
    """Membership and weights fixed without access to the outcome; missing outcomes reported."""
    cells=[]
    for (day,sector,dip,iv),g in frame.groupby(["date","sector","dip_bin","iv_bin"],observed=True):
        low=g[~g.highvol]
        high=g[g.highvol]
        if min(len(low),len(high))<2:
            continue
        row=dict(date=day,sector=sector,dip_bin=dip,iv_bin=iv,
                 low_n=len(low),high_n=len(high),weight=min(len(low),len(high)),
                 low_valid=low.net10.count(),high_valid=high.net10.count(),
                 low_dip=low.relative.mean(),high_dip=high.relative.mean(),
                 low_iv=low.iv3.mean(),high_iv=high.iv3.mean())
        # Report missingness; retain paired cells only when at least 2 outcomes each.
        if min(row["low_valid"],row["high_valid"])>=2:
            for field in ("early","late","net3","net10","speed3","speed7"):
                row["low_"+field]=low[field].mean()
                row["high_"+field]=high[field].mean()
                row["diff_"+field]=high[field].mean()-low[field].mean()
            row["speed_diff"]=row["diff_speed3"]-row["diff_speed7"]
        cells.append(row)
    table=pd.DataFrame(cells)
    fields=[c for c in table if c.startswith("diff_") or c=="speed_diff"]
    qualified=table.dropna(subset=["speed_diff"])
    daily=[]
    for day,g in qualified.groupby("date"):
        row=dict(date=day,cells=len(g),low_n=g.low_n.sum(),high_n=g.high_n.sum(),weight=g.weight.sum())
        for field in fields:
            row[field]=np.average(g[field],weights=g.weight)
        for field in ["low_early","high_early","low_late","high_late","low_net3","high_net3","low_net10","high_net10"]:
            row[field]=np.average(g[field],weights=g.weight)
        row["dip_diff"]=np.average(g.high_dip-g.low_dip,weights=g.weight)
        row["iv_diff"]=np.average(g.high_iv-g.low_iv,weights=g.weight)
        daily.append(row)
    return table,pd.DataFrame(daily)


def bootstrap(daily,calendar,block=10,draws=5000):
    columns=["diff_early","diff_late","speed_diff","diff_net10"]
    x=daily.set_index("date").reindex(calendar)[columns].to_numpy()
    rng=np.random.default_rng(20261222)
    n=len(x)
    s=np.zeros((draws,len(columns)))
    count=np.zeros_like(s)
    idx=rng.integers(n,size=draws)
    for i in range(n):
        if i:
            idx=np.where(rng.random(draws)<1/block,rng.integers(n,size=draws),(idx+1)%n)
        v=x[idx]
        s+=np.nan_to_num(v,nan=0.)
        count+=np.isfinite(v)
    sample=np.divide(s,count,out=np.full_like(s,np.nan),where=count>0)
    low,high=np.nanquantile(sample,[.025,.975],axis=0)
    return pd.DataFrame(dict(block=block,metric=columns,mean=np.nanmean(x,axis=0),low=low,high=high))


def export(x,name):
    x.to_csv(DOC/f"{name}.csv",index=False,sep=";",decimal=",",float_format="%.8f")


def report(frame,cov):
    DOC.mkdir(parents=True,exist_ok=True)
    assert cov.report_dip.max()<50 and cov.derived_dip.max()<50, "Rotation coverage needs full factorial replay"
    assert cov.reported_or_derived.max()<50, "Combined coverage needs rotation investigation"
    cells,daily=matched(frame)
    export(cov,"couverture")
    export(cells,"strates")
    export(daily,"quotidien")
    export(pd.concat([bootstrap(daily,cov.date,b) for b in (5,10,20)]),"incertitude")
    columns=["low_early","high_early","low_late","high_late","low_net3","high_net3",
             "low_net10","high_net10","diff_early","diff_late","speed_diff","diff_net10"]
    annual=[]
    for label,g in [("all",daily),("outside_october",daily[daily.date.dt.month.ne(10)]),
                    *[(str(m),g) for m,g in daily.groupby(daily.date.dt.month)]]:
        annual.append(dict(period=label,n=len(g),**g[columns].mean().to_dict()))
    export(pd.DataFrame(annual),"periodes")
    baskets=[]
    for day,g in frame.groupby("date"):
        for name,x in [("common",g),("dip_iv",g[g.base]),("low",g[~g.highvol]),("high",g[g.highvol])]:
            baskets.append(dict(date=day,arm=name,n=len(x),valid=x.net10.count(),net3=x.net3.mean(),
                                net10=x.net10.mean(),early=x.early.mean(),late=x.late.mean()))
    export(pd.DataFrame(baskets),"temoins")
    summary=pd.DataFrame(baskets).groupby("arm").agg(days=("date","size"),n=("n","sum"),valid=("valid","sum"),
                         net3=("net3","mean"),net10=("net10","mean"),early=("early","mean"),late=("late","mean")).reset_index()
    export(summary,"temoins_synthese")
    # Every tenth calendar date starting from each offset; compare nonoverlapping paths.
    offsets=[]
    lookup={d:i for i,d in enumerate(cov.date)}
    for k in range(10):
        sub=daily[daily.date.map(lookup).mod(10).eq(k)]
        offsets.append(dict(offset=k,n=len(sub),**sub[columns].mean().to_dict()))
    export(pd.DataFrame(offsets),"non_chevauchement")
    spec=json.loads((OUT/"protocol.json").read_bytes())
    spec["rotation"]="ABSTENTION_COUVERTURE"
    spec["results_sha256"]={p.as_posix():digest(p) for p in [OUT/"panel.parquet",OUT/"coverage.csv",*DOC.glob("*.csv")]}
    (DOC/"manifest.json").write_text(json.dumps(spec,indent=2))
    print("Matched",len(daily),"sessions",len(cells),"cells",len(frame),"rows")
    print(pd.DataFrame(annual).to_string(index=False))


if __name__=="__main__":
    seal()
    report(*build())
