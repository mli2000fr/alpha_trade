"""Descriptive checks after E11. No model selection or portfolio changes."""

import matplotlib
import numpy as np
import pandas as pd

from scripts.research.us_e11_early import DOC, OUT

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap


def shifted_detection(test):
    """Same episode boundaries, same 100 circular offsets already used in the replay."""
    events = pd.read_csv(DOC / "episodes.csv", parse_dates=["start", "end"])
    events = events[(events.arm == "e11") & ~events.censored]
    paths = pd.read_csv(DOC / "portfolios.csv")
    offsets = paths.loc[paths.bp.eq(8), "shift"].unique()
    rows = []
    for offset in offsets:
        alert = pd.Series(np.roll(test.e11.lt(1), offset), index=test.index)
        delays = []
        for e in events.itertuples():
            pos = np.flatnonzero(alert.loc[e.start : e.end])
            if len(pos):
                delays.append(int(pos[0]))
        rows.append((offset, len(delays), np.median(delays), sum(d == 0 for d in delays)))
    v = pd.DataFrame(rows, columns=["offset", "detected", "median_delay_if_detected", "day_zero"])
    v.to_csv(DOC / "review_timing.csv", index=False)
    print(v.iloc[0], v.iloc[1:].median(), (v.detected.iloc[1:] >= v.detected.iloc[0]).sum())


def plot(test):
    eq = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=["date"])
    nav = eq.loc["2024-12-31":"2025-06-30", ["reference_8", "e10_8", "e11_8"]]
    ret = (nav / nav.iloc[0] - 1) * 100
    days = test.loc["2025-01":"2025-06", ["e10", "e11"]]
    pos = np.arange(len(ret))
    navy, blue, orange = "#162e45", "#007877", "#bf4a1f"
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 6), height_ratios=[4, 1], sharex=True)
    fig.subplots_adjust(left=0.085, right=0.865, top=0.79, bottom=0.18, hspace=0.41)
    fig.text(0.085, 0.91, "E11 a souvent réduit les achats pendant le rebond", fontsize=18, weight="bold", color=navy)
    fig.text(
        0.085,
        0.852,
        "Premier semestre 2025    /    Performance depuis le 31 décembre 2024    /    Frais de 0,08 % par côté",
        color=navy,
    )
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, colors=navy)
        ax.set_xlim(-0.5, len(ret) - 0.5)
    top.grid(axis="y", color="#dce4eb")
    top.axhline(0, color="#98a5af", lw=1)
    top.yaxis.set_major_formatter("{x:.0f} %")
    top.axvline(60.5, color="#9ba9b9", ls="--", lw=1)
    for col, name, color, y in zip(ret, ["B29", "E10", "E11"], [navy, blue, orange], [11.5, 15, 8], strict=True):
        top.plot(pos, ret[col], lw=2, color=color, label=name)
        text = f"{name}   +{ret[col].iloc[-1]:.2f} %".replace(".", ",")
        top.text(len(pos) + 0.5, y, text, color=color, weight="bold", fontsize=9, va="center")
    top.legend(ncol=3, loc="lower left", frameon=False)
    bottom.set_title(
        "Réduction demandée à la clôture pour les prochains achats", loc="left", color=navy, pad=10, fontsize=11
    )
    colors = ["#edf2f5", "#ffce90", "#ee893f", "#a93716"]
    z = np.searchsorted([0, 0.14, 0.29, 0.49], 1 - days.to_numpy().T, side="right") - 1
    bottom.imshow(
        z,
        cmap=ListedColormap(colors),
        vmin=0,
        vmax=3,
        aspect="auto",
        interpolation="nearest",
        extent=(0.5, len(days) + 0.5, 1.5, -0.5),
    )
    bottom.axhline(0.5, color="white", lw=3)
    bottom.axvline(60.5, color=navy, lw=1)
    bottom.set_yticks([0, 1], ["E10", "E11"])
    bottom.set_xticks(
        [pos[nav.index.month == i].mean() for i in range(1, 7)], ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin"]
    )
    for i, label in enumerate(["Aucune réduction", "−15 %", "−30 %", "−50 %"]):
        x = [0.085, 0.30, 0.445, 0.59][i]
        fig.text(x, 0.044, "■", color=colors[i], fontsize=18)
        fig.text(x + 0.023, 0.05, label, color=navy, fontsize=10)
    fig.savefig(DOC / "semestre.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    decisions = pd.read_csv(OUT / "daily.csv", index_col="date", parse_dates=["date"]).loc["2022":]
    shifted_detection(decisions)
    plot(decisions)
