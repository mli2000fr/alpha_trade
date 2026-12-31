"""Visualize B5 realized outcomes against information available before entry."""

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from scripts.research.us_e70_gagnants import DOC


def plot():
    x = pd.read_csv(DOC / "labels.csv")
    x = x[(x.selection == "B5") & (x.bp == 8) & x.reduced].copy()
    if x[["relative5", "relative20"]].isna().any().any():
        raise ValueError("Missing price comparison")
    x["short"] = 100 * x.relative5
    x["long"] = 100 * x.relative20
    navy, teal, red, gray = "#163653", "#008171", "#b33e30", "#879cad"
    fig = Figure(figsize=(10.8, 6.35), dpi=140)
    fig.text(
        0.04,
        0.925,
        "E70    |    Où se trouvaient les grands gagnants avant l’achat ?",
        size=16,
        color=navy,
        weight="bold",
    )
    fig.text(
        0.04,
        0.86,
        "B5 en 2026    •    40 achats clôturés dont E68-C a réduit la taille    •    Écarts de rendement face à SPY",
        size=11,
        color="#405b71",
    )
    ax = fig.add_axes([0.105, 0.255, 0.85, 0.55])
    ax.set_xlim(-26, 12)
    ax.set_ylim(-43, 28)
    ax.fill_between([-26, 0], -43, 0, color="#e7f4f2")
    ax.axhline(0, color="#738fa2", lw=1)
    ax.axvline(0, color="#738fa2", lw=1)
    ax.set_axisbelow(True)
    ax.grid(color="#dce4ec", lw=0.6)
    for mask, color, size, marker in (
        (~x.large & ~x.E, gray, 57, "o"),
        (x.large, teal, 118, "o"),
        (x.E, red, 115, "D"),
    ):
        ax.scatter(
            x.loc[mask, "short"],
            x.loc[mask, "long"],
            color=color,
            s=size,
            marker=marker,
            edgecolor="white",
            linewidth=1,
            zorder=3,
        )
    labels = {"2026-02-24": (-25, -10), "2026-07-17": (-22.8, -36), "2026-09-16": (-11.5, -33), "2026-09-09": (2.4, 11)}
    for t in x[x.large | x.E].itertuples():
        color = teal if t.large else red
        ax.annotate(
            f"{t.symbol}  {100 * t.ret:+.1f} %".replace(".", ",").replace("-", "−"),
            xy=(t.short, t.long),
            xytext=labels[t.entry],
            size=10,
            weight="bold",
            color=color,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": "none", "alpha": 0.93},
            arrowprops={"arrowstyle": "-", "color": color, "lw": 1.1, "shrinkB": 6},
            zorder=5,
        )
    ax.set_xlabel("Écart sur 5 séances (points de pourcentage)", labelpad=9, color=navy)
    ax.set_ylabel("Écart sur 20 séances (points)", labelpad=9, color=navy)
    ax.tick_params(length=0, pad=5, colors="#42586b")
    ax.spines[:].set_visible(False)
    legend = [
        Line2D([], [], marker=shape, color=color, lw=0, markersize=9, label=label)
        for color, shape, label in [
            (teal, "o", "Gain net d’au moins 15 %"),
            (red, "D", "Signal de trois indicateurs"),
            (gray, "o", "Autres achats"),
        ]
    ]
    fig.legend(handles=legend, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.075), labelcolor=navy)
    fig.text(
        0.04,
        0.04,
        "La zone verte indique un retard sur les deux durées. Les pourcentages annotés sont les résultats ultérieurs du témoin N.",
        size=9.7,
        color="#405b71",
    )
    fig.savefig(DOC / "e70.png")
