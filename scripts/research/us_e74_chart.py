"""Path of the advantage over uniform 90% sizing for resumed portfolios."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter


def draw(daily, path):
    navy, muted, teal, orange = "#162e48", "#485f75", "#007764", "#b24b31"
    fig = Figure(figsize=(11, 5.25), dpi=140, facecolor="white")
    fig.text(
        0.055, 0.907, "E74   |   Avantage sur les achats à 90 % du montant prévu", size=17, weight="bold", color=navy
    )
    fig.text(
        0.055,
        0.835,
        "Écart de capital en USD à chaque clôture   •   Positions conservées le 17 juin 2026   •   Frais de 0,08 % par côté",
        color=muted,
        size=10.5,
    )
    axes = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=0.095, right=0.965, wspace=0.10, bottom=0.22, top=0.69)
    for ax, (selection, name) in zip(axes, [("C5", "C5  +  E71-D"), ("B5", "B5  +  E68-C")], strict=True):
        df = daily[daily.selection == selection].sort_values("date")
        dates = pd.to_datetime(df.date)
        t = np.arange(len(df))
        y = df.gap.to_numpy()
        ax.set_title(name, weight="bold", color=navy, pad=14, size=12)
        ax.set_xlim(0, len(df) + 13)
        ax.set_ylim(-2000, 4200)
        ax.set_xticks(
            [0, *[np.flatnonzero(dates.dt.month == m)[0] for m in range(7, 11)]],
            ["18 juin", "juil.", "août", "sept.", "oct."],
        )
        ax.tick_params(length=0, pad=7, labelcolor=muted, labelsize=9)
        ax.spines[:].set_visible(False)
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", " ").replace("-", "−"))
        )
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e1e8ec")
        ax.axhline(0, color="#7d92a6", lw=1)
        for mask, color in [(y >= 0, teal), (y < 0, orange)]:
            ax.fill_between(t, 0, y, where=mask, color=color, alpha=0.16, interpolate=True)
        ax.plot(t, y, color=navy, lw=1.6)
        marker = np.argmax(np.abs(df.change.to_numpy()))
        ax.scatter([marker], [y[marker]], color=orange, s=35, zorder=5, edgecolors="white")
        ax.annotate(
            f"{dates.iloc[marker].day} "
            + {6: "juin", 7: "juil.", 8: "août", 9: "sept.", 10: "oct."}[dates.iloc[marker].month],
            (marker, y[marker]),
            (marker - 16, 3510),
            ha="right",
            color=orange,
            weight="bold",
            size=9,
            arrowprops={"arrowstyle": "-", "color": orange},
        )
        ax.scatter([t[-1]], [y[-1]], color=teal, zorder=4, s=28)
        ax.text(t[-1] + 1.7, y[-1], f"{y[-1]:+,.0f}".replace(",", " "), va="center", size=10, weight="bold", color=teal)
    fig.text(
        0.055,
        0.061,
        "Au-dessus de zéro, la règle dynamique conserve plus de capital. Les deux comptes dynamiques ont perdu de la valeur sur la période.",
        size=9.7,
        color=muted,
    )
    fig.savefig(path)
