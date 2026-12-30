"""Two paired comparisons on identical launches, with ties visible."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, path):
    f = Figure(figsize=(10.8, 6.45), dpi=128, facecolor="white")
    navy = "#163752"
    f.text(
        0.045, 0.92, "E92    |    Faut-il garder les deux conditions sur le titre ?", size=17, weight="bold", color=navy
    )
    f.text(
        0.045,
        0.855,
        "139 départs de 100 000 $    ·    Soldes après 40 séances    ·    Frais de 0,08 % à l’achat et à la vente",
        size=10.6,
        color="#3c5269",
    )
    p = pairs[(pairs.bp == 8) & (pairs.sessions == 40)].set_index(["arm", "ref"])
    for i, (title, comparisons) in enumerate(
        [
            ("Face au premier palier d’E90-C, sans filtre sur le titre", ["BA", "CA", "DA"]),
            ("Face à la double confirmation d’E91-C", ["BD", "CD"]),
        ]
    ):
        ax = f.add_axes([0.29, 0.52 if not i else 0.195, 0.575, 0.069 * len(comparisons)])
        ax.set_title(title, loc="left", pad=16, size=11.4, color=navy, weight="bold")
        ax.text(
            1.04, 1 + 0.35 / len(comparisons), "Écart moyen", transform=ax.transAxes, color=navy, size=9, weight="bold"
        )
        pos = np.arange(len(comparisons))
        rows = p.loc[[tuple(x) for x in comparisons]]
        left = np.zeros(len(rows))
        for k, color, label in [
            ("wins", "#007869", "Supérieur"),
            ("ties", "#e2ebf1", "Identique"),
            ("losses", "#b04c30", "Inférieur"),
        ]:
            vals = rows[k].values
            ax.barh(pos, vals, left=left, color=color, label=label, height=0.68)
            for y, v in enumerate(vals):
                ax.text(
                    left[y] + v / 2,
                    y,
                    str(v),
                    ha="center",
                    va="center",
                    weight="bold",
                    size=9 if v > 5 else 8,
                    color=navy if k == "ties" else "white",
                )
            left += vals
        for y, v in enumerate(rows["mean"]):
            ax.text(
                151, y, f"{v:+.2f} $".replace(".", ","), ha="center", va="center", weight="bold", size=10, color=navy
            )
        ax.set_xlim(0, 139)
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.set_xticks([])
        ax.set_yticks(pos, ["B   Amélioration du titre", "C   Force relative", "D   Les deux conditions"][: len(rows)])
        ax.tick_params(length=0, pad=12, colors=navy)
        ax.spines[:].set_visible(False)
        if i:
            ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.28), frameon=False)
    f.savefig(path)
