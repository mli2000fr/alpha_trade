"""Show the paired effects of removing an alias and the distribution of large winners."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e47_essoufflement import DOC


def money(n):
    return f"{n:+,.0f} $".replace(",", " ")


def chart():
    r = pd.read_csv(DOC / "identity.csv").query("bp==8").pivot(index="mode", columns="arm", values="end")
    diff = (r.E47 - r.E44).loc[["original", "drop_duplicate", "drop_stale", "exclude_pair_day"]]
    w = pd.read_csv(DOC / "phases.csv").query("bp==8").set_index("phase")
    ink, gray = "#122e48", "#495e72"
    teal, pale, rust = "#00756b", "#b1c8de", "#b64931"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.3), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.226, right=0.97, bottom=0.245, top=0.67, wspace=0.31)
    fig.text(0.035, 0.895, "E47   /   Le doublon amplifie l’écart avec E44", fontsize=21, weight="bold", color=ink)
    fig.text(
        0.035,
        0.815,
        "Du 3 janvier 2023 au 1ᵉʳ octobre 2026     •     Frais de 0,08 % par côté     •     Même capital au départ de chaque simulation",
        fontsize=11,
        color=gray,
    )
    a.set_title("Avantage final d’E47 sur E44", loc="left", x=-0.49, color=ink, weight="bold", fontsize=12, pad=14)
    a.barh(range(4), diff, color=[rust, teal, pale, pale], height=0.62)
    a.set_yticks(
        range(4),
        ["Historique initial", "EXPI seul le 8 avril", "Sans AGNT avant le 8 mai", "Ni EXPI ni AGNT le 8 avril"],
    )
    a.set_xlim(0, 16400)
    for i, n in enumerate(diff):
        a.text(n + 220, i, money(n), va="center", color=ink, weight="bold", fontsize=10)
    a.set_xticks([])
    a.set_ylim(3.55, -0.55)
    a.tick_params(length=0, pad=9, labelcolor=ink)
    a.spines[:].set_visible(False)
    b.set_title("16 grands gagnants dans la baisse", loc="left", color=ink, weight="bold", fontsize=12, pad=14)
    total = w.large.sum()
    raised = total - w.at["no_slowdown", "large"]
    b.scatter(
        np.tile(np.arange(8), 2),
        np.repeat([1, 0], 8),
        s=610,
        color=[teal] * raised + [pale] * (total - raised),
        linewidths=0,
    )
    b.set_xlim(-0.65, 7.65)
    b.set_ylim(-2.2, 1.8)
    b.axis("off")
    b.text(-0.4, -1.06, f"{raised} seul achat renforcé sur {total}", fontsize=13, weight="bold", color=teal)
    b.text(-0.4, -1.78, "Les 15 autres ont gardé le budget réduit.", color=ink, fontsize=10)
    fig.text(
        0.035,
        0.127,
        "EXPI et AGNT désignent le même titre. Le changement de symbole a pris effet le 8 mai 2026. Les achats écartés restent en liquidités.",
        color=gray,
        fontsize=10,
    )
    fig.text(
        0.035,
        0.061,
        "Chaque point représente un achat E44 clôturé avec au moins 15 % de gain net après un signal en marché très dégradé et en baisse sur trois séances.",
        color=gray,
        fontsize=9.4,
    )
    fig.savefig(DOC / "e47.png", dpi=135)
    plt.close(fig)
