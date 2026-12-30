"""Show capital and protection separately for every prespecified E41 variant."""

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.research.us_e41_tailles import DOC, MAIN, SIZES


def signed(v, decimals):
    return f"{v:+,.{decimals}f}".replace(",", " ").replace(".", ",").replace("-", "−")


def main():
    runs = pd.read_csv(DOC / "summary.csv").query("bp==8").set_index("arm")
    navy, gray = "#13304a", "#4d6379"
    colors = ["#3869a5", "#008273", "#b95727"]
    fig = plt.figure(figsize=(12, 7.1))
    fig.text(
        0.045, 0.921, "E41    /    Que gagne-t-on en réduisant les achats ?", fontsize=20, color=navy, weight="bold"
    )
    fig.text(
        0.046,
        0.863,
        "Écart face à B29, frais de 0,08 % à chaque achat et vente. Les barres à droite du zéro favorisent E41.",
        color=gray,
        fontsize=11.4,
    )
    for x, label, color in zip(
        (0.20, 0.46, 0.72), ("75 % investis", "50 % investis", "0 % investis"), colors, strict=True
    ):
        fig.text(x, 0.79, "■  " + label, color=color, fontsize=12, weight="bold")
    ys = np.arange(len(MAIN)) * 1.28
    labels = ["E39\nDivergence", "E40\n3 variations", "E40\n5 variations", "E40\n10 variations", "E40\n20 variations"]
    for left, winter in ((0.15, False), (0.60, True)):
        fig.text(
            left,
            0.718,
            "Baisse évitée en points" if winter else "Écart de capital final en $",
            fontsize=13.2,
            color=navy,
            weight="bold",
        )
        fig.text(
            left,
            0.678,
            "Du 27 nov. 2024 au 4 avr. 2025, même départ" if winter else "Au 1er octobre 2026, B29 clôture à 380 035 $",
            fontsize=9.6,
            color=gray,
        )
        ax = fig.add_axes([left, 0.118, 0.355, 0.532])
        ax.set_xlim((-3.05, 4.22) if winter else (-82000, 39000))
        for y in ys[1::2]:
            ax.axhspan(y - 0.61, y + 0.61, color="#f2f6f9", lw=0)
        ax.axvline(0, color="#7b90a3", lw=1)
        for j, size in enumerate(SIZES):
            frame = runs.loc[[f"{k}_{size}" for k in MAIN]]
            values = (frame.same_start - runs.at["B29", "same_start"]) * 100 if winter else frame.delta
            pos = ys + (j - 1) * 0.32
            ax.barh(pos, values, color=colors[j], height=0.23)
            for y, v in zip(pos, values, strict=True):
                x = v + (0.085 if winter else 1300) * (1 if v >= 0 else -1)
                text = signed(v, 2 if winter else 0) if abs(v) > 1e-8 else "0,00"
                ax.text(x, y, text, ha="right" if v < 0 else "left", va="center", color=navy, fontsize=9.5)
        ax.set_ylim(ys[-1] + 0.6, -0.6)
        ax.set_yticks(ys, [""] * len(ys) if winter else labels, fontsize=10, color=navy)
        ax.spines[:].set_visible(False)
        ax.tick_params(left=False, pad=10)
        ax.xaxis.set_visible(False)
    fig.text(
        0.046,
        0.042,
        "Seuls les achats signalés sont réduits. Le solde reste disponible pour les séances suivantes. Aucun titre de remplacement.",
        color=gray,
        fontsize=10,
    )
    fig.savefig(DOC / "e41.png", dpi=128)
    plt.close(fig)


if __name__ == "__main__":
    main()
