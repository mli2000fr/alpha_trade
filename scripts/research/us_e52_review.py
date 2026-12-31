"""Audit E52 pairs and report returns conditional on information known at J."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e50_inputs import PREVIOUS
from scripts.research.us_e52_inputs import ARMS
from scripts.research.us_e52_oracle import DOC, OUT, e49

PERIODS = ("reference", "fresh", "continuous", "runoff")
MAIN = ["E49", "hybrid"]


def pair(df, index):
    a, b = [df[df.arm.eq(s)].set_index(index).sort_index() for s in MAIN]
    pd.testing.assert_index_equal(a.index, b.index)
    if a.index.has_duplicates:
        raise ValueError("Not a pair")
    cols = ["ret", "dd", "end", "buys", "large", "win_rate"]
    result = a[cols].join(b[cols], lsuffix="_E49", rsuffix="_hybrid")
    result["advantage"] = b.ret - a.ret
    result["risk_improvement"] = b.dd - a.dd
    return result


def regimes(frame):
    prior = frame.E49_8.shift().fillna(100000.0)
    dd = prior / prior.cummax() - 1
    returns = frame[["E49_8", "hybrid_8"]] / frame[["E49_8", "hybrid_8"]].shift().fillna(100000.0) - 1
    data = []
    for state, mask in {
        "spy20_down": frame.spy20 < 0,
        "spy20_up": frame.spy20 >= 0,
        "spy60_dd5": frame.spy60 <= -0.05,
        "E49_dd5": dd <= -0.05,
        "E49_above": dd > -0.05,
    }.items():
        x = returns.loc[mask]
        row = {"state": state, "sessions": len(x)}
        for arm in MAIN:
            v = x[arm + "_8"]
            row[arm] = (1 + v).prod() - 1 if len(v) else np.nan
            row[arm + "_avg_bp"] = v.mean() * 10000
        row["paired_days_ahead"] = int(x.hybrid_8.gt(x.E49_8).sum())
        data.append(row)
    return pd.DataFrame(data)


def orders(period):
    x = pd.read_csv(DOC / f"{period}_orders.csv")
    sides = []
    for arm in MAIN:
        subset = x[x.arm == arm]
        buys = subset[subset.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
        sales = subset[subset.pnl.notna()][["entry", "symbol", "pnl", "net_return", "day", "reason"]]
        sides.append(
            buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1").set_index(["entry", "symbol"])
        )
    result = sides[0].join(sides[1], how="outer", lsuffix="_E49", rsuffix="_hybrid")
    result["status"] = np.select([result.qty_E49.isna(), result.qty_hybrid.isna()], ["hybrid_only", "E49_only"], "both")
    return result


def graphic(curves):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.3), sharey=True)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.75, bottom=0.15, wspace=0.10)
    fig.text(0.067, 0.91, "E52   /   Deux départs à 100 000 USD", fontsize=18, weight="bold", color="#14354b")
    fig.text(
        0.067,
        0.84,
        "Capital en milliers de dollars   ·   0,08 % à chaque achat ou vente   ·   Pilotes et comptes réinitialisés à chaque départ",
        fontsize=10,
        color="#455b6e",
    )
    for ax, period, title in zip(axes, PERIODS[:2], ["Période E51", "Nouvelles séances"], strict=True):
        frame = curves[period]
        ax.set_title(f"{title}   ·   {len(frame)} séances", fontsize=11, loc="left", weight="bold", color="#163550")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, labelcolor="#455b6e")
        ax.grid(axis="y", color="#d9e3ed")
        ax.axhline(100, c="#8596a7", ls="--", lw=1)
        for k, name, color in [("E49_8", "E49 actif", "#234b78"), ("hybrid_8", "Hybride", "#bd4e2d")]:
            s = frame[k] / 1000
            ax.plot(s.index, s.values, label=f"{name}   {s.iloc[-1]:.1f}".replace(".", ","), color=color, lw=2.2)
        ax.set_xticks(frame.index[np.linspace(0, len(frame) - 1, 5, dtype=int)])
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
        ax.legend(loc="upper left", frameon=False, fontsize=9)
    axes[0].set_ylim(top=max(f[["E49_8", "hybrid_8"]].max().max() / 1000 for f in list(curves.values())[:2]) + 6)
    fig.savefig(DOC / "e52.png", dpi=150)
    plt.close(fig)


def main():
    curves = {p: pd.read_csv(DOC / f"{p}_equity.csv", index_col="date", parse_dates=["date"]) for p in PERIODS}
    all_pairs = []
    groups = []
    months = []
    for period, frame in curves.items():
        accounts = pd.read_csv(DOC / f"{period}_accounts.csv")
        all_pairs.append(pair(accounts, ["capital", "bp"]).reset_index().assign(period=period))
        groups.append(regimes(frame).assign(period=period))
        monthly = frame[[arm + "_8" for arm in ARMS]].groupby(frame.index.strftime("%Y-%m")).last()
        months.append((monthly / monthly.shift().fillna(100000.0) - 1).assign(period=period))
    pd.concat(months).to_csv(DOC / "months.csv")
    pd.concat(groups).to_csv(DOC / "regimes.csv", index=False)
    pd.concat(all_pairs).to_csv(DOC / "pairs.csv", index=False)
    orders("fresh").to_csv(DOC / "purchases.csv")
    pair(pd.read_csv(DOC / "starts.csv"), ["start", "bp"]).to_csv(DOC / "start_pairs.csv")
    graphic(curves)
    files = [f for f in DOC.glob("*") if f.suffix in (".csv", ".png")] + [DOC / "protocole.md"]
    files += list(Path("scripts/research").glob("us_e52_*.py"))
    files.extend(f for f in OUT.glob("*") if f.suffix in (".parquet", ".npz", ".csv", ".json"))
    hashes = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(
        json.dumps({"active": e49.BATCH, "former": PREVIOUS, "sha256": hashes}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
