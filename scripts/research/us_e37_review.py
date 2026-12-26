"""Evaluate the frozen daily selection and separate portfolio priority experiments."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e37_replay import ARMS, DOC, OUT, IDS, RULES, PRIORITIES, e36, select, digest, seal
from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e37_scores import CANDIDATES


def daily_stats(p, dates):
    g = p.groupby("date")
    d = pd.DataFrame(index=dates)
    d["k"] = g.selected.sum().reindex(dates, fill_value=0)
    d["eligible"] = g.size().reindex(dates, fill_value=0)
    d["ready"] = g.ready.sum().reindex(dates, fill_value=0)
    d["documented"] = (p.ready & p.selected).groupby(p.date).sum().reindex(dates, fill_value=0)
    d["complete"] = d.k.gt(0) & g.net.count().reindex(dates).eq(d.eligible)
    d["common"] = d.k.gt(0)
    for name in RULES:
        z = p[p["pick_"+name]]
        group = z.groupby("date")
        valid = group.net.count().reindex(dates).eq(d.k) & d.k.gt(0)
        if name in ["B29", *ARMS]:
            d["common"] &= valid
        d[name] = group.net.mean().reindex(dates).where(valid)
        d[name+"_changed"] = (~z.selected).groupby(z.date).sum().reindex(dates, fill_value=0)
        d[name+"_wins"] = z.net.gt(0).groupby(z.date).sum()
        d[name+"_large"] = z.net.ge(.15).groupby(z.date).sum()
        d[name+"_kept"] = (z.net.ge(.15) & z.selected).groupby(z.date).sum()
    return d


def baskets(d):
    for name in RULES:
        common = d.common & d[name].notna()
        groups = {"common": common, "complete":d.complete, "changed":common & d[name+"_changed"].gt(0)}
        groups.update({str(y):common & (d.index.year == y) for y in d.index.year.unique()})
        groups.update({str(m):common & (d.index.to_period("M") == m) for m in pd.period_range("2024-11", "2025-04", freq="M")})
        for label, mask in groups.items():
            x = d[mask]
            n = x.k.sum()
            if not n:
                continue
            def high(v):
                return (1+v)*(1+.0008)/(1-.0008)*(1-.0018)/(1+.0018)-1
            yield dict(arm=name, scope=label, sessions=len(x), picks=n,
                       changed=x[name+"_changed"].sum(), changed_days=x[name+"_changed"].gt(0).sum(),
                       net=x[name].mean(), ref=x.B29.mean(), delta=(x[name]-x.B29).mean(),
                       net18=high(x[name]).mean(), delta18=(high(x[name])-high(x.B29)).mean(),
                       wins=x[name+"_wins"].sum()/n, large=x[name+"_large"].sum(),
                       ref_large=x.B29_large.sum(), kept=x[name+"_kept"].sum())


def test_blocks(d, paths):
    gaps = d[ARMS].sub(d.B29, axis=0).where(d.common, axis=0)
    yield from (bootstrap(gaps, b).assign(family="basket") for b in [10, 20, 40])
    for bp in (8,18):
        rets = paths[[f"{name}_{bp}" for name in ["B29", *ARMS]]].pct_change(fill_method=None).iloc[1:]
        gap = rets.iloc[:, 1:].sub(rets.iloc[:, 0], axis=0)
        gap.columns = ARMS
        yield from (bootstrap(gap, b).assign(family=f"priority_{bp}") for b in [10, 20, 40])


def checks(summary, runs, tests):
    passed = tests[tests.block.eq(20) & tests.arm.eq("blend")].set_index("family").passed
    b = summary[summary.arm == "blend"].set_index("scope")
    row = b.loc["common"]
    checks = {"selection":dict(positive=bool(row.delta > 0 and row.delta18 > 0),
                               years=bool(b.loc[[str(i) for i in range(2022,2027)]].delta.gt(0).sum() >= 3),
                               large=bool(row.large >= row.ref_large), statistical=bool(passed.basket)),
              "priority":dict(statistical=bool(passed.priority_8))}
    for bp in (8,18):
        t = runs[runs.bp == bp].set_index("arm")
        checks["priority"][f"capital_{bp}"] = bool(t.at["blend","end"] > t.loc[["raw","B29"],"end"].max())
        checks["priority"][f"dd_{bp}"] = bool(t.at["blend","intraday_dd"] >= t.at["B29","intraday_dd"])
    return checks


def matched(orders, runs):
    for bp in (8,18):
        by_arm = {}
        for arm in PRIORITIES:
            g = orders[orders.arm.eq(arm) & orders.bp.eq(bp)]
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day":"entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl"]]
            t = buys.merge(sales, on=["entry","symbol"], how="left", validate="1:1").set_index(["entry","symbol"])
            t["large"] = t.pnl.ge(.15*t.qty*t.price)
            assert t.large.sum() == runs.loc[(runs.arm==arm) & (runs.bp==bp),"large"].item()
            by_arm[arm] = t
        ref = by_arm["B29"]
        for arm, t in by_arm.items():
            overlap = t.index.isin(ref.index)
            yield dict(arm=arm, bp=bp, buys=len(t), same=overlap.sum(), large=t.large.sum(),
                       kept=t.large[t.index.isin(ref[ref.large].index)].sum(),
                       pnl_new=t.pnl[~overlap].sum(), pnl_missed=ref.pnl[~ref.index.isin(t.index)].sum())


def chart(paths):
    ink, gray, teal, amber = "#112f48", "#536b7d", "#007666", "#b65127"
    fig, (ax, gap) = plt.subplots(2, 1, figsize=(11, 6.9), sharex=True, height_ratios=[2.5, 1])
    fig.subplots_adjust(left=.095, right=.865, top=.80, bottom=.15, hspace=.30)
    fig.text(.04,.925,"E37    /    À quels titres donner la priorité d’achat ?", fontsize=18,
             color=ink, weight="bold")
    fig.text(.04,.866,"Même sélection LONG de B29   •   100 000 $ au départ en 2021   •   Frais de 0,08 % par côté",
             color=gray, fontsize=11)
    for axis in (ax, gap):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, labelcolor=gray, pad=6)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#e5edf1")
        axis.set_xlim(paths.index[0], paths.index[-1])
        axis.axvspan(pd.Timestamp(e36.HIGH),pd.Timestamp(e36.TROUGH),color="#f8e9d8",lw=0)
    for name, label, color in [("rarity","Rareté seule",teal),("B29","B29",ink),("blend","Score + rareté",amber)]:
        s = paths[name+"_8"]/1000
        ax.plot(paths.index, s, lw=1.6, color=color, label=label)
        ax.text(1.015, s.iloc[-1], f"{s.iloc[-1]*1000:,.0f} $".replace(","," "),
                color=color, transform=ax.get_yaxis_transform(), va="center", weight="bold")
    ax.legend(loc="upper left", frameon=False, labelcolor="linecolor", ncol=3, fontsize=10)
    ax.set_title("Capital simulé en milliers de dollars", color=ink, loc="left", fontsize=10)
    diff = paths.rarity_8/paths.B29_8-1
    gap.fill_between(paths.index, diff, 0, where=diff.ge(0), interpolate=True, color=teal)
    gap.fill_between(paths.index, diff, 0, where=diff.lt(0), interpolate=True, color=amber)
    gap.axhline(0,color=gray,lw=.8)
    gap.set_title("Avance ou retard du portefeuille « rareté seule » par rapport à B29", loc="left",color=ink,fontsize=10)
    gap.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ticks = [paths.index[0], *[pd.Timestamp(y,1,1) for y in range(2023,2027)], paths.index[-1]]
    gap.set_xticks(ticks, ["2022","2023","2024","2025","2026","1 oct. 2026"])
    fig.text(.04,.045,"La zone beige couvre la baisse étudiée du 27 novembre 2024 au 4 avril 2025. Capital commun au 3 janvier 2022 de 93 717 $.",
             color=gray,fontsize=9.6)
    fig.savefig(DOC / "e37.png", dpi=135)
    plt.close(fig)


def review():
    seal()
    for path, sha in json.loads((OUT / "replay.json").read_bytes()).items():
        if digest(Path(path)) != sha:
            raise ValueError(f"Different source {path}")
    scores = pd.read_parquet(OUT / "features.parquet")
    choices = select(scores).reset_index(drop=True)
    frozen = pd.read_csv(DOC / "choices.csv", parse_dates=["date","cal_end"], float_precision="round_trip")
    pd.testing.assert_frame_equal(choices, frozen, check_dtype=False, check_exact=True)
    paths = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    returns = pd.read_parquet(CANDIDATES, columns=[*IDS,"net","available"])
    p = choices.merge(returns, on=IDS, how="left", validate="1:1")
    valid = p.net.notna()
    if not np.array_equal(paths.index.get_indexer(p.date[valid])+11, paths.index.get_indexer(p.available[valid])):
        raise ValueError("Wrong evaluation dates")
    d = daily_stats(p, paths.index[:-1])
    baseline = pd.read_csv(e36.DOC / "outcomes.csv", index_col=0, parse_dates=True)
    np.testing.assert_allclose(d.B29, baseline.basket, atol=1e-12)
    np.testing.assert_array_equal(d.k, baseline.k)
    d.to_csv(DOC / "daily.csv", index_label="date")
    summary = pd.DataFrame(baskets(d))
    summary.to_csv(DOC / "baskets.csv", index=False)
    tests = pd.concat(test_blocks(d, paths))
    tests.to_csv(DOC / "tests.csv", index=False)
    runs = pd.read_csv(DOC / "portfolios.csv")
    orders = pd.read_csv(OUT / "orders.csv")
    pd.DataFrame(matched(orders, runs)).to_csv(DOC / "overlap.csv", index=False)
    annual = paths.pct_change(fill_method=None).iloc[1:].add(1)
    annual.groupby(annual.index.year).prod().sub(1).to_csv(DOC / "annual.csv", index_label="year")
    criteria = checks(summary, runs, tests)
    chart(paths)
    print(criteria, flush=True)
    files = [*sorted(Path("scripts/research").glob("us_e37_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             DOC / "e37.png", *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv"))]
    result = dict(eligibility={k:all(v.values()) for k,v in criteria.items()}, criteria=criteria,
                  sessions=len(d), scores=len(scores), selected=int(p.selected.sum()),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
