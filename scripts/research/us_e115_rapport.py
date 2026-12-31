"""Render E115 from the exported diagnostics."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e115_stabilite import DOC, YEARS, sim


def render():
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mt

    def read(name):
        return pd.read_csv(DOC / f"{name}.csv", sep=";", decimal=",")

    mobile = read("fenetres")
    dates = pd.to_datetime(mobile.date)
    trades = read("attribution")
    trades = trades[
        trades.groupe.eq("ensemble") & trades.etat.eq("demi") & trades.periode.isin([str(y) for y in YEARS])
    ]
    ink = "#182e47"
    muted = "#456079"
    colors = ["#006f65", "#b44a24"]
    fig, (top, bot) = plt.subplots(2, 1, figsize=(12, 8), gridspec_kw={"height_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.1, right=0.966, top=0.79, bottom=0.13, hspace=0.48)
    fig.text(
        0.04,
        0.928,
        "E115   /   La réduction des achats a changé d’effet en 2026",
        weight="bold",
        fontsize=19,
        color=ink,
    )
    for i, (name, base) in enumerate([("E114-A", "E33"), ("E114-C", "E74-B5")]):
        fig.text(
            0.1 + 0.41 * i, 0.87, f"{name}   ·   avec la règle sur {base}", color=colors[i], weight="bold", fontsize=13
        )
        top.plot(dates, 100 * mobile[name + " vs " + base], color=colors[i], lw=1.7)
        values = trades[trades.variante.eq(name)].sort_values("periode").direct.to_numpy()
        xi = np.arange(6) + (i - 0.5) * 0.39
        bot.bar(xi, values, width=0.35, color=colors[i])
        for x, v in zip(xi, values, strict=True):
            bot.text(
                x,
                v + (85 if v > 0 else -100),
                f"{v:+,.0f}".replace(",", " ").replace("-", "−"),
                ha="center",
                va="bottom" if v > 0 else "top",
                color=colors[i],
                fontsize=10,
                weight="bold",
            )
    top.axvspan(pd.Timestamp("2026-01-01"), dates.iloc[-1], color="#fff0d6", zorder=-1)
    top.set_xlim(pd.Timestamp("2022-01-01"), dates.iloc[-1])
    top.xaxis.set_major_locator(md.YearLocator())
    top.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    top.set_title(
        "Avantage de rendement sur les 252 dernières séances, en points face à la stratégie d’origine",
        loc="left",
        weight="bold",
        color=ink,
        pad=12,
        fontsize=12,
    )
    bot.set_title(
        "Effet estimé en dollars si chaque achat concerné avait été divisé par deux, à sorties identiques",
        loc="left",
        weight="bold",
        color=ink,
        pad=12,
        fontsize=12,
    )
    bot.set_ylim(-1550, 2980)
    bot.set_xticks(np.arange(6), list(YEARS))
    bot.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, pos: f"{x:,.0f}".replace(",", " ")))
    for ax in (top, bot):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, labelcolor=muted)
        ax.axhline(0, color=ink, lw=0.95)
        ax.grid(axis="y", color="#dee6ec")
        ax.set_axisbelow(True)
    fig.text(
        0.04,
        0.047,
        "En haut, les comptes simulés avec réinvestissement. En bas, l’effet isolé sur les achats de l’année, hors réinvestissement.",
        fontsize=10.6,
        color=muted,
    )
    fig.savefig(DOC / "stabilite.png", dpi=140)
    plt.close(fig)


def seal():
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "stabilite.png",
        *Path("scripts/research").glob("us_e115*.py"),
        Path("tests/test_us_e115_stabilite.py"),
        sim.OUT / "slates.parquet",
        sim.OUT / "close.parquet",
        sim.OUT / "open.parquet",
        sim.OUT / "low.parquet",
        DOC.parent / "us_e114_correlation_20261231/manifest.json",
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    render()
    seal()
