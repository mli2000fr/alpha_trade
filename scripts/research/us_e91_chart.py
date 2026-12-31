"""Show both baseline and incremental paired results on a common scale."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, path):
    f = Figure(figsize=(10.8, 6.6), dpi=128, facecolor="white")
    navy = "#163752"
    f.text(
        0.045,
        0.92,
        "E91    |    La trajectoire du titre améliore-t-elle les achats ?",
        size=17,
        weight="bold",
        color=navy,
    )
    f.text(
        0.045,
        0.858,
        "139 départs de 100 000 $    ·    Soldes après 40 séances    ·    Frais de 0,08 % à l’achat et à la vente",
        size=10.6,
        color="#3c5269",
    )
    p = pairs[(pairs.bp == 8) & (pairs.sessions == 40)].set_index(["arm", "ref"])
    for i, (title, comparisons, labels) in enumerate(
        [
            (
                "Face à E87-B, sans rétablissement",
                ["BA", "CA", "DA"],
                ["B   Pilotes seuls", "C   Double confirmation", "D   Titre seul en période faible"],
            ),
            (
                "Ce que change chaque condition",
                ["CB", "DC", "DB"],
                [
                    "C face à B   Filtrer les achats",
                    "D face à C   Élargir les achats",
                    "D face à B   Changer de signal",
                ],
            ),
        ]
    ):
        ax = f.add_axes([0.32, 0.522 - 0.37 * i, 0.565, 0.205])
        ax.set_title(title, loc="left", pad=12, size=12, color=navy, weight="bold")
        ax.text(1.04, 1.12, "Écart moyen", transform=ax.transAxes, color=navy, size=9, weight="bold")
        pos = np.arange(3)
        rows = p.loc[[tuple(x) for x in comparisons]]
        left = np.zeros(3)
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
            ax.text(150, y, f"{v:+.0f} $", ha="center", va="center", weight="bold", size=10, color=navy)
        ax.set_xlim(0, 139)
        ax.set_xticks([])
        ax.set_yticks(pos, labels)
        ax.invert_yaxis()
        ax.tick_params(length=0, pad=12, colors=navy)
        ax.spines[:].set_visible(False)
        if i:
            ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.12), frameon=False)
    f.savefig(path)
