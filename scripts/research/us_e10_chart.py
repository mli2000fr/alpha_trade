"""Reproduce the E10 first-semester illustration from the portfolio receipts."""

import matplotlib
import pandas as pd

from scripts.research.us_e10_suivi import DOC, OUT

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def main():
    equity = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=["date"])
    watch = pd.read_csv(OUT / "daily.csv", index_col="date", parse_dates=["date"])
    view = equity.loc["2024-12-31":"2025-06-30", ["reference_8", "adaptive_8"]]
    returns = (view / view.iloc[0] - 1) * 100
    amounts = watch.factor.reindex(equity.index).shift(1).reindex(view.index)
    colors = ["#294467", "#00806D"]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 6), sharex=True, height_ratios=[3, 1])
    fig.subplots_adjust(left=0.085, right=0.965, bottom=0.16, top=0.80, hspace=0.29)
    fig.text(0.085, 0.92, "E10 a réduit les achats avant le rebond", fontsize=19, weight="bold", color=colors[0])
    fig.text(
        0.085,
        0.86,
        "Premier semestre 2025   /   Évolution du portefeuille depuis le 31 décembre 2024   /   Frais de 0,08 % par côté",
        fontsize=10,
    )
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=colors[0])
        ax.grid(axis="y", color="#dee6ec", lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlim(view.index.min(), view.index.max())
    top.axhline(0, color="#a6b0bd", lw=1)
    for col, label, c in zip(returns, ["B29", "B29 avec E10"], colors, strict=True):
        top.plot(returns.index, returns[col], label=label, color=c, lw=2)
    top.legend(frameon=False, loc="upper left", ncol=2)
    top.yaxis.set_major_formatter("{x:.0f} %")
    bottom.set_title(
        "Part de la cible d’achat conservée le jour de l’exécution", loc="left", fontsize=11, color=colors[0]
    )
    bottom.step(amounts.index, amounts * 100, where="post", color=colors[1], lw=1.6)
    bottom.fill_between(amounts.index, amounts * 100, 100, step="post", color="#f0be84", alpha=0.8)
    bottom.set_ylim(48, 105)
    bottom.set_yticks([50, 70, 85, 100], ["50 %", "70 %", "85 %", "100 %"])
    bottom.set_xticks(
        pd.date_range("2025-01-01", periods=6, freq="MS") + pd.Timedelta(days=14),
        ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin"],
    )
    fig.text(
        0.085,
        0.035,
        "Simulation historique • Le coefficient s’applique uniquement si le pilote propose un achat. Les positions déjà détenues restent en place.",
        fontsize=9,
        color=colors[0],
    )
    fig.savefig(DOC / "semestre_2025.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
