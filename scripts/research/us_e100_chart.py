"""Plot long-run differences alongside shorter paired launches."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(pairs, frame, path):
    names = [
        "B   Propositions · 4 séances",
        "C   Présélections · 4 séances",
        "D   Présélections · 10 séances",
        "U   Budget de C réparti au prorata",
        "R   Réduction uniforme de moitié",
    ]
    arms = list("BCDUR")
    long = frame[(frame.sessions == 178) & (frame.bp == 8)].set_index("arm").end
    diff = long.loc[arms] - long.A
    short = pairs.query("bp==8 and sessions==40 and ref=='A'").set_index("arm").loc[arms]
    ink = "#182e45"
    colors = ["#10776f", "#dce4ef", "#bd4937"]
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": ink}):
        fig, (ax, bx) = plt.subplots(1, 2, figsize=(13, 5.1), gridspec_kw={"width_ratios": [1, 1.3]})
        fig.subplots_adjust(left=0.245, right=0.97, bottom=0.18, top=0.72, wspace=0.16)
        fig.text(0.035, 0.895, "E100    |    La trajectoire des votes face à E98-B", weight="bold", size=19)
        fig.text(
            0.035, 0.82, "Capital initial de 100 000 $    •    Frais de 0,08 % par côté    •    Alertes E96-C", size=12
        )
        y = np.arange(len(names))
        for a in (ax, bx):
            a.set_ylim(len(y) - 0.45, -0.55)
            a.set_xticks([])
            a.set_yticks([])
            a.spines[:].set_visible(False)
            a.tick_params(length=0)
        ax.set_yticks(y, names)
        ax.set_title("Écart final sur 178 séances", weight="bold", color=ink)
        ax.axvline(0, color=ink, lw=0.8)
        ax.set_xlim(min(0, diff.min()) - 1900, max(0, diff.max()) + 1500)
        ax.barh(y, diff, color=np.where(diff > 0, colors[0], colors[2]), height=0.56)
        for i, x in enumerate(diff):
            ax.text(
                x + np.sign(x) * 100,
                i,
                f"{x:+,.0f} $".replace(",", " "),
                va="center",
                ha="left" if x >= 0 else "right",
                weight="bold",
            )
        bx.set_title("139 départs sur 40 séances", weight="bold", color=ink)
        left = np.zeros(len(y))
        for key, label, color in zip(["wins", "ties", "losses"], ["Gains", "Égalités", "Pertes"], colors, strict=True):
            values = short[key].to_numpy()
            bx.barh(y, values, left=left, color=color, label=label, height=0.56)
            for i, n in enumerate(values):
                if n:
                    bx.text(
                        left[i] + n / 2,
                        i,
                        str(n),
                        color=ink if key == "ties" else "white",
                        va="center",
                        ha="center",
                        weight="bold",
                        fontsize=10,
                    )
            left += values
        bx.set_xlim(0, 139)
        bx.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), frameon=False, ncol=3)
        fig.text(0.035, 0.065, "Les départs se chevauchent. Gains et pertes sont mesurés par rapport à E98-B.", size=10)
        fig.savefig(path, dpi=130)
        plt.close(fig)
