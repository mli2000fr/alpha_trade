"""Show the paired return and risk tradeoff rather than just a single launch."""

import numpy as np
from matplotlib.figure import Figure


def plot(frame, path):
    f = Figure(figsize=(11, 7.6), dpi=128, facecolor="white")
    f.text(
        0.055, 0.939, "E87   |   Réduire le montant ou changer le classement ?", size=17, weight="bold", color="#143450"
    )
    f.text(
        0.055,
        0.891,
        "139 départs de 40 séances   ·   100 000 $ au départ   ·   Frais de 0,08 % par côté",
        size=11,
        color="#34495b",
    )
    short = frame[(frame.bp == 8) & (frame.sessions == 40)]
    labels = ["B   Montant", "C   Priorité", "D   Combinaison", "U   Réduction uniforme"]
    colors = ["#007566", "#8551a0", "#bd5d17", "#617387"]
    for left, field, title in [(0.236, "end", "Solde supérieur à A"), (0.617, "dd", "Recul moins fort que A")]:
        ax = f.add_axes([left, 0.535, 0.33, 0.264])
        tab = short.pivot(index="offset", columns="arm", values=field)
        counts = [int((tab[k] > tab.A).sum()) for k in "BCDU"]
        ax.set_title(title, loc="left", size=12, weight="bold", pad=12, color="#143450")
        ax.barh(range(4), [139] * 4, color="#eef2f6", height=0.6)
        ax.barh(range(4), counts, color=colors, height=0.6)
        ax.axvline(69.5, color="#203246", ls=":", lw=1.4)
        ax.set_xlim(0, 139)
        ax.set_xticks([])
        ax.set_yticks(range(4), labels if left < 0.5 else [""] * 4)
        ax.invert_yaxis()
        for i, k in enumerate(counts):
            ax.text(k - 3, i, str(k), ha="right", va="center", size=10, weight="bold", color="white")
        ax.tick_params(length=0, pad=10, colors="#34495b")
        ax.spines[:].set_visible(False)
    f.text(
        0.237,
        0.495,
        "Les pointillés marquent la moitié des 139 départs. Les égalités sont exclues des victoires.",
        size=9,
        color="#34495b",
    )
    long = frame[(frame.bp == 8) & (frame.sessions == 178)].set_index("arm")
    f.text(0.055, 0.413, "Du 3 février au 16 octobre 2026   ·   178 séances", size=12, weight="bold", color="#143450")
    for left, field, title in [(0.236, "end", "Gain net en dollars"), (0.617, "dd", "Recul maximal en %")]:
        ax = f.add_axes([left, 0.061, 0.33, 0.263])
        cols = ["#163450", *colors]
        values = [long.loc[k, field] for k in "ABCDU"]
        v = np.array(values) - 100000 if field == "end" else -100 * np.array(values)
        ax.set_title(title, loc="left", size=10, pad=7, color="#143450")
        ax.barh(range(5), v, color=cols, height=0.6)
        ax.set_xlim(0, v.max() * 1.32)
        ax.set_xticks([])
        ax.set_yticks(range(5), ["A   Référence", *labels] if left < 0.5 else [""] * 5)
        ax.invert_yaxis()
        for i, k in enumerate(v):
            value = f"{k:,.0f} $".replace(",", " ") if field == "end" else f"−{k:.2f} %".replace(".", ",")
            ax.text(k + v.max() * 0.03, i, value, ha="left", va="center", size=9, weight="bold", color=cols[i])
        ax.tick_params(length=0, pad=10, colors="#34495b")
        ax.spines[:].set_visible(False)
    f.savefig(path)
