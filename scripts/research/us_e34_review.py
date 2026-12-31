"""Audit E34 and display sensitivity of incremental capital versus E26."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e34_validation import BASES, DOC, GROUPS, OUT, base, digest, e33, scenarios, verify


def coverage(p):
    trades = pd.read_csv(e33.OUT / "matched_trades.csv", parse_dates=["date"])
    z = trades.merge(p[[*e33.KEYS, "coverage", "sector", "regime", "breadth", "changed"]],
                     how="left", on=e33.KEYS, validate="m:1")
    assert len(z) == 2 * len(p) and z.coverage.notna().all()
    result = []
    for bp, day in z.groupby("bp"):
        for key in ["coverage", "sector", "regime", "breadth"]:
            sub = day if key == "coverage" else day[day.changed]
            for label, g in sub.groupby(key):
                result.append(dict(bp=bp, kind=key, label=label, proposals=len(g), symbols=g.symbol.nunique(),
                                   buys=g.trajectory_qty.count(), closed=g.trajectory_pnl.count(),
                                   large=int(g.trajectory_win.eq(True).sum()), pnl=g.trajectory_pnl.sum(),
                                   baseline_pnl=g.E26_pnl.sum(), delta=(g.trajectory_pnl.sum()-g.E26_pnl.sum())))
    return pd.DataFrame(result)


def audit(p, runs, refs, nav):
    assert not p.duplicated(e33.KEYS).any() and len(p) == 860
    table = runs.set_index(["kind", "label", "bp"], verify_integrity=True)
    for kind, label, factors in scenarios(p):
        assert np.all((factors <= p.E26) | (label == "shared")) and np.all(factors > 0)
        for bp in base.FEES:
            r = table.loc[kind, label, bp]
            curve = nav[f"{kind}_{label}_{bp}"]
            assert r.moves == (factors != p.trajectory).sum()
            np.testing.assert_allclose([r.initial, r.end, r.close_dd, r.stress],
                                       [curve.iloc[0], curve.iloc[-1], (curve / curve.cummax()-1).min(),
                                        curve.at[pd.Timestamp("2025-04-08")]/curve.at[pd.Timestamp("2024-11-26")]-1])
    for bp in base.FEES:
        for key in ["q_3", "grid_0.50/0.75"]:
            np.testing.assert_allclose(nav[f"{key}_{bp}"], nav[f"trajectory_100000_{bp}"], atol=1e-6, rtol=0)
        for variant, ref in [("overlay", "E26"), ("shared", "B29")]:
            np.testing.assert_allclose(nav[f"outage_{variant}_{bp}"], nav[f"{ref}_100000_{bp}"])
    assert len(refs) == len(BASES)*4 and (nav > 0).all().all()


def checks(runs, refs, missing, five):
    criteria, counts, details = {}, [], []
    for bp in base.FEES:
        fixed = refs[(refs.capital == 100000) & (refs.bp == bp)].set_index("arm")
        control, main = fixed.loc["E26"], fixed.loc["trajectory"]
        z = runs[runs.bp == bp]
        grid = z[z.kind == "grid"]
        common = z[z.kind == "common"]
        worst = z[(z.kind == "top") & z.label.str.count(",").eq(4)]
        assert len(grid) == 25 and len(common) == 5 and len(worst) == 1
        passed = dict(central=bool(main.end > control.end and main.intraday_dd > control.intraday_dd),
                      grid=bool(((grid.end > control.end) & (grid.intraday_dd > control.intraday_dd)).sum() >= 20),
                      depths=bool((common.end > control.end).sum() >= 3),
                      top5=bool(worst.end.item() > control.end))
        for group in GROUPS[:-1]:
            subset = z[z.kind == "off_" + group]
            assert not subset.empty
            passed[group] = bool(subset.end.min() > control.end)
        for (pct, shared), group in missing[missing.bp == bp].groupby(["pct", "shared"]):
            assert group.trial.nunique() == len(group) == 100
            delta = group.end - group.baseline
            if pct == 25 and not shared:
                passed["availability"] = bool(delta.gt(0).sum() >= 75)
            counts.append(dict(bp=bp, pct=pct, shared=shared, wins=int(delta.gt(0).sum()),
                               safer=int((group.dd > group.base_dd).sum()), median=delta.median(),
                               p05=delta.quantile(.05), p95=delta.quantile(.95),
                               min_delta=delta.min(), max_delta=delta.max()))
        random = five[five.bp == bp]
        assert random.trial.nunique() == len(random) == 200 and "availability" in passed
        details.append(dict(bp=bp, random_wins=int((random.end > control.end).sum()),
                            random_median=random.end.median(), random_min=random.end.min(),
                            top5=worst.end.item(), top5_advantage=worst.end.item()-control.end,
                            grid_min=grid.end.min(), grid_max=grid.end.max(),
                            grid_wins=int(((grid.end > control.end) & (grid.intraday_dd > control.intraday_dd)).sum())))
        criteria[bp] = passed
    return criteria, pd.DataFrame(counts), pd.DataFrame(details)


def fmt(n):
    return f"{n:+,.0f} $".replace(",", " ").replace("-", "−")


def plot(runs, refs, details, missing):
    ink, gray, red, green = "#163149", "#566c80", "#b74721", "#00715f"
    z = runs[runs.bp == 8]
    tab = refs[(refs.capital == 100000) & (refs.bp == 8)].set_index("arm")
    ref = tab.at["E26", "end"]
    delta = tab.at["trajectory", "end"] - ref
    top = z[z.kind == "top"]
    random = details[details.bp == 8].iloc[0]
    gaps = missing[(missing.bp == 8) & (missing.pct == 25) & ~missing.shared].iloc[0]
    scenarios = [
        ("E33 simple · règle initiale", delta),
        ("Réglage le moins favorable sur 25", random.grid_min - ref),
        ("Données manquantes sur 25 % des titres¹", gaps["median"]),
        ("Sans ajustement du secteur le plus influent²", z[z.kind.isin(["off_sector", "off_first_sector"])].end.min()-ref),
        ("Sans ajustement en marché haussier calme³", z[(z.kind=="off_regime") & (z.label=="above_low")].end.item()-ref),
        ("Cinq titres au hasard¹", random.random_median - ref),
        ("Trois titres les plus influents", top[top.label.str.count(",")==2].end.item() - ref),
        ("Cinq titres les plus influents", random.top5_advantage),
    ]
    fig, ax = plt.subplots(figsize=(11.8, 6.7))
    fig.subplots_adjust(left=.385, right=.965, top=.78, bottom=.22)
    fig.text(.035, .925, "E34   /   L’avance sur E26 dépend de quelques titres", weight="bold", fontsize=17, color=ink)
    fig.text(.035, .862, "Écart de capital final en dollars   •   100 000 $ au départ   •   Frais de 0,08 % par côté", fontsize=11, color=gray)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.set_xlim(-20500, 30000)
    ax.axvline(0, color=gray, lw=1.0)
    ax.set_xticks([-20000,-10000,0,10000,20000])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x/1000:+.0f} k" if x else "E26"))
    ax.xaxis.grid(True, color="#e1e8ed")
    ax.tick_params(length=0, labelcolor=ink, labelsize=10, pad=6)
    ax.set_yticks(range(len(scenarios)), [label for label, _ in scenarios])
    ax.invert_yaxis()
    for i, (_, value) in enumerate(scenarios):
        color = green if value >= 0 else red
        ax.barh(i, value, height=.54, color=color)
        ax.text(value + np.sign(value)*540, i, fmt(value), color=color, va="center",
                ha="left" if value >= 0 else "right", fontsize=10, weight="bold")
    fig.text(.035, .113, "Les titres restent dans le portefeuille. Pour les cas indiqués, la simulation rétablit les montants d’E26.",
             color=ink, fontsize=10)
    fig.text(.035, .064, "¹ Médiane des tirages.    ² Classements sectoriels rétrospectifs.    ³ SPY au-dessus de sa moyenne à 200 séances et volatilité sous 20 %.",
             color=gray, fontsize=9)
    fig.savefig(DOC / "e34.png", dpi=145)
    plt.close(fig)


def review():
    verify()
    p = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    runs = pd.read_csv(DOC / "sensitivity.csv")
    refs = pd.read_csv(DOC / "references.csv")
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    missing = pd.read_csv(DOC / "missing.csv")
    five = pd.read_csv(DOC / "five_random.csv")
    audit(p, runs, refs, nav)
    criteria, counts, details = checks(runs, refs, missing, five)
    coverage(p).to_csv(DOC / "coverage.csv", index=False)
    counts.to_csv(DOC / "availability.csv", index=False)
    details.to_csv(DOC / "summary.csv", index=False)
    plot(runs, refs, details, counts)
    result = dict(propose_virtual=all(all(c.values()) for c in criteria.values()), criteria=criteria,
                  proposals=len(p), sessions=len(nav)-1, rising=int(p.price.eq(1).sum()), documented=int(p.rising.sum()))
    files = [*sorted(Path("scripts/research").glob("us_e34_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e34.png"]
    result["hashes"] = {p.as_posix():digest(p) for p in files}
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(criteria)


if __name__ == "__main__":
    review()
