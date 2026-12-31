"""E109. Price trajectories of returning stocks and endpoint differences."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from scripts.research.us_e109_signals import DOC, e, read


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

    label(0.05, 0.95, "E109    |    Faut-il attendre un rebond pour investir à 100 % ?", 18, weight="bold")
    label(
        0.05,
        0.90,
        "100 000 $ au départ    •    3 février au 16 octobre 2026    •    178 séances    •    5 positions maximum",
        11.5,
        muted,
    )
    label(0.05, 0.825, "Six retours dans E105-B avec 0,08 % de frais par côté", 14, weight="bold")
    label(
        0.05,
        0.782,
        "E109-A réduit uniquement PVH parmi ces six retours. B, C et D réduisent aussi INTU, ALGT et NICE.",
        11,
        muted,
    )
    xs = [0.095, 0.205, 0.344, 0.496, 0.62, 0.746, 0.898]
    for x, title in zip(
        xs,
        ["Titre", "Achat", "Pendant l’absence", "Jour du retour", "Taille A", "Taille B/C/D", "Gain net E105-B"],
        strict=True,
    ):
        label(x, 0.725, title, 10, muted, "bold", "center")
    for j, r in enumerate(rows.itertuples()):
        y = 0.675 - j * 0.05
        ax.add_patch(
            Rectangle(
                (0.05, y - 0.023),
                0.91,
                0.046,
                color="#fff0d9" if r.symbol == "PVH" else "#eff4f8" if j % 2 == 0 else "#f8fafc",
                lw=0,
            )
        )

        def pct(v):
            return f"{100 * v:+.2f} %".replace(".", ",").replace("-", "−")

        for x, t in zip(
            xs,
            [
                r.symbol,
                r.date[8:] + "/" + r.date[5:7],
                pct(r.absence),
                pct(r.today),
                f"{r.A:.0%}",
                f"{r.B:.0%}",
                amount(r.pnl),
            ],
            strict=True,
        ):
            c = (teal if r.pnl > 0 else orange) if x == xs[-1] else ink
            label(x, y, t, 11, c, "bold" if x in (xs[0], xs[-1]) else "normal", "center")
    label(0.05, 0.365, "Écart final avec E105-B selon les frais par côté", 14, weight="bold")
    for x, bp, title in [(0.43, 8, "0,08 %"), (0.82, 18, "0,18 %")]:
        label(x, 0.317, title, 11, muted, "bold", "center")
        ax.plot([x, x], [0.105, 0.29], color="#a2afbb", lw=1)
        for j, (arm, name) in enumerate(
            [("R", "E108-B   Tout retour"), ("A", "E109-A   Correction"), ("B", "E109-B, C et D")]
        ):
            y = 0.26 - j * 0.063
            if bp == 8:
                label(0.052, y, name, 11, weight="bold")
            v = stats.loc[bp, arm]
            dx = v * 0.00009
            color = teal if v >= 0 else orange
            ax.add_patch(Rectangle((x, y - 0.014), dx, 0.028, color=color, lw=0))
            label(x + dx + (0.01 if v >= 0 else -0.01), y, amount(v), 11, color, "bold", "left" if v >= 0 else "right")
    label(
        0.05,
        0.054,
        "Les tailles indiquent la fraction du montant prévu. La dernière colonne montre les gains ou pertes de la référence.",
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
    stats = read("sensitivity").query("trial=='base'").pivot(index="bp", columns="arm", values="vs_T")
    obs = read("replacements").query("bp==8 and offset==20 and back and filled")
    keys = ["date", "symbol"]
    rows = obs.query("arm=='T'")[keys + ["absence", "today", "pnl"]].merge(
        obs.pivot(index=keys, columns="arm", values="factor"), on=keys, validate="one_to_one"
    )
    if len(rows) != 6 or not (rows.B.eq(rows.C) & rows.B.eq(rows.D)).all():
        raise ValueError("Check grouping of the six events")
    chart(stats, rows, DOC / "e109.png")
    for path in (
        DOC / "sensitivity.json",
        DOC / "e109.png",
        Path("scripts/research/us_e109_chart.py"),
        Path("tests/test_us_e109_rebond.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
