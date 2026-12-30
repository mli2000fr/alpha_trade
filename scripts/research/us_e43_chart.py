"""Paired four-quarter return differences by starting quarter."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e43_deux_tailles import DOC


def chart(paired):
    ink, positive, negative, muted = "#132e45", "#007a68", "#bd542a", "#53677a"
    fig = plt.figure(figsize=(11, 6.6), facecolor="white")
    fig.text(0.07, 0.924, "E43   /   L’avantage dépend de la date de départ", fontsize=19, weight="bold", color=ink)
    fig.text(
        0.07,
        0.865,
        "Écart de rendement sur quatre trimestres, en points  ·  Frais de 0,08 % par côté",
        color=muted,
        fontsize=12,
    )
    z = paired.query("period=='q4' and bp==8").sort_values("start")
    x = np.arange(len(z))
    quarters = pd.to_datetime(z.start).dt.to_period("Q")
    for pos, arm in [(0.53, "B29"), (0.19, "E42")]:
        ax = fig.add_axes([0.07, pos, 0.885, 0.247])
        y = z[f"points_{arm}"].to_numpy()
        ax.set_ylim(-8.6, 16.9)
        ax.set_xlim(-0.65, len(z) - 0.35)
        ax.axhline(0, color=muted, linewidth=0.8)
        ax.bar(x, y, width=0.67, color=np.where(y >= 0, positive, negative))
        for i, v in enumerate(y):
            ax.text(
                i,
                v + (0.65 if v >= 0 else -0.65),
                f"{v:+.1f}".replace(".", ",").replace("-", "−"),
                ha="center",
                va="bottom" if v >= 0 else "top",
                color=positive if v >= 0 else negative,
                fontsize=9,
            )
        ax.text(
            0,
            1.045,
            f"E43 face à {arm}    ·    {(y > 0).sum()} périodes sur {len(y)} en avance",
            transform=ax.transAxes,
            color=ink,
            weight="bold",
            fontsize=12,
        )
        for i, q in enumerate(quarters):
            if q.quarter == 1:
                ax.axvline(i - 0.5, color="#dce4ea", lw=0.8)
        ax.set_yticks([])
        ax.set_xticks(x, [f"T{q.quarter}\n{q.year}" for q in quarters] if arm == "E42" else [])
        ax.tick_params(length=0, pad=6, colors=muted, labelsize=9)
        ax.spines[:].set_visible(False)
    fig.text(
        0.07,
        0.049,
        "Trimestre de départ   ·   Chaque comparaison reprend les mêmes positions B29. Les périodes se chevauchent.",
        color=muted,
        fontsize=10,
    )
    fig.savefig(DOC / "e43.png", dpi=130)
    plt.close(fig)
