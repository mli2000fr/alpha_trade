"""Two views of score calibration and time-delayed alerts."""

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

NAVY, GRAY, GREEN, RED, BLUE = "#142f46", "#486078", "#00786a", "#b94824", "#2364ac"


def style(ax):
    ax.tick_params(length=0, pad=6, colors=GRAY, labelsize=9)
    ax.grid(axis="y", color="#dee5ea")
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)


def draw(data, doc):
    z = data["daily"]
    z = z[(z.batch == "B29") & z.date.between("2024-11-01", "2025-04-30")].set_index("date")
    fig = Figure(figsize=(11.5, 6.6), dpi=140, facecolor="white")
    fig.text(
        0.055, 0.923, "E78    |    Quand le classement LONG s’est-il inversé ?", size=17, weight="bold", color=NAVY
    )
    fig.text(
        0.055,
        0.853,
        "B29    ·    Rendement net des dix premiers moins celui des dix derniers. Sous zéro, les derniers font mieux.",
        color=GRAY,
        size=11,
    )
    ax = fig.add_axes([0.09, 0.29, 0.86, 0.46])
    style(ax)
    t = np.arange(len(z))
    for j in t[z.alarm]:
        ax.axvspan(j - 0.5, j + 0.5, facecolor="#f9dccb", edgecolor="none", zorder=-1)
    ax.axhline(0, color=GRAY, lw=1)
    for n, color in ((5, "#8baabc"), (20, BLUE), (60, GREEN)):
        ax.plot(t, z[f"spread{n}"] * 100, label=f"{n} séances", color=color, lw=2.2 if n != 5 else 1.4)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g} pt"))
    idx = np.flatnonzero(~z.index.to_period("M").duplicated())
    ax.set_xticks(idx, ["Nov. 2024", "Déc.", "Jan. 2025", "Févr.", "Mars", "Avril"])
    ax.set_xlim(-0.5, len(t) - 0.5)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005), frameon=False, ncol=3, fontsize=10)
    fig.text(0.76, 0.782, "Fond orange   ·   Alerte active", size=10, color=RED)
    fig.text(
        0.055,
        0.145,
        "Les courbes montrent les résultats disponibles à chaque clôture. Un résultat définitif arrive onze séances après le signal.",
        size=10,
        color=NAVY,
    )
    fig.text(
        0.055,
        0.083,
        "L’alerte demande trois horizons négatifs sur cinq pendant trois clôtures consécutives. Les horizons de 10 et 40 séances participent au vote.",
        size=9.4,
        color=GRAY,
    )
    fig.savefig(doc / "e78.png")

    fig = Figure(figsize=(11, 5.3), dpi=140, facecolor="white")
    fig.text(0.05, 0.91, "E78    |    Score LONG et fréquence de réussite observée", size=17, weight="bold", color=NAVY)
    fig.text(
        0.05,
        0.833,
        "Candidats Oracle avec score   ·   Une prévision bien calibrée se place sur la diagonale.",
        size=11,
        color=GRAY,
    )
    for j, (batch, title) in enumerate(
        [("B29", "B29    ·    2022 à septembre 2026"), ("E49", "E49    ·    Janvier à octobre 2026")]
    ):
        ax = fig.add_axes([0.085 + j * 0.47, 0.226, 0.385, 0.48])
        style(ax)
        ax.set_title(title, loc="left", color=NAVY, weight="bold", pad=10, fontsize=11)
        bins = data["ranges"]
        b = bins[(bins.batch == batch) & (bins.scope == "pool") & (bins.n >= 30)]
        ax.plot([0, 1], [0, 1], color=GRAY, ls="--", lw=1)
        ax.plot(b.score, b.observed, color=BLUE, lw=2, marker="o")
        ax.plot(b.score, b.corrected, color=GREEN, lw=1.6, marker="s", ms=4)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xlabel("Score brut moyen de la tranche", color=GRAY)
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_formatter(FuncFormatter(lambda x, _: f"{100 * x:.0f} %"))
    fig.text(0.08, 0.063, "Bleu   ·   Réussite observée", color=BLUE, size=10)
    fig.text(0.38, 0.063, "Vert   ·   Score corrigé par tranche", color=GREEN, size=10)
    fig.text(0.73, 0.063, "30 observations minimum", color=GRAY, size=9)
    fig.savefig(doc / "calibration.png")
