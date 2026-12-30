"""Paired B5 contrasts to the same protected accounts, in USD."""

from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from scripts.research.us_e71_chart import amount
from scripts.research.us_e72_replay import RESTORE


def draw(resistance, checks, path):
    arms = list(RESTORE)
    labels = ["E72-A    25 %", "E72-B    50 %", "E72-C    75 %", "E71-D  100 %"]
    navy, blue, amber, muted = "#172e4a", "#006b79", "#b64a20", "#425a71"
    fig = Figure(figsize=(11, 4.9), dpi=140, facecolor="white")
    fig.text(0.04, 0.90, "E72   |   Quelle part de l’avantage dépend de STX ?", color=navy, size=18, weight="bold")
    fig.text(
        0.04,
        0.82,
        "Écart de capital final face à E68-C, en USD   •   B5   •   0,08 % de frais par côté   •   16 octobre 2026",
        color=muted,
        size=11,
    )
    handles = [
        Line2D([], [], marker=shape, linestyle="", color=color, markersize=8)
        for shape, color in [("o", blue), ("D", amber)]
    ]
    fig.legend(
        handles,
        ["Règle appliquée à tous les titres", "STX acheté au montant protégé"],
        loc="upper left",
        bbox_to_anchor=(0.027, 0.79),
        frameon=False,
        ncol=2,
        fontsize=11,
        labelcolor=navy,
        handletextpad=0.3,
    )
    panes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.18, right=0.985, top=0.59, bottom=0.18, wspace=0.06)
    for i, (ax, period, title) in enumerate(
        zip(panes, ["continuous", "fresh"], ["Départ le 5 janvier", "Départ le 18 juin"], strict=True)
    ):

        def pick(frame, period=period):
            return (
                frame[(frame.selection == "B5") & (frame.bp == 8) & (frame.period == period)].set_index("arm").loc[arms]
            )

        full = pick(resistance).delta
        protected = pick(checks[checks.symbol == "STX"]).vs_C
        ax.set_title(title, pad=12, color=navy, weight="bold", size=12)
        ax.set_xlim(-1950, 2900)
        ax.set_ylim(3.5, -0.5)
        ax.set_yticks(range(4), labels if not i else [""] * 4, color=navy, size=11)
        ax.tick_params(length=0, pad=8)
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
        for y in (0, 2):
            ax.axhspan(y - 0.5, y + 0.5, color="#f1f5f8", zorder=-1)
        ax.axvline(0, color="#8095a9", lw=1)
        for y, (x1, x2) in enumerate(zip(protected, full, strict=True)):
            ax.plot([x1, x2], [y, y], color="#aabecd", lw=2, zorder=1)
            for x, shape, color, direction in [(x1, "D", amber, -1), (x2, "o", blue, 1)]:
                ax.plot(x, y, marker=shape, color=color, markersize=7, zorder=3)
                ax.text(
                    x + direction * 125,
                    y,
                    amount(x),
                    color=color,
                    size=10,
                    weight="bold",
                    bbox={"facecolor": "#f1f5f8" if y % 2 == 0 else "white", "edgecolor": "none", "pad": 0.6},
                    va="center",
                    ha="left" if direction > 0 else "right",
                )
    fig.text(
        0.04,
        0.07,
        "Les pourcentages indiquent la part de la réduction annulée. Les deux simulations conservent STX dans la sélection.",
        size=10,
        color=muted,
    )
    fig.savefig(path)
