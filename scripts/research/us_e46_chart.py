"""Results among eligible E44 trades and incremental realized profit in E46."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from scripts.research.us_e46_resistance import DOC


def chart():
    x = pd.read_csv(DOC / "severe.csv").query('bp==8 and eligible46 and status=="closed"')
    y = x[x.restored].sort_values("entry")
    group = x.votes46.where(x.covered, -1).clip(upper=3)
    counts = pd.crosstab(group, np.select([x.net.lt(0), x.net.ge(0.15)], [0, 2], default=1)).reindex(
        index=[3, 2, 1, 0, -1], columns=[0, 1, 2], fill_value=0
    )
    ink, gray = "#142e48", "#50657a"
    colors = ["#bc4a39", "#98b7d5", "#007564"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.5), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.133, right=0.975, bottom=0.233, top=0.69, wspace=0.31)
    fig.text(0.035, 0.90, "E46   /   Un seul grand gagnant renforcé sur seize", fontsize=21, weight="bold", color=ink)
    fig.text(
        0.035,
        0.829,
        "Marché très dégradé et SPY en baisse sur 3 séances    •    Janvier 2023 – octobre 2026    •    Frais de 0,08 % par côté",
        fontsize=11,
        color=gray,
    )
    for ax in [a, b]:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor=ink, pad=6)
        ax.set_xticks([])
        ax.invert_yaxis()
    a.set_title(
        "92 achats clôturés, par nombre d’horizons favorables",
        loc="left",
        fontsize=11,
        color=ink,
        weight="bold",
        pad=16,
        x=-0.24,
    )
    a.set_yticks(range(5), ["3 ou 4  ·  E46", "2", "1", "0", "Sans secteur¹"])
    a.get_yticklabels()[0].set_weight("bold")
    a.set_xlim(0, 46)
    left = np.zeros(5)
    for j, c in enumerate(colors):
        values = counts[j].to_numpy()
        a.barh(range(5), values, left=left, height=0.63, color=c)
        for i, v in enumerate(values):
            if v:
                a.text(
                    left[i] + v / 2,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    fontsize=9,
                    color=ink if j == 1 else "white",
                    weight="bold",
                )
        left += values
    a.legend(
        handles=[
            Patch(facecolor=c, label=t)
            for c, t in zip(colors, ["Perte", "De 0 à moins de 15 %", "Au moins 15 %"], strict=True)
        ],
        ncols=3,
        loc="upper left",
        bbox_to_anchor=(-0.27, -0.036),
        frameon=False,
        fontsize=9,
        handlelength=1.1,
        columnspacing=1.1,
    )
    b.set_title(
        "Gain supplémentaire par achat renforcé", loc="left", fontsize=11, color=ink, weight="bold", pad=16, x=-0.12
    )
    b.set_xlim(-295, 2030)
    b.set_yticks(range(len(y)), y.symbol)
    b.axvline(0, color=gray, lw=0.7)
    b.barh(range(len(y)), y.difference, color=np.where(y.difference > 0, colors[2], colors[0]), height=0.63)
    for i, delta in enumerate(y.difference):
        b.text(max(0, delta) + 45, i, f"{delta:+,.0f} $".replace(",", " "), va="center", color=ink, weight="bold")
    b.text(
        0.125,
        -0.125,
        f"Écart total sur ces cinq achats    {y.difference.sum():+,.0f} $".replace(",", " "),
        transform=b.transAxes,
        fontsize=10,
        color=ink,
        weight="bold",
    )
    fig.text(
        0.035,
        0.046,
        "¹ Aucun ETF assez corrélé ou historique insuffisant. Les résultats à gauche sont ceux d’E44. À droite, chaque écart compare E46 à E44.",
        color=gray,
        fontsize=9.5,
    )
    fig.savefig(DOC / "e46.png", dpi=135)
    plt.close(fig)
