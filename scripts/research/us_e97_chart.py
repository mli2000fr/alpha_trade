"""Show the paired gain and drawdown together for each portfolio."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, frame, path):
    navy = "#163752"
    teal = "#007869"
    red = "#ac4829"
    fig = Figure(figsize=(11, 7.4), dpi=125, facecolor="white")
    fig.text(0.045, 0.925, "E97    |    La divergence accélère-t-elle ?", size=19, weight="bold", color=navy)
    fig.text(
        0.045,
        0.872,
        "100 000 $ par départ    ·    0,08 % de frais par côté    ·    Écarts mesurés face à E96-C",
        size=11,
        color=navy,
    )
    names = [
        "B   Expansion",
        "C   Accélération",
        "D   Alerte E96-C modulée",
        "U   Réduction fixe sur alerte",
        "R   E91-C",
    ]
    arms = list("BCDUR")
    long = frame[(frame.bp == 8) & (frame.sessions == 178)].set_index("arm")
    short = pairs.query("bp==8 and ref=='A' and sessions==40").set_index("arm").loc[arms]
    gap = long.loc[arms, "end"] - long.loc["A", "end"]
    dd = 100 * (long.loc[arms, "dd"] - long.loc["A", "dd"])
    for k, (title, values, suffix) in enumerate([("Solde final", gap, " $"), ("Baisse maximale", dd, " pt")]):
        ax = fig.add_axes([0.267 + 0.37 * k, 0.485, 0.32, 0.27])
        ax.set_title(title, weight="bold", color=navy, pad=11)
        ax.axvline(0, color=navy, linewidth=1)
        ax.barh(range(5), values, color=[teal if v >= 0 else red for v in values], height=0.62)
        bounds = max(abs(values).max(), 0.01)
        ax.set_xlim(min(0, values.min()) - 0.5 * bounds, max(0, values.max()) + 0.5 * bounds)
        for j, v in enumerate(values):
            txt = f"{v:+,.0f}".replace(",", " ") if k == 0 else f"{v:+.2f}".replace(".", ",")
            ax.text(
                v + (0.03 if v >= 0 else -0.03) * bounds,
                j,
                txt + suffix,
                ha="left" if v >= 0 else "right",
                va="center",
                size=9.6,
                color=navy,
            )
        ax.set_yticks(range(5), names if not k else [""] * 5)
    fig.text(
        0.045,
        0.422,
        "Sur 178 séances, le vert indique un solde supérieur ou une baisse maximale moins forte. Écarts de baisse en points.",
        size=10,
        color=navy,
    )
    ax = fig.add_axes([0.267, 0.128, 0.69, 0.195])
    ax.set_title("Après 40 séances sur 139 départs qui se chevauchent", pad=12, color=navy, weight="bold")
    left = np.zeros(5)
    for col, name, color in [
        ("wins", "Solde supérieur", teal),
        ("ties", "Identique", "#c3d6e2"),
        ("losses", "Solde inférieur", red),
    ]:
        vals = short[col].values
        ax.barh(range(5), vals, left=left, color=color, label=name, height=0.74)
        for j, v in enumerate(vals):
            if v:
                ax.text(
                    left[j] + v / 2,
                    j,
                    str(v),
                    ha="center",
                    va="center",
                    color=navy if col == "ties" else "white",
                    size=9,
                    weight="bold",
                )
        left += vals
    ax.set_yticks(range(5), names)
    ax.set_xlim(0, 139)
    ax.legend(loc="upper center", bbox_to_anchor=(0.42, -0.07), frameon=False, ncol=3)
    for ax in fig.axes:
        ax.set_xticks([])
        ax.invert_yaxis()
        ax.tick_params(length=0, pad=11, colors=navy)
        ax.spines[:].set_visible(False)
    fig.savefig(path)
