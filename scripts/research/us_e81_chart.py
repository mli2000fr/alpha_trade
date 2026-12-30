"""Plot ranking ability next to realised portfolio paths."""

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter


def draw(daily, quality, path):
    colors = {"A": "#52697c", "B": "#087968", "C": "#bd561f", "D": "#4151c7", "E": "#a47610", "F": "#804679"}
    names = ["A   Per Symbol", "B   Commun", "C   Familles", "D   Combinaison", "E   Aléatoire", "F   Oracle + LONG"]
    navy = "#102e4c"
    fig = Figure(figsize=(12, 5.8), dpi=140, facecolor="white")
    fig.text(0.055, 0.91, "E81   |   Un modèle par famille de titres", weight="bold", size=17, color=navy)
    fig.text(
        0.055,
        0.84,
        "5 janvier au 16 octobre 2026     •     100 000 $ au départ     •     Cinq places     •     Frais de 0,08 % par côté",
        color="#405b73",
        size=11,
    )
    vals = daily[(daily.period == "continuous") & (daily.bp == 8)].pivot(index="date", columns="arm", values="nav")
    ax = fig.add_axes([0.09, 0.275, 0.51, 0.44])
    ax.set_title("Capital sur 198 séances", loc="left", pad=12, color=navy, weight="bold")
    ax.axhline(100000, color="#8999aa", ls=":", lw=1)
    for (arm, color), name in zip(colors.items(), names, strict=True):
        ax.plot(
            np.r_[100000.0, vals[arm]],
            label=name,
            color=color,
            lw=2 if arm != "F" else 1.5,
            ls="--" if arm == "F" else "-",
        )
    ax.set_xlim(0, len(vals))
    ax.set_xticks(
        [
            1,
            *(next(i + 1 for i, d in enumerate(vals.index) if d[5:7] == n) for n in ("03", "05", "07", "09")),
            len(vals),
        ],
        ["5 janv.", "Mars", "Mai", "Juil.", "Sept.", "16 oct."],
    )
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1000:.0f} k$"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, fontsize=9, frameon=False)
    ax.grid(axis="y", color="#e2e8ef")
    ax.set_axisbelow(True)
    dots = fig.add_axes([0.69, 0.275, 0.245, 0.44])
    dots.set_title("AUC moyenne par séance", loc="left", weight="bold", color=navy, pad=12)
    dots.axvline(0.5, lw=1, color="#8999aa", ls="--")
    dots.set(xlim=(0.493, 0.56), ylim=(-0.6, 4.6))
    for j, k in enumerate("ABCDE"):
        v = quality.loc[k, "auc"]
        y = 4 - j
        dots.plot([0.50, v], [y, y], color=colors[k], lw=3)
        dots.plot(v, y, "o", color=colors[k], ms=8)
        dots.text(v + 0.003, y, f"{v:.4f}".replace(".", ","), va="center", color=navy)
        dots.text(0.494, y, k, weight="bold", color=colors[k], va="center")
    dots.set_yticks([])
    dots.set_xticks([0.50, 0.52, 0.54, 0.56], ["0,50", "0,52", "0,54", "0,56"])
    for a in (dots, ax):
        for spine in a.spines.values():
            spine.set_visible(False)
        a.tick_params(length=0, pad=6, colors=navy, labelsize=9)
    fig.text(0.69, 0.155, "0,50 correspond à un classement aléatoire.", color=navy, size=9)
    fig.text(0.69, 0.11, "188 séances avec résultats disponibles.", color=navy, size=9)
    fig.savefig(path)
