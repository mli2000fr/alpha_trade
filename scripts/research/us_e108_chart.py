"""E108. Compare gaps with E105-B and show the actual pilot pre-selection histories."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from scripts.research.us_e108_replay import DOC, e, read


def amount(value):
    return f"{value:+,.0f}".replace(",", " ").replace("-", "−") + " $"


def chart(stats, rows, path):
    ink, muted, teal, orange = "#16334d", "#50647b", "#00766d", "#b74b27"
    fig = plt.figure(figsize=(12, 8.5), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def label(x, y, msg, size=11, color=ink, weight="normal", ha="left"):
        ax.text(x, y, msg, fontsize=size, va="center", ha=ha, color=color, weight=weight)

    label(0.052, 0.937, "E108    |    Moduler les achats après une vente anticipée", 19, weight="bold")
    label(
        0.052,
        0.882,
        "100 000 $ par compte   •   3 février au 16 octobre 2026   •   178 séances   •   0,08 % de frais par côté",
        11.6,
        muted,
    )
    label(0.052, 0.808, "Écart final avec E105-B, recalculé dans chaque scénario", 14, weight="bold")
    for x, title in zip(
        (0.455, 0.665, 0.875), ("Tous les achats", "Sans deux achats¹", "Sans les deux titres²"), strict=True
    ):
        label(x, 0.748, title, 10.6, muted, "bold", "center")
    for i, (k, name) in enumerate(
        [
            ("B", "Retour après absence"),
            ("C", "Présence régulière"),
            ("D", "Retour et accord"),
            ("U", "Taille uniforme à 75 %"),
        ]
    ):
        y = 0.692 - i * 0.064
        label(0.055, y, k, 12, ink, "bold")
        label(0.094, y, name, 11.6)
        for j, trial in enumerate(["base", "dates", "symbols"]):
            x = 0.455 + 0.21 * j
            v = stats.loc[trial, k]
            ax.add_patch(Rectangle((x - 0.1, y - 0.027), 0.2, 0.054, color="#e1f4ef" if v > 0 else "#fceddf", lw=0))
            label(x, y, amount(v), 12.5, teal if v > 0 else orange, "bold", "center")
    label(
        0.052,
        0.436,
        "¹ Sans INTU le 24 février et TSEM le 10 mars.     ² Sans aucun achat de ces deux titres sur la période.",
        10,
        muted,
    )
    ax.plot([0.052, 0.97], [0.393, 0.393], color="#d6e0e6")
    label(0.052, 0.343, "Nombre de pilotes qui présélectionnent chaque titre avant l’achat", 14, weight="bold")
    for j in range(10):
        x = 0.215 + j * 0.062
        label(x, 0.285, "J" if j == 9 else f"J−{9 - j}", 10, muted, ha="center")
    label(0.865, 0.285, "Taille B", 10, muted, "bold", "center")
    label(0.944, 0.285, "Taille D", 10, muted, "bold", "center")
    shades = ["#edf2f6", "#c0e0df", "#7dc5c1", "#369886", "#107567", "#005548"]
    for i, symbol in enumerate(["INTU", "TSEM", "NICE"]):
        y = 0.236 - 0.059 * i
        label(0.055, y, symbol, 11.6, weight="bold")
        r = rows.loc[(symbol, "B")]
        for j in range(10):
            x = 0.215 + j * 0.062
            n = int(r[f"p{9 - j}"])
            ax.add_patch(Rectangle((x - 0.029, y - 0.026), 0.058, 0.052, color=shades[n], lw=0))
            label(x, y, str(n), 11.5, ink if n < 3 else "white", "bold", "center")
        for arm, x in (("B", 0.865), ("D", 0.944)):
            label(x, y, f"{100 * rows.loc[(symbol, arm), 'factor']:g} %".replace(".", ","), 11, ink, "bold", "center")
    label(
        0.052,
        0.049,
        "J désigne la clôture du signal. D conserve 100 % si le titre revient avec davantage de pilotes qu’avant son absence.",
        10,
        muted,
    )
    fig.savefig(path, dpi=125)
    plt.close(fig)


def main():
    report = json.loads((DOC / "sensitivity.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    stats = read("sensitivity").query("bp==8").pivot(index="trial", columns="arm", values="vs_A")
    rows = read("replacements").query("bp==8 and offset==20").set_index(["symbol", "arm"], verify_integrity=True)
    chart(stats, rows, DOC / "e108.png")
    for path in (
        DOC / "sensitivity.json",
        DOC / "e108.png",
        Path("scripts/research/us_e108_chart.py"),
        Path("tests/test_us_e108_reapparition.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
