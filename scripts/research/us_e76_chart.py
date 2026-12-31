"""Plot two June starts on common scales."""

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter


def draw(daily, path):
    navy, gray = "#16304b", "#46617a"
    fig = Figure(figsize=(11.6, 5.6), dpi=140, facecolor="white")
    fig.text(
        0.055,
        0.91,
        "E76    |    L’effet du point de départ sur les deux répartitions dynamiques",
        weight="bold",
        size=16,
        color=navy,
    )
    fig.text(
        0.055,
        0.837,
        "Écart de capital face au 50/50 à chaque clôture, en dollars. Au-dessus de zéro, la variante fait mieux.",
        size=11,
        color=gray,
    )
    data = daily[(daily.bp == 8) & (daily.month == "all")]
    colors = {"B": "#be5221", "C": "#006c85"}
    for i, (period, title) in enumerate(
        [("fork", "Positions du 17 juin conservées"), ("fresh", "Départ avec 100 000 $ en liquidités")]
    ):
        ax = fig.add_axes([0.09 + i * 0.46, 0.248, 0.365, 0.46])
        z = data[data.period == period].pivot(index="date", columns="arm", values="nav")
        ax.set_title(title, loc="left", weight="bold", size=12, color=navy, pad=14)
        ax.axhline(0, color=gray, lw=1)
        for arm, label in [("B", "B · 5 séances"), ("C", "C · 5, 10 et 20 séances")]:
            curve = np.r_[0, (z[arm] - z.A).values]
            ax.plot(curve, color=colors[arm], label=label, lw=2)
            ax.scatter(len(z), curve[-1], s=22, color=colors[arm])
        ax.set_xticks(
            [1, *(next(j + 1 for j, dt in enumerate(z.index) if dt[5:7] == n) for n in ("07", "08", "09", "10")), 84],
            ["18 juin", "Juil.", "Août", "Sept.", "Oct.", "16 oct."],
        )
        ax.tick_params(length=0, colors=gray, labelsize=9, pad=5)
        ax.set_xlim(0, 86)
        ax.grid(axis="y", color="#dce4e8", lw=0.8)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " ").replace("-", "−")))
        for spine in ax.spines.values():
            spine.set_visible(False)
        if i == 0:
            left = ax
        else:
            lo, hi = min(left.get_ylim()[0], ax.get_ylim()[0]), max(left.get_ylim()[1], ax.get_ylim()[1])
            left.set_ylim(lo, hi)
            ax.set_ylim(lo, hi)
    fig.legend(
        *left.get_legend_handles_labels(),
        loc="center",
        bbox_to_anchor=(0.50, 0.123),
        ncol=2,
        frameon=False,
        fontsize=11,
    )
    fig.text(
        0.055,
        0.037,
        "84 séances du 18 juin au 16 octobre 2026   •   Frais de 0,08 % par côté   •   Transferts limités aux liquidités disponibles",
        size=10,
        color=gray,
    )
    fig.savefig(path)
