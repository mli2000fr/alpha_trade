"""Paired launch effects and the longest common horizon."""

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure


def plot(daily, frame, path):
    fig = Figure(figsize=(11, 7.8), dpi=128, facecolor="white")
    top, bottom = fig.subplots(2, 1, gridspec_kw={"height_ratios": [2.1, 1]})
    fig.subplots_adjust(left=0.1, right=0.965, top=0.87, bottom=0.18, hspace=0.56)
    fig.text(
        0.10,
        0.945,
        "E84   |   Faut-il préparer les pilotes avant d’investir ?",
        size=17,
        weight="bold",
        color="#143450",
    )
    top.set_title(
        "Capital en milliers de dollars depuis le 29 juin 2026   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=10,
        size=11,
    )
    t = daily[(daily.bp == 8) & (daily.offset == 120)].pivot(index="date", columns="arm", values="nav")
    palette = {"A": "#234061", "B": "#c07619", "C": "#7650a1", "D": "#008372"}
    names = ["A   Sans historique", "B   20 séances", "C   60 séances", "D   120 séances"]
    for (arm, color), label in zip(palette.items(), names, strict=True):
        top.plot(np.arange(len(t) + 1), np.r_[100.0, t[arm].values / 1000], lw=2, color=color, label=label)
    ticks = [1, 12, 23, 34, 45, 56, 67, len(t)]
    top.set_xticks(ticks, pd.to_datetime(t.index)[np.array(ticks) - 1].strftime("%d/%m"))
    top.set_xlim(0, len(t))
    top.axhline(100, lw=0.8, color="#5c6470", ls="--")
    top.set_axisbelow(True)
    top.grid(axis="y", color="#dae3ea")
    top.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.11), fontsize=10)
    bottom.set_title(
        "Écart après 40 séances face à A, en milliers de dollars   ·   39 dates de départ", loc="left", pad=10, size=11
    )
    sub = frame[(frame.bp == 8) & (frame.sessions == 40) & (frame.offset >= 120)]
    tab = sub.pivot(index="start", columns="arm", values="end")
    change = tab[["B", "C", "D"]].sub(tab.A, axis=0).T / 1000
    bound = np.ceil(np.abs(change.values).max())
    cmap = LinearSegmentedColormap.from_list("gap", ["#b33724", "#f5b788", "#f5f6f7", "#65c4b8", "#006052"])
    im = bottom.imshow(change, cmap=cmap, aspect="auto", vmin=-bound, vmax=bound)
    bottom.set_yticks([0, 1, 2], ["B   20 j", "C   60 j", "D   120 j"])
    ticks = [0, 5, 10, 15, 20, 25, 30, 34, 38]
    bottom.set_xticks(ticks, pd.to_datetime(tab.index)[ticks].strftime("%d/%m"))
    for ax in [top, bottom]:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#34495b", labelsize=9)
    cax = fig.add_axes([0.32, 0.081, 0.43, 0.018])
    bar = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-bound, -bound / 2, 0, bound / 2, bound])
    bar.outline.set_visible(False)
    cax.tick_params(length=0, labelsize=9)
    fig.text(0.28, 0.083, "Moins que A", ha="right", size=10, color="#ac3920")
    fig.text(0.79, 0.083, "Plus que A", size=10, color="#006052")
    fig.savefig(path)
