"""E71 portfolio deltas against E68-C for two independent cash starts."""

import numpy as np
from matplotlib.figure import Figure


def amount(value):
    return f"{value:+,.0f}".replace(",", " ").replace("-", "−") if abs(value) >= 0.5 else "0"


def draw(runs, path):
    x = runs[(runs.selection == "B5") & (runs.bp == 8)]
    labels = [
        "A   Retard sur 5 et 20 séances",
        "B   Baisse qui ralentit",
        "C   Rang Oracle en hausse",
        "D   Per Symbol en hausse",
        "E   Pression vendeuse en baisse",
        "F   Prix et modèle confirment",
    ]
    arms = ["E71" + s for s in "ABCDEF"]
    navy, muted = "#172f49", "#496075"
    fig = Figure(figsize=(11, 5.3), dpi=135, facecolor="white")
    fig.text(0.035, 0.91, "E71   |   Écart de capital final par rapport à E68-C", size=18, weight="bold", color=navy)
    fig.text(
        0.035,
        0.85,
        "B5   •   100 000 USD au départ   •   0,08 % de frais par côté   •   Valeur au 16 octobre 2026",
        color=muted,
        size=11,
    )
    panes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.30, right=0.985, bottom=0.22, top=0.73, wspace=0.06)
    for i, (ax, period, start) in enumerate(zip(panes, ["continuous", "fresh"], ["5 janvier", "18 juin"], strict=True)):
        end = x[x.period == period].set_index("arm").end
        delta = end.loc[arms] - end["C"]
        ax.set_title("Départ le " + start, size=12, color=navy, weight="bold", pad=10)
        ax.set_xlim(-1950, 3100)
        ax.set_ylim(5.5, -0.5)
        ax.set_yticks(range(6), labels if not i else [""] * 6, color=navy, size=10)
        ax.tick_params(length=0, pad=12)
        ax.spines[:].set_visible(False)
        ax.set_xticks([])
        ax.axvline(0, color="#93a2b3", lw=1)
        for y in range(0, 6, 2):
            ax.axhspan(y - 0.5, y + 0.5, color="#f2f6fa", zorder=-1)
        ax.barh(range(6), delta, color=np.where(delta > 0, "#00796a", "#b94c33"), height=0.46)
        for y, v in enumerate(delta):
            ax.text(
                v + (80 if v >= 0 else -80),
                y,
                amount(v),
                va="center",
                ha="right" if v < 0 else "left",
                color=navy,
                size=10,
                weight="bold",
            )
    fig.text(
        0.035,
        0.115,
        "Montants en USD. Une barre verte indique un avantage sur E68-C pour le même départ.",
        color=navy,
        size=10,
    )
    fig.text(
        0.035,
        0.057,
        "Au départ de juin, les six variantes terminent sous les 100 000 USD initiaux.",
        color=muted,
        size=10,
    )
    fig.savefig(path)
