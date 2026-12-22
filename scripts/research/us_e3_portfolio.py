"""E3 portfolio comparisons using the unchanged research Book and archived candidates."""
from collections import Counter
from copy import copy
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research.us_e3_tails import OUT, DOC, ARMS, KEY, seal, digest
from scripts.research.us_e2_capacity import load, guide_day, advance
from scripts.research.us_e1_inputs import ARGS, CFG, OUT as E1
from scripts.research.us_e1_b29 import ranking, CAPITALS, FEES
from backtesting.winner_pilot_book import Book

RULES = ["reference", *ARMS]


def replay(days, predictions, rule):
    pilot = Book("pilot",CFG,CFG.capital,.0008,ARGS.margin_interest_annual)
    books = {(k,bp):Book("account",CFG,k,bp/10000,ARGS.margin_interest_annual) for k in CAPITALS for bp in FEES}
    equity = {key:[] for key in books}
    stats = {key:Counter() for key in books}
    history = []
    for b in books.values():
        b.mixed.observe(b,days[0].spy_open,{})
    by_date = {}
    if rule != "reference":
        for day,g in predictions.loc[predictions.arm.eq(rule)&predictions.selected].groupby("date"):
            by_date[str(day.date())] = dict(zip(g.symbol,g.ev_new))
    for day in days:
        d=copy(day)
        if rule!="reference" and d.signal[:4]>="2022" and not d.fallback:
            ev=by_date.get(d.signal,{})
            assert set(d.names)<=set(ev)
            d.ev={s:ev[s] for s in d.names}
        names,_=ranking(d,pilot)
        guide=guide_day(pilot,history,d,names)
        for key,b in books.items():
            previous=set(b.held)
            stats[key]["mixed"]+=int(b.mixed.active)
            bought=advance(b,d,guide)
            stats[key]["fallback"]+=sum(d.method[s].startswith("DAILY") for s in previous|set(bought))
            stats[key]["observations"]+=len(previous|set(bought))
            equity[key].append(b.nav)
    rows, curves, receipts=[],{},[]
    post=np.array([d.signal[:4]>="2022" for d in days])
    first=np.flatnonzero(post)[0]
    for (k,bp),b in books.items():
        nav=np.array([k]+equity[k,bp])
        curves[f"{rule}_{k}_{bp}"]=nav[1:]
        daily=nav[1:]/nav[:-1]-1
        closed=[o for o in b.orders if "pnl" in o and o["entry"]>=str(days[first].day)]
        buys=[o for o in b.orders if o["reason"]=="OPEN" and o["day"]>=str(days[first].day)]
        big=sum(o["pnl"]/(o.get("initial_qty",o["qty"])*o["entry_price"])>=.15 for o in closed)
        row=dict(rule=rule,capital=k,bp=bp,final=b.nav,ret=100*(b.nav/k-1),
                 ret_test=100*(b.nav/nav[first]-1),mean_bp=10000*daily[post].mean(),
                 dd_close=100*(nav/np.maximum.accumulate(nav)-1).min(),dd_intra=100*b.dd,
                 fees=b.fees,exposure=100*b.exposure/b.bars,closed_test=len(closed),buys_test=len(buys),
                 large_test=big,stops_test=sum(o["reason"].startswith("STOP") for o in closed),
                 mixed_days=stats[k,bp]["mixed"],observations=stats[k,bp]["observations"],
                 fallback=stats[k,bp]["fallback"])
        rows.append(row)
        if k==4000:
            receipts.extend(dict(rule=rule,bp=bp,**o) for o in b.orders)
    return rows,curves,receipts


def run():
    seal()
    days=load()
    preds=pd.read_parquet(OUT/"predictions.parquet")
    rows,curves,orders=[],{},[]
    baseline=pd.read_csv(E1/"equity.csv",index_col="date")
    for rule in RULES:
        r,c,o=replay(days,preds,rule)
        if rule=="reference":
            for key,curve in c.items():
                np.testing.assert_allclose(curve,baseline[key],rtol=0,atol=1e-6)
        else:
            warm=np.array([d.signal[:4]<"2022" for d in days])
            for key,curve in c.items():
                np.testing.assert_allclose(curve[warm],baseline[key.replace(rule,"reference")].values[warm],
                                           rtol=0,atol=1e-6)
        rows.extend(r)
        curves.update(c)
        orders.extend(o)
        print(rule,pd.DataFrame(r).query("capital==4000")[["bp","ret","ret_test","dd_intra","large_test"]].to_string(index=False),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"portfolios.csv",index=False)
    pd.DataFrame(curves,index=[d.day for d in days]).to_csv(OUT/"equity.csv",index_label="date")
    pd.DataFrame(orders).to_csv(OUT/"orders.csv",index=False)


if __name__=="__main__":
    run()
