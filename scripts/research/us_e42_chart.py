"""E42 historical comparison at the primary fee assumption."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e42_risque import DOC, e41


def chart(nav, summary):
    ink, base, teal, muted = "#132e45", "#5777ad", "#007764", "#526c7c"
    fig = plt.figure(figsize=(11, 6.6), facecolor="white")
    fig.text(0.075, 0.926, "E42   /   Dimensionner les achats LONG", fontsize=20, weight="bold", color=ink)
    fig.text(
        0.075,
        0.87,
        "Capital à la clôture en milliers de dollars   ·   Du 3 janvier 2023 au 1ᵉʳ octobre 2026   ·   Frais de 0,08 % par côté",
        color=muted,
        fontsize=11,
    )
    ax = fig.add_axes([0.075, 0.345, 0.77, 0.46])
    ax.axvspan(mdates.datestr2num(e41.HIGH), mdates.datestr2num(e41.LOW), color="#fcebd6", zorder=0)
    ax.set_ylim(90, 490)
    ax.set_xlim(nav.index.min(), nav.index.max())
    ax.set_yticks(range(100, 481, 100))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda n, _: f"{n:.0f}"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(
        FuncFormatter(
            lambda n, _: ("janv. " if mdates.num2date(n).month == 1 else "juil. ") + mdates.num2date(n).strftime("%Y")
        )
    )
    ax.tick_params(length=0, pad=9, colors=muted, labelsize=9)
    ax.grid(axis="y", color="#dce4ea", lw=0.8)
    ax.spines[:].set_visible(False)
    ax.text(0.55, 0.925, "Baisse étudiée", transform=ax.transAxes, color="#995411", fontsize=9, ha="center")
    for name, color in [("B29", base), ("E42", teal)]:
        curve = nav[f"{name}_8"] / 1000
        ax.plot(curve, color=color, lw=1.6)
        end = curve.iloc[-1]
        ax.plot(curve.index[-1], end, "o", color=color, clip_on=False)
        label = f"{name}   {end:.1f}".replace(".", ",")
        ax.annotate(
            label,
            (curve.index[-1], end),
            xytext=(9, 0),
            textcoords="offset points",
            va="center",
            color=color,
            fontsize=11,
            weight="bold",
        )
    a, b = summary.loc[("E42", 8)], summary.loc[("B29", 8)]
    for x, head, value in [
        (0.075, "Avance finale", f"{a.delta:+,.0f} $".replace(",", " ")),
        (0.36, "Recul maximal en séance", f"{b.intraday_dd:.2%}  →  {a.intraday_dd:.2%}"),
        (0.705, "Gains des grands gagnants", f"{a.winner_share:.1%} conservés"),
    ]:
        fig.text(x, 0.19, head, fontsize=11, color=muted)
        fig.text(
            x,
            0.134,
            value.replace(".", ",").replace("%", " %").replace("-", "−"),
            fontsize=14,
            color=ink,
            weight="bold",
        )
    fig.text(
        0.075,
        0.052,
        "Simulation historique   ·   656 achats communs   ·   Avantage statistique non confirmé au seuil de 5 %",
        color=muted,
        fontsize=10,
    )
    fig.savefig(DOC / "e42.png", dpi=130)
    plt.close(fig)
