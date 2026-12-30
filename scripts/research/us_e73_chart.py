"""Paired effects on return and drawdown relative to N, using active pairs."""

from matplotlib.figure import Figure


def draw(pairs, scenarios, path):
    navy, muted, jan, jun = "#142f49", "#455c70", "#355eaf", "#007769"
    fig = Figure(figsize=(10.8, 5.9), dpi=140, facecolor="white")
    fig.text(
        0.055, 0.92, "C5 et E71-D   |   Un recul plus faible dans les deux cas", size=17, weight="bold", color=navy
    )
    fig.text(
        0.055,
        0.855,
        "Comparaison avec le compte habituel C5 au 16 octobre 2026   •   100 000 USD au départ   •   Frais de 0,08 % par côté",
        color=muted,
        size=10,
    )
    ax = fig.add_axes([0.108, 0.225, 0.84, 0.53])
    ax.set_xlim(-5500, 5500)
    ax.set_ylim(0, 5.05)
    ax.set_yticks(range(6))
    ticks = list(range(-5000, 5001, 1000))
    ax.set_xticks(ticks, [f"{x:+,}".replace(",", " ").replace("-", "−") if x else "0" for x in ticks])
    ax.tick_params(length=0, pad=7, labelcolor=muted, labelsize=9)
    ax.spines[:].set_visible(False)
    ax.axvspan(0, 5500, color="#f1faf6", zorder=-2)
    ax.grid(axis="y", color="#dce4ea", lw=0.8, zorder=-1)
    ax.set_axisbelow(True)
    ax.axvline(0, color="#728698", lw=1)
    ax.set_xlabel("Écart de capital final en USD", labelpad=9, color=navy, size=10)
    ax.set_ylabel("Recul maximal évité en points", labelpad=10, color=navy, size=10)
    ax.text(-2750, 5.25, "Capital inférieur au compte habituel", color=muted, ha="center", size=10)
    ax.text(2750, 5.25, "Capital supérieur au compte habituel", color=muted, ha="center", size=10)
    for period, color, label, x, y in [
        ("continuous", jan, "5 janvier", -5050, 3.16),
        ("fresh", jun, "18 juin", 1050, 2.67),
    ]:

        def select(frame, period=period):
            return frame[(frame.period == period) & (frame.arm == "E71D") & (frame.bp == 8)]

        pts = select(pairs[pairs.active == 2])
        base = select(scenarios[scenarios.scenario == "original"])
        ax.scatter(pts.vs_N, pts.dd_vs_N, s=29, color=color, alpha=0.55, linewidths=0)
        ax.scatter(base.vs_N, base.dd_vs_N, marker="*", s=245, color=color, edgecolors="white", linewidths=1, zorder=4)
        ax.text(x, y, "Départ le " + label, size=12, weight="bold", color=color)
        ax.text(x, y - 0.43, f"{(pts.vs_N > 0).sum()} paires sur {len(pts)} finissent devant", size=10, color=color)
    fig.text(
        0.055,
        0.045,
        "Chaque point représente une paire d’exceptions suspendues. Les étoiles indiquent les comptes sans suspension.",
        size=10,
        color=muted,
    )
    fig.savefig(path)
