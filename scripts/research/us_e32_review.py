"""Audit E32 receipts and compare the fixed and progressive limits."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter

from scripts.research.us_e30_review import periods
from scripts.research.us_e32_hausses_fragiles import ARMS, DOC, OUT, VOTES, base, digest, prior, sizing, verify


def cohorts(selected, pool):
    labels = pd.read_parquet(prior.SCORES, columns=[*prior.KEYS, "net", "stop3", "large"])
    rows = []
    for name, signals in (("LONG", selected), ("pilot", pool[pool.points.notna()])):
        data = signals.merge(labels, on=prior.KEYS, how="left", validate="1:1")
        for cap, group in data.groupby("ceiling"):
            valid = group[group.net.notna()]
            assert valid[["stop3", "large"]].notna().all().all()
            rows.append(dict(sample=name, ceiling=cap, signals=len(group), symbols=group.symbol.nunique(),
                             known=len(valid), mean_net=valid.net.mean(), median_net=valid.net.median(),
                             stops=int(valid.stop3.sum()), stop3=valid.stop3.mean(), large=valid.large.mean()))
    return pd.DataFrame(rows)


def trades(nav, pool, orders):
    cols = ["date", "symbol", *VOTES, "points", "ceiling", "E26", "E31cap", "E32"]
    proposals = pool.loc[pool.points.notna(), cols].copy()
    proposals["entry"] = proposals.date.map(dict(zip(nav.index[:-1], nav.index[1:].strftime("%Y-%m-%d"), strict=True)))
    assert proposals.entry.notna().all()
    result = []
    for bp in base.FEES:
        z = proposals.copy()
        for arm in ("E26", "E31cap", "E32", "omit_volume"):
            g = orders[(orders.arm == arm) & (orders.bp == bp) & (orders.capital == 100000)]
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty"]].rename(columns={"day": "entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl", "reason", "day"]]
            t = buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1")
            z = z.merge(t.rename(columns={k: f"{arm}_{k}" for k in ("qty", "pnl", "reason", "day")}),
                        on=["entry", "symbol"], how="left", validate="1:1")
        z["bp"] = bp
        result.append(z)
    return pd.concat(result, ignore_index=True)


def checks(runs, tests):
    results = {}
    controls = pd.read_csv(DOC / "controls.csv")
    extra = pd.read_csv(DOC / "influence.csv")
    for bp in base.FEES:
        table = runs[(runs.capital == 100000) & (runs.bp == bp)].set_index("arm")
        main = table.loc["E32"]
        ref = table.loc[["E26", "E31cap"]]
        h = controls[(controls.bp == bp) & controls.cap.isna()]
        assert h.trial.nunique() == len(h) == 200
        high = h.end >= main.end
        safer = h.intraday_dd >= main.intraday_dd
        altered = extra[(extra.bp == bp) & extra.kind.eq("symbol")]
        results[bp] = dict(capital=bool(main.end > ref.end.max()),
                           drawdown=bool(main.intraday_dd >= ref.intraday_dd.max() - .01),
                           median=float(h.end.median()), ge=int(high.sum()), safer=int(safer.sum()),
                           both=int((high & safer).sum()), titles=len(altered),
                           below_e26=int((altered.end < ref.at["E26", "end"]).sum()),
                           below_e31cap=int((altered.end < ref.at["E31cap", "end"]).sum()))
    assert len(tests[tests.block == 20]) == 4
    passed = all(z["capital"] and z["drawdown"] for z in results.values()) and tests[tests.block == 20].passed.all()
    return dict(approved=bool(passed), criteria=results)


def plot(nav, groups):
    ink, gray, red, blue = "#152f46", "#536b81", "#bf4a1b", "#195999"
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 8), gridspec_kw={"height_ratios": [1.32, 1]})
    fig.subplots_adjust(left=.105, right=.95, top=.80, bottom=.125, hspace=.56)
    fig.text(.04, .944, "E32   /   Le plafond progressif termine au niveau d’E26",
             weight="bold", fontsize=17, color=ink)
    fig.text(.04, .899, "Capital initial de 100 000 $ en 2021   •   0,08 % de frais par côté   •   1 190 séances comparées",
             fontsize=10, color=gray)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#e1e8ed")
        ax.tick_params(length=0, labelcolor=gray, labelsize=9, pad=6)
        ax.set_axisbelow(True)
    a.set_title("Avance ou retard du capital d’E32 à chaque clôture", loc="left", color=ink,
                fontsize=11, weight="bold", pad=10)
    a.axhline(0, color=gray, lw=.9)
    for arm, color, name in (("E26", red, "E26"), ("E31cap", blue, "E31 à plafond fixe")):
        gap = nav.E32_100000_8 - nav[f"{arm}_100000_8"]
        label = f"Face à {name}   {gap.iloc[-1]:+,.0f} $".replace(",", " ")
        a.plot(nav.index, gap, color=color, lw=1.3, label=label)
        a.scatter(nav.index[-1], gap.iloc[-1], s=23, color=color, zorder=5)
    a.xaxis.set_major_locator(mdates.YearLocator())
    a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:+.0f} k $" if v else "0 $"))
    a.set_xlim(pd.Timestamp("2022-01-01"), nav.index[-1] + pd.Timedelta(days=15))
    a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -.095), ncol=2, fontsize=9)
    b.set_title("Les stops précoces sont les plus fréquents dans le groupe à deux points",
                loc="left", fontsize=11, weight="bold", color=ink, pad=12)
    z = groups[groups["sample"] == "pilot"].sort_values("ceiling", ascending=False)
    b.bar(np.arange(3), z.stop3, color=[blue, red, blue], width=.48)
    b.set_xticks(np.arange(3), ["0 ou 1 point  ·  plafond 75 %", "2 points  ·  plafond 50 %", "3 points et plus  ·  plafond 25 %"])
    b.set_ylim(0, .56)
    b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for j, r in enumerate(z.itertuples()):
        b.text(j, r.stop3 + .02, f"{r.stops} sur {r.known}  ·  {r.stop3:.1%}".replace(".", ","),
               ha="center", color=ink, fontsize=10, weight="bold")
    fig.text(.04, .032, "Stop de 5 % pendant les trois premières séances, sur les 89 propositions en hausse fragile. Résultats simulés.",
             fontsize=9, color=gray)
    fig.savefig(DOC / "e32.png", dpi=145)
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
        assert r.changed == pool[r.arm].ne(pool.E31cap).sum()
    groups = cohorts(selected, pool)
    groups.to_csv(DOC / "cohorts.csv", index=False)
    periods(nav).to_csv(DOC / "periods.csv", index=False)
    trades(nav, pool, orders).to_csv(DOC / "trades.csv", index=False)
    plot(nav, groups)
    result = checks(runs, tests)
    print(result)
    files = [*sorted(Path("scripts/research").glob("us_e32_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e32.png"]
    result.update(sessions=len(nav)-1, fragile_signals=len(selected), proposals=len(pool),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
