"""Visualize the timing of the 16 large gains, using E44 amounts as reference."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e45_rebond import DOC


def chart():
    z = pd.read_csv(DOC / "severe.csv")
    ink, base, teal, muted, orange = "#132e45", "#92a6ba", "#007764", "#526c7c", "#c54f25"
    fig = plt.figure(figsize=(11, 6.1), facecolor="white")
    fig.text(0.073, 0.915, "E45   /   Le signal manque les 16 grands gagnants", fontsize=19, weight="bold", color=ink)
    fig.text(
        0.073,
        0.856,
        "113 achats clôturés en marché très dégradé   ·   Janvier 2023 à octobre 2026   ·   Frais de 0,08 % par côté",
        color=muted,
        fontsize=11,
    )
    ax = fig.add_axes([0.09, 0.24, 0.86, 0.49])
    ax.axvspan(0, max(z.ret3.max() * 100 + 1, 2), color="#fff3eb")
    ax.axhline(15, color=teal, alpha=0.6, ls="--", lw=1)
    ax.axvline(0, color=ink, lw=0.9)
    ax.axhline(0, color="#b6c4ce", lw=0.8)
    for mask, c, label in [
        (~z.big & ~z.restored, base, "Autres achats"),
        (z.big, teal, "Gains nets ≥ 15 %"),
        (z.restored, orange, "Renforcés par E45"),
    ]:
        g = z[mask]
        ax.scatter(
            g.ret3 * 100,
            g.net * 100,
            c=c,
            s=62 if c != base else 38,
            edgecolor="white",
            linewidth=0.65,
            label=f"{label}  ({len(g)})",
            zorder=3,
        )
    ax.legend(
        loc="lower left", bbox_to_anchor=(0, 1.015), borderaxespad=0, frameon=False, ncol=3, fontsize=10, labelcolor=ink
    )
    ax.text(
        0.99,
        0.93,
        "SPY en hausse sur 3 séances",
        transform=ax.transAxes,
        ha="right",
        color=orange,
        fontsize=10,
        weight="bold",
    )
    ax.set_xlim(z.ret3.min() * 100 - 0.8, z.ret3.max() * 100 + 0.8)
    ax.set_ylim(min(-9, z.net.min() * 100 - 2), z.net.max() * 100 + 4)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda n, _: f"{n:g} %".replace("-", "−")))
    ax.tick_params(length=0, pad=7, colors=muted, labelsize=9)
    ax.spines[:].set_visible(False)
    ax.set_ylabel("Gain ou perte par achat E44", labelpad=9, color=ink)
    ax.set_xlabel("Variation du SPY sur les 3 séances précédant l’achat", labelpad=11, color=ink)
    fig.text(
        0.073,
        0.06,
        "Le SPY devait être en hausse pour qu’E45 augmente la taille d’un achat. Aucun des 16 grands gagnants ne remplissait cette condition.",
        color=muted,
        fontsize=9.6,
    )
    fig.savefig(DOC / "e45.png", dpi=125)
    plt.close(fig)
