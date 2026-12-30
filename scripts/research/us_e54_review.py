"""Descriptive comparisons, not independent samples."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DOC = Path("doc/backtesting/us_e54_consensus_20261227")


def rolling(runs):
    rows = []
    for (period, arm), group in runs[runs.period.isin(["winter_spring", "summer"])].groupby(["period", "arm"]):
        x = group.pivot(index="start", columns="mode", values="end")
        if x.isna().any().any():
            raise ValueError("Missing comparisons")
        for mode, values in x.items():
            ref = "full" + mode[-1] if mode.startswith("vote") else "single"
            g = group[group["mode"] == mode]
            row = {
                "period": period,
                "arm": arm,
                "mode": mode,
                "n": len(values),
                "median": values.median(),
                "p10": values.quantile(0.1),
                "sd": values.std(ddof=0),
                "positive": (values > 100000).sum(),
                "exposure": g.exposure.median(),
                "dd": g.dd.median(),
                "after": g.after.median(),
            }
            for other in ("single", "half", "four", ref):
                delta = values - x[other]
                row["wins_" + other] = (delta > 0).sum()
                row["delta_" + other] = delta.median()
            rows.append(row)
    return pd.DataFrame(rows)


def trades():
    orders = pd.read_csv(DOC / "orders.csv")
    votes = pd.read_csv(DOC / "votes.csv")
    keys = ["period", "arm", "mode", "symbol", "entry"]
    votes["mode"] = "vote" + votes.window.astype(str)
    buys = orders[orders["mode"].str.startswith("vote") & orders.reason.eq("OPEN")].copy()
    buys["entry"] = buys.day
    buys["amount"] = buys.qty * buys.price
    matched = buys[keys + ["amount"]].merge(votes.rename(columns={"date": "entry"}), on=keys, validate="1:1")
    if len(matched) != len(buys):
        raise ValueError("Purchase without votes")
    matched = matched.merge(
        orders[orders.pnl.notna() & orders["mode"].str.startswith("vote")][keys + ["pnl"]],
        on=keys,
        how="left",
        validate="1:1",
    )
    matched["win"] = matched.pnl.gt(0)
    return (
        matched.groupby(["period", "arm", "mode", "votes"])
        .agg(
            buys=("amount", "size"),
            mean_amount=("amount", "mean"),
            closed=("pnl", "count"),
            wins=("win", "sum"),
            realized=("pnl", "sum"),
        )
        .reset_index()
    )


def graphic():
    nav = pd.read_csv(DOC / "equity.csv", parse_dates=["date"])
    nav = nav[nav.period == "continuous"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.1), sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.18, top=0.75, wspace=0.1)
    fig.suptitle("E54   |   Un compte unique, quatre pilotes qui votent", fontsize=17, y=0.96, fontweight="bold")
    for ax, arm, title in zip(axes, ("E49", "hybrid"), ("E49", "Hybride"), strict=True):
        x = nav[nav.arm == arm].pivot(index="date", columns="mode", values="nav") / 1000
        ax.set_title(title, loc="left", fontweight="bold")
        ax.axhline(100, lw=1, color="#789", ls="--")
        for mode, name, color in [
            ("single", "Un pilote", "#395c7a"),
            ("half", "Un pilote à 50 %", "#bf7a36"),
            ("vote1", "Votes du jour", "#007e67"),
            ("vote5", "Votes sur cinq séances", "#8454ad"),
        ]:
            ax.plot(x.index, x[mode], color=color, lw=2.3 if mode == "vote1" else 1.25, label=name)
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
        ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(interval=2))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="y", alpha=0.22)
    axes[0].set_ylabel("Capital en milliers de dollars")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.9), frameon=False, ncol=4
    )
    fig.text(
        0.5,
        0.05,
        "Du 5 janvier au 16 octobre 2026   •   100 000 $ au départ   •   Frais de 0,08 % par achat et par vente",
        ha="center",
    )
    fig.savefig(DOC / "e54.png", dpi=135)
    plt.close(fig)


def main():
    df = pd.read_csv(DOC / "runs.csv")
    rolling(df).to_csv(DOC / "starts.csv", index=False)
    trades().to_csv(DOC / "trades.csv", index=False)
    graphic()
    files = [
        *DOC.glob("*.csv"),
        DOC / "e54.png",
        DOC / "protocole.md",
        DOC.parent / "us_e53_decalage_20261227" / "manifest.json",
        *Path("scripts/research").glob("us_e54_*.py"),
        Path("service/q051_paper/pilot.py"),
        Path("service/q051_paper/e53.py"),
    ]
    data = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": data}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
