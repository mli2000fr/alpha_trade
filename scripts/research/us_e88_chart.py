"""Visualize when B cuts allocations and how often that helps."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure


def plot(frame, signals, pilots, names, path):
    f = Figure(figsize=(11, 7.5), dpi=128, facecolor="white")
    f.text(0.055, 0.939, "E88   |   Quand réduire les achats ?", size=18, weight="bold", color="#143450")
    f.text(
        0.055,
        0.888,
        "Capital cumulé des cinq pilotes en milliers de dollars   ·   Du 3 février au 16 octobre 2026",
        size=11,
        color="#34495b",
    )
    top = f.add_axes([0.09, 0.565, 0.865, 0.235])
    s = signals[(signals.offset == 20) & (signals.bp == 8)]
    values = pilots[(pilots.offset == 20) & (pilots.bp == 8)][names].sum(axis=1).values
    for i in np.flatnonzero(s.B.to_numpy() < 1):
        top.axvspan(i, i + 1, color="#fbd5ac", lw=0)
    top.plot(np.arange(len(s) + 1), np.r_[100, values / 1000], lw=2, color="#173f63")
    top.axhline(100, lw=0.8, color="#5c6470", ls="--")
    ticks = [1, 21, 42, 63, 84, 105, 126, 147, 168]
    top.set_xticks(ticks, pd.to_datetime(s.entry).dt.strftime("%d/%m").iloc[np.array(ticks) - 1])
    top.set_xlim(0, len(s))
    top.grid(axis="y", color="#dae3ea")
    top.set_axisbelow(True)
    top.spines[:].set_visible(False)
    top.tick_params(length=0, pad=6, colors="#34495b", labelsize=9)
    f.text(
        0.09,
        0.832,
        "Les bandes orange indiquent les jours où B réduit les montants demandés de 25 %.",
        size=10,
        color="#99541b",
    )
    f.text(
        0.055,
        0.437,
        "139 départs de 40 séances   ·   Frais de 0,08 % par côté",
        size=13,
        weight="bold",
        color="#143450",
    )
    short = frame[(frame.bp == 8) & (frame.sessions == 40)]
    labels = ["B   Majorité", "C   Accélération", "D   Paliers", "U   Réduction fixe", "E87-B   Individuelle"]
    colors = ["#bc5c14", "#8253a0", "#007566", "#768795", "#21486b"]
    for left, field, title in [(0.22, "end", "Solde supérieur à A"), (0.605, "dd", "Recul moins fort que A")]:
        ax = f.add_axes([left, 0.103, 0.345, 0.245])
        tab = short.pivot(index="offset", columns="arm", values=field)
        counts = [int((tab[k] > tab.A).sum()) for k in ("B", "C", "D", "U", "E87-B")]
        ax.set_title(title, loc="left", size=11, weight="bold", pad=10, color="#143450")
        ax.barh(range(5), [139] * 5, color="#eef2f6", height=0.6)
        ax.barh(range(5), counts, color=colors, height=0.6)
        ax.axvline(69.5, color="#203246", ls=":", lw=1.4)
        ax.set_xlim(0, 139)
        ax.set_xticks([])
        ax.set_yticks(range(5), labels if left < 0.5 else [""] * 5)
        ax.invert_yaxis()
        for i, k in enumerate(counts):
            ax.text(k - 3, i, str(k), ha="right", va="center", size=10, weight="bold", color="white")
        ax.tick_params(length=0, pad=10, colors="#34495b")
        ax.spines[:].set_visible(False)
    f.text(
        0.22,
        0.047,
        "Les pointillés marquent la moitié des 139 départs. Les égalités sont exclues des victoires.",
        size=9,
        color="#34495b",
    )
    f.savefig(path)
