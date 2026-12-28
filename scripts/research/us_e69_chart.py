"""E69 figure: account differences and matched opportunity sizing."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from scripts.research.us_e69_reprise import DOC, HYBRIDS


def chart(runs):
    navy, blue, teal, gray = "#193651", "#42698d", "#08796b", "#e2e8ef"
    rows = list(HYBRIDS)
    frame = runs[(runs.selection == "B5") & (runs.period == "continuous") & (runs.bp == 8)].set_index("arm")
    delta = frame.loc[rows, "end"] - frame.at["C", "end"]
    events = pd.read_csv(DOC / "events.csv")
    events = events[(events.selection == "B5") & (events.horizon == 10) & (events.bp == 8)]
    fig = Figure(figsize=(12, 5.6), dpi=135)
    fig.text(0.035, 0.91, "E69    |    Que change une deuxième confirmation ?", size=18, color=navy, weight="bold")
    fig.text(
        0.035,
        0.845,
        "B5 en 2026   •   100 000 USD au départ   •   Frais de 0,08 % par côté   •   E68-C termine à 140 419 USD",
        color="#405b71",
        size=11,
    )
    left, right = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.202, right=0.974, top=0.70, bottom=0.245, wspace=0.21)
    left.barh(np.arange(len(rows)), delta, color=blue, height=0.51)
    left.set_xlim(-4600, 90)
    left.axvline(0, color=navy, lw=1)
    left.set_xticks([])
    left.set_yticks(
        np.arange(len(rows)),
        [
            "SPY du jour",
            "Pente sur 3 séances",
            "Pente sur 5 séances",
            "Pente sur 10 séances",
            "Pente sur 20 séances",
            "3 pentes sur 4",
        ],
    )
    left.set_title("Écart final par rapport à E68-C", size=12, color=navy, weight="bold", pad=16)
    for i, v in enumerate(delta):
        left.text(
            v - 90,
            i,
            f"{v:+,.0f} $".replace(",", " ").replace("-", "−"),
            ha="right",
            va="center",
            size=10,
            weight="bold",
            color=navy,
        )
    right.set_title("Reprises autorisées lors des 10 alertes", size=12, color=navy, weight="bold", pad=16)
    palette = {"full": teal, "partial": "#de982f", "none": gray}
    right.set_xticks([2.5, 8.5], ["6 rebonds", "4 faux rebonds"])
    right.set_xlim(-0.6, 10.6)
    right.set_yticks([])
    for i, arm in enumerate(rows):
        group = events[events.arm == arm].sort_values(["rebound", "signal"], ascending=[False, True])
        if len(group) != 10 or group.rebound.sum() != 6:
            raise ValueError("Unexpected event count")
        for j, t in enumerate(group.itertuples()):
            right.scatter(j + int(not t.rebound), i, s=185, color=palette[t.stage], edgecolor="none")
    for ax in (left, right):
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=navy, labelsize=10)
        for i in np.arange(0.5, len(rows) - 1, 1):
            ax.axhline(i, c="#eff3f6", lw=1, zorder=0)
    legend = [
        Line2D([], [], marker="o", color=color, lw=0, markersize=9, label=label)
        for color, label in zip(
            palette.values(), ["Retour à 100 %", "75 % seulement", "Aucune confirmation"], strict=True
        )
    ]
    fig.legend(handles=legend, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.075), labelcolor=navy)
    fig.text(
        0.035,
        0.04,
        "Chaque point indique la plus forte confirmation obtenue en cinq clôtures. Le résultat à dix séances classe les épisodes.",
        size=10,
        color="#405b71",
    )
    fig.savefig(DOC / "e69.png")
