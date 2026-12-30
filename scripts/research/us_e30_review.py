"""Audit E30 simulations and export common-period tables and charts."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter

from scripts.research.us_e30_trajectoires import ARMS, DOC, OUT, VOTES, base, digest, verify

START = "2024-11-26"
END = "2025-04-08"
MAIN = ["B29", "E26", "E30"]


def periods(nav):
    rows = []
    windows = {"stress": (START, END), "end_2024": (START, "2024-12-31"), "early_2025": ("2024-12-31", END)}
    for year, group in nav.iloc[1:].groupby(nav.index[1:].year):
        windows[str(year)] = (nav.index[nav.index.get_loc(group.index[0])-1], group.index[-1])
    for name, (start, end) in windows.items():
        window = nav.loc[start:end]
        for col, values in window.items():
            arm, capital, bp = col.rsplit("_", 2)
            dd = values / values.cummax() - 1
            rows.append(dict(period=name, arm=arm, capital=capital, bp=bp, start=window.index[0],
                             end=window.index[-1], initial=values.iloc[0], final=values.iloc[-1],
                             ret=values.iloc[-1] / values.iloc[0] - 1, close_dd=dd.min(),
                             peak=values.loc[:dd.idxmin()].idxmax(), trough=dd.idxmin()))
    return pd.DataFrame(rows)


def audit_entries(nav, proposals, orders):
    # Entry date, never the closing date, links the order to its decision.
    p = proposals[proposals.E26.lt(1)].copy()
    p["entry"] = p.date.map(dict(zip(nav.index[:-1], nav.index[1:].strftime("%Y-%m-%d"), strict=True)))
    assert p.entry.notna().all()
    result = []
    for bp in base.FEES:
        z = p.copy()
        for arm in MAIN:
            group = orders[(orders.capital == 100000) & (orders.arm == arm) & (orders.bp == bp)]
            opened = group[group.reason.eq("OPEN")][["day", "symbol", "qty"]].rename(columns={"day": "entry"})
            closed = group[group.pnl.notna()][["entry", "symbol", "day", "reason", "pnl"]]
            trades = opened.merge(closed, on=["entry", "symbol"], how="left", validate="1:1")
            z = z.merge(trades.rename(columns={k: f"{arm}_{k}" for k in ("qty", "day", "reason", "pnl")}),
                        on=["entry", "symbol"], how="left", validate="1:1")
        z["bp"] = bp
        z["estimated_saving"] = (z.E26 - 1) * z.B29_pnl
        result.append(z)
    return pd.concat(result, ignore_index=True)


def chart(nav):
    colors = {"B29": "#546a80", "E26": "#007966", "E30": "#c54e17"}
    view = nav[[f"{a}_100000_8" for a in MAIN]].copy()
    view.columns = MAIN
    stress = view.loc[START:END]
    stress = stress.div(stress.iloc[0]) - 1
    fig, axes = plt.subplots(2, 1, figsize=(11, 7.8), gridspec_kw={"height_ratios": [1.35, 1]})
    fig.subplots_adjust(left=.095, right=.865, top=.82, bottom=.105, hspace=.45)
    fig.text(.028, .948, "E30   /   Les trajectoires améliorent B29, mais E26 reste devant",
             weight="bold", fontsize=16, color="#16324b")
    fig.text(.028, .906, "Simulation à 100 000 $ en 2021   •   Frais de 0,08 % par côté   •   Décisions distinctes dès janvier 2022",
             fontsize=10, color="#48647d")
    for i, (ax, data) in enumerate(zip(axes, [view, stress], strict=True)):
        ax.set_title(["Capital aux clôtures · dollars", "Baisse de fin 2024 et début 2025 · variation depuis le 26 novembre"][i],
                     fontsize=11, loc="left", weight="bold", color="#16324b", pad=10)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#e1e8ed")
        ax.tick_params(length=0, labelcolor="#52677a", labelsize=9, pad=6)
        ax.set_xlim(data.index[0], data.index[-1])
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1) if i else mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y" if i else "%Y"))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0) if i else FuncFormatter(lambda v, _: f"{v/1000:.0f} k"))
        if i == 0:
            ax.axvspan(pd.Timestamp(START), pd.Timestamp(END), color="#e7edf4")
        for arm in MAIN:
            y = data[arm]
            last = y.iloc[-1]
            color = colors[arm]
            ax.plot(y.index, y, color=color, lw=1.6 if arm != "B29" else 1.15)
            label = (f"{last:.2%}" if i else f"{last:,.0f} $".replace(",", " ")).replace(".", ",")
            offset = {"E26": 10, "E30": 0, "B29": -12}[arm] if i else 0
            ax.annotate(f"{arm}   {label}", (y.index[-1], last), xytext=(6, offset), textcoords="offset points",
                        color=color, weight="bold", fontsize=9, va="center")
    fig.text(.028, .022, "La zone grisée correspond au graphique du bas. Historique déjà exploré dans E26 et E27.",
             fontsize=9, color="#48647d")
    fig.savefig(DOC / "e30.png", dpi=155)
    plt.close(fig)

def review():
    verify()
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    signals = pd.read_csv(DOC / "signals.csv", index_col=0, parse_dates=True)
    proposals = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"])
    orders = pd.read_csv(OUT / "orders.csv")
    controls = pd.read_csv(OUT / "controls.csv")
    runs = pd.read_csv(DOC / "portfolios.csv")
    tests = pd.read_csv(DOC / "bootstrap.csv")
    assert signals.index.equals(nav.index[:-1]) and (nav > 0).all().all()
    assert len(runs) == len(ARMS) * 4 and len(runs) == nav.shape[1]
    assert signals[VOTES].sum(axis=1).ge(4).equals(signals.E30)
    for r in runs.itertuples():
        curve = nav[f"{r.arm}_{r.capital}_{r.bp}"]
        np.testing.assert_allclose([r.initial, r.end, r.close_dd],
                                   [curve.iloc[0], curve.iloc[-1], (curve / curve.cummax() - 1).min()])
        assert r.reduced == proposals[r.arm].lt(1).sum()
    checks = {}
    for bp in base.FEES:
        g = runs[(runs.capital == 100000) & (runs.bp == bp)].set_index("arm")
        e = g.loc["E30"]
        ref = g.loc[["B29", "E26"]]
        group = controls[controls.bp == bp]
        assert group["shift"].nunique() == len(group) == int(g.loc["E26", "reduced"]) - 1
        checks[bp] = dict(capital=bool(e.end > ref.end.max()),
                          drawdown=bool(e.intraday_dd >= ref.intraday_dd.max() - .01),
                          shifted_ge=int((group.end >= e.end).sum()), shifted_median=float(group.end.median()))
    assert len(tests[tests.block == 20]) == 4
    approved = all(c["capital"] and c["drawdown"] for c in checks.values()) and tests[tests.block == 20].passed.all()
    periods(nav).to_csv(DOC / "periods.csv", index=False)
    audit_entries(nav, proposals, orders).to_csv(DOC / "reductions.csv", index=False)
    chart(nav)
    files = [Path(__file__).resolve().relative_to(Path.cwd()), *sorted(OUT.glob("*.*")),
             *sorted(DOC.glob("*.csv")), DOC / "protocole.md", DOC / "e30.png"]
    manifest = dict(approved=bool(approved), checks=checks, sessions=len(signals),
                    proposals=len(proposals), hashes={f.as_posix(): digest(f) for f in files})
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(checks, "approved", approved)


if __name__ == "__main__":
    review()
