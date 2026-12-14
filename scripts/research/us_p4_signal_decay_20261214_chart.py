"""Paired daily equity and close-to-close drawdowns, frozen 4,000 USD runs."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_p4_signal_decay_20261214 import OUT


def draw():
    curves = pd.read_csv(OUT / "curves.csv", index_col="date", parse_dates=True)
    stats = pd.read_csv(OUT / "results.csv").query("initial==4000 and fee_bp==8")
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.5), height_ratios=[2, 1], sharex=True, sharey="row")
    fig.subplots_adjust(left=0.068, right=0.98, bottom=0.115, top=0.785, hspace=0.095, wspace=0.065)
    fig.patch.set_facecolor("#f4f7fb")
    ink = "#182d46"
    fig.text(
        0.067,
        0.929,
        "Dégradation des signaux  |  Quand réduire les nouveaux achats ?",
        fontsize=21,
        weight="bold",
        color=ink,
    )
    fig.text(
        0.068,
        0.885,
        "Du 4 janvier 2021 au 1ᵉʳ octobre 2026    •    4 000 $ au départ    •    Frais de 0,08 % par opération    •    Entrées à l’ouverture",
        fontsize=12,
        color="#526779",
    )
    colors = {"base": "#2655c2", "stock": "#058064", "joint": "#c15f14"}
    labels = {"base": "Témoin", "stock": "Baisse sur le titre", "joint": "Alerte collective"}
    for i, profile in enumerate(["P1A", "P2"]):
        top, bot = axes[:, i]
        top.set_title(["P1-A", "P2 brut"][i], loc="left", color=ink, weight="bold", fontsize=16, pad=12)
        for ax in (top, bot):
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="#dce4ef")
            ax.spines[:].set_visible(False)
            ax.tick_params(colors="#53677e", length=0, pad=7)
            ax.set_xlim(pd.Timestamp("2021-01-01"), pd.Timestamp("2026-11-15"))
            ax.axvspan(pd.Timestamp("2024-11-26"), pd.Timestamp("2025-04-08"), color="#d9e2ef", alpha=0.55)
        top.set_ylim(2000, 21200)
        top.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x / 1000:g} k$"))
        top.set_yticks([4000, 8000, 12000, 16000, 20000])
        bot.set_ylim(-30, 1)
        bot.set_yticks([-30, -20, -10, 0])
        bot.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:g} %"))
        bot.xaxis.set_major_locator(mdates.YearLocator())
        bot.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        for rule, color in colors.items():
            nav = curves[profile + "_" + rule]
            dd = 100 * (nav / nav.cummax().clip(lower=4000) - 1)
            row = stats.loc[stats.profile.eq(profile) & stats.rule.eq(rule)].iloc[0]
            text = f"{labels[rule]}    {row.return_pct:+.2f} %    DD max {row.dd_pct:.2f} %".replace(".", ",")
            top.plot(nav, color=color, lw=1.5, label=text)
            bot.plot(dd, color=color, lw=1.08)
        top.legend(loc="upper left", frameon=False, fontsize=10, labelcolor="linecolor", handlelength=2.2)
    axes[0, 0].set_ylabel("Capital à la clôture", fontsize=11, color=ink)
    axes[1, 0].set_ylabel("Repli à la clôture", fontsize=11, color=ink)
    fig.text(
        0.067,
        0.033,
        "Zone grisée du 26/11/2024 au 08/04/2025. Les DD max de la légende incluent les observations intraday disponibles. Données 5 min partielles.",
        color="#516479",
        fontsize=10.4,
    )
    fig.savefig(OUT / "comparaison.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    draw()
