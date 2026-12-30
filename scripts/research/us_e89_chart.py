"""Paired window outcomes and sensitivity of the long replay."""

import numpy as np
from matplotlib.figure import Figure


def plot(decision, stress, path):
    f = Figure(figsize=(10.5, 7.3), dpi=128, facecolor="white")
    f.text(
        0.05, 0.936, "E89   |   Faut-il rétablir les achats après une hausse ?", size=17, weight="bold", color="#143450"
    )
    f.text(
        0.05,
        0.886,
        "Écarts face à E87-B   ·   Capital initial de 100 000 $   ·   Frais de 0,08 % par côté",
        size=11,
        color="#34495b",
    )
    axes = [f.add_axes([0.225, 0.565, 0.72, 0.21]), f.add_axes([0.225, 0.12, 0.72, 0.225])]
    top, bot = axes
    rows = decision[decision.bp == 8].set_index("arm").loc[list("BCD")]
    top.set_title(
        "Solde après 40 séances sur 139 dates de départ", loc="left", pad=12, size=12, weight="bold", color="#143450"
    )
    pos = np.arange(3)
    left = np.zeros(3)
    for k, c, label in [
        ("wins", "#00796b", "Supérieur"),
        ("ties", "#e1e9ee", "Identique"),
        ("losses", "#bb502b", "Inférieur"),
    ]:
        values = rows[k].values
        top.barh(pos, values, left=left, color=c, label=label, height=0.64)
        for i, v in enumerate(values):
            if v >= 5:
                top.text(
                    left[i] + v / 2,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    color="white" if k != "ties" else "#143450",
                    weight="bold",
                )
        left += values
    top.set_xticks([])
    top.set_xlim(0, 139)
    top.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.05), frameon=False)
    bot.set_title(
        "Écart final en dollars sur les 178 séances du 3 février au 16 octobre",
        loc="left",
        pad=12,
        size=12,
        weight="bold",
        color="#143450",
    )
    tab = stress[stress.bp == 8].set_index("arm").loc[list("BCD")]
    for y, v, c, label in [
        (pos - 0.16, tab.original - tab.reference, "#235180", "Règle complète"),
        (pos + 0.16, tab.gap, "#bb772c", "Sans le supplément le plus rentable"),
    ]:
        bot.barh(y, v, height=0.26, color=c, label=label)
        for yy, val in zip(y, v, strict=True):
            bot.text(
                val + np.sign(val) * 35,
                yy,
                f"{val:+,.0f} $".replace(",", " "),
                va="center",
                ha="left" if val >= 0 else "right",
                color=c,
                weight="bold",
                size=9,
            )
    bot.set_xlim(min(tab.gap.min(), rows.gap178.min()) - 450, rows.gap178.max() + 400)
    bot.set_xticks([])
    bot.axvline(0, color="#69788b", lw=0.8)
    bot.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    for ax in axes:
        ax.set_yticks(pos, ["B   2 hausses", "C   3 hausses", "D   Vitesse"])
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=10, colors="#34495b")
    f.savefig(path)
