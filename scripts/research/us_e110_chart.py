"""Plot the frozen E110 comparisons after checking the two source manifests."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e110_audit import DOC, digest

INK = "#142e49"
MUTED = "#50647b"
GREEN = "#00776f"
BLUE = "#42619d"


def money(value):
    return f"{value:+,.0f}".replace(",", " ").replace("-", "−") + " $"


def chart():
    walk = pd.read_csv(DOC / "walk.csv").query("bp==8").pivot(index="n", columns="strategy", values="gain")
    stress = pd.read_csv(DOC / "stress.csv").query("bp==8").set_index("label")
    fig = plt.figure(figsize=(12, 8), facecolor="white")

    def label(x, y, t, size=11, weight="normal", color=INK):
        fig.text(x, y, t, fontsize=size, weight=weight, color=color, va="center")

    label(0.055, 0.949, "E110   |   La solidité des résultats d’E98-B et d’E105-B", 20, "bold")
    label(
        0.055,
        0.895,
        "100 000 $ par départ   •   0,08 % de frais à l’achat et à la vente   •   Archives de 2026 déjà étudiées",
        12,
        color=MUTED,
    )
    label(0.055, 0.819, "Gains et pertes sur trois périodes successives de 40 séances", 14, "bold")
    ax = fig.add_axes((0.11, 0.444, 0.84, 0.327))
    for k, color, dx in [("E98-B", GREEN, -0.15), ("E105-B", BLUE, 0.15)]:
        bars = ax.bar(np.arange(3) + dx, walk[k], width=0.275, label=k, color=color)
        for bar, v in zip(bars, walk[k], strict=True):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + (750 if v >= 0 else -750),
                money(v),
                ha="center",
                va="bottom" if v >= 0 else "top",
                color=color,
                fontsize=11,
                weight="bold",
            )
    ax.set_xticks(range(3), ["28 avr. – 24 juin", "25 juin – 20 août", "21 août – 16 oct."])
    ax.set_ylim(-13000, 22500)
    ax.set_yticks([-10000, 0, 10000, 20000])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: money(v).lstrip("+")))
    ax.tick_params(length=0, colors=MUTED, pad=8)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#e3e8ec")
    ax.set_axisbelow(True)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.legend(loc="upper left", frameon=False, fontsize=11)
    label(0.055, 0.337, "Effet d’un petit changement de réglage sur le solde à 178 séances", 14, "bold")
    label(
        0.055,
        0.287,
        "Écart par rapport au réglage actuel de chaque stratégie, sur le même départ du 3 février.",
        11,
        color=MUTED,
    )
    for x, name, desc, arms, params, color in [
        (
            0.055,
            "E98-B",
            "Montant en cas de faible accord",
            ["size45", "size55"],
            ["50 % → 45 %", "50 % → 55 %"],
            GREEN,
        ),
        (
            0.526,
            "E105-B",
            "Stop relevé après cinq séances",
            ["stop97", "stop98"],
            ["−2,5 % → −3 %", "−2,5 % → −2 %"],
            BLUE,
        ),
    ]:
        label(x, 0.224, f"{name}    {desc}", 12, "bold", color)
        for j, k in enumerate(arms):
            label(x, 0.169 - 0.047 * j, params[j])
            label(x + 0.208, 0.169 - 0.047 * j, money(stress.loc[k, "gap"]), 12, "bold", color)
    label(
        0.055,
        0.048,
        "Les trois tests repartent en liquidités. Les écarts de réglage mesurent la sensibilité de la simulation historique.",
        10,
        color=MUTED,
    )
    fig.savefig(DOC / "e110.png", dpi=130)
    plt.close(fig)


def main():
    hashes = json.loads((DOC / "manifest.json").read_bytes())["sha256"]
    hashes.update(json.loads((DOC / "stress.json").read_bytes()))
    for name, value in hashes.items():
        if digest(Path(name)) != value:
            raise ValueError(name)
    chart()
    for path in (
        DOC / "manifest.json",
        DOC / "stress.json",
        DOC / "e110.png",
        Path("scripts/research/us_e110_chart.py"),
        Path("tests/test_us_e110_robustesse.py"),
    ):
        hashes[path.as_posix()] = digest(path)
    (DOC / "checksums.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
