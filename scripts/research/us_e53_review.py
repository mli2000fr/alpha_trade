"""E53. Descriptive paired comparisons. Windows overlap, no independence assumption."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DOC = Path("doc/backtesting/us_e53_decalage_20261227")
ARMS = {"E49": "E49", "hybrid": "Hybride E52"}
STYLES = {
    "single": ("Compte unique", "#174569"),
    "shared": ("4 parts, pilote commun", "#bf7334"),
    "four": ("4 pilotes indépendants", "#008477"),
}


def compare(frame):
    rows = []
    for (window, arm, bp), group in frame.groupby(["window", "arm", "bp"]):

        def by_start(mode, group=group):
            return group[group["mode"] == mode].set_index("start", verify_integrity=True).sort_index()

        single, shared = by_start("single"), by_start("shared")
        for mode in group["mode"].unique():
            g = by_start(mode)
            for value in ["end", "after"]:
                x = g[value]
                delta = x - single[value]
                control = x - shared[value]
                if not x.index.equals(single.index) or not x.index.equals(shared.index) or x.isna().any():
                    raise ValueError("Unpaired dates")
                rows.append(
                    {
                        "window": window,
                        "arm": arm,
                        "bp": bp,
                        "mode": mode,
                        "measure": value,
                        "n": len(x),
                        "median": x.median(),
                        "p10": x.quantile(0.1),
                        "min": x.min(),
                        "sd": x.std(ddof=0),
                        "positive": (x > 100000).sum(),
                        "wins_vs_single": (delta > 0).sum(),
                        "median_vs_single": delta.median(),
                        "wins_vs_shared": (control > 0).sum(),
                        "median_vs_shared": control.median(),
                        "median_exposure": g["exposure" if value == "end" else "exposure_after"].median(),
                        "median_dd_full_window": g.dd.median(),
                    }
                )
    return pd.DataFrame(rows)


def graphic(frame):
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharey="row")
    fig.subplots_adjust(left=0.085, right=0.97, top=0.79, bottom=0.13, wspace=0.12, hspace=0.45)
    fig.suptitle("E53   |   Un seul départ ou quatre départs décalés ?", fontsize=18, fontweight="bold", y=0.97)
    curves = pd.read_csv(DOC / "equity.csv", parse_dates=["date"])
    for col, (arm, title) in enumerate(ARMS.items()):
        for row, (data, xlabel) in enumerate(
            [
                (
                    curves[(curves.period == "fresh") & (curves.arm == arm) & (curves.bp == 8)].pivot(
                        index="date", columns="mode", values="nav"
                    ),
                    "Évolution du compte ouvert le 18 juin",
                ),
                (
                    frame[(frame.window == "fixed") & (frame.arm == arm) & (frame.bp == 8)].pivot(
                        index="start", columns="mode", values="end"
                    ),
                    "Capital après 40 séances selon la date de départ",
                ),
            ]
        ):
            ax = axes[row, col]
            ax.axhline(100, color="#8d9ca5", lw=1, ls="--")
            for mode, (label, color) in STYLES.items():
                ax.plot(
                    pd.to_datetime(data.index),
                    data[mode] / 1000,
                    label=label,
                    color=color,
                    lw=2.2 if mode == "four" else 1.4,
                    ls="--" if mode == "shared" else "-",
                )
            ax.set_title(f"{title}  ·  {xlabel}", fontsize=10.5, loc="left", fontweight="bold")
            ax.grid(axis="y", alpha=0.2)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.xaxis.set_major_locator(matplotlib.dates.WeekdayLocator(interval=3 if row == 0 else 2))
            ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
            if not col:
                ax.set_ylabel("Milliers de dollars")
    fig.legend(
        *axes[0, 0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.91), ncol=3, frameon=False
    )
    fig.text(
        0.5,
        0.027,
        "2026   •   100 000 $ au départ   •   0,08 % par achat et vente   •   En bas, chaque point représente une simulation distincte.",
        ha="center",
        fontsize=10,
    )
    fig.savefig(DOC / "e53.png", dpi=150)
    plt.close(fig)


def main():
    frame = pd.read_csv(DOC / "runs.csv")
    compare(frame).to_csv(DOC / "comparisons.csv", index=False)
    graphic(frame)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "complement.md",
        DOC / "e53.png",
        DOC.parent / "us_e52_hybride_20261227" / "manifest.json",
        *Path("scripts/research").glob("us_e53_*.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
        Path("scripts/research/us_e50_replay.py"),
    ]
    hashes = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": hashes}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
