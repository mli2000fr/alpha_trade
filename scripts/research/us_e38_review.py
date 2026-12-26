"""Paired attribution and out-of-sample diagnostics for E38, computed after picks."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e38_transition import CANDIDATES, DOC, OUT, REF, IDS, RAW, PCT, digest, seal
from scripts.research.us_e38_replay import SCORES, PERCENTILES, select, e36
from scripts.research.us_e7_report import bootstrap


def paired(p):
    """Same title/date population; pick extremes before checking outcome availability."""
    x = p[p.old.notna()].copy()
    x["y"] = x.net.gt(0).astype(float).where(x.net.notna())
    counts = x.groupby("date").size()
    d = pd.DataFrame(dict(pairs=counts))
    for k in ("current", "old", "usual"):
        r = x.sort_values(["date",k,"oracle_rank","symbol"], ascending=[True,False,True,True])
        pos = r.groupby("date").cumcount()
        n = r.date.map(counts)
        for label, valid in [("top",pos.lt(10)), ("bottom",pos.ge(n-10))]:
            z = r[(n >= 20) & valid]
            g = z.groupby("date").net
            d[k+"_"+label] = g.mean().where(g.count().eq(10))
            if label == "top":
                x[k+"_top"] = x.index.isin(z.index)
        d[k+"_spread"] = d[k+"_top"]-d[k+"_bottom"]
        d[k+"_brier"] = (x[k]-x.y).pow(2).groupby(x.date).mean()
        d[k+"_positive"] = x[k].gt(.5).groupby(x.date).sum()
    for k in ("old","usual"):
        d[k+"_overlap"] = (x.current_top & x[k+"_top"]).groupby(x.date).sum()
        d[k+"_disagree"] = (x.current.gt(.5) != x[k].gt(.5)).groupby(x.date).sum()
        d[k+"_gap"] = (x.current-x[k]).abs().groupby(x.date).mean()
        for label, cond in [("new_only", x.current.gt(.5) & x[k].le(.5)),
                            ("old_only", x.current.le(.5) & x[k].gt(.5)),
                            ("both", x.current.gt(.5) & x[k].gt(.5))]:
            g = x[cond].groupby("date").net
            d[k+"_"+label+"_n"] = g.count().reindex(d.index, fill_value=0)
            d[k+"_"+label+"_sum"] = g.sum().reindex(d.index, fill_value=0)
    d["complete"] = d[["current_spread","old_spread","usual_spread"]].notna().all(axis=1)
    return d


def periods(d, length):
    window = d.session.le(length)
    yield f"first{length}", d[window]
    for year in range(2022,2027):
        yield f"{year}_{length}", d[window & (d.index.year == year)]
    for month in [1,2,3]:
        yield f"2025-{month:02}", d[(d.index.year==2025) & (d.index.month==month)]


def diagnostic(d):
    for length in (20,40,60):
        for label,z in periods(d, length):
            if "-" in label and length!=60:
                continue
            valid = z[z.complete]
            stats = dict(scope=label, sessions=len(z), complete=len(valid), coverage=z.pairs.sum()/z.candidates.sum(),
                         pairs=z.pairs.sum(), selections=z.k.sum(), covered=z.covered.sum(),
                         ready=z.ready.sum(), inherited=z.inherited.sum(), oracle=z.oracle.mean(), basket=z.basket.mean())
            for k in ("current","old","usual"):
                for col in ("top","bottom","spread","brier"):
                    stats[k+"_"+col] = valid[k+"_"+col].mean()
                stats[k+"_positive"] = z[k+"_positive"].sum()/stats["pairs"]
            for k in ("old","usual"):
                stats[k+"_overlap"] = valid[k+"_overlap"].mean()
                stats[k+"_disagree"] = z[k+"_disagree"].sum()/stats["pairs"]
                stats[k+"_gap"] = z[k+"_gap"].mean()
                for kind in ("new_only","old_only","both"):
                    key = k+"_"+kind
                    count = z[key+"_n"].sum()
                    stats[key+"_n"] = count
                    stats[key] = z[key+"_sum"].sum()/count if count else np.nan
            yield stats


def evaluate(p, d):
    pieces = {}
    for family, arms, prefix in [("raw",SCORES,"pick_"), ("pct",PERCENTILES,"pick_"),
                                  ("screen",SCORES,"screen_")]:
        ref = p[p[prefix+arms[0]]].index
        for arm in arms:
            flag = p[prefix+arm]
            part = p[flag]
            g = part.groupby("date").net
            q = pd.DataFrame(index=d.index)
            q["n"] = g.size().reindex(d.index, fill_value=0)
            q["net"] = g.mean().where(g.count().eq(g.size()))
            q["large"] = part.net.ge(.15).groupby(part.date).sum()
            q["replaced"] = (~part.index.to_series().isin(ref)).groupby(part.date).sum().reindex(d.index, fill_value=0)
            pieces[family,arm] = q
    return pieces


def summaries(frames, d):
    rows, diffs = [], {}
    for family, arms, length in [("raw",SCORES,40), ("pct",PERCENTILES,60), ("screen",SCORES,40)]:
        base = frames[family,arms[0]]
        common = pd.concat([frames[family,arm].net for arm in arms],axis=1).notna().all(axis=1)
        if family != "screen":
            diffs[family] = pd.DataFrame({arm:(frames[family,arm].net-base.net).where(
                d.session.le(length)&common) for arm in arms[-3:]})
        for label, sub in periods(d, length):
            for name in arms:
                v = frames[family,name].loc[sub.index]
                z = v[common.reindex(v.index)]
                ref = base.loc[z.index]
                rows.append(dict(family=family, scope=label, arm=name, dates=len(v), valid=len(z),
                                 proposed=v.n.sum(), evaluated=z.n.sum(), replacements=z.replaced.sum(),
                                 net=z.net.mean(), delta=(z.net-ref.net).mean(), large=z.large.sum()))
    return pd.DataFrame(rows), diffs


def inference(paths, diffs):
    for bp in (8,18):
        changes = paths.pct_change(fill_method=None).iloc[1:]
        for family, arms, ref in [("raw",RAW,"current"), ("pct",PCT,"rarity")]:
            diffs[f"{family}_{bp}"] = pd.DataFrame({
                arm:changes[f"{arm}_{bp}"]-changes[f"{ref}_{bp}"] for arm in arms})
    return pd.concat([bootstrap(v, b).assign(family=k) for k,v in diffs.items() for b in (10,20,40)])


def checks(baskets, tests, runs):
    stat = tests[tests.block.eq(20)].set_index(["family","arm"]).passed
    results = {}
    for family, name, ref, length in [("raw","mix20","current",40), ("pct","bridge20","rarity",60)]:
        z = baskets[(baskets.family==family)&(baskets.arm==name)&baskets.scope.str.endswith(f"_{length}")]
        c = dict(years=bool(z.delta.gt(0).sum()>=3), selection=bool(stat[family,name]),
                 priority=bool(stat[family+"_8",name]))
        for bp in (8,18):
            r = runs[runs.bp==bp].set_index("arm")
            c[f"capital_{bp}"] = bool(r.at[name,"end"] > r.loc[[ref,"B29"],"end"].max())
            c[f"risk_{bp}"] = bool(r.at[name,"intraday_dd"] >= r.at["B29","intraday_dd"])
            if bp==8:
                c["winners"] = bool(r.at[name,"large"]>=r.at["B29","large"])
        results[family] = c
    return results

def chart():
    z = pd.read_csv(DOC/"diagnostic.csv").set_index("scope").loc[["2025-01","2025-02","2025-03"]]
    baskets = pd.read_csv(DOC/"baskets.csv")
    samples = baskets[(baskets.family=="raw") & (baskets.arm=="mix40") & baskets.scope.str.endswith("_40")]
    ink, gray, teal, amber = "#102f46", "#536b7d", "#007666", "#b65127"
    fig, (a,b) = plt.subplots(1,2,figsize=(11.6,5.9))
    fig.subplots_adjust(left=.085,right=.97,top=.69,bottom=.22,wspace=.31)
    fig.text(.04,.90,"E38    /    Le changement de modèle explique-t-il la baisse ?",fontsize=17,
             weight="bold",color=ink)
    fig.text(.04,.826,"Sélections LONG après Oracle   •   Gains nets à dix séances   •   Frais de 0,08 % par côté",
             fontsize=11,color=gray)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,labelcolor=gray,pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#e5edf1")
        ax.axhline(0,color=gray,lw=.9)
    a.set_title("Dix meilleurs scores moins les dix derniers",loc="left",color=ink,weight="bold",fontsize=10,pad=14)
    for i,(key,label,color) in enumerate([("old","Dernière version 2024",amber),("current","Version 2025",teal)]):
        a.bar(np.arange(3)+.19*(2*i-1),z[key+"_spread"]*100,width=.36,label=label,color=color)
    a.set_xticks(range(3),["Janvier","Février","Mars"])
    a.set_ylim(-3.3,2.)
    a.legend(frameon=False,fontsize=9,loc="lower right",labelcolor="linecolor")
    b.set_title("Transition sur 40 séances moins B29",loc="left",color=ink,weight="bold",fontsize=10,pad=14)
    v = samples.delta.to_numpy()*100
    b.bar(np.arange(5),v,color=np.where(v>=0,teal,amber),width=.62)
    b.set_xticks(range(5),samples.scope.str[:4])
    b.set_ylim(-.65,1.1)
    for i,val in enumerate(v):
        b.text(i,val+(.05 if val>=0 else -.05),f"{val:+.2f}".replace(".",","),ha="center",
               va="bottom" if val>=0 else "top",color=ink,fontsize=10)
    fig.text(.04,.09,"Écarts en points de pourcentage. À gauche, mêmes candidats pour les deux versions à chaque séance de 2025.",
             color=gray,fontsize=9.5)
    fig.text(.04,.046,"À droite, variation du rendement moyen des paniers à taille fixe pendant les 40 premières séances de chaque année.",
             color=gray,fontsize=9.5)
    fig.savefig(DOC/"e38.png",dpi=135)
    plt.close(fig)


def review():
    seal()
    for path, sha in json.loads((OUT/"replay.json").read_bytes()).items():
        if digest(Path(path)) != sha:
            raise ValueError(f"Different source {path}")
    scores = pd.read_parquet(OUT / "scores.parquet")
    choices, screen = select(scores)
    pd.testing.assert_frame_equal(screen,pd.read_parquet(OUT/"screen.parquet"))
    paths = pd.read_csv(OUT / "equity.csv",index_col=0,parse_dates=True)
    ref = pd.read_csv(REF,index_col=0,parse_dates=True)
    assert paths.index.equals(ref.index)
    runs = pd.read_csv(DOC/"portfolios.csv")
    for row in runs.itertuples():
        name = f"{row.arm}_{row.bp}"
        v = paths[name]
        np.testing.assert_allclose([row.initial,row.end,row.close_dd],[v.iloc[0],v.iloc[-1],(v/v.cummax()-1).min()])
        if row.arm in ("B29","rarity"):
            np.testing.assert_allclose(v,ref[name],atol=1e-6,rtol=0)
    p = scores.join(screen.filter(regex="^screen_")).join(choices.filter(regex="^pick_"))
    for col in p.filter(regex="^pick_"):
        p[col] = p[col].eq(True)
    returns = pd.read_parquet(CANDIDATES,columns=[*IDS,"net","available"])
    p = p.merge(returns,on=IDS,how="left",validate="1:1")
    ok = p.net.notna()
    if not np.array_equal(paths.index.get_indexer(p.date[ok])+11, paths.index.get_indexer(p.available[ok])):
        raise ValueError("Wrong maturities")
    base = pd.read_csv(e36.DAILY,index_col="date",parse_dates=True,usecols=["date","oracle","basket","k"])
    d = base.loc[paths.index[:-1]].copy()
    d["session"] = p.groupby("date").session.first()
    d["candidates"] = p.groupby("date").size()
    chosen = p[p.selected]
    np.testing.assert_array_equal(chosen.groupby("date").size().reindex(d.index,fill_value=0),d.k)
    for col, field in [("covered","old"),("ready","rarity"),("inherited","bridge20")]:
        d[col] = chosen.groupby("date")[field].count().reindex(d.index,fill_value=0)
    pairs = d[d.session.le(60)].join(paired(p))
    assert pairs.complete.notna().all()
    pairs.to_csv(DOC/"paired_daily.csv",index_label="date")
    pd.DataFrame(diagnostic(pairs)).to_csv(DOC/"diagnostic.csv",index=False)
    frames = evaluate(p,d)
    np.testing.assert_allclose(frames["raw","current"].net,d.basket,atol=1e-12)
    baskets, diffs = summaries(frames,d)
    baskets.to_csv(DOC/"baskets.csv",index=False)
    tests = inference(paths,diffs)
    assert tests.step_lower.notna().all()
    tests.to_csv(DOC/"tests.csv",index=False)
    criteria = checks(baskets,tests,runs)
    chart()
    print(criteria)
    files = [*sorted(Path("scripts/research").glob("us_e38_*.py")), DOC/"protocole.md",
             DOC/"diagnostic.md", DOC/"e38.png", *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv"))]
    result = dict(eligibility={k:all(v.values()) for k,v in criteria.items()},criteria=criteria,
                  pairs=int(pairs.pairs.sum()),sessions=len(d),hashes={p.as_posix():digest(p) for p in files})
    (DOC/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__ == "__main__":
    review()
