"""Visualize the spread of matched outcomes and the long launch, at base fees."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure


def plot(daily, frame, path):
    f = Figure(figsize=(11, 8), dpi=128, facecolor="white")
    top, bottom = f.subplots(2, 1, gridspec_kw={"height_ratios": [1.25, 1]})
    f.subplots_adjust(left=0.18, right=0.96, top=0.88, bottom=0.115, hspace=0.61)
    f.text(0.055, 0.945, "E85   |   Quand passer aux nouveaux poids ?", size=18, weight="bold", color="#143450")
    top.set_title(
        "Capital en milliers de dollars depuis le 3 février 2026   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=12,
        size=11,
    )
    t = daily[(daily.bp == 8) & (daily.offset == 20)].pivot(index="date", columns="arm", values="nav")
    palette = {"T": "#5f6b7b", "A": "#007566", "B": "#bf610d", "C": "#9156ad", "D": "#2466a9"}
    for k, label in [
        ("T", "Témoin sans préparation"),
        ("A", "A   Voix préparées"),
        ("B", None),
        ("C", None),
        ("D", "B, C et D   Transitions"),
    ]:
        top.plot(np.arange(len(t) + 1), np.r_[100.0, t[k].values / 1000], lw=1.8, color=palette[k], label=label)
    ticks = [1, 21, 42, 63, 84, 105, 126, 147, 168]
    top.set_xticks(ticks, pd.to_datetime(t.index)[np.array(ticks) - 1].strftime("%d/%m"))
    top.set_xlim(0, len(t))
    top.axhline(100, lw=0.8, color="#5c6470", ls="--")
    top.set_axisbelow(True)
    top.grid(axis="y", color="#dae3ea")
    top.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=9)
    bottom.set_title(
        "Écart face au témoin à 40 séances   ·   139 départs, en milliers de dollars", loc="left", pad=12, size=11
    )
    tab = frame[(frame.bp == 8) & (frame.sessions == 40)].pivot(index="offset", columns="arm", values="end")
    bottom.axvline(0, color="#95a0ab", lw=1, ls="--")
    for pos, k in enumerate("ABCD"):
        delta = (tab[k] - tab["T"]) / 1000
        q = delta.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).values
        c = palette[k]
        bottom.plot(q[[0, 4]], [pos] * 2, lw=2, color=c)
        bottom.plot(q[[1, 3]], [pos] * 2, lw=11, solid_capstyle="butt", color=c)
        bottom.scatter(q[2], pos, color="#142e43", edgecolor="white", s=65, zorder=3)
        bottom.text(6.75, pos, f"{(delta > 0).sum()} victoires", ha="left", va="center", size=9, color=c)
    bottom.set_xlim(-6.3, 9)
    bottom.set_xticks(np.arange(-6, 7, 2))
    bottom.set_ylim(3.55, -0.55)
    bottom.set_yticks(range(4), ["A   Voix préparées", "B   5 séances", "C   10 séances", "D   20 séances"])
    f.text(
        0.18,
        0.041,
        "Point = médiane     •     Trait épais = 50 % centraux des écarts     •     Trait fin = 80 % centraux",
        size=9,
        color="#34495b",
    )
    for ax in [top, bottom]:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#34495b", labelsize=9)
    f.savefig(path)
