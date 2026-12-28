"""Visual comparison of ending balances and confirmation errors on common alerts."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from scripts.research.us_e68_confirmations import DOC


def chart(runs):
    navy, teal, red, gray = "#193651", "#087c73", "#b3412f", "#d5e0e6"
    x = runs[(runs.selection == "B5") & (runs.period == "continuous") & (runs.bp == 8)].set_index("arm")
    data = pd.read_csv(DOC / "events.csv")
    events = data[(data.selection == "B5") & (data.bp == 8) & (data.horizon == 10)]
    rows = list("ABCDE")
    diff = x.loc[rows, "end"] - x.at["I", "end"]
    fig = Figure(figsize=(12, 5.25), dpi=140)
    fig.text(0.035, 0.905, "E68    |    Cinq façons de confirmer une reprise", size=18, color=navy, weight="bold")
    fig.text(
        0.035,
        0.835,
        "Liste B5 en 2026    •    Capital initial de 100 000 $    •    Frais de 0,08 % à l’achat et à la vente",
        color="#405b71",
        size=11,
    )
    left, right = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.226, right=0.966, top=0.68, bottom=0.245, wspace=0.18)
    y = np.arange(5)
    left.barh(y, diff, color=[teal if v > 0 else red for v in diff], height=0.49)
    left.axvline(0, color=navy, lw=1)
    left.set_xlim(-7450, 2500)
    left.set_yticks(
        y,
        [
            "A   Deux hausses",
            "B   Trois hausses",
            "C   Compte et SPY",
            "D   Compte et Per Symbol",
            "E   Compte et titres LONG",
        ],
    )
    left.set_xticks([])
    left.set_title("Écart final face à la reprise immédiate", loc="center", color=navy, size=11, weight="bold", pad=16)
    for i, v in enumerate(diff):
        left.text(
            v + 130 * np.sign(v),
            i,
            f"{v:+,.0f} $".replace(",", " ").replace("-", "−"),
            ha="left" if v > 0 else "right",
            va="center",
            size=10,
            color=navy,
            weight="bold",
        )
    right.set_title(
        "Signaux lors des 10 allègements du risque", loc="center", color=navy, size=11, weight="bold", pad=16
    )
    right.set_xlim(-0.6, 10.6)
    right.set_yticks([])
    right.set_xticks([2.5, 8.5], ["6 rebonds", "4 faux rebonds"])
    for i, arm in enumerate(rows):
        items = events[events.arm == arm].sort_values(["rebound", "signal"], ascending=[False, True])
        if len(items) != 10 or items.rebound.sum() != 6:
            raise ValueError("Unexpected event count")
        for j, t in enumerate(items.itertuples()):
            color = (teal if t.rebound else red) if t.confirmed else gray
            right.scatter(j + int(not t.rebound), i, s=195, c=color, marker="o", edgecolor="none")
    for ax in (left, right):
        ax.set_ylim(4.5, -0.5)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=navy, labelsize=10)
        for i in np.arange(0.5, 4, 1):
            ax.axhline(i, c="#eff3f6", lw=1, zorder=0)
    legend = [
        Line2D([], [], marker="o", color=color, lw=0, markersize=9, label=label)
        for color, label in [(teal, "Rebond confirmé"), (red, "Faux rebond confirmé"), (gray, "Sans confirmation")]
    ]
    fig.legend(handles=legend, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.081), labelcolor=navy)
    fig.text(
        0.035,
        0.04,
        "La règle dispose de cinq clôtures pour confirmer. Le résultat du compte habituel à dix séances classe chaque épisode.",
        size=10,
        color="#405b71",
    )
    fig.savefig(DOC / "e68.png")
