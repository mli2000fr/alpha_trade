"""Plot the main comparisons only."""

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.research.us_e40_degradation import ARMS, DOC, OUT


def main():
    navy, gray = "#153451", "#516b80"
    colors = [navy, "#486eb4", "#c86435", "#008375", "#95639d"]
    labels = ["B29", "3 variations", "5 variations", "10 variations", "20 variations"]
    arms = ["B29", *ARMS]
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    stats = pd.read_csv(DOC / "portfolios.csv").query("bp==8").set_index("arm").loc[arms]
    fig = plt.figure(figsize=(12, 7.8))
    fig.text(
        0.055,
        0.929,
        "E40    /    La baisse du score LONG justifie-t-elle un refus ?",
        fontsize=20,
        weight="bold",
        color=navy,
    )
    fig.text(
        0.055,
        0.878,
        "Capital simulé en milliers de dollars     •     100 000 $ au départ en 2021     •     Frais de 0,08 % par côté",
        fontsize=12,
        color=gray,
    )
    ax = fig.add_axes([0.09, 0.5, 0.855, 0.319])
    ax.axvspan(pd.Timestamp("2024-11-27"), pd.Timestamp("2025-04-04"), color="#f4e8d8")
    for i, arm in enumerate(arms):
        ax.plot(nav.index, nav[f"{arm}_8"] / 1000, label=labels[i], c=colors[i], lw=2 if not i else 1.15, zorder=6 - i)
    ax.set_xlim(nav.index.min(), nav.index.max())
    ax.set_ylim(40, 455)
    ax.set_yticks([100, 200, 300, 400])
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=10, labelcolor="linecolor")
    fig.text(0.09, 0.391, "Capital final au 1er octobre 2026", fontsize=13, color=navy, weight="bold")
    fig.text(0.57, 0.391, "Perte pendant la période en beige", fontsize=13, color=navy, weight="bold")
    fig.text(0.57, 0.354, "Mêmes positions au 27 nov. 2024, jusqu’au 4 avr. 2025", fontsize=10, color=gray)
    fig.text(0.09, 0.354, "Comptes autonomes depuis janvier 2022", fontsize=10, color=gray)
    y = np.arange(5)
    for x, values, limit, percent in [(0.09, stats.end / 1000, 475, False), (0.57, -stats.same_start, 0.30, True)]:
        a = fig.add_axes([x, 0.093, 0.37, 0.229])
        a.barh(y, values, color=colors, height=0.62)
        for i, v in enumerate(values):
            txt = f"−{100 * v:.2f} %".replace(".", ",") if percent else f"{1000 * v:,.0f} $".replace(",", " ")
            a.text(v + limit * 0.016, i, txt, va="center", color=navy, fontsize=10, weight="bold")
        a.set_xlim(0, limit)
        a.set_yticks(y, labels, fontsize=9.5)
        a.invert_yaxis()
        a.xaxis.set_visible(False)
    for a in fig.axes:
        a.spines[:].set_visible(False)
        a.tick_params(axis="both", colors=gray, length=0, pad=6)
    ax.yaxis.grid(color="#e0e9ef")
    fig.text(
        0.055,
        0.031,
        "Chaque filtre exige une perte d’au moins 5 points du score et au moins 60 % de variations négatives.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "e40.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
