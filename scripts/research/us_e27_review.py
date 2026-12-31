"""Summarise sensitivity without selecting a new rule on the E26 data."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e27_robustesse import CENTRE, DOC, FEES, GROUPS, OUT, h, prior, verify


def intervals(nav):
    ret = nav.pct_change().iloc[1:]
    diff = np.column_stack([ret[f"matched_{bp}"] - ret[f"reference_{bp}"] for bp in FEES]) * 10000
    n = len(diff)
    result = []
    for block in (10, 20, 40):
        rng = np.random.default_rng(270027 + block)
        means = []
        for _ in range(100):
            idx = rng.integers(n, size=(100, (n + block - 1) // block, 1))
            ids = (idx + np.arange(block)).reshape(100, -1)[:, :n] % n
            means.append(diff[ids].mean(axis=1))
        lo, hi = np.quantile(np.vstack(means), [0.025, 0.975], axis=0)
        for j, bp in enumerate(FEES):
            result.append(
                {"bp": bp, "block": block, "daily_delta_bp": diff[:, j].mean(), "lower": lo[j], "upper": hi[j]}
            )
    return pd.DataFrame(result)


def group_audit(purchases, runs):
    rows = []
    for bp, g in purchases.groupby("bp"):
        r = runs[runs.bp.eq(bp)]
        ref = r.loc[r.arm.eq("reference"), "end"].item()
        full = r.loc[r.arm.eq("matched"), "end"].item()
        for col in GROUPS:
            for t in r[r.arm.eq("off_" + col)].itertuples():
                x = g[g[col].eq(t.label)]
                a = x[x.matched.lt(1)]
                if a.pnl.isna().any():
                    raise ValueError("unclosed reduced purchase")
                only = r[r.arm.eq("only_" + col) & r.label.eq(t.label)]
                rows.append(
                    {
                        "bp": bp,
                        "dimension": col,
                        "group": t.label,
                        "purchases": len(x),
                        "ready": x.ready.sum(),
                        "reduced": len(a),
                        "strong": a.matched.eq(0.25).sum(),
                        "direct": (-a.pnl * (1 - a.matched)).sum(),
                        "off_end": t.end,
                        "off_vs_b29": t.end - ref,
                        "full_minus_off": full - t.end,
                        "only_vs_b29": only.end.iloc[0] - ref if len(only) else None,
                    }
                )
    return pd.DataFrame(rows)


def graph(grid, stress, groups):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.9), layout="constrained", width_ratios=[1, 1.25])
    q = grid[grid.bp.eq(8)].groupby(["low", "high"]).delta.median().unstack()
    ax.imshow(q, cmap="GnBu", vmin=0, vmax=q.to_numpy().max() * 1.25, aspect="auto")
    for i, j in np.ndindex(q.shape):
        v = q.iloc[i, j]
        ax.text(
            j,
            i,
            f"{v:+,.0f} $".replace(",", " "),
            ha="center",
            va="center",
            weight="bold",
            color="white" if v > q.to_numpy().max() * 0.78 else "#102e44",
        )
    ax.set_xticks(range(3), ["20 %", "25 %", "30 %"])
    ax.set_yticks(range(3), ["10 %", "12,5 %", "15 %"])
    ax.set_xlabel("Seuil de réduction modérée")
    ax.set_ylabel("Seuil de réduction forte")
    ax.set_title("Avantage médian sur B29\n9 tailles par paire de seuils", loc="left", weight="bold", fontsize=12)
    z = stress[stress.bp.eq(8)]
    g = groups[groups.bp.eq(8)]
    values = [
        z.loc[z.arm.eq("matched"), "delta"].item(),
        g[g.dimension.eq("symbol")].off_vs_b29.min(),
        g[g.dimension.eq("sector")].off_vs_b29.min(),
        z.loc[z.n.eq(5), "delta"].item(),
        g.loc[g.group.eq("above_low"), "off_vs_b29"].item(),
        z.loc[z.n.eq(10), "delta"].item(),
    ]
    labels = ["Aucune", "Un titre (DAKT)", "Industrie", "Cinq titres", "SPY haut, vol. faible", "Dix titres"]
    bars = bx.barh(labels, values, color=["#20445d"] + ["#008377"] * 4 + ["#b54a29"], height=0.58)
    bx.bar_label(bars, labels=[f"{v:+,.0f} $".replace(",", " ") for v in values], padding=4)
    bx.set_xlim(-700, 2750)
    bx.axvline(0, color="#485567", lw=0.8)
    bx.invert_yaxis()
    bx.set_xticks([])
    bx.set_title("Avantage restant sur B29\nRéductions désactivées", loc="left", weight="bold", fontsize=12)
    for a in (ax, bx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0)
    fig.suptitle("E27   •   Écart de capital final simulé à 0,08 % de frais par côté", weight="bold", fontsize=14)
    fig.savefig(DOC / "e27.png", dpi=130)
    plt.close(fig)


def review():
    verify()
    runs = pd.read_csv(OUT / "runs.csv")
    timing = pd.read_csv(OUT / "timing.csv")
    pool = pd.read_parquet(OUT / "proposals.parquet")
    p = pd.read_parquet(prior.OUT / "purchases.parquet").merge(
        pool[["date", *GROUPS]], on=["date", "symbol"], how="left", validate="m:1"
    )
    if p[GROUPS].isna().any().any():
        raise ValueError("missing group")
    nav = pd.read_csv(prior.OUT / "equity.csv", index_col=0, parse_dates=[0]).loc["2022-01-03":]
    intervals(nav).to_csv(DOC / "intervals.csv", index=False)
    groups = group_audit(p, runs)
    groups.to_csv(DOC / "groups.csv", index=False)
    base = runs[runs.arm.eq("reference")].set_index("bp")
    runs["delta"] = runs.end - runs.bp.map(base.end)
    runs["dd_delta"] = runs.intraday_dd - runs.bp.map(base.intraday_dd)
    grid = runs[runs.arm.eq("grid")]
    grid.to_csv(DOC / "grid.csv", index=False)
    stress = runs[runs.arm.isin(["reference", "matched", "top"])]
    stress.to_csv(DOC / "concentration.csv", index=False)
    graph(grid, stress, groups)
    summary = []
    criteria = {}
    for bp, g in runs.groupby("bp"):
        a = g[g.arm.eq("matched")].iloc[0]
        u = g[g.arm.eq("grid")]
        cols = ["low", "high", "small", "medium"]
        assert len(u) == 81 and not u.duplicated(cols).any()
        assert abs(u.set_index(cols).at[CENTRE, "end"] - a.end) < 1e-6
        criteria[str(bp)] = {
            "grid_end": bool(u.delta.gt(0).mean() >= 0.8),
            "grid_dd": bool(u.dd_delta.ge(0).mean() >= 0.75),
            "without_five": bool(g.loc[g.n.eq(5), "delta"].item() > 0),
        }
        for col in GROUPS:
            criteria[str(bp)][col] = bool(g.loc[g.arm.eq("off_" + col), "delta"].min() > 0)
        for arm, c in [("sector_quarter", g[g.arm.eq("random")]), ("symbol", timing[timing.bp.eq(bp)])]:
            assert len(c) == 200
            count = int(c.end.ge(a.end).sum())
            if arm == "sector_quarter":
                criteria[str(bp)]["random"] = count < 10
            summary.append(
                {
                    "bp": bp,
                    "test": arm,
                    "trials": len(c),
                    "ge": count,
                    "actual": a.end,
                    "median": c.end.median(),
                    "median_exposure": c.exposure.median(),
                    "avg_changes": c.moves.mean(),
                }
            )
    pd.DataFrame(summary).to_csv(DOC / "permutations.csv", index=False)
    stats = pd.read_csv(prior.DOC / "exploratory.csv")
    selected = stats[stats.arm.isin([f"matched_{bp}" for bp in FEES])]
    assert len(selected) == len(FEES)
    selected.to_csv(DOC / "e26_holm.csv", index=False)
    files = [
        *sorted(Path("scripts/research").glob("us_e27_*.py")),
        Path("tests/test_us_e27_robustesse.py"),
        DOC / "protocole.md",
        DOC / "e27.png",
        *sorted(DOC.glob("*.csv")),
        *sorted(OUT.glob("*.*")),
    ]
    audit = {
        "prospective_candidate": all(all(c.values()) for c in criteria.values()),
        "criteria": criteria,
        "holm_pass": bool(selected.passed.all()),
        "runs": len(runs) + len(timing),
        "hashes": {str(path): h.digest(path) for path in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
