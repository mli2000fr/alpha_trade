"""Descriptive E55 measurements. No tests assuming independent overlapping observations."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DOC = Path("doc/backtesting/us_e55_force_consensus_20261227")


def paired(probes):
    rows = []
    for arm, g in probes.groupby("arm"):
        for threshold in (3, 4):
            for day, h in g.groupby("date"):
                high = h.loc[h.votes >= threshold, "net"]
                low = h.loc[h.votes < threshold, "net"]
                if not high.empty and not low.empty:
                    rows.append(
                        {
                            "arm": arm,
                            "threshold": threshold,
                            "date": day,
                            "high": high.mean(),
                            "low": low.mean(),
                            "delta": high.mean() - low.mean(),
                            "n_high": len(high),
                            "n_low": len(low),
                        }
                    )
    return pd.DataFrame(rows)


def rolling(runs):
    rows = []
    for (period, arm), group in runs[runs.period.isin(["winter_spring", "summer"])].groupby(["period", "arm"]):
        matrix = group.pivot(index="start", columns="mode", values="end")
        if matrix.isna().any().any():
            raise ValueError("Unpaired horizons")
        for mode, values in matrix.items():
            same = group[group["mode"] == mode]
            row = {
                "arm": arm,
                "period": period,
                "mode": mode,
                "n": len(values),
                "profitable": (values > 100000).sum(),
                "median": values.median(),
                "p10": values.quantile(0.1),
                "sd": values.std(ddof=0),
                "median_dd": same.dd.median(),
                "median_exposure": same.exposure.median(),
                "median_after": same.after.median(),
                "zero_trades": same.buys.eq(0).sum(),
            }
            for ref in ("vote1", "single", "half"):
                delta = values - matrix[ref]
                row[f"wins_{ref}"] = (delta > 0).sum()
                row[f"delta_{ref}"] = delta.median()
            rows.append(row)
    return pd.DataFrame(rows)


def graphic(data, omissions):
    nav = data.query("arm=='E49' and period=='continuous'").pivot(index="date", columns="mode", values="nav") / 1000
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.25), gridspec_kw={"width_ratios": [1.6, 1]})
    fig.subplots_adjust(left=0.065, right=0.975, bottom=0.2, top=0.75, wspace=0.18)
    fig.suptitle("E55   |   La taille des achats selon les votes", fontsize=18, fontweight="bold", y=0.96)
    styles = [
        ("single", "Un pilote", "#6c778b"),
        ("vote1", "E54 proportionnel", "#bd6c30"),
        ("all4", "4 votes exigés", "#5350ad"),
        ("split", "4 votes à 100 %, 3 à 50 %", "#007764"),
    ]
    for mode, name, color in styles:
        ax.plot(nav.index, nav[mode], lw=2.2 if mode == "split" else 1.4, label=name, color=color)
    ax.set_title("Capital avec E49, en milliers de dollars", loc="left", fontsize=11, fontweight="bold")
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    bx.set_title("Retrait des meilleurs contributeurs¹", loc="left", fontsize=11, fontweight="bold")
    for j, (mode, _, color) in enumerate([styles[1], styles[3]]):
        x = omissions[
            (omissions.arm == "E49") & (omissions.basis == "split") & (omissions["mode"] == mode)
        ].sort_values("count")
        v = np.r_[nav[mode].iloc[-1], x.end.to_numpy() / 1000]
        bars = bx.bar(np.arange(4) + (j - 0.5) * 0.39, v - 100, bottom=100, color=color, width=0.36)
        for bar, value in zip(bars, v, strict=True):
            bx.text(
                bar.get_x() + bar.get_width() / 2,
                value + (0.7 if value >= 100 else -1.6),
                f"{value:.1f}".replace(".", ","),
                ha="center",
                fontsize=8,
            )
    bx.set_xticks(np.arange(4), ["Aucun", "1 titre", "3 titres", "5 titres"])
    bx.set_ylim(83, 117)
    for panel in [ax, bx]:
        panel.axhline(100, lw=1, color="#789", ls="--")
        panel.grid(axis="y", alpha=0.16)
        panel.spines[["top", "right", "left"]].set_visible(False)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.9), ncol=4, frameon=False)
    fig.text(
        0.5,
        0.082,
        "Du 5 janvier au 16 octobre 2026   •   100 000 $ au départ   •   Frais de 0,08 % par achat et par vente",
        ha="center",
    )
    fig.text(
        0.5,
        0.029,
        "¹ Même liste de titres retirés des deux comptes, établie après coup selon les gains nets clôturés de la règle 100 % / 50 %.",
        ha="center",
        fontsize=9,
    )
    fig.savefig(DOC / "e55.png", dpi=140)
    plt.close(fig)


def main():
    runs = pd.read_csv(DOC / "runs.csv")
    probes = pd.read_csv(DOC / "probes.csv")
    paired(probes).to_csv(DOC / "paired.csv", index=False)
    rolling(runs).to_csv(DOC / "starts.csv", index=False)
    probes["win"] = probes.net > 0
    # Post-hoc diagnostic. The entire day's proposals are known before entry.
    probes["only_unanimous"] = probes.groupby(["arm", "date"]).votes.transform("min").eq(4)
    probes[probes.votes.eq(4)].groupby(["arm", "only_unanimous"]).agg(
        days=("date", "nunique"),
        symbols=("symbol", "nunique"),
        proposals=("net", "size"),
        winners=("win", "sum"),
        mean=("net", "mean"),
        median=("net", "median"),
    ).to_csv(DOC / "unanimity.csv")
    probes.groupby(["arm", "votes"]).agg(
        proposals=("net", "size"),
        symbols=("symbol", "nunique"),
        mean=("net", "mean"),
        median=("net", "median"),
        winners=("win", "sum"),
        win_rate=("win", "mean"),
    ).to_csv(DOC / "by_vote.csv")
    graphic(pd.read_csv(DOC / "equity.csv", parse_dates=["date"]), pd.read_csv(DOC / "omissions.csv"))
    files = [
        *DOC.glob("*.csv"),
        DOC / "e55.png",
        DOC / "protocole.md",
        DOC.parent / "us_e54_consensus_20261227" / "manifest.json",
        *Path("scripts/research").glob("us_e55_*.py"),
    ]
    hashes = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": hashes}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
