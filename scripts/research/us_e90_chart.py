"""Show both calendar dispersion and the influence of a single strengthened entry."""

import numpy as np
from matplotlib.figure import Figure


def plot(decision, single, path):
    f = Figure(figsize=(10.8, 7.2), dpi=128, facecolor="white")
    navy = "#163752"
    f.text(0.055, 0.923, "E90    |    Quand les pertes ralentissent", size=19, weight="bold", color=navy)
    f.text(
        0.055,
        0.87,
        "Comparaison avec E87-B     ·     100 000 $ au départ     ·     Frais de 0,08 % à l’achat et à la vente",
        size=11,
        color="#3c5269",
    )
    a = f.add_axes([0.245, 0.568, 0.69, 0.19])
    b = f.add_axes([0.245, 0.13, 0.69, 0.21])
    pos = np.arange(3)
    rows = decision[decision.bp == 8].set_index("arm").loc[list("BCD")]
    table = single[single.bp == 8].set_index("arm").loc[list("BCD")]
    a.set_title(
        "Solde après 40 séances sur 139 dates de départ", loc="left", pad=14, size=12, color=navy, weight="bold"
    )
    left = np.zeros(3)
    for k, color, title in [
        ("wins", "#007869", "Supérieur"),
        ("ties", "#e2ebf1", "Identique"),
        ("losses", "#b04c30", "Inférieur"),
    ]:
        values = rows[k].values
        a.barh(pos, values, left=left, color=color, label=title, height=0.65)
        for i, v in enumerate(values):
            a.text(
                left[i] + v / 2,
                i,
                str(v),
                ha="center",
                va="center",
                weight="bold",
                size=10,
                color=navy if k == "ties" else "white",
            )
        left += values
    a.set_xlim(0, 139)
    a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.05), frameon=False)
    b.set_title(
        "Avance ou retard sur les 178 séances du 3 février au 16 octobre 2026",
        loc="left",
        pad=14,
        size=12,
        color=navy,
        weight="bold",
    )
    b.axvline(0, color="#91a2ae", lw=0.8)
    for y, vals, color, title in [
        (pos - 0.16, rows.gap178, "#205488", "Règle complète"),
        (pos + 0.16, table.gap, "#ad641a", "Meilleur achat renforcé ramené au montant de référence"),
    ]:
        b.barh(y, vals, height=0.26, color=color, label=title)
        for yy, v in zip(y, vals, strict=True):
            label = "0 $" if abs(v) < 0.5 else f"{v:+,.0f} $".replace(",", " ")
            b.text(
                v + 20 if v >= -0.5 else v - 20,
                yy,
                label,
                va="center",
                ha="left" if v >= -0.5 else "right",
                weight="bold",
                size=9,
                color=color,
            )
    b.set_xlim(min(0, table.gap.min()) - 235, max(rows.gap178.max(), table.gap.max()) + 240)
    b.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.42, -0.09), frameon=False, fontsize=9)
    for ax in [a, b]:
        ax.set_yticks(pos, ["B   Première hausse", "C   Par paliers", "D   Deux blocs"])
        ax.set_xticks([])
        ax.invert_yaxis()
        ax.tick_params(length=0, pad=11, colors=navy)
        ax.spines[:].set_visible(False)
    f.savefig(path)
