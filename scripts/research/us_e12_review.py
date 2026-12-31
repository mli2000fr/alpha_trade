"""Descriptive audit after the locked E12 replay, no additional trading rules."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from scripts.research.us_e12_regimes import DOC, OUT, audit, digest, seal

matplotlib.use("Agg")
from matplotlib import pyplot as plt

REPORT = DOC / "diagnostic"


def verify():
    seal()
    for path, expected in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != expected:
            raise ValueError(f"Changed E12 output {path}")
    x = pd.read_csv(OUT / "features.csv", index_col="date", parse_dates=["date"])
    df = pd.read_csv(OUT / "daily.csv", index_col="date", parse_dates=["date"]).loc["2022":]
    for m in json.loads((DOC / "fits.json").read_bytes()):
        assert pd.Timestamp(m["known"]).year < m["year"]
        a = x.loc[str(m["year"]), m["columns"]]
        f = a.fillna(pd.Series(m["median"], index=a.columns))
        values = ((f.to_numpy() - m["mean"]) / m["scale"]).clip(-4, 4)
        scores = values @ np.asarray(m["weights"]) + m["bias"]
        np.testing.assert_allclose(1 / (1 + np.exp(-scores)), df.loc[f.index, "p_" + m["arm"]], atol=1e-10)
    return df


def audit_entries(df):
    eq = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=["date"])
    orders = pd.read_csv(OUT / "orders.csv", parse_dates=["day", "entry"])
    scores = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "selected"])
    previous = eq.index.to_series().shift(1)
    groups = []
    for bp in (8, 18):
        base = orders[(orders.arm == "reference") & (orders.bp == bp)]
        buys = base[base.reason == "OPEN"][["day", "symbol", "price", "qty"]].rename(
            columns={"day": "entry", "qty": "bought"}
        )
        buys["date"] = buys.entry.map(previous)
        buys = buys.merge(scores, how="left", on=["date", "symbol"], validate="1:1")
        if not buys.selected.eq(True).all() or not buys.date.isin(df.index).all():
            raise ValueError("An entry does not belong to the prior decision basket")
        closed = base[base.pnl.notna() & base.entry.ge(buys.entry.min())]
        lots = buys.merge(
            closed[["entry", "symbol", "entry_price", "initial_qty", "qty", "pnl"]],
            on=["entry", "symbol"],
            how="left",
            validate="1:1",
        )
        done = lots[lots.pnl.notna()].copy()
        np.testing.assert_allclose(done.initial_qty.fillna(done.qty), done.bought)
        np.testing.assert_allclose(done.price, done.entry_price)
        done["gain"] = done.pnl / (done.price * done.bought)
        done["alert"] = done.date.map(df.e12) < 1
        for alert in (True, False):
            v = df[df.e12.lt(1) == alert]
            executed = v.index.isin(buys.date)
            trades = done[done.alert == alert]
            groups.append(
                {
                    "bp": bp,
                    "alert": alert,
                    "days": len(v),
                    "baskets": v.basket.count(),
                    "net": v.basket.mean(),
                    "with_buys": executed.sum(),
                    "with_buys_measured": v.basket[executed].count(),
                    "net_with_buys": v.basket[executed].mean(),
                    "net_without_buys": v.basket[~executed].mean(),
                    "closed": len(trades),
                    "wins": trades.gain.gt(0).sum(),
                    "large": trades.gain.ge(0.15).sum(),
                    "mean_trade": trades.gain.mean(),
                    "net_usd": trades.pnl.sum(),
                }
            )
    result = pd.DataFrame(groups)
    result.to_csv(REPORT / "entries.csv", index=False)
    print(result.round(5).to_string(index=False))


def semester(df):
    rows = []
    for month, v in df.loc["2025-01":"2025-06"].groupby(lambda d: d.month):
        q = v.dropna(subset=["basket"])
        rows.append(
            {
                "month": month,
                "days": len(v),
                "alerts": v.e12.lt(1).sum(),
                "picks": q.k.sum(),
                "wins": q.wins.sum(),
                "rate": q.wins.sum() / q.k.sum(),
                "basket": q.basket.mean(),
                "edge": q.vs_oracle.mean(),
                "degradation": v.event.mean(),
                "inverted": v.inverted.mean(),
            }
        )
    month = pd.DataFrame(rows)
    month.to_csv(REPORT / "months.csv", index=False)
    print(month.round(5).to_string(index=False))
    navy, orange, teal = "#183553", "#bd4618", "#007670"
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.7), sharey=True)
    fig.subplots_adjust(left=0.12, right=0.95, top=0.74, bottom=0.15, wspace=0.31)
    fig.text(0.045, 0.895, "Février 2025 passe sous le radar d’E12", fontsize=19, color=navy, weight="bold")
    fig.text(
        0.045,
        0.82,
        "Paniers B29 par mois de décision   /   Frais de 0,08 % par côté   /   Six premiers mois de 2025",
        color=navy,
    )
    y = np.arange(6)
    for ax, values, labels, title, limit, tone in [
        (
            left,
            month.rate * 100,
            [f"{s:.1f} %".replace(".", ",") for s in month.rate * 100],
            "Part des signaux LONG gagnants",
            70,
            teal,
        ),
        (
            right,
            month.alerts,
            [f"{a} sur {n}" for a, n in zip(month.alerts, month.days, strict=True)],
            "Séances avec réduction demandée",
            23,
            navy,
        ),
    ]:
        ax.barh(y, values, height=0.54, color=[orange if i == 1 else tone for i in y])
        ax.set_xlim(0, limit)
        ax.set_title(title, loc="left", fontsize=12, color=navy, pad=12)
        ax.set_yticks(y, ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin"])
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=navy)
        for i, value in enumerate(values):
            ax.text(value + limit * 0.024, i, labels[i], va="center", color=orange if i == 1 else navy, weight="bold")
    left.invert_yaxis()
    fig.text(
        0.045,
        0.05,
        "Une alerte réduit la cible des nouveaux achats à la séance suivante. Le nombre d’achats dépend des places disponibles.",
        color=navy,
        fontsize=9,
    )
    fig.savefig(REPORT / "semestre.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    decisions = verify()
    REPORT.mkdir(exist_ok=True)
    audit_entries(decisions)
    semester(decisions)
