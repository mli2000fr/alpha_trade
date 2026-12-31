"""E112. Render a French comparison from the published tables, no model access."""

import hashlib
import json
import os

import numpy as np
import pandas as pd

from scripts.research.us_e112_signaux import CACHE, DOC, NAMES, OUT


def french(x):
    return f"{x:+.2f}".replace(".", ",").replace("-", "−")


def render():
    os.environ.setdefault("MPLCONFIGDIR", str((CACHE / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def read(name):
        return pd.read_csv(DOC / f"{name}.csv", sep=";", decimal=",")

    b = read("bilan").set_index("signal").loc[list(NAMES)]
    y = read("annees")
    c = y[y.signal == "D_corr"].set_index("year")
    navy = "#152e48"
    teal = "#006e69"
    blue = "#52708f"
    coral = "#bd4c33"
    fig, (ax, annual) = plt.subplots(1, 2, figsize=(13.5, 6.2), gridspec_kw={"width_ratios": [1.52, 1]})
    fig.subplots_adjust(left=0.245, right=0.97, top=0.72, bottom=0.22, wspace=0.31)
    fig.text(
        0.035, 0.925, "E112   /   Quand les titres évoluent davantage ensemble", fontsize=21, weight="bold", color=navy
    )
    fig.text(
        0.035,
        0.853,
        "Résultat net du nouveau panier LONG avec alerte moins celui sans alerte, en points de pourcentage.",
        fontsize=13,
        color=blue,
    )
    ax.axvline(0, color=navy, lw=1)
    labels = [
        "A   Part de scores LONG",
        "B   Écart de confiance",
        "C   Accord des classements",
        "D   Même secteur estimé",
        "D   Corrélation en hausse",
        "E   Dégradation à 1 séance",
        "E   Dégradation à 3 séances",
        "E   Dégradation à 5 séances",
    ]
    for i, (name, row) in enumerate(b.iterrows()):
        color = teal if name == "D_corr" else blue
        if name == "D_corr":
            ax.axhspan(i - 0.43, i + 0.43, color="#e1f4ef")
        ax.plot([row.bas_corrige * 100, row.haut_corrige * 100], [i, i], color=color, lw=1.6)
        ax.scatter(row.ecart * 100, i, s=52, color=color, zorder=3)
        ax.text(2.94, i, french(row.ecart * 100), ha="right", va="center", fontsize=11, color=color, weight="bold")
    ax.set_yticks(range(8), labels)
    ax.get_yticklabels()[4].set_color(teal)
    ax.get_yticklabels()[4].set_weight("bold")
    ax.set_xlim(-1.6, 3)
    ax.set_xticks([-1, 0, 1, 2], ["−1", "0", "+1", "+2"])
    ax.set_ylim(7.5, -0.5)
    ax.set_title("Les huit alertes, 2021–2026", loc="left", pad=16, color=navy, weight="bold")
    annual.axhline(0, lw=1, color=navy)
    values = c.ecart.to_numpy() * 100
    annual.bar(np.arange(6), values, color=[teal if v > 0 else coral for v in values], width=0.69)
    for i, v in enumerate(values):
        annual.text(i, v + (0.1 if v > 0 else -0.24), french(v), color=navy, weight="bold", ha="center", fontsize=10)
    annual.set_xticks(range(6), [str(k) for k in c.index])
    annual.set_yticks([])
    annual.set_ylim(-0.5, 3.05)
    annual.set_title("Corrélation en hausse, par année", loc="left", pad=16, color=navy, weight="bold")
    for a in (ax, annual):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=7, labelsize=10.5, labelcolor=navy)
    fig.text(
        0.035,
        0.087,
        "Un écart négatif était attendu en cas de danger. Les traits montrent les intervalles corrigés pour les huit tests.",
        color=navy,
        fontsize=11,
    )
    fig.text(
        0.035,
        0.038,
        "Sélections du 4 janvier 2021 au 30 septembre 2026  •  Paniers théoriques à J+11  •  Frais inclus  •  Rendements non cumulables",
        color=blue,
        fontsize=10,
    )
    fig.savefig(DOC / "comparaison.png", dpi=150)
    plt.close(fig)


def seal():
    from pathlib import Path

    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e112_*.py"),
        Path("scripts/research/us_e111_fiabilite.py"),
        Path("tests/test_us_e112_signaux.py"),
        *CACHE.glob("*.parquet"),
        *[OUT / f"{n}.parquet" for n in ("enhanced", "slates", "open", "close", "low")],
    ]
    hashes = {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")


if __name__ == "__main__":
    render()
    seal()
