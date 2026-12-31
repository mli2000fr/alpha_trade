"""Audit E33 predictions, matched trades and net profit from the reference winners."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter
from sklearn.metrics import roc_auc_score

from scripts.research.us_e30_review import periods
from scripts.research.us_e33_ventes_marges import ARMS, DOC, KEYS, OUT, PANEL, TARGETS, base, digest, sizing, verify


def cohorts(selected, pool):
    labels = pd.read_parquet(PANEL, columns=[*KEYS, "net", "stop3", "large"])
    rows, diagnostics = [], []
    for name, signals in (("LONG", selected), ("pilot", pool)):
        z = signals[signals.rising].merge(labels, on=KEYS, how="left", validate="1:1")
        z["flags"] = np.select([z.path_stop3_high & z.path_large_high, z.path_stop3_high, z.path_large_high],
                               ["both", "stop", "gain"], default="neither")
        for key in ["state", "flags"]:
            for group, part in z.groupby(key):
                valid = part[part.net.notna()]
                rows.append(dict(sample=name, kind=key, group=group, proposals=len(part), known=len(valid),
                                 symbols=part.symbol.nunique(), mean_net=valid.net.mean(), stop3=valid.stop3.mean(),
                                 large=valid.large.mean(), winners=valid.large.sum()))
        for task in TARGETS:
            valid = z.dropna(subset=[task])
            for version in ("path", "snapshot"):
                score = valid[f"{version}_{task}"]
                diagnostics.append(dict(sample=name, version=version, target=task, n=len(score),
                                        auc=roc_auc_score(valid[task], score), predicted=score.mean(),
                                        observed=valid[task].mean(), brier=((valid[task]-score)**2).mean()))
    pd.DataFrame(diagnostics).to_csv(DOC / "prediction.csv", index=False)
    return pd.DataFrame(rows)


def match_trades(nav, pool, orders, runs):
    cols = [*KEYS, "rising", "state", "path_stop3_high", "path_large_high", *ARMS]
    proposals = pool[cols].copy()
    proposals["entry"] = proposals.date.map(dict(zip(nav.index[:-1], nav.index[1:].strftime("%Y-%m-%d"), strict=True)))
    assert proposals.entry.notna().all()
    result, totals = [], []
    for bp in base.FEES:
        z = proposals.copy()
        for arm in ARMS:
            g = orders[(orders.arm == arm) & (orders.bp == bp) & (orders.capital == 100000)]
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl", "reason", "day"]]
            t = buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1")
            t["win"] = t.pnl.ge(.15 * t.qty * t.price)
            run = runs[(runs.capital == 100000) & (runs.bp == bp) & (runs.arm == arm)].iloc[0]
            assert t.win.sum() == run.large and len(t) == run.buys and t.pnl.count() == run.closed
            z = z.merge(t.rename(columns={k: f"{arm}_{k}" for k in ("qty", "price", "pnl", "reason", "day", "win")}),
                        on=["entry", "symbol"], how="left", validate="1:1")
            assert z[arm + "_qty"].count() == len(t)
        z["bp"] = bp
        for arm in ARMS:
            pnl = z[arm + "_pnl"]
            for name, eligible in (("all", z.date.notna()), ("rising", z.rising),
                                   ("protected", z.E33 > z.risk_only),
                                   ("both_high", z.rising & z.path_stop3_high & z.path_large_high)):
                ref = z.E26_qty.notna() & eligible
                big = ref & z.E26_win.eq(True)
                loss = ref & z.E26_pnl.lt(0)
                shared = ref & z[arm + "_qty"].notna()
                totals.append(dict(bp=bp, arm=arm, subset=name, proposals=int(eligible.sum()), bought=int(shared.sum()),
                                   absent=int((ref & ~shared).sum()), new=int((eligible & ~ref & z[arm+"_qty"].notna()).sum()),
                                   ref_large=int(big.sum()), retained=int((big & z[arm + "_win"].eq(True)).sum()),
                                   fewer_shares=int((big & (z[arm+"_qty"] < z.E26_qty)).sum()),
                                   win_profit=pnl[big].sum(), loss_profit=pnl[loss].sum(),
                                   other_profit=pnl[ref & ~loss & ~big].sum(), pnl=pnl[eligible].sum()))
        result.append(z)
    pd.DataFrame(totals).to_csv(DOC / "winners.csv", index=False)
    return pd.concat(result, ignore_index=True)


def checks(runs, tests):
    results = {}
    controls = pd.read_csv(DOC / "controls.csv")
    for bp in base.FEES:
        table = runs[(runs.capital == 100000) & (runs.bp == bp)].set_index("arm")
        main = table.loc["E33"]
        ref = table.loc[["E26", "E31cap"]]
        h = controls[controls.bp == bp]
        assert h.trial.nunique() == len(h) == 100
        results[bp] = dict(capital=bool(main.end > ref.end.max()),
                           drawdown=bool(main.intraday_dd > ref.at["E26", "intraday_dd"] and
                                         main.intraday_dd > ref.at["E31cap", "intraday_dd"] - .01),
                           large=bool(main.large >= ref.at["E26", "large"]),
                           median=float(h.end.median()), ge=int((h.end >= main.end).sum()))
    assert len(tests[tests.block == 20]) == 4
    passed = all(z["capital"] and z["drawdown"] and z["large"] for z in results.values())
    return dict(approved=bool(passed and tests[tests.block == 20].passed.all()), criteria=results)


def plot(nav, groups):
    ink, gray = "#14334a", "#526980"
    colors = {"E33": "#be531c", "trajectory": "#007563"}
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 8), gridspec_kw={"height_ratios": [1.35, 1]})
    fig.subplots_adjust(left=.095, right=.95, top=.80, bottom=.125, hspace=.60)
    fig.text(.04, .944, "E33   /   Les trajectoires seules terminent devant les deux modèles",
             weight="bold", fontsize=15, color=ink)
    fig.text(.04, .899, "Capital initial de 100 000 $ en 2021   •   0,08 % de frais par côté   •   1 190 séances comparées",
             fontsize=10, color=gray)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#e1e8ed")
        ax.tick_params(length=0, labelcolor=gray, labelsize=9, pad=6)
        ax.set_axisbelow(True)
    a.set_title("Avance ou retard du capital face à E26, à chaque clôture", loc="left", color=ink,
                fontsize=11, weight="bold", pad=10)
    a.axhline(0, color=gray, lw=.9)
    for arm, name in (("E33", "E33 avec modèles"), ("trajectory", "Trajectoires seules")):
        gap = nav[f"{arm}_100000_8"] - nav.E26_100000_8
        label = f"{name}   {gap.iloc[-1]:+,.0f} $".replace(",", " ")
        a.plot(nav.index, gap, color=colors[arm], lw=1.5, label=label)
        a.scatter(nav.index[-1], gap.iloc[-1], s=23, color=colors[arm], zorder=5)
    a.xaxis.set_major_locator(mdates.YearLocator())
    a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:+.0f} k $" if v else "0 $"))
    a.set_xlim(pd.Timestamp("2022-01-01"), nav.index[-1] + pd.Timedelta(days=15))
    a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -.095), ncol=2, fontsize=9)
    b.set_title("Fréquence de stop précoce selon la trajectoire des ventes et des marges",
                loc="left", fontsize=11, weight="bold", color=ink, pad=12)
    z = groups[(groups["sample"] == "pilot") & (groups.kind == "state")].set_index("group")
    z = z.loc[["stable_or_up", "interrupted", "recent", "persistent"]]
    b.bar(np.arange(4), z.stop3, color=["#748fa5", "#748fa5", "#be7840", "#aa472b"], width=.52)
    b.set_xticks(np.arange(4), ["Stables ou en hausse", "Recul interrompu", "Recul récent", "Recul persistant"])
    b.set_ylim(0, .51)
    b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for j, r in enumerate(z.itertuples()):
        b.text(j, r.stop3 + .02, f"{round(r.stop3*r.known)} sur {r.known}  ·  {r.stop3:.1%}".replace(".", ","),
               ha="center", color=ink, fontsize=10, weight="bold")
    fig.text(.04, .032, "Stop de 5 % pendant les trois premières séances, sur 161 propositions en hausse avec trois trimestres comparables.",
             fontsize=9, color=gray)
    fig.savefig(DOC / "e33.png", dpi=145)
    plt.close(fig)


def review():
    verify()
    selected = pd.read_parquet(OUT / "signals.parquet")
    pool = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"])
    nav = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=True)
    orders = pd.read_csv(OUT / "orders.csv")
    runs = pd.read_csv(DOC / "portfolios.csv")
    tests = pd.read_csv(DOC / "bootstrap.csv")
    assert len(runs) == len(ARMS) * 4 == nav.shape[1] and (nav > 0).all().all()
    np.testing.assert_array_equal(sizing(pool), pool[ARMS])
    for r in runs.itertuples():
        curve = nav[f"{r.arm}_{r.capital}_{r.bp}"]
        np.testing.assert_allclose([r.initial, r.end, r.close_dd], [curve.iloc[0], curve.iloc[-1],
                                                                   (curve / curve.cummax() - 1).min()])
        assert r.changed == pool[r.arm].ne(pool.E26).sum()
    from scripts.research.us_e7_report import bootstrap
    ret = nav.pct_change(fill_method=None).iloc[1:]
    diff = pd.DataFrame({f"{a}_{b}": 10000 * (ret[f"trajectory_100000_{b}"] - ret[f"{a}_100000_{b}"])
                         for b in base.FEES for a in ("E26", "E31cap")})
    bootstrap(diff, 20).to_csv(DOC / "exploratory.csv", index=False)
    groups = cohorts(selected, pool)
    groups.to_csv(DOC / "cohorts.csv", index=False)
    periods(nav).to_csv(DOC / "periods.csv", index=False)
    match_trades(nav, pool, orders, runs).to_csv(OUT / "matched_trades.csv", index=False)
    plot(nav, groups)
    result = checks(runs, tests)
    print(result)
    files = [*sorted(Path("scripts/research").glob("us_e33_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e33.png"]
    result.update(sessions=len(nav)-1, rising=int(pool.rising.sum()), proposals=len(pool),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
