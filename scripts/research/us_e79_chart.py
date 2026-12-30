"""Show continuous capital and the consistency of fresh starts on equal dates."""

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter


def draw(daily, comp, path):
    navy, gray = "#122f49", "#4a6378"
    colors = {"A": "#45566b", "B": "#a36920", "C": "#006c63", "D": "#425ed2", "E": "#ab4676", "F": "#733b18"}
    labels = [
        "A   Per Symbol",
        "B   Mutualisation",
        "C   Trajectoires",
        "D   Espérance",
        "E   Protection",
        "F   Oracle + LONG",
    ]
    fig = Figure(figsize=(12, 6.1), dpi=140, facecolor="white")
    fig.text(0.055, 0.923, "E79    |    La date de départ change le classement", size=17, color=navy, weight="bold")
    fig.text(
        0.055,
        0.86,
        "Capital de 100 000 $ par portefeuille    •    Cinq positions maximum    •    Frais de 0,08 % par côté",
        color=gray,
        size=11,
    )
    vals = daily[(daily.period == "continuous") & (daily.bp == 8)].pivot(index="date", columns="arm", values="nav")
    t = np.arange(len(vals) + 1)
    ax = fig.add_axes([0.09, 0.295, 0.505, 0.435])
    ax.set_title("Capital au fil des 198 séances", loc="left", weight="bold", size=12, color=navy, pad=14)
    ax.axhline(100000, color=gray, lw=1, ls=":")
    for key, name in zip(colors, labels, strict=True):
        ax.plot(
            t,
            np.r_[100000.0, vals[key]],
            color=colors[key],
            label=name,
            lw=2.2 if key in "AC" else 1.4,
            linestyle="--" if key == "F" else "-",
        )
    ax.grid(axis="y", color="#dce4e8")
    ax.set_axisbelow(True)
    ax.set_xlim(0, len(vals))
    ax.set_xticks(
        [
            1,
            *(next(j + 1 for j, d in enumerate(vals.index) if d[5:7] == n) for n in ("03", "05", "07", "09")),
            len(vals),
        ],
        ["5 janv.", "Mars", "Mai", "Juil.", "Sept.", "16 oct."],
    )
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x / 1000:.0f} k$"))
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.17),
        ncol=3,
        fontsize=9,
        frameon=False,
        columnspacing=1.3,
        handlelength=1.8,
    )
    ax.tick_params(length=0, pad=5, colors=gray, labelsize=9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    bars = fig.add_axes([0.67, 0.285, 0.28, 0.445])
    bars.set_title("Victoires face à A sur 15 départs", loc="left", weight="bold", size=11, color=navy, pad=14)
    windows = comp[(comp.period == "window") & (comp.bp == 8)]
    bars.set_xlim(-2.2, 17)
    bars.set_ylim(-0.5, 4.5)
    for j, key in enumerate("BCDEF"):
        count = int(windows[windows.arm == key].gain_A.gt(1e-6).sum())
        y = 4 - j
        bars.barh(y, 15, color="#edf1f4", height=0.43)
        bars.barh(y, count, color=colors[key], height=0.43)
        bars.text(-1.1, y, key, ha="center", va="center", weight="bold", color=colors[key])
        bars.text(16.1, y, str(count), ha="center", va="center", weight="bold", color=navy)
    bars.axvline(7.5, color=gray, lw=1, ls=":")
    bars.set_axis_off()
    fig.text(0.67, 0.185, "Chaque départ ouvre un nouveau compte", color=gray, size=9.6)
    fig.text(0.67, 0.143, "en liquidités pour 40 séances.", color=gray, size=9.6)
    fig.text(
        0.055,
        0.05,
        "Du 5 janvier au 16 octobre 2026   •   Comparaison historique E49   •   Les fenêtres de 40 séances se chevauchent.",
        color=gray,
        size=9.5,
    )
    fig.savefig(path)
