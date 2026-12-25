"""Post-replay checks. Family-wise inference on variants, no further selection or training."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from scripts.research.us_e1_inputs import digest
from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e13_trajectoires import ARMS, DOC, OUT, TARGETS, WINDOWS, seal

matplotlib.use("Agg")
from matplotlib import pyplot as plt

REPORT = DOC / "diagnostic"


def verify():
    seal()
    for path, expected in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != expected:
            raise ValueError(f"Changed E13 result {path}")
    fits = pd.read_csv(DOC / "fits.csv", parse_dates=["known"])
    assert (fits.known.dt.year < fits.year).all()
    scores = pd.read_parquet(OUT / "scores.parquet")
    for t in TARGETS:
        for main, arm in [("summary", "summary"), ("e13", "path")]:
            avg = scores[[f"{arm}{h}_{t}" for h in WINDOWS]].mean(axis=1)
            np.testing.assert_allclose(scores[f"{main}_{t}"], avg, atol=1e-12)
    for (year, arm), v in fits.groupby(["year", "arm"]):
        s = scores[scores.date.dt.year == year]
        pred = s[arm + "_net"]
        expected = np.select([pred <= v.q10.iloc[0], pred <= v.q25.iloc[0]], [0.5, 0.7], default=1.0)
        np.testing.assert_array_equal(expected, s[arm])


def robustness():
    equity = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=["date"])
    ret = equity.pct_change().loc["2022-01-04":]
    paired = pd.DataFrame(
        {f"{arm}_{bp}": ret[f"{arm}_{bp}"] - ret[f"reference_{bp}"] for bp in (8, 18) for arm in ARMS}
    )
    table = bootstrap(paired, 20)
    table.to_csv(REPORT / "variants.csv", index=False)
    print(table[table.arm.str.contains("summary10")].round(6))
    buys = pd.read_csv(OUT / "buys.csv", parse_dates=["date"])
    valid = buys[buys.valid & buys.net.notna()]
    losses = {}
    for t in TARGETS:
        for baseline in ("day", "summary"):
            losses[baseline + "_" + t] = (valid[t] - valid[baseline + "_" + t]) ** 2 - (
                valid[t] - valid["e13_" + t]
            ) ** 2
    signal = equity.index.to_series().shift(1).loc[ret.index]
    diff = pd.DataFrame(losses).groupby(valid.date).mean().reindex(pd.DatetimeIndex(signal))
    tests = bootstrap(diff, 20)
    tests.to_csv(REPORT / "targets.csv", index=False)
    print(tests.round(6).to_string(index=False))
    rows = []
    for arm in ("day", "summary", "e13"):
        for t in ("stop1", "stop3", "large"):
            score = valid[arm + "_" + t]
            for label, g in valid.groupby(pd.qcut(score, 4, labels=False)):
                rows.append(
                    {
                        "model": arm,
                        "target": t,
                        "quartile": label + 1,
                        "observations": len(g),
                        "predicted": g[arm + "_" + t].mean(),
                        "observed": g[t].mean(),
                        "large": g.large.mean(),
                        "net": g.net.mean(),
                    }
                )
    pd.DataFrame(rows).to_csv(REPORT / "quartiles.csv", index=False)


def chart():
    p = pd.read_csv(DOC / "portfolios.csv")
    navy, teal, orange = "#1a3551", "#006e69", "#b84817"
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7))
    fig.subplots_adjust(left=0.145, right=0.96, top=0.74, bottom=0.18, wspace=0.31)
    fig.text(0.05, 0.90, "Le résultat dépend de la durée observée", color=navy, fontsize=19, weight="bold")
    fig.text(
        0.05,
        0.825,
        "Écart de capital final par rapport à B29, en dollars   /   Capital initial de 4 000 $   /   Simulation 2021–2026",
        color=navy,
        fontsize=10,
    )
    y = np.arange(5)
    for ax, bp in zip(axes, (8, 18), strict=True):
        values = p[p.bp == bp].set_index("arm").end
        delta = values - values["reference"]
        ax.axvline(0, color=navy, lw=1)
        for ordered, arm, last, c, title in [
            (False, "summary", "summary", teal, "Résumés"),
            (True, "path", "e13", orange, "Trajectoires ordonnées"),
        ]:
            d = delta.loc[[arm + str(h) for h in WINDOWS] + [last]]
            a = y + (0.15 if ordered else -0.15)
            ax.barh(a, d, height=0.27, color=c, label=title)
            for i, v in enumerate(d):
                ax.text(
                    v + (35 if v >= 0 else -35),
                    a[i],
                    f"{v:+,.0f}".replace(",", " "),
                    va="center",
                    ha="left" if v >= 0 else "right",
                    fontsize=9,
                    color=c,
                )
        ax.set_yticks(y, ["5 séances", "10 séances", "20 séances", "60 séances", "Moyenne*"])
        ax.set_xticks([])
        ax.set_xlim(-2520, 1240)
        ax.invert_yaxis()
        ax.set_title(
            f"Frais de {bp / 100:.2f} % par côté".replace(".", ","), loc="left", color=navy, fontsize=12, weight="bold"
        )
        ax.tick_params(length=0, pad=6, colors=navy)
        ax.spines[:].set_visible(False)
    axes[0].legend(frameon=False, loc="upper left", bbox_to_anchor=(-0.32, -0.09), ncol=2, fontsize=10)
    fig.text(0.49, 0.065, "* Moyenne des prévisions des quatre durées avant achat.", fontsize=9, color=navy)
    fig.savefig(REPORT / "horizons.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    verify()
    REPORT.mkdir(exist_ok=True)
    robustness()
    chart()
