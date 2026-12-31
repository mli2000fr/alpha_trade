"""Plot performance and the paired E58 sensitivity to 25 different start dates."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

DOC = Path("doc/backtesting/us_e58_accord_20261227")
COLORS = {"E56": "#167762", "E55": "#7861a8", "E58": "#0769ae", "fixed75": "#dc721c", "E49": "#617386"}
LABELS = {"E56": "E56", "E55": "E55", "E58": "E58", "fixed75": "75 % fixe", "E49": "E49"}


def review():
    x = pd.read_csv(DOC / "equity.csv", parse_dates=["date"]).pivot(index="date", columns="mode", values="nav")
    r = pd.read_csv(DOC / "runs.csv")
    v = r[r.period.isin(["offset", "continuous"]) & r.bp.eq(8)].pivot(index="offset", columns="mode", values="end")
    assert list(v.index) == list(range(25))
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 7.8), height_ratios=[1.6, 1], layout="constrained")
    fig.suptitle(
        "E58   /   Combiner rareté, comptes publiés et risque LONG", fontsize=17, fontweight="bold", color="#112e46"
    )
    for ax in (a, b):
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.tick_params(length=0, pad=7, colors="#425469")
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
    a.set_title(
        "Capital en milliers de dollars  ·  5 janvier au 16 octobre 2026  ·  frais de 0,08 % par côté",
        loc="left",
        pad=14,
    )
    a.axhline(100, color="#90a0ae", lw=1, ls="--")
    for mode, c in COLORS.items():
        a.plot(
            x.index,
            x[mode] / 1000,
            lw=2.6 if mode == "E58" else 1.6,
            label=LABELS[mode],
            color=c,
            zorder=5 if mode == "E58" else 2,
        )
    a.set_xticks(
        x.groupby(x.index.month).head(1).index,
        ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct."],
    )
    a.margins(x=0.01)
    a.legend(frameon=False, ncols=5, loc="upper center", bbox_to_anchor=(0.5, -0.09))
    b.set_title(
        "Écart final d’E58 en dollars selon le départ  ·  au-dessus de zéro, E58 termine devant", loc="left", pad=14
    )
    for k, mode in enumerate(["E49", "fixed75"]):
        b.bar(
            v.index + (k - 0.5) * 0.4, v.E58 - v[mode], width=0.39, color=COLORS[mode], label="Face à " + LABELS[mode]
        )
    b.axhline(0, color="#112e46", lw=1)
    b.set_xticks(np.arange(25))
    b.set_xlabel("Décalage de la première séance d’achat possible par rapport au 5 janvier", labelpad=9)
    b.yaxis.set_major_formatter(FuncFormatter(lambda t, _: f"{t:,.0f}".replace(",", " ")))
    b.margins(x=0.01)
    b.legend(frameon=False, ncols=2, loc="upper center", bbox_to_anchor=(0.5, -0.25))
    fig.savefig(DOC / "e58.png", dpi=138)
    plt.close(fig)
    for ref in ["E49", "fixed75", "E55", "E56", "E33", "E37", "E42", "caps", "confirm", "half"]:
        diff = v.E58 - v[ref]
        print(ref, int((diff > 0).sum()), round(diff.median()), round(diff.min()), round(diff.max()))
    print(v.median().round().to_dict())


if __name__ == "__main__":
    review()
