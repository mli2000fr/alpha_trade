"""Audit E36. Labels, intervals and trade diagnostics stay outside portfolio decisions."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research import us_e36_competence as e
from scripts.research.us_e35_review import drawdowns, early
from scripts.research.us_e36_competence import DOC, OUT, SKILL, digest


def metrics(x):
    z = pd.DataFrame(index=x.index)
    for k in ("edge", "net", "spread"):
        v = x[k+"10"]
        z[k] = v.lt(0).astype(float).where(v.notna())
    z["both"] = z.edge*z.net
    return z


def summary(x, name):
    z = metrics(x)
    return dict(group=name, sessions=len(x), days_with_orders=x.proposals.gt(0).sum(),
                proposals=x.proposals.sum(), valid=z.edge.count(), lagged=z.edge.sum(),
                loss_count=z.net.sum(), lag_rate=z.edge.mean(), loss_rate=z.net.mean(),
                inverted=z.spread.mean(), both=z.both.mean(), edge=x.edge10.mean(),
                net=x.net10.mean(), account=x.account20.mean())


def segments(a):
    for col in [*e.ARMS, "suspended"]:
        yield summary(a[a[col]], col)
    yield summary(a[~a.E36], "outside")
    yield summary(a[~a.background], "ordinary")
    for col in ("E36", "suspended"):
        yield summary(a[a[col] & a.proposals.gt(0)], col+"_orders")
        yield summary(a[a[col] & ~a[col].shift(1, fill_value=False)], col+"_starts")


def bootstrap(x, nav, block, draws=5000):
    # All rows in a block are kept together, including missing targets.
    n = len(x)
    rng = np.random.default_rng(36036+block)
    starts = rng.integers(n, size=(draws, (n+block-1)//block))
    idx = ((starts[:, :, None]+np.arange(block)) % n).reshape(draws, -1)[:, :n].astype(np.int32)

    def interval(name, v, paired=None):
        def calc(s):
            arr = s.to_numpy()[idx]
            count = np.isfinite(arr).sum(axis=1)
            return np.nansum(arr, axis=1)/np.where(count > 0, count, np.nan)
        sample, estimate = calc(v), v.mean()
        if paired is not None:
            sample -= calc(paired)
            estimate -= paired.mean()
        low, high = np.nanquantile(sample, [.025, .975])
        return dict(block=block, metric=name, estimate=estimate, low=low, high=high,
                    draws=np.isfinite(sample).sum())

    for k, y in metrics(x).items():
        yield interval(k, y.where(x.E36), y.where(~x.E36))
    for bp in e.base.FEES:
        r = nav[[f"E26_E36_{bp}", f"E26_reference_{bp}"]].pct_change(fill_method=None).iloc[1:]
        yield interval(f"daily_bp_{bp}", (r.iloc[:, 0]-r.iloc[:, 1])*10000)


def decision(x, intervals, runs, rotations):
    checks = {"early": bool(early(x.E36, e.HIGH).any()),
              "predictive": bool(intervals.set_index(["metric", "block"]).loc[("edge", 40), "low"] > 0)}
    controls = []
    for bp in e.base.FEES:
        table = runs[(runs.parent == "E26") & (runs.bp == bp)].set_index("arm")
        r, b = table.loc["E36"], table.loc["reference"]
        sample = rotations[rotations.bp == bp]
        q95 = sample.end.quantile(.95)
        controls.append(dict(bp=bp, median=sample.end.median(), q95=q95, lower=(sample.end < r.end).sum(),
                             n=len(sample), median_proposals=sample.proposals.median()))
        for key, value in dict(capital=r.end > b.end, risk_reduction=r.intraday_dd > b.intraday_dd,
                               stress=r.stress > b.stress, placebo=r.end > q95,
                               rebound=r.rebound > b.rebound-.01).items():
            checks[f"{key}_{bp}"] = bool(value)
    return checks, pd.DataFrame(controls)


def trades(a, pool, nav):
    # Extra matched-account diagnostic, with the original pilot and independent cash balances.
    books, days, _ = e.prev.prepare(a, pool, pd.read_parquet(e.e35.old.SIGNALS))
    guides = e.base.plan(pool, pool.E26, len(days))
    results = []
    for bp in e.base.FEES:
        m = pool[["date", "symbol"]].join(a[["E36", "suspended"]], on="date")
        m["entry"] = nav.index[1:].take(pool.j).strftime("%Y-%m-%d")
        for arm in ("reference", "E36"):
            f = np.where(a.E36 & (arm == "E36"), .5, 1.)
            r, values, events = e.base.follow(days, guides, books[100000, bp], bp, arm, f, 0)
            np.testing.assert_allclose(values, nav[f"E26_{arm}_{bp}"].iloc[1:], atol=1e-6, rtol=0)
            g = pd.DataFrame(events)
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl"]]
            t = buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1")
            t["large"] = t.pnl.ge(.15*t.qty*t.price)
            assert t.large.sum() == r["large"] and t.pnl.count() == r["closed"] and len(t) == r["buys"]
            cols = {k: arm+"_"+k for k in ("qty", "price", "pnl", "large")}
            m = m.merge(t.rename(columns=cols), on=["entry", "symbol"], how="left", validate="1:1")
            assert m[arm+"_qty"].count() == r["buys"]
        results.append(m.assign(bp=bp))
    return pd.concat(results, ignore_index=True)


def periods(x, raw, nav):
    joined = x.join(raw)
    for period, group in [(x.index.year, "year"), (x.index.to_period("M"), "month")]:
        for label, z in joined.groupby(period):
            i = nav.index.get_indexer(z.index)
            perf = nav.iloc[i[-1]+1]/nav.iloc[i[0]]-1
            yield dict(period=group, label=label, sessions=len(z), alerts=z.E36.sum(),
                       suspended=z.suspended.sum(), proposals=z.proposals[z.E36].sum(),
                       flags35=z.E35.sum(), net=z.basket.mean(), votes=z.votes.mean(),
                       baseline=perf.E26_reference_8, protected=perf.E26_E36_8,
                       **{k:z[k].mean() for k in SKILL},
                       **{"vote_"+k:z["vote_"+k].sum() for k in SKILL})


def chart(x, nav):
    ink, gray, teal, red = "#102f46", "#53677a", "#04796a", "#bf472f"
    v = x.loc["2024-11":"2025-04"]
    dates = v.index
    t = np.arange(len(v))
    fig, (ax, flags, buys) = plt.subplots(3, 1, figsize=(11, 6.7), sharex=True, height_ratios=[2.5, 1.15, 1.1])
    fig.subplots_adjust(left=.095, right=.965, top=.80, bottom=.155, hspace=.40)
    fig.text(.04,.925,"E36    /    La baisse est déjà engagée le 9 décembre", fontsize=18,
             color=ink, weight="bold")
    fig.text(.04,.87,"Variation depuis la clôture du 27 novembre 2024   •   Frais de 0,08 % par côté",
             color=gray, fontsize=11)
    for axis in (ax, flags, buys):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, labelcolor=gray, pad=6)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#e5edf1")
        axis.set_xlim(-1, len(t))
    for label, key, color in [("E26","reference",ink), ("E26 avec E36","E36",teal)]:
        curve = nav[f"E26_{key}_8"]
        ax.plot(t, curve.loc[dates]/curve[e.HIGH]-1, color=color, lw=2.1, label=label)
    ax.legend(loc="lower left", ncol=1, frameon=True, framealpha=1, edgecolor="white", labelcolor="linecolor")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_ylim(-.22,.025)
    for date, label, y in [("2024-12-09","9 déc.   E36",.01), ("2025-02-28","28 fév.   E35",.01)]:
        j = dates.get_loc(date)
        ax.axvline(j, color=red, lw=1.1, ls="--")
        ax.text(j+1, y, label, color=red, fontsize=10, weight="bold")
    flags.bar(t, v.votes, color=np.select([v.E36,v.suspended], [red,teal], default="#b7c8d3"), width=.83)
    flags.set_yticks([0,2,4])
    flags.set_title("Indicateurs dégradés sur quatre    /    Rouge = alerte active     Vert = réduction suspendue",
                    loc="left", fontsize=10, color=ink)
    buys.bar(t,v.proposals,color=np.where(v.E36,red,"#b7c8d3"),width=.83)
    buys.set_title("Achats proposés par le pilote    /    En rouge, les montants à réduire",loc="left",
                   fontsize=10,color=ink)
    buys.set_yticks(range(0, int(v.proposals.max())+1, 2))
    buys.set_xticks(t[~dates.to_period("M").duplicated()], ["Nov. 2024","Déc.","Janv. 2025","Févr.","Mars","Avril"])
    fig.text(.04,.05,"Dates des premières alertes après le sommet. Décision à la clôture pour l’ouverture suivante.",
             color=gray, fontsize=10)
    fig.savefig(DOC / "e36.png", dpi=135)
    plt.close(fig)


def review():
    e.seal()
    ref, a, pool, raw, daily = e.inputs()
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    runs = pd.read_csv(DOC / "portfolios.csv")
    rotations = pd.read_csv(DOC / "rotations.csv")
    pd.testing.assert_frame_equal(a, pd.read_csv(DOC / "signals.csv", index_col=0,
                                               parse_dates=["date", "last_cohort"]))
    targets = e.outcomes(daily, raw, ref.E26_100000_8)
    pd.testing.assert_frame_equal(targets, pd.read_csv(DOC / "outcomes.csv", index_col=0,
                                                     parse_dates=["date", "known"]))
    x = a.join(targets)
    assert len(x) == 1190 and len(pool) == 860 and nav.index.equals(ref.index)
    assert rotations.groupby("bp")["shift"].nunique().tolist() == [199, 199]
    for r in runs.itertuples():
        curve = nav[f"{r.parent}_{r.arm}_{r.bp}"]
        np.testing.assert_allclose([r.initial, r.end, r.stress, r.close_dd, r.decline, r.rebound], [
            curve.iloc[0], curve.iloc[-1], curve[e.e35.LOW]/curve[e.e35.PEAK]-1,
            (curve/curve.cummax()-1).min(), curve[e.TROUGH]/curve[e.HIGH]-1, curve[e.END]/curve[e.TROUGH]-1])
        if r.arm == "reference":
            np.testing.assert_allclose(curve, ref[f"{r.parent}_100000_{r.bp}"], atol=1e-6, rtol=0)
        else:
            assert r.proposals == x.proposals[x[r.arm]].sum()
    pd.DataFrame(segments(x)).to_csv(DOC / "detection.csv", index=False)
    pd.DataFrame(periods(x, raw, nav)).to_csv(DOC / "periods.csv", index=False)
    pd.DataFrame(drawdowns(nav.E26_reference_8, a.E36)).to_csv(DOC / "drawdowns.csv", index=False)
    intervals = pd.DataFrame(row for b in (20, 40, 60) for row in bootstrap(x, nav, b))
    intervals.to_csv(DOC / "intervals.csv", index=False)
    checks, controls = decision(x, intervals, runs, rotations)
    controls.to_csv(DOC / "controls.csv", index=False)
    chart(x, nav)
    trades(a, pool, nav).to_csv(DOC / "trades.csv", index=False)
    files = [*sorted(Path("scripts/research").glob("us_e36_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e36.png"]
    result = dict(eligible=all(checks.values()), criteria=checks, sessions=len(a), proposals=len(pool),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    review()
