"""E126. Verify archived references and compare independently settled books."""

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e121_presence import RANKS
from scripts.research.us_e126_audit import ACTIVE, CACHE, DOC, ROOTS, VINTAGES, digest, save, sim
from scripts.research.us_e126_replay import REMOVED

CASES = ["reference", "retrait", "sensibilite"]


def read_case(case):
    path = CACHE / case
    frames = [pd.read_csv(path / name, index_col="date", parse_dates=True) for name in ["nav.csv", "extra.csv"]]
    assert frames[0].index.equals(frames[1].index)
    nav = pd.concat(frames, axis=1)
    assert nav.shape[1] == 32 and nav.columns.is_unique and nav.notna().all().all()
    orders = pd.concat(
        [pd.read_parquet(path / name) for name in ["orders.parquet", "extra.parquet"]], ignore_index=True
    )
    if case == "reference":
        old = pd.read_csv(sim.OUT / "principal/nav.csv", index_col="date", parse_dates=True)
        a = pd.read_parquet(sim.OUT / "e113/principal/trace.parquet").query("mode=='E113'").set_index("date").nav
        a.index = pd.to_datetime(a.index)
        old["E113"] = a
        old["E114-A"] = pd.read_csv(sim.OUT / "e114/principal/courbes.csv", index_col="date", parse_dates=True)[
            "E114-A"
        ]
        pd.testing.assert_frame_equal(nav[old.columns], old, check_exact=False, atol=1e-7, rtol=0)
    else:
        assert not orders.symbol.isin(REMOVED).any()
    return nav, orders


def chart(f):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    navy, gray, green, rust = "#132e45", "#4c647b", "#007768", "#af471f"
    fig, ax = plt.subplots(figsize=(10.7, 10.8))
    fig.subplots_adjust(left=0.18, right=0.96, top=0.861, bottom=0.092)
    fig.text(0.045, 0.941, "E126   /   Effet du retrait de DD et MLI", color=navy, fontsize=20, weight="bold")
    fig.text(
        0.045,
        0.902,
        "Écart de capital final en dollars pour les 32 comptes simulés, à sélections initiales identiques.",
        fontsize=11,
        color=gray,
    )
    data = f.sort_values("ecart")
    y = np.arange(len(data))
    ax.set_xlim(-585, 1830)
    ax.set_ylim(-0.6, len(data) - 0.4)
    ax.set_yticks(y, data.index)
    ax.set_xticks([])
    ax.tick_params(length=0, labelcolor=navy, labelsize=10)
    ax.axvline(0, color="#91a4b2", lw=1)
    ax.spines[:].set_visible(False)
    for k, value in enumerate(data.ecart):
        color = green if value > 0 else rust if value < 0 else gray
        ax.barh(k, value, height=0.62, color=color)
        ax.text(
            value + (20 if value >= 0 else -20),
            k,
            format(value, "+,.0f").replace(",", " ").replace("-", "−") if value else "0",
            ha="left" if value >= 0 else "right",
            va="center",
            color=color,
            fontsize=10,
            weight="bold",
        )
    fig.text(
        0.045,
        0.05,
        "Du 4 janvier 2021 au 30 décembre 2026   •   5 000 $ par compte   •   Aucun titre de remplacement",
        color=navy,
        fontsize=10,
    )
    fig.text(
        0.045,
        0.024,
        "Les ordres et les soldes sont recalculés. Les modèles et les listes historiques restent figés.",
        color=gray,
        fontsize=10,
    )
    fig.savefig(DOC / "impact.png", dpi=125)
    plt.close(fig)


def main():
    report = pd.DataFrame()
    paths = []
    trades = []
    for case in CASES:
        nav, orders = read_case(case)
        report[case] = nav.iloc[-1]
        report[case + "_dd"] = (nav / nav.cummax() - 1).min()
        report[case + "_2026"] = nav.iloc[-1] / nav.loc["2025"].iloc[-1] - 1
        report[case + "_achats"] = orders[orders.reason.eq("OPEN")].groupby("mode").size()
        entries = orders[orders.reason.eq("OPEN") & orders.symbol.isin([*REMOVED, "KLAC", "SBS", "NVDA"])]
        trades.append(entries[["day", "mode", "symbol", "qty", "price"]].assign(scenario=case))
        paths.append(nav.add_prefix(case + "_"))
    report["ecart"] = report.retrait - report.reference
    report["ecart_supplementaire"] = report.sensibilite - report.retrait
    report = report.sort_values("retrait", ascending=False)
    assert report.notna().all().all()
    print(report.ecart.agg(["min", "max", "mean", "median"]), np.sign(report.ecart).value_counts())
    print(
        report.ecart_supplementaire.agg(["min", "max", "mean", "median"]),
        np.sign(report.ecart_supplementaire).value_counts(),
    )
    assert paths[0].index.equals(paths[1].index) and paths[0].index.equals(paths[2].index)
    np.testing.assert_array_equal(paths[0].loc[:"2025"].to_numpy(), paths[1].loc[:"2025"].to_numpy())
    save(report.rename_axis("portefeuille").reset_index(), "portefeuilles")
    save(pd.concat(paths, axis=1).reset_index(), "courbes")
    save(pd.concat(trades, ignore_index=True), "achats")
    chart(report)
    winners = pd.read_csv(DOC / "ruptures.csv", sep=";", decimal=",")
    save(winners[(winners.lot == ACTIVE) & winners.divergence], "divergences_actives")
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "barres.json",
        DOC / "impact.png",
        *Path("scripts/research").glob("us_e126*.py"),
        Path("tests/test_us_e126_audit.py"),
        Path("scripts/research/us_virtual30_replay.py"),
        Path("scripts/research/us_e113_correlation.py"),
        RANKS,
        RANKS.parent / "features.parquet",
        sim.b.SPLITS,
        sim.OUT / "slates.parquet",
        sim.OUT / "enhanced.parquet",
        *[sim.OUT / (k + ".parquet") for k in ["open", "low", "close"]],
        *[
            ROOTS[key] / name
            for key in VINTAGES
            for name in ("protocol.json", "report.json", "directional/manifest.json", "labels.parquet")
        ],
        *[
            CACHE / case / name
            for case in CASES
            for name in ("nav.csv", "extra.csv", "orders.parquet", "extra.parquet")
        ],
    ]
    (DOC / "manifest.json").write_text(json.dumps({f.as_posix(): digest(f) for f in files}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
