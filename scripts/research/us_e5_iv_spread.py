"""E5: exact call/put IV differences at fixed contract identity over three sessions."""
from datetime import datetime,UTC
from pathlib import Path
import json
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from scripts.research.us_long_replay_audit import AUDIT,load
from service.long_us.detector import detect, rank
from service.long_us.data import BREAKS,cutoff
from scripts.research.us_e4_rebound import future,digest

OUT=Path("artifacts/research/us_e5_iv_spread/20261222-v1")
DOC=Path("doc/backtesting/us_e5_iv_spread_20261222")
PAIR=["symbol","expiry","strike","call","put"]
PLAN=dict(
    period=["2026-09-21","2026-12-03"],session_cutoff="13 UTC before immediately following NYSE session",
    contracts="same symbol, strike, expiry, OCC call and put identity, standard root and confirmed size/multiplier=100, "
              "American style, no deliverables adjustment; exclude known OCC ambiguity",
    moneyness="7-25 calendar days to expiry, abs(strike/spot-1)<=5%; same-run SIP regular close",
    quotes="positive bid, ask>=bid, relative spread <=50%, finite positive IV, timestamps within "
           "30 min of regular close and not after close+5min or observation; pair timestamps <=5min apart; "
           "same run and exact collector observation timestamp",
    triple="same call and put contracts on all three consecutive exchange sessions, each observation known by next cutoff; "
           "mean IV call-put and last-minus-first change across fixed common pairs equally weighted",
    eligibility="same IV+dip detector population and sector, min 50 symbols per date; abstain otherwise",
    primary="equal-date return difference at 10 sessions for top20 equal ranks of IV+dip+spread-change "
            "vs top20 same-coverage IV+dip, 20bp round trip; positive change favors calls",
    secondary="spread level, H3, paired same-sector IV and relative dip calipers; "
              "inspect dates, coverage and outcomes without expanding eligibility",
    inference="5000 stationary bootstrap draws over calendar, mean blocks 10 (5/20 sensitivity); "
              "descriptive with limited and overlapping data")


def calendar():
    schedule=mcal.get_calendar("NYSE").schedule("2026-08-03","2026-12-16")
    return schedule.index,schedule.market_close.dt.tz_convert(None)


def candidates():
    raw=load()
    dates,_=calendar()
    bars=raw["bars"]
    events=raw["events"][raw["events"].kind.isin(BREAKS)]
    frames,coverage=[],[]
    for i in range(dates.get_loc("2026-09-21"),len(dates)-9):
        day=dates[i]; prior=dates[i-13:i]
        window=dates[i:i+10]
        f,rep=detect(day,prior,{
            "bars":bars[bars.d.isin(prior)],"events":events[events.d.between(prior[0],day)],
            "iv":raw["iv"][raw["iv"].d.isin(prior[-3:])],
            "borrow":raw["borrow"][raw["borrow"].t.between(day-pd.Timedelta(days=7),day,inclusive="left")],
            "sector":raw["sector"][raw["sector"].d.between(day-pd.Timedelta(days=30),day,inclusive="left")&raw["sector"].sector.notna()],
            "macro":raw["macro"][raw["macro"].d.between(day-pd.Timedelta(days=30),day,inclusive="left")&raw["macro"].k.eq("TREASURY_CMT_NOMINAL_10Y")],
            "opening":raw["opening"][raw["opening"].d.eq(prior[-1])],
            "fund":raw["fund"][raw["fund"].d.between(day-pd.Timedelta(days=580),day,inclusive="left")]
        })
        coverage.append(dict(date=day,original=len(f),status=rep["status"]))
        if f.empty:
            continue
        f=f.join(future(f,window,bars,events))
        f["date"]=day
        f["relative"]=f.ret5-f.sector5
        frames.append(f.reset_index(names="symbol"))
    cov=pd.DataFrame(coverage)
    result=pd.concat(frames,ignore_index=True)
    assert len(result)==35114 and len(cov)==53
    return result,cov


def local_day(stamps):
    return pd.to_datetime(stamps,utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()


def paired_quotes():
    dates,closes=calendar()
    next_cut=pd.Series([cutoff(d) for d in dates[1:]],index=dates[:-1])
    s=pd.read_parquet(OUT/"snapshots.parquet")
    s["session"]=local_day(s.observed)
    s["expiry"]=pd.to_datetime(s.expiry)
    s["deadline"]=s.session.map(next_cut)
    s["close"]=s.session.map(closes)
    s["root"]=s.contract.str.extract(r"^(.+)\d{6}[CP]\d{8}$")[0]
    s=s[s.t.lt(s.deadline)&s.expiry.sub(s.session).dt.days.between(7,25)&s.root.eq(s.symbol)].copy()
    quote_ok=(s.quote.ge(s.close-pd.Timedelta(minutes=30))&s.quote.le(s.close+pd.Timedelta(minutes=5))
              &s.quote.le(s.observed)&s.bid.ge(.01)&s.ask.ge(s.bid)&(2*(s.ask-s.bid)/(s.ask+s.bid)).le(.5)
              &np.isfinite(s.iv)&s.iv.gt(0))
    print("qualified capture rows",len(s),"quotes",quote_ok.sum(),flush=True)
    s=s[quote_ok].copy()
    # Fix the same collector capture for each symbol before considering pair/contract availability.
    cap=s[["symbol","session","run_id","observed"]].drop_duplicates().sort_values(["observed","run_id"])
    cap=cap.drop_duplicates(["symbol","session"],keep="last")
    s=s.merge(cap,on=["symbol","session","run_id","observed"],validate="many_to_one")
    spots=pd.read_parquet(OUT/"spots.parquet")
    spots["session"]=local_day(spots.price_ts)
    spots=spots[spots.spot.gt(0)].sort_values(["t","id"]).drop_duplicates(["symbol","session","run_id"],keep="last")
    s=s.merge(spots[["symbol","session","run_id","spot","t"]].rename(columns={"t":"spot_t"}),
              on=["symbol","session","run_id"],validate="many_to_one")
    s=s[s.spot_t.lt(s.deadline)&(s.strike/s.spot-1).abs().le(.05)]
    k=["symbol","session","expiry","strike","run_id","observed"]
    unique=~s.duplicated(k+["side"],keep=False)
    s=s[unique]
    c=s[s.side.eq("CALL")];p=s[s.side.eq("PUT")]
    pairs=c.merge(p,on=k,validate="one_to_one",suffixes=("_c","_p"))
    pairs=pairs[(pairs.quote_c-pairs.quote_p).abs().le(pd.Timedelta(minutes=5))]
    pairs=pairs.rename(columns={"contract_c":"call","contract_p":"put","deadline_c":"deadline"})
    pairs["spread"]=pairs.iv_c-pairs.iv_p
    pairs["iv_mean"]=(pairs.iv_c+pairs.iv_p)/2
    keep=PAIR+["session","run_id","observed","deadline","spread","iv_mean","quote_c","quote_p","spot_c","iv_c","iv_p"]
    return pairs[keep].copy()


def triples(pairs):
    """Match fixed contract pair identities on consecutive source sessions."""
    dates,_=calendar()
    order=pd.Series(np.arange(len(dates)),index=dates)
    x=pairs.copy()
    x["i"]=x.session.map(order)
    assert not x.duplicated(PAIR+["i"]).any()
    keys=PAIR+["i"]
    base=x[PAIR+["i","session","run_id","spread","iv_mean"]]
    result=base.merge(base.assign(i=base.i+1),on=keys,validate="one_to_one",suffixes=("","_prev"))
    result=result.merge(base.assign(i=base.i+2),on=keys,validate="one_to_one",suffixes=("","_first"))
    result["date"]=result.i.map(dict(enumerate(dates[1:])))
    result["change"]=result.spread-result.spread_first
    result["level"]=(result.spread+result.spread_prev+result.spread_first)/3
    result["pair_iv"]=(result.iv_mean+result.iv_mean_prev+result.iv_mean_first)/3
    return result


def metadata_normalized(pairs):
    meta=pd.read_parquet(OUT/"metadata_versions.parquet")
    meta["expiry"]=pd.to_datetime(meta.expiry)
    legs=pd.concat([pairs.assign(contract=pairs.call,side="CALL"),pairs.assign(contract=pairs.put,side="PUT")],
                   ignore_index=True)
    legs=legs[["symbol","expiry","strike","side","contract","session","deadline"]].drop_duplicates()
    meta=meta.rename(columns={c:"m_"+c for c in ["symbol","expiry","strike","side","t"]})
    # Delay catalogue rows may be available later in the same evening, but before the fixed cutoff.
    legs=pd.merge_asof(legs.sort_values("deadline"),meta.sort_values("m_t"),
                       left_on="deadline",right_on="m_t",by="contract",direction="backward",
                       allow_exact_matches=False,tolerance=pd.Timedelta(days=14))
    valid=(legs.symbol.eq(legs.m_symbol)&legs.expiry.eq(legs.m_expiry)&legs.strike.eq(legs.m_strike)
           &legs.side.eq(legs.m_side)&legs.root.eq(legs.symbol)&legs.multiplier.eq(100)&legs["size"].eq(100)
           &legs["style"].eq("american")&legs.contract_status.eq("active")&legs.deliverables.eq("[]"))
    legs["standard"]=valid
    return legs[["contract","session","standard","m_t"]]


def preliminary():
    frame,cov=candidates()
    pairs=paired_quotes()
    triples_all=triples(pairs)
    pairs.to_parquet(OUT/"pairs_quote.parquet",index=False)
    frame.to_parquet(OUT/"candidates.parquet",index=False)
    cov.to_csv(OUT/"calendar.csv",index=False)
    common=triples_all.merge(frame[["date","symbol"]],on=["date","symbol"],validate="many_to_one")
    common.to_parquet(OUT/"potential_triples.parquet",index=False)
    meta=metadata_normalized(pairs)
    meta.to_parquet(OUT/"metadata_qualified.parquet",index=False)
    print("quote pairs",len(pairs),"triples",len(triples_all),"candidate triples",len(common),flush=True)
    print("candidate triple symbols per day",common.groupby("date").symbol.nunique().describe(),flush=True)
    keep=common.copy()
    for t,col in [("session","run_id"),("session_prev","run_id_prev"),("session_first","run_id_first")]:
        for side in ["call","put"]:
            q=meta[meta.standard][["contract","session"]].rename(columns={"session":t,"contract":side})
            keep=keep.merge(q,on=[side,t],validate="many_to_one")
    print("normalized metadata triples",len(keep),"dates with >=50",(keep.groupby("date").symbol.nunique()>=50).sum(),flush=True)


if __name__=="__main__":
    preliminary()
