"""Show what changes when switching benchmarks on the same starts."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, path):
    fig = Figure(figsize=(11.0, 8.35), dpi=128, facecolor="white")
    navy = "#163752"
    fig.text(
        0.045, 0.94, "E94    |    Comparer le titre au marché ou aux cinq pilotes ?", size=17, weight="bold", color=navy
    )
    fig.text(
        0.045,
        0.89,
        "139 départs de 100 000 $    ·    Soldes après 40 séances    ·    Frais de 0,08 % à l’achat et à la vente",
        size=10.6,
        color="#3c5269",
    )
    p = pairs[(pairs.bp == 8) & (pairs.sessions == 40)].set_index(["arm", "ref"])
    for i, (title, comparisons, labels) in enumerate(
        [
            (
                "Face à la double confirmation d’E91-C",
                ["BA", "PA", "CA", "QA", "DA", "SA"],
                [
                    "B   Deux blocs · SPY",
                    "P   Deux blocs · pilotes",
                    "C   Progression · SPY",
                    "Q   Progression · pilotes",
                    "D   Montant gradué · SPY",
                    "S   Montant gradué · pilotes",
                ],
            ),
            (
                "Même règle, SPY comparé aux pilotes",
                ["BP", "CQ", "DS"],
                ["B face à P   Deux blocs", "C face à Q   Progression", "D face à S   Montant gradué"],
            ),
        ]
    ):
        ax = fig.add_axes([0.294, 0.477 if not i else 0.138, 0.575, 0.053 * len(comparisons)])
        ax.set_title(title, loc="left", pad=16, size=11.6, color=navy, weight="bold")
        ax.text(
            1.035, 1 + 0.35 / len(comparisons), "Écart moyen", transform=ax.transAxes, color=navy, size=9, weight="bold"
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
                if v <= 2:
                    ax.text(left[y] + v + 1.25, y, str(v), ha="left", va="center", weight="bold", size=9, color=color)
                else:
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
        ax.set_yticks(pos, labels)
        ax.tick_params(length=0, pad=12, colors=navy)
        ax.spines[:].set_visible(False)
        if i:
            ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.19), frameon=False)
    fig.savefig(path)
