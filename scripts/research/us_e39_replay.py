"""Replay B29 with a veto after ranking. Leave existing lots and exits alone."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e37_replay import engine, e36
from scripts.research.us_e39_consensus import ARMS, DOC, OUT, REF, RULES, digest, seal

ALL = ["B29", *RULES, *["common_"+k for k in ARMS]]


def masks(panel, arm):
    common = arm.startswith("common_")
    key = arm.removeprefix("common_")
    covered = panel.common if common else panel["known_"+key]
    skip = covered & panel["skip_"+key]
    return covered,skip


def daily_veto(panel, days, arm):
    if arm == "B29":
        return [set() for _ in days], []
    covered,skip = masks(panel,arm)
    groups = panel[covered].groupby("date")
    blocked = panel[skip].groupby("date").symbol.agg(set).to_dict()
    veto = [blocked.get(day.signal,set()) for day in days]
    ids = {day.signal:i for i,day in enumerate(days)}
    movable = [(ids[t],g.symbol.to_numpy()) for t,g in groups
               if 0 < len(blocked.get(t,())) < len(g)]
    return veto, movable


def shuffle(veto, movable, rng):
    altered = veto.copy()
    for i, pool in movable:
        altered[i] = set(rng.choice(pool, size=len(veto[i]), replace=False))
    return altered


def guide_path(initial, history, days, veto):
    pilot = engine.fork(initial)
    past = history.copy()
    guides = []
    for day,blocked in zip(days,veto,strict=True):
        names,_ = engine.ranking(day,pilot)
        allowed = [s for s in names if s not in blocked]
        guide = engine.guide_day(pilot,past,day,allowed)
        if set(guide) & blocked:
            raise ValueError("Vetoed buy")
        guides.append(guide)
    return guides


def setup(ref):
    schedule = engine.load()
    first = len(schedule)-len(ref)+1
    days = schedule[first:]
    if not pd.to_datetime([d.signal for d in days]).equals(ref.index[:-1]) or not pd.to_datetime(
            [str(d.day) for d in days]).equals(ref.index[1:]):
        raise ValueError("Calendar mismatch")
    pilot = engine.Book("pilot",engine.CFG,engine.CFG.capital,.0008,engine.ARGS.margin_interest_annual)
    books = {bp:engine.Book("account",engine.CFG,100000,bp/10000,engine.ARGS.margin_interest_annual)
             for bp in engine.FEES}
    history = []
    for d in schedule[:first]:
        guide = engine.guide_day(pilot,history,d,engine.ranking(d,pilot)[0])
        for book in books.values():
            engine.advance(book,d,guide)
    return days,pilot,history,books


def replay():
    seal()
    files = [OUT/"protocol.json",DOC/"choices.csv",DOC/"models.csv",Path(__file__).resolve().relative_to(Path.cwd()),
             Path("scripts/research/us_e19_portfolio.py")]
    spec = {p.as_posix():digest(p) for p in files}
    lock = OUT/"replay.json"
    if lock.exists() and json.loads(lock.read_bytes()) != spec:
        raise ValueError("Changed E39 decisions")
    if not lock.exists():
        lock.write_text(json.dumps(spec,indent=2),encoding="utf-8")
    panel = pd.read_csv(DOC/"choices.csv")
    ref = pd.read_csv(REF,index_col=0,parse_dates=True)
    days,pilot,history,books = setup(ref)
    slates = panel.groupby("date").symbol.agg(set).to_dict()
    if any(set(d.names)!=slates.get(d.signal,set()) for d in days):
        raise ValueError("Different B29 slate")
    runs,paths,orders,proposals = [],{},[],[]
    for arm in ALL:
        veto,_ = daily_veto(panel,days,arm)
        guides = guide_path(pilot,history,days,veto)
        proposals.extend(dict(date=d.signal,arm=arm,blocked=" ".join(sorted(v)),guide=" ".join(g))
                         for d,v,g in zip(days,veto,guides,strict=True))
        for bp,book in books.items():
            r,nav,events = engine.follow(days,guides,book,bp,arm,np.ones(len(days)),0)
            curve = pd.Series(np.r_[book.nav,nav],index=ref.index)
            if arm=="B29":
                np.testing.assert_allclose(curve,ref[f"B29_{bp}"],atol=1e-6,rtol=0)
            t = pd.DataFrame(events).assign(arm="account",capital=100000,bp=bp,mode="account")
            if e36.base.reconcile(t)!=r["closed"]:
                raise ValueError("Unreconciled orders")
            orders.append(t.assign(arm=arm))
            paths[f"{arm}_{bp}"] = curve
            runs.append(dict(r,blocked=sum(map(len,veto)),stress=curve[e36.TROUGH]/curve[e36.HIGH]-1,
                             rebound=curve[e36.END]/curve[e36.TROUGH]-1))
        print(arm,round(runs[-2]["end"]),flush=True)
    pd.DataFrame(runs).to_csv(DOC/"portfolios.csv",index=False)
    pd.DataFrame(proposals).to_csv(DOC/"guides.csv",index=False)
    pd.DataFrame(paths).to_csv(OUT/"equity.csv",index_label="date")
    pd.concat(orders).to_csv(OUT/"orders.csv",index=False)
    rng = np.random.default_rng(39039)
    controls = []
    for r in runs:
        if r["bp"]!=8 or r["end"]<=runs[0]["end"] or r["arm"] not in RULES:
            continue
        arm = r["arm"]
        veto,movable = daily_veto(panel,days,arm)
        for i in range(99):
            guides = guide_path(pilot,history,days,shuffle(veto,movable,rng))
            for bp,book in books.items():
                sample,_,_ = engine.follow(days,guides,book,bp,arm,np.ones(len(days)),0)
                controls.append(dict(arm=arm,bp=bp,trial=i,end=sample["end"],dd=sample["intraday_dd"],
                                     large=sample["large"],movable=len(movable)))
            if (i+1)%33==0:
                print(arm,i+1,flush=True)
    pd.DataFrame(controls,columns=["arm","bp","trial","end","dd","large","movable"]).to_csv(
        DOC/"permutations.csv",index=False)


if __name__=="__main__":
    replay()
