"""Capital, drawdown and winter loss comparison at ordinary costs."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scripts.research.us_e44_regime import DOC


def chart(runs):
    ink, base, teal, muted, blue = "#132e45", "#8598a9", "#007764", "#526c7c", "#436aa6"
    fig = plt.figure(figsize=(11.5, 5.7), facecolor="white")
    fig.text(0.045, 0.903, "E44   /   Une baisse amortie, des gains réduits", fontsize=20, weight="bold", color=ink)
    fig.text(
        0.045,
        0.84,
        "Du 3 janvier 2023 au 1ᵉʳ octobre 2026   ·   Frais de 0,08 % par achat ou vente",
        color=muted,
        fontsize=12,
    )
    arms = ["B29", "E42", "E43", "switch", "E44"]
    labels = ["B29", "E42", "E43", "Bascule seule", "E44"]
    colors = [base, base, base, blue, teal]
    data = runs.query("bp==8").set_index(["period", "arm"])
    x = data.loc["main"].loc[arms]
    winter = data.loc["winter"].loc[arms]
    for k, (left, title, values, limit) in enumerate(
        [
            (0.19, "Capital final", x.end, 445000),
            (0.49, "Recul maximal", x.intraday_dd.abs(), 0.25),
            (0.75, "Baisse 2024–2025", winter.ret.abs(), 0.25),
        ]
    ):
        ax = fig.add_axes([left, 0.245, 0.21 if k == 0 else 0.18, 0.46])
        ax.set_xlim(0, limit * 1.35)
        ax.set_ylim(4.5, -0.5)
        ax.barh(np.arange(5), values, color=colors, height=0.49)
        ax.set_axis_off()
        ax.set_title(title, fontsize=12, weight="bold", loc="left", color=ink, pad=12)
        for i, v in enumerate(values):
            color = colors[i] if i >= 3 else ink
            weight = "bold" if i >= 3 else "normal"
            if k == 0:
                ax.text(-0.06 * limit, i, labels[i], ha="right", va="center", color=color, fontsize=11, weight=weight)
            txt = f"{v:,.0f} $".replace(",", " ") if k == 0 else f"−{v * 100:.2f} %".replace(".", ",")
            ax.text(v + 0.04 * limit, i, txt, va="center", color=color, fontsize=10.5, weight=weight)
    fig.text(
        0.045,
        0.142,
        "La bascule seule alterne entre E43 et E42. E44 réduit encore les achats de 25 % dès trois alertes.",
        fontsize=11,
        color=ink,
    )
    fig.text(
        0.045,
        0.075,
        "La baisse du 27 novembre 2024 au 4 avril 2025 est rejouée avec les mêmes positions de départ.",
        color=muted,
        fontsize=10,
    )
    fig.savefig(DOC / "e44.png", dpi=130)
    plt.close(fig)
