"""E31 diagnostics. Only this stage reads outcome labels."""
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
from scripts.research.us_e31_divergences import ARMS, DOC, KEYS, OUT, SCORES, base, digest, sizing, verify


def cohorts(selected, pool):
    labels = pd.read_parquet(SCORES, columns=[*KEYS, "net", "stop3", "large"])
    rows = []
    for name, signals in (("LONG", selected), ("pilot", pool), ("changed", pool[pool.E31.ne(pool.E26)]),
                          ("retained", pool[pool.E31.eq(pool.E26)])):
        data = signals.merge(labels, on=KEYS, how="left", validate="1:1")
        for state, group in data.groupby("group"):
            valid = group[group.net.notna()]
            assert valid[["stop3", "large"]].notna().all().all()
            rows.append(dict(sample=name, group=state, signals=len(group), symbols=group.symbol.nunique(),
                             known=len(valid), mean_net=valid.net.mean(), median_net=valid.net.median(),
                             positive=(valid.net > 0).mean(), stop3=valid.stop3.mean(), large=valid.large.mean()))
    return pd.DataFrame(rows)


def trades(nav, pool, orders):
    changes = pool.loc[pool.E31.ne(pool.E26), ["date", "symbol", "group", "E26", "E31"]].copy()
    changes["entry"] = changes.date.map(dict(zip(nav.index[:-1], nav.index[1:].strftime("%Y-%m-%d"), strict=True)))
    assert changes.entry.notna().all()
    result = []
    for bp in base.FEES:
        z = changes.copy()
        for arm in ("B29", "E26", "E31", "cap"):
            g = orders[(orders.arm == arm) & (orders.bp == bp) & (orders.capital == 100000)]
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty"]].rename(columns={"day": "entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl", "reason", "day"]]
            t = buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1")
            z = z.merge(t.rename(columns={k: f"{arm}_{k}" for k in ("qty", "pnl", "reason", "day")}),
                        on=["entry", "symbol"], how="left", validate="1:1")
        z["bp"] = bp
        z["direct_estimate"] = (z.E31 / z.E26 - 1) * z.E26_pnl
        result.append(z)
    return pd.concat(result, ignore_index=True)


def checks(runs, tests):
    results = {}
    controls = pd.read_csv(DOC / "controls.csv")
    extra = pd.read_csv(DOC / "extra.csv")
    for bp in base.FEES:
        table = runs[(runs.capital == 100000) & (runs.bp == bp)].set_index("arm")
        main = table.loc["E31"]
        ref = table.loc[["E26", "B29"]]
        alt = table.loc["cap"]
        placebo = controls[controls.bp == bp]
        h = extra[(extra.bp == bp) & extra.control.eq("shuffle_rising")]
        assert placebo.trial.nunique() == h.trial.nunique() == 100
        high = h.end >= alt.end
        safer = h.intraday_dd >= alt.intraday_dd
        results[bp] = dict(capital=bool(main.end > ref.end.max()),
                           drawdown=bool(main.intraday_dd >= ref.intraday_dd.max() - .01),
                           median=float(placebo.end.median()), ge=int((placebo.end >= main.end).sum()),
                           cap_ge=int(high.sum()), cap_safer=int(safer.sum()), cap_both=int((high & safer).sum()))
    assert len(tests[tests.block == 20]) == 4
    passed = all(z["capital"] and z["drawdown"] for z in results.values()) and tests[tests.block == 20].passed.all()
    return dict(approved=bool(passed), criteria=results)


def plot(nav):
    palette = {"B29": "#697a90", "E26": "#007966", "E31": "#c54e17", "cap": "#5940b1"}
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 8), gridspec_kw={"height_ratios": [1.32, 1]})
    fig.subplots_adjust(left=.085, right=.78, top=.80, bottom=.10, hspace=.45)
    fig.text(.028, .947, "E31   /   Réduire les achats quand le cours monte et les comptes se dégradent",
             weight="bold", fontsize=14, color="#16324b")
    fig.text(.028, .900, "Capital initial de 100 000 $ en 2021   •   0,08 % de frais par côté   •   Historique commun jusqu’au 3 janvier 2022",
             fontsize=10, color="#48647d")
    for i, ax in enumerate(axes):
        ax.set_title(["Capital aux clôtures · dollars", "Baisse de fin 2024 et début 2025 · variation depuis le 26 novembre"][i],
                     fontsize=11, loc="left", weight="bold", color="#16324b", pad=10)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#e1e8ed")
        ax.tick_params(length=0, labelcolor="#52677a", labelsize=9, pad=6)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1) if i else mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y" if i else "%Y"))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0) if i else FuncFormatter(lambda v, _: f"{v/1000:.0f} k"))
        if not i:
            ax.axvspan(pd.Timestamp("2024-11-26"), pd.Timestamp("2025-04-08"), color="#e7edf4")
        for arm, color in palette.items():
            y = nav[f"{arm}_100000_8"]
            if i:
                y = y.loc["2024-11-26":"2025-04-08"]
                y = y / y.iloc[0] - 1
            ax.set_xlim(y.index[0], y.index[-1])
            ax.plot(y.index, y, color=color, lw=1.6 if arm != "B29" else 1.15)
            label = (f"{y.iloc[-1]:.2%}" if i else f"{y.iloc[-1]:,.0f} $".replace(",", " ")).replace(".", ",")
            name = "Plafond seul" if arm == "cap" else arm
            offset = ({"cap": 18, "E31": 6, "E26": 0, "B29": -4} if i else
                      {"E26": 14, "cap": 1, "E31": -10, "B29": -6})[arm]
            ax.annotate(f"{name}   {label}", (y.index[-1], y.iloc[-1]), xytext=(12, offset), textcoords="offset points",
                        color=color, weight="bold", fontsize=9, va="center",
                        arrowprops=dict(arrowstyle="-", lw=.85, color=color, relpos=(0, .5)))
    fig.text(.028, .022, "Plafond seul conserve les réductions E26 et limite les hausses fragiles à 50 % de la taille B29. Variante exploratoire.",
             fontsize=9, color="#48647d")
    fig.savefig(DOC / "e31.png", dpi=150)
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
    cohorts(selected, pool).to_csv(DOC / "cohorts.csv", index=False)
    periods(nav).to_csv(DOC / "periods.csv", index=False)
    trades(nav, pool, orders).to_csv(DOC / "changes.csv", index=False)
    plot(nav)
    result = checks(runs, tests)
    print(result)
    files = [*sorted(Path("scripts/research").glob("us_e31_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e31.png"]
    result.update(sessions=len(nav)-1, signals=len(selected), proposals=len(pool),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
