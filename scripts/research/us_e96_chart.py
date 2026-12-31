"""Explain the five-day risk and repeated-start results separately."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, forecasts, path):
    navy = "#163752"
    teal = "#007869"
    grey = "#aec1d0"
    fig = Figure(figsize=(11, 8), dpi=125, facecolor="white")
    fig.text(0.045, 0.94, "E96    |    Quand les cinq pilotes divergent", color=navy, size=19, weight="bold")
    fig.text(
        0.045,
        0.894,
        "Portefeuilles simulés de 100 000 $    ·    Frais de 0,08 % à l’achat et à la vente",
        color=navy,
        size=11,
    )
    labels = ["B   Écart ≥ 5 points", "C   Écart qui se creuse", "D   Groupe stable ou en hausse"]
    section = forecasts.query("bp==8 and sample=='main' and horizon==5")
    ax = fig.add_axes([0.293, 0.56, 0.61, 0.215])
    ax.set_title(
        "Risque de perdre au moins 2 % à une clôture dans les cinq séances suivantes",
        loc="left",
        pad=16,
        size=11,
        color=navy,
        weight="bold",
    )
    for active, off, color in [(True, -0.18, teal), (False, 0.18, grey)]:
        g = section[section.alert == active].set_index("arm").loc[list("BCD")]
        pos = np.arange(3) + off
        vals = g.dip * 100
        ax.barh(pos, vals, color=color, height=0.31, label="Avec alerte" if active else "Sans alerte")
        for y, v, n in zip(pos, vals, g.n, strict=True):
            ax.text(v + 0.7, y, f"{v:.1f} %   ({n})".replace(".", ","), va="center", size=10, color=navy)
    ax.set_xlim(0, 55)
    ax.set_yticks(range(3), labels)
    ax.invert_yaxis()
    ax.legend(loc="upper center", bbox_to_anchor=(0.43, -0.025), ncol=2, frameon=False)
    fig.text(
        0.045,
        0.467,
        "Parcours de 178 séances. Effectifs entre parenthèses. Pour D, les deux groupes excluent les phases de baisse collective.",
        size=9.6,
        color=navy,
    )
    bottom = fig.add_axes([0.293, 0.16, 0.61, 0.21])
    bottom.set_title(
        "Solde après 40 séances face à E91-C sur 139 départs", loc="left", pad=16, size=11, color=navy, weight="bold"
    )
    p = pairs.query("bp==8 and sessions==40 and ref=='A'").set_index("arm").loc[list("BCDU")]
    left = np.zeros(len(p))
    for k, color, title in [
        ("wins", teal, "Supérieur"),
        ("ties", grey, "Identique"),
        ("losses", "#b04c30", "Inférieur"),
    ]:
        values = p[k].values
        bottom.barh(range(len(p)), values, left=left, color=color, label=title, height=0.7)
        for i, v in enumerate(values):
            if v:
                bottom.text(
                    left[i] + v / 2,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    color=navy if k == "ties" else "white",
                    size=9,
                    weight="bold",
                )
        left += values
    bottom.set_yticks(range(4), labels + ["U   Réduction fixe de 5 %"])
    bottom.invert_yaxis()
    bottom.set_xlim(0, 139)
    bottom.legend(loc="upper center", bbox_to_anchor=(0.43, -0.06), ncol=3, frameon=False)
    for a in [ax, bottom]:
        a.set_xticks([])
        a.tick_params(length=0, pad=10, colors=navy)
        a.spines[:].set_visible(False)
    fig.text(
        0.045,
        0.038,
        "Les dates de départ se chevauchent. Les 139 résultats ne sont pas indépendants.",
        size=9.6,
        color=navy,
    )
    fig.savefig(path)
