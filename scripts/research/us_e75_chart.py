"""Report E75, on inherited accounts."""

from matplotlib.figure import Figure


def usd(x):
    return f"{x:+,.0f}".replace(",", " ").replace("-", "−")


def draw(effects, path):
    navy, gray, green, red = "#142c46", "#465e76", "#00786c", "#b34327"
    fig = Figure(figsize=(11, 5.3), dpi=140, facecolor="white")
    fig.text(0.055, 0.90, "E75   |   Un seul mois à 90 % change-t-il le résultat ?", size=17, weight="bold", color=navy)
    fig.text(
        0.055,
        0.83,
        "Écart final en dollars face au compte qui applique 90 % pendant toute la période.",
        size=12,
        color=gray,
    )
    for i, (name, title) in enumerate([("C5", "C5 + E71-D"), ("B5", "B5 + E68-C")]):
        ax = fig.add_axes([0.055 + i * 0.49, 0.235, 0.412, 0.45])
        sample = effects[
            (effects.period == "ongoing") & (effects.control == "F90") & (effects.bp == 8) & (effects.selection == name)
        ].sort_values("month")
        ref = sample.original_gain.iloc[0]
        ax.set_title(
            f"{title}     •     Règle intacte   {usd(ref)} $", loc="left", pad=16, color=navy, weight="bold", size=12
        )
        ax.axhline(0, color=gray, lw=1)
        ax.axhline(ref, color=navy, ls=(0, (4, 3)), lw=1, zorder=3)
        for j, y in enumerate(sample.gain):
            color = green if y > 0 else red
            ax.bar(j, y, color=color, width=0.69)
            ax.text(
                j,
                y + (185 if 0 <= ref - y < 240 else 85 if y > 0 else -85),
                usd(y),
                ha="center",
                va="bottom" if y > 0 else "top",
                color=color,
                size=10,
                weight="bold",
                zorder=4,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5},
            )
        ax.set_ylim(-950, 3450)
        ax.set_xticks(range(5), ["Juin", "Juillet", "Août", "Sept.", "Oct."])
        ax.tick_params(length=0, colors=gray, labelsize=10)
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(
        0.055,
        0.105,
        "Chaque barre correspond à une simulation indépendante. Le trait pointillé indique le résultat sans suspension.",
        size=10,
        color=navy,
    )
    fig.text(
        0.055,
        0.05,
        "Positions du 17 juin conservées   •   18 juin au 16 octobre 2026   •   Frais de 0,08 % par côté   •   Juin et octobre partiels",
        size=9.6,
        color=gray,
    )
    fig.savefig(path)
