"""E6 true portfolio replay: common execution rules for B29, IV+dip and combinations."""
from collections import Counter,defaultdict
from dataclasses import replace
from datetime import datetime,UTC
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research.us_e6_inference import OUT,ROOT,BATCH
from scripts.research.us_e6_prices import IV,SCHEDULE
from backtesting.winner_pilot_book import Book,PilotSettings
from backtesting.winner_pilot_intraday import qualify,SessionTape
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e5_iv_spread import calendar
from scripts.research.us_long_replay_audit import load
from service.long_us.detector import latest

DOC=Path("doc/backtesting/us_e6_complementarity_20261222")
CAPITALS=[4000,2000,6000,8000,10000]
FEES=[8,18]
CFG=PilotSettings(expected_value=False,t3=False,pilot=False,sizing="T3")
RULES=["B29","IV","fusion","consensus","B29_unique","IV_unique","sleeves_50_50","B29_all"]
PLAN=dict(
    signal_days=["2026-09-21","2026-12-03"],valuation_end="2026-12-17",model=BATCH,
    B29="fixed historical Oracle fold plus annual B29, top179 then top10 p>.5 and AUC>=.5; rank by B29 score",
    IV="top20 mean rank IV low and five-session dip from independent archived 13UTC detector",
    common="only entry dates with IV coverage >=50 and reconstructed full model population >=90%; "
           "standalone B29_all diagnostic also trades on IV abstention days; all accounts manage exits every day",
    execution="same 5 slots, cap20%, whole shares, stop5% rounded cents, H10 open exit, dividends, "
              "shared exclusions 10 entries/90 days and 3 consecutive losses/90 days, no financing leverage beyond Book rules",
    fusion="shared five slots, alternate B29 and IV candidates by original rank, alternate first detector by calendar parity; deduplicate",
    sleeves="2 independent equal capital accounts, 5 slots each, combined NAV same total initial capital; no rebalance, may share symbol",
    concordance="consensus only intersection; unique legs only candidates not in other top list; no replacement while full",
    sizing="identical fixed 20% for each selector; no EV-T3 ranking, P2/P4 or mixed protection; "
           "test selection complementarity, not identity to production P2-P4",
    prices="SIP raw daily + 5m; fallback archive daily only if SIP missing; no selection on later bars; "
           "cash merger effective-date rate, defer unavailable mandatory exit to next quoted day; "
           "unsupported corporate adjustments fail visibly",
    costs=FEES,capital=CAPITALS,
    evidence="same model weights and archived raw IV; historical B29 inference from current versioned canonical data "
             "is reconstructed, not publication before date; 53 decisions overlapping, no untouched holdout")


def signal_sets():
    x=pd.read_parquet(OUT/"b29_pool.parquet")
    oracle=pd.read_parquet(OUT/"oracle_scores.parquet")
    iv=pd.read_parquet(IV)
    dates,_=calendar()
    next_day=dict(zip(dates[:-1],dates[1:]))
    cov=oracle.groupby("date").size().rename("oracle_n").reset_index()
    cov["date"]=cov.date.map(next_day)
    cov=cov.set_index("date").oracle_n
    b=x[x.selected].copy()
    b["date"]=b.date.map(next_day)
    b=b.sort_values(["date","rank","symbol"])
    iv=iv[iv.dip_iv_rank.le(20)].sort_values(["date","dip_iv_rank","symbol"])
    bdays=b.groupby("date").symbol.agg(list).to_dict()
    idays=iv.groupby("date").symbol.agg(list).to_dict()
    assert len(cov)==53 and cov.ge(1611).all()
    signal_days=set(cov.index)
    common=signal_days & set(idays)
    rows=[]
    for d in sorted(signal_days):
        bb=bdays.get(d,[])
        ii=idays.get(d,[])
        rows.append(dict(date=d,oracle_n=cov[d],B29=len(bb),IV=len(ii),both=len(set(bb)&set(ii)),
                         B29_only=len(set(bb)-set(ii)),IV_only=len(set(ii)-set(bb)),common=d in common,
                         B29_symbols=" ".join(bb),IV_symbols=" ".join(ii)))
    return bdays,idays,common,pd.DataFrame(rows)


def fused(b,i,first_b=True):
    """Stable round-robin, skipping duplicates without consuming a second place."""
    first,second=(b,i) if first_b else (i,b)
    out=[]
    for j in range(max(len(first),len(second))):
        for group in (first,second):
            if j<len(group) and group[j] not in out:
                out.append(group[j])
    return out


class Market:
    def __init__(self):
        raw=pd.concat([pd.read_parquet(OUT/"daily_sip.parquet"),
                       pd.read_parquet(OUT/"b29_daily_sip.parquet")],ignore_index=True)
        raw["date"]=pd.to_datetime(raw.t,utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
        assert not raw.duplicated(["date","symbol"]).any()
        self.daily={d:g.set_index("symbol") for d,g in raw.groupby("date")}
        self.symbols=set(json.loads((OUT/"daily_requested.json").read_text()))|set(
            json.loads((OUT/"b29_requested.json").read_text()))
        archive=load()["bars"]
        archive=latest(archive,["symbol","d"])
        self.archive={d:g.set_index("symbol") for d,g in archive.groupby("d")}
        self.actions=defaultdict(list)
        self.dividends=defaultdict(list)
        events=json.loads((OUT/"actions_sip.json").read_text())+json.loads((OUT/"b29_actions_sip.json").read_text())
        seen=set()
        for e in events:
            key=e.get("id")
            if key in seen:
                continue
            seen.add(key)
            day=pd.Timestamp(e.get("ex_date") or e.get("effective_date") or e.get("process_date"))
            if e["kind"]=="cash_dividends":
                pay=pd.Timestamp(e["payable_date"]).date()
                self.dividends[day].append((e["symbol"],float(e["rate"]),pay))
            else:
                self.actions[day].append(e)
        self.sessions=list(SCHEDULE.index)
        supplement=pd.read_parquet(OUT/"b29_intraday_sip.parquet")
        self.supplement=dict(tuple(supplement.drop(columns="day").assign(day=supplement.day).groupby("day")))
        self.session={}
        for d in self.sessions:
            self.session[d]=self.read_day(d)

    def read_day(self,day):
        times=pd.date_range(SCHEDULE.at[day,"market_open"],SCHEDULE.at[day,"market_close"],
                            freq="5min",inclusive="left")
        n=len(times)
        raw=pd.concat([pd.read_parquet(OUT/"intraday"/f"{day.date()}.parquet"),
                       self.supplement.get(day,pd.DataFrame()).drop(columns="day",errors="ignore")],ignore_index=True)
        assert not raw.duplicated(["symbol","t"]).any()
        raw=raw.rename(columns={"t":"timestamp","o":"open","h":"high","l":"low","c":"close","v":"volume"})
        groups=dict(tuple(raw.groupby("symbol")))
        daily=self.daily.get(day,pd.DataFrame())
        archive=self.archive.get(day,pd.DataFrame())
        tape,methods={},{}
        for s in (set(groups)|set(daily.index)|set(archive.index)) & self.symbols:
            g=groups.get(s)
            # A complete regular-session SIP grid establishes its own opening,
            # low and close. Avoid importing any extended-hours daily trades.
            if g is not None and len(g)==n:
                ordered=g.sort_values("timestamp")
                if pd.DatetimeIndex(pd.to_datetime(ordered.timestamp,utc=True)).equals(times):
                    o,l,h,c=map(float,[ordered.open.iloc[0],ordered.low.min(),
                                       ordered.high.max(),ordered.close.iloc[-1]])
                    q=qualify(ordered,times,(o,l,h,c))
                    if q.method=="FULL":
                        tape[s]=q.prices
                        methods[s]="FULL"
                        continue
            if s in daily.index:
                r=daily.loc[s]
                o,l,h,c=map(float,[r.o,r.l,r.h,r.c])
                fallback="SIP"
            elif s in archive.index:
                r=archive.loc[s]
                o,l,h,c=map(float,[r.o,r.l,r.h,r.c])
                fallback="BQ"
            else:
                continue
            if not np.isfinite([o,l,h,c]).all() or not 0<l<=min(o,c)<=max(o,c)<=h:
                continue
            q=qualify(g,times,(o,l,h,c))
            tape[s]=q.prices
            methods[s]=q.method+"_"+fallback
        return n,tape,methods


def action_symbol(e):
    return e.get("symbol") or e.get("acquiree_symbol") or e.get("source_symbol") or e.get("old_symbol")


def advance(book,day,j,market,names,last):
    n,source,methods=market.session[day]
    wanted=set(names)|set(book.held)
    tape={s:source[s] for s in wanted if s in source}
    reasons={s:methods[s] for s in tape}
    prior=set(book.held)
    forced={}
    for e in market.actions[day]:
        s=action_symbol(e)
        if s not in prior:
            continue
        if e["kind"]=="cash_mergers":
            price=float(e["rate"])
            qty=book.held[s]["qty"]
            assert price>0 and qty>0
            forced[s]=(j-book.held[s]["index"],"CASH_MERGER")
            book.held[s]["index"]=j-10
            tape[s]=np.full((n,3),price)
            reasons[s]="CASH_MERGER"
        else:
            raise ValueError(f"Unresolved held corporate event {e['kind']} {s} {day.date()}")
    for s in prior-set(tape):
        # Suspended/missing quote: maintain previous close, postpone mandatory exit.
        assert s in last and last[s]>0
        tape[s]=np.full((n,3),last[s])
        reasons[s]="UNAVAILABLE_CARRY"
        if j-book.held[s]["index"]>=10:
            book.held[s]["index"]=j-9
    # Ineligible missing opening candidates are omitted. No forward quote is used.
    targets={s:.2 for s in names if s in source and s not in forced}
    px={s:float(tape[s][0,0]) for s in targets}
    offset=len(book.orders)
    bought=book.settle(day.date(),j,px,tape,n,market.dividends[day],targets)
    for o in book.orders[offset:]:
        if o["symbol"] in forced and o["side"]=="sell":
            age,why=forced[o["symbol"]]
            assert o["reason"]=="HORIZON_OPEN"
            o.update(reason=why,holding_days=age)
    for s in book.held:
        last[s]=float(tape[s][-1,2])
    quality=Counter(reasons[s] for s in prior|set(bought))
    return bought,quality


def order_for(rule,b,i,j):
    if rule in ("B29","B29_all"):
        return b
    if rule=="IV":
        return i
    if rule=="fusion":
        return fused(b,i,first_b=(j%2==0))
    if rule=="fusion_reverse":
        return fused(b,i,first_b=(j%2!=0))
    if rule=="fusion_B29_first":
        return fused(b,i,first_b=True)
    if rule=="fusion_IV_first":
        return fused(b,i,first_b=False)
    if rule=="consensus":
        return [s for s in b if s in i]
    if rule=="B29_unique":
        return [s for s in b if s not in i]
    if rule=="IV_unique":
        return [s for s in i if s not in b]
    raise ValueError(rule)


def replay(market,bdays,idays,common,rule,capital,bp):
    sleeves=rule=="sleeves_50_50"
    books=[Book("account",CFG,capital/2 if sleeves else capital,bp/10000,.065)
           for _ in range(2 if sleeves else 1)]
    last=[{} for _ in books]
    quality=Counter()
    nav=[capital]
    exposure=[]
    peak=capital
    dd=0.
    details=[]
    for j,d in enumerate(market.sessions):
        b=bdays.get(d,[])
        i=idays.get(d,[])
        if d not in common and rule!="B29_all":
            b,i=[],[]
        guides=[b,i] if sleeves else [order_for(rule,b,i,j)]
        bought=[]
        for k,(book,names) in enumerate(zip(books,guides)):
            fill,q=advance(book,d,j,market,names,last[k])
            quality.update(q)
            bought.append(list(fill))
        path=sum((book.last_equity for book in books),np.zeros_like(books[0].last_equity))
        gross=sum((book.last_gross for book in books),np.zeros_like(path))
        dd=min(dd,float((path/np.maximum.accumulate(np.maximum(peak,path))-1).min()))
        peak=max(peak,float(path.max()))
        exposure.extend(gross/path)
        nav.append(sum(book.nav for book in books))
        details.append(dict(date=d,bought="|".join(" ".join(x) for x in bought),
                            held=sum(len(book.held) for book in books),equity=nav[-1]))
    curve=np.array(nav)
    ret=curve[1:]/curve[:-1]-1
    closed=[o for book in books for o in book.orders if "pnl" in o]
    orders=[dict(sleeve=k,**o) for k,book in enumerate(books) for o in book.orders]
    row=dict(rule=rule,capital=capital,bp=bp,final=curve[-1],ret=100*(curve[-1]/capital-1),
             mean_bp=10000*ret.mean(),dd_close=100*(curve/np.maximum.accumulate(curve)-1).min(),dd_intra=dd*100,
             exposure=100*np.mean(exposure),fees=sum(b.fees for b in books),interest=sum(b.interest for b in books),
             buys=sum(o["reason"]=="OPEN" for o in orders),closed=len(closed),
             stops=sum(o["reason"].startswith("STOP") for o in closed),
             large=sum(o["pnl"]/(o.get("initial_qty",o["qty"])*o["entry_price"])>=.15 for o in closed),
             open=sum(len(b.held) for b in books),observations=sum(quality.values()),
             fallback=sum(v for k,v in quality.items() if k.startswith("DAILY")),
             partial=sum(v for k,v in quality.items() if k.startswith("PARTIAL")),
             unavailable=quality["UNAVAILABLE_CARRY"],cash_merger=quality["CASH_MERGER"])
    assert row["closed"]+row["open"]==row["buys"]
    return row,curve[1:],orders,details


def run():
    DOC.mkdir(parents=True,exist_ok=True)
    b,i,common,signals=signal_sets()
    signals.to_csv(OUT/"signals.csv",index=False)
    market=Market()
    rows,curves,orders,details=[],{},[],[]
    for rule in RULES:
        for cap in CAPITALS:
            for bp in FEES:
                r,v,o,d=replay(market,b,i,common,rule,cap,bp)
                rows.append(r);curves[f"{rule}_{cap}_{bp}"]=v
                if cap==4000:
                    orders.extend(dict(rule=rule,bp=bp,**x) for x in o)
                    details.extend(dict(rule=rule,bp=bp,**x) for x in d)
        print(rule,pd.DataFrame(rows).query("rule==@rule and capital==4000")[["bp","ret","dd_intra","buys","large","open","unavailable"]].to_string(index=False),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"portfolios.csv",index=False)
    pd.DataFrame(curves,index=market.sessions).to_csv(OUT/"equity.csv",index_label="date")
    pd.DataFrame(orders).to_csv(OUT/"orders.csv",index=False)
    pd.DataFrame(details).to_csv(OUT/"decisions.csv",index=False)
    # Ordering sensitivity, defined after observing the main deterministic fusion.
    # Keep it separate from the pre-specified comparisons.
    extra=[]
    for rule in ("fusion_reverse","fusion_B29_first","fusion_IV_first"):
        for cap in CAPITALS:
            for bp in FEES:
                r,_,_,_=replay(market,b,i,common,rule,cap,bp)
                extra.append(r)
    pd.DataFrame(extra).to_csv(OUT/"fusion_sensitivity.csv",index=False)

if __name__=="__main__":
    run()
