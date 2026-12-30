"""Audit realized purchases and held-out selection outcomes after E39 decisions."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e39_consensus import ARMS, CANDIDATES, DOC, IDS, OUT, REF, RULES, digest, seal, votes
from scripts.research.us_e39_replay import ALL, masks
from scripts.research.us_e7_report import bootstrap


def match(orders,runs):
    for bp in (8,18):
        for arm in ALL:
            g = orders[orders.arm.eq(arm) & orders.bp.eq(bp)]
            buys = g[g.reason.eq("OPEN")][["day","symbol","qty","price"]].rename(columns={"day":"entry"})
            sales = g[g.pnl.notna()][["entry","symbol","pnl"]]
            t = buys.merge(sales,on=["entry","symbol"],how="left",validate="1:1").set_index(["entry","symbol"])
            big = t.pnl.ge(.15*t.qty*t.price)
            row = runs[runs.arm.eq(arm)&runs.bp.eq(bp)].iloc[0]
            assert big.sum()==row.large and len(t)==row.buys and t.pnl.count()==row.closed
            if arm=="B29":
                base = t
                winners = t.index[big]
            yield dict(arm=arm,bp=bp,buys=len(t),same=t.index.isin(base.index).sum(),
                       large=big.sum(),kept=t.index[big].isin(winners).sum(),original=len(winners),
                       pnl_same=t.pnl[t.index.isin(base.index)].sum(),
                       pnl_new=t.pnl[~t.index.isin(base.index)].sum(),
                       pnl_missed=base.pnl[~base.index.isin(t.index)].sum())


def basket_stats(p, dates):
    g = p.groupby("date")
    size = g.size().reindex(dates,fill_value=0)
    full = size.gt(0) & g.net.count().reindex(dates).eq(size)
    daily = pd.DataFrame(dict(k=size,complete=full,reference=g.net.mean().reindex(dates).where(full)))
    valid = p.date.isin(dates[full])
    rows = []
    for arm in ALL[1:]:
        known, skip = masks(p,arm)
        daily[arm] = p.net.mask(skip,0.).groupby(p.date).mean().reindex(dates).where(full)
        for label, scope in [("all",valid),("first60",valid & p.first60),
                             *[(f"2025-0{m}",valid & p.date.dt.year.eq(2025) & p.date.dt.month.eq(m))
                               for m in (1,2,3)]]:
            ix = p.date[scope].unique()
            allowed = scope & known & ~skip
            refused = scope & skip
            rows.append(dict(arm=arm,scope=label,days=len(ix),signals=scope.sum(),
                             covered=(scope&known).sum(),passed=allowed.sum(),blocked=refused.sum(),
                             allowed_net=p.net[allowed].mean(),blocked_net=p.net[refused].mean(),
                             approved_large=p.net[allowed].ge(.15).sum(),blocked_large=p.net[refused].ge(.15).sum(),
                             original_large=p.net[scope].ge(.15).sum(),reference=daily.reference.loc[ix].mean(),
                             cash=daily[arm].loc[ix].mean()))
    return daily,pd.DataFrame(rows)


def decision(runs, matched, tests, annual):
    criteria = {}
    sign = tests[tests.bp.eq(8)&tests.block.eq(20)].set_index("arm").passed
    for arm in ARMS:
        r = matched[(matched.arm==arm)&(matched.bp==8)].iloc[0]
        c = dict(statistical=bool(sign[arm]),winners=bool(r.kept>=.90*r.original),
                 years=bool((annual[arm+"_8"]-annual.B29_8>1e-10).sum()>=3))
        for bp in (8,18):
            table = runs[runs.bp==bp].set_index("arm")
            c[f"capital_{bp}"] = bool(table.at[arm,"end"]>table.at["B29","end"])
            c[f"risk_{bp}"] = bool(table.at[arm,"intraday_dd"]>=table.at["B29","intraday_dd"])
        criteria[arm] = c
    return criteria


def chart(nav):
    ink, gray, teal, amber = "#112f48", "#536b7d", "#007666", "#b65127"
    fig, (a,b) = plt.subplots(2,1,figsize=(11,6.9),sharex=True,height_ratios=[2.5,1])
    fig.subplots_adjust(left=.095,right=.865,top=.80,bottom=.15,hspace=.35)
    fig.text(.04,.925,"E39    /    Six dates de décision changent les achats",fontsize=18,
             color=ink,weight="bold")
    fig.text(.04,.865,"Portefeuilles simulés   •   100 000 $ au départ en 2021   •   Frais de 0,08 % par côté",
             color=gray,fontsize=11)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,labelcolor=gray,pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#e5edf1")
        ax.set_xlim(nav.index[0],nav.index[-1])
        ax.axvspan(pd.Timestamp("2024-11-27"),pd.Timestamp("2025-04-04"),color="#f5e6d5",lw=0)
    for key,label,color in [("divergence","Divergence sur 5 séances",teal),("B29","B29",ink),
                            ("divergence10","Divergence sur 10 séances",amber)]:
        curve = nav[key+"_8"]/1000
        a.plot(nav.index,curve,lw=1.6,color=color,label=label)
        a.text(1.015,curve.iloc[-1],f"{curve.iloc[-1]*1000:,.0f} $".replace(","," "),
               color=color,transform=a.get_yaxis_transform(),va="center",weight="bold")
    a.legend(loc="upper left",frameon=False,labelcolor="linecolor",fontsize=10)
    a.set_title("Capital en milliers de dollars",color=ink,loc="left",fontsize=10)
    gap = nav.divergence_8/nav.B29_8-1
    b.fill_between(nav.index,0,gap,color=teal,alpha=.72)
    b.axhline(0,color=gray,lw=.8)
    b.set_title("Écart de capital du portefeuille à 5 séances par rapport à B29",loc="left",color=ink,fontsize=10)
    b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ticks = [nav.index[0], *[pd.Timestamp(y,1,1) for y in range(2023,2027)],nav.index[-1]]
    b.set_xticks(ticks,["2022","2023","2024","2025","2026","1 oct. 2026"])
    fig.text(.04,.045,"La zone beige couvre la baisse du 27 novembre 2024 au 4 avril 2025. Les deux règles de divergence laissent alors les comptes en perte.",
             color=gray,fontsize=9.4)
    fig.savefig(DOC/"e39.png",dpi=135)
    plt.close(fig)


def review():
    seal()
    for path,sha in json.loads((OUT/"replay.json").read_bytes()).items():
        if digest(Path(path)) != sha:
            raise ValueError(f"Different source {path}")
    scores = pd.read_csv(DOC/"choices.csv",parse_dates=["date"],float_precision="round_trip")
    pd.testing.assert_frame_equal(scores,votes(scores))
    ref = pd.read_csv(REF,index_col=0,parse_dates=True)
    nav = pd.read_csv(OUT/"equity.csv",index_col=0,parse_dates=True)
    if not nav.index.equals(ref.index):
        raise ValueError("Calendar mismatch")
    runs = pd.read_csv(DOC/"portfolios.csv")
    orders = pd.read_csv(OUT/"orders.csv")
    matched = pd.DataFrame(match(orders,runs))
    matched.to_csv(DOC/"overlap.csv",index=False)
    for r in runs.itertuples():
        curve = nav[f"{r.arm}_{r.bp}"]
        np.testing.assert_allclose([r.initial,r.end,r.close_dd,r.mean_bp],[curve.iloc[0],curve.iloc[-1],
            (curve/curve.cummax()-1).min(),curve.pct_change(fill_method=None).mean()*10000])
        if r.arm=="B29":
            np.testing.assert_allclose(curve,ref[f"B29_{r.bp}"],atol=1e-6,rtol=0)
        else:
            assert r.blocked==masks(scores,r.arm)[1].sum()
    labels = pd.read_parquet(CANDIDATES,columns=[*IDS,"net","available"])
    p = scores.merge(labels,on=IDS,how="left",validate="1:1")
    valid = p.net.notna()
    if not np.array_equal(nav.index.get_indexer(p.date[valid])+11,nav.index.get_indexer(p.available[valid])):
        raise ValueError("Maturity")
    days = nav.index[:-1]
    p["first60"] = p.date.map(pd.Series(days,index=days).groupby(days.year).cumcount()).lt(60)
    daily, stats = basket_stats(p,days)
    daily.to_csv(DOC/"daily.csv",index_label="date")
    stats.to_csv(DOC/"baskets.csv",index=False)
    returns = nav.pct_change(fill_method=None).iloc[1:]
    annual = (returns+1).groupby(returns.index.year).prod()-1
    annual.to_csv(DOC/"annual.csv",index_label="year")
    samples = []
    for bp in (8,18):
        gaps = pd.DataFrame({k:returns[f"{k}_{bp}"]-returns[f"B29_{bp}"] for k in ARMS})
        samples.extend(bootstrap(gaps,n).assign(bp=bp) for n in (10,20,40))
    tests = pd.concat(samples)
    tests.to_csv(DOC/"tests.csv",index=False)
    criteria = decision(runs,matched,tests,annual)
    chart(nav)
    print(criteria)
    files = [*sorted(Path("scripts/research").glob("us_e39_*.py")), DOC/"protocole.md", DOC/"diagnostic.md",
             DOC/"e39.png", *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv"))]
    result = dict(eligibility={k:all(v.values()) for k,v in criteria.items()},criteria=criteria,
                  sessions=len(days),signals=len(p),hashes={f.as_posix():digest(f) for f in files})
    (DOC/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    review()
