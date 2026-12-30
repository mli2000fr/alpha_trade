"""Show the paired results and the frequency of actual high-consensus orders."""

import numpy as np
from matplotlib.figure import Figure


def plot(pairs, frame, support, path):
    navy, teal, grey, red = "#163752", "#007869", "#d0dfe9", "#ac4829"
    fig = Figure(figsize=(11, 7.7), dpi=128, facecolor="white")
    fig.text(0.044, 0.93, "E98    |    Combien de pilotes soutiennent l’achat ?", size=18.5, weight="bold", color=navy)
    fig.text(
        0.044,
        0.88,
        "100 000 $ par départ    ·    0,08 % de frais par côté    ·    Comparaison à E96-C",
        size=11,
        color=navy,
    )
    labels = [
        "B   Les trois paliers",
        "C   Renforcer les 4–5 voix",
        "D   Réduire les 1–2 voix",
        "U   Budget de B réparti uniformément",
    ]
    arms = list("BCDU")
    long = frame[(frame.bp == 8) & (frame.sessions == 178)].set_index("arm")
    delta = long.loc[arms, "end"] - long.loc["A", "end"]
    ax = fig.add_axes([0.32, 0.56, 0.61, 0.22])
    ax.set_title("Écart de capital après 178 séances", loc="left", pad=12, weight="bold", color=navy)
    ax.barh(range(4), delta, color=[teal, "#6590ad", "#437694", "#859bac"], height=0.65)
    ax.set_yticks(range(4), labels)
    for i, x in enumerate(delta):
        ax.text(x + 90, i, f"{x:+,.0f} $".replace(",", " "), va="center", size=11, color=navy, weight="bold")
    ax.set_xlim(0, delta.max() * 1.23)
    bought = support.query("arm=='A' and bp==8 and offset==20")
    counts = [int(bought.loc[bought.votes.isin(v), "bought"].sum()) for v in [(1, 2), (3,), (4, 5)]]
    fig.text(
        0.044,
        0.50,
        f"Achats d’E96-C pendant les alertes    ·    {counts[0]} avec 1–2 voix    ·    {counts[1]} avec 3 voix    ·    {counts[2]} avec 4–5 voix",
        color=navy,
        size=11,
    )
    short = pairs.query("bp==8 and sessions==40 and ref=='A'").set_index("arm").loc[arms]
    ax = fig.add_axes([0.32, 0.157, 0.61, 0.22])
    ax.set_title("Solde après 40 séances sur 139 départs", loc="left", pad=12, weight="bold", color=navy)
    left = np.zeros(4)
    for k, color, title in [("wins", teal, "Supérieur"), ("ties", grey, "Identique"), ("losses", red, "Inférieur")]:
        values = short[k].values
        ax.barh(range(4), values, left=left, color=color, label=title, height=0.68)
        for i, v in enumerate(values):
            if v:
                ax.text(
                    left[i] + v / 2,
                    i,
                    str(v),
                    ha="center",
                    va="center",
                    size=10,
                    weight="bold",
                    color=navy if k == "ties" else "white",
                )
        left += values
    ax.set_yticks(range(4), labels)
    ax.set_xlim(0, 139)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.43, -0.04), frameon=False)
    for ax in fig.axes:
        ax.invert_yaxis()
        ax.set_xticks([])
        ax.tick_params(length=0, pad=10, colors=navy)
        ax.spines[:].set_visible(False)
    fig.text(
        0.044,
        0.035,
        "Les périodes se chevauchent. Un même achat peut apparaître dans plusieurs départs.",
        size=10,
        color=navy,
    )
    fig.savefig(path)
