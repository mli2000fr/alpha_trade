"""Plot three matched comparisons to the permanent 50/50."""

from matplotlib.figure import Figure


def draw(comparison, path):
    navy, gray, green, red = "#142c46", "#496079", "#007867", "#b44827"
    fig = Figure(figsize=(11.8, 5.25), dpi=140, facecolor="white")
    fig.text(0.05, 0.90, "E77    |    Renforcer la stratégie en retard", size=18, weight="bold", color=navy)
    fig.text(
        0.05,
        0.819,
        "Écart final en dollars face au 50/50. Un écart positif peut correspondre à une perte moins importante.",
        size=11,
        color=gray,
    )
    data = comparison[(comparison.bp == 8) & (comparison.month == "all")]
    for j, (period, title, subtitle) in enumerate(
        [
            ("whole", "Depuis janvier", "100 000 $ au départ"),
            ("fork", "Juin avec positions", "140 157 $ au départ"),
            ("fresh", "Juin en liquidités", "100 000 $ au départ"),
        ]
    ):
        x = 0.215 + j * 0.263
        fig.text(x + 0.11, 0.705, title, size=12, weight="bold", color=navy, ha="center")
        fig.text(x + 0.11, 0.649, subtitle, size=10, color=gray, ha="center")
        ax = fig.add_axes([x, 0.196, 0.24, 0.42])
        ax.set_xlim(-2650, 6900)
        ax.set_ylim(-0.5, 3.5)
        ax.axvline(0, color="#8193a6", lw=1)
        vals = data[data.period == period].set_index("arm").gain
        for i, (arm, desc) in enumerate(
            [
                ("77A", "Retard sur 5 séances"),
                ("77B", "Rebond confirmé"),
                ("77C", "Amélioration progressive"),
                ("77D", "Avec filtre Per Symbol"),
            ]
        ):
            value = vals.loc[arm]
            color = green if value > 0 else red if value < 0 else gray
            y = 3 - i
            if j == 0:
                fig.text(
                    0.05, 0.196 + (y + 0.5) * 0.105 + 0.012, "E" + arm, size=11, weight="bold", color=navy, va="center"
                )
                fig.text(0.05, 0.196 + (y + 0.5) * 0.105 - 0.025, desc, size=9, color=gray, va="center")
            ax.barh(y, value, height=0.44, color=color)
            if value == 0:
                ax.scatter(0, y, color=gray, s=16)
            label = f"{value:+,.0f}".replace(",", " ").replace("-", "−") if value else "0"
            ax.text(
                value + (165 if value >= 0 else -165),
                y,
                label,
                color=color,
                va="center",
                ha="left" if value >= 0 else "right",
                weight="bold",
                size=10,
            )
        ax.set_axis_off()
    fig.text(
        0.05,
        0.098,
        "Les trois tests se terminent le 16 octobre 2026. Le test avec positions reprend le même compte 50/50 au 17 juin.",
        size=10,
        color=navy,
    )
    fig.text(
        0.05,
        0.046,
        "Frais de 0,08 % par côté   •   Actions entières   •   Transferts limités aux liquidités disponibles   •   Simulations historiques E49",
        size=9.4,
        color=gray,
    )
    fig.savefig(path)
