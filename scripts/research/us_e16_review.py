"""Descriptive checks and reporting after the locked E16 experiment."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e16_collectif import ARMS, DOC, MODELS, OUT, audit, digest, seal
from scripts.research.us_e16_portfolio import schedules

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E16 result {name}")
    d = pd.read_csv(OUT / "daily.csv", index_col=0, parse_dates=[0])
    x = pd.read_csv(OUT / "features.csv", index_col=0, parse_dates=[0])
    fits = json.loads((DOC / "fits.json").read_bytes())
    assert len(fits) == len(MODELS) * 5
    for fold in fits:
        arm = fold["model"]
        year = fold["year"]
        assert fold["known"] < f"{year}-01-01"
        z = x.loc[str(year), fold["columns"]]
        values = (np.where(z.isna(), fold["median"], z) - fold["mean"]) / fold["scale"]
        p = 1 / (1 + np.exp(-(values @ fold["weights"] + fold["bias"])))
        np.testing.assert_allclose(p, d.loc[z.index, "p_" + arm], atol=1e-10, rtol=0)
        factors = np.choose(np.searchsorted(fold["cuts"], p, side="right"), [1, 0.85, 0.7, 0.5])
        np.testing.assert_allclose(np.where(z.notna().any(axis=1), factors, 1.0), d.loc[z.index, arm])
    return d.loc["2022":], x


def placebo(d):
    # Post-hoc diagnostic. At the same alert frequency, how often are episodes hit anyway?
    episodes = pd.read_csv(DOC / "episodes.csv", parse_dates=["start", "end"])
    spans = [d.index.slice_indexer(r.start, r.end) for r in episodes.query("arm=='e16' and not censored").itertuples()]
    rows = []
    for arm, factors, offset in schedules(d):
        if not offset and arm != "e16":
            continue
        delays = []
        for span in spans:
            z = factors[span] < 1
            delays.append(int(np.argmax(z)) if z.any() else len(z))
        rows.append(
            {
                "arm": arm,
                "offset": offset,
                "delay": np.mean(delays),
                "detected": sum((factors[span] < 1).any() for span in spans),
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "alert_shifts.csv", index=False)


def summary(d, x, e):
    orders = pd.read_csv(OUT / "orders.csv", parse_dates=["day"])
    buys = orders.loc[orders.reason.eq("OPEN"), ["day", "symbol", "arm", "bp", "qty"]].copy()
    buys["date"] = buys.day.map(e.index.to_series().shift(1))
    assert buys.date.isin(d.index).all()
    spans = {
        "dec": ("2024-12-01", "2024-12-31"),
        "q1": ("2025-01-01", "2025-03-31"),
        "q2": ("2025-04-01", "2025-06-30"),
        "decline": (START, END),
        "dec_episode": ("2024-12-03", "2024-12-24"),
        "winter_episode": ("2025-01-22", "2025-03-07"),
    }
    results = []
    for (arm, bp), b in buys.groupby(["arm", "bp"]):
        if arm == "uniform":
            continue
        nav = e[f"{arm}_{bp}"]
        f = d[arm] if arm in ARMS else pd.Series(1.0, index=d.index)
        for period, (start, end) in spans.items():
            w = f.loc[start:end]
            alerts = w[w.lt(1)]
            selected = b[b.date.isin(w.index)]
            changed = selected[selected.date.isin(alerts.index)]
            ret = (
                nav.loc[end if end in nav.index else nav.loc[:end].index[-1]]
                / (nav.loc[start] if period == "decline" else nav.loc[nav.index < pd.Timestamp(start)].iloc[-1])
                - 1
            )
            results.append(
                {
                    "arm": arm,
                    "bp": bp,
                    "period": period,
                    "return": ret,
                    "signals": len(w),
                    "alerts": len(alerts),
                    "first": alerts.index.min(),
                    "buys": len(selected),
                    "scaled": len(changed),
                    "first_execution": changed.day.min(),
                    "profitable_baskets": d.basket.loc[alerts.index].gt(0).sum(),
                }
            )
    pd.DataFrame(results).to_csv(DEST / "windows.csv", index=False)
    detail = d[["e10", "e11", "e16", "rule", "h3", "p_e16", "basket"]].join(
        x.filter(regex="^(market_loss|top_loss|excess)_[135]$")
    )
    detail["buys"] = buys.query("arm=='e16' and bp==8").groupby("date").size().reindex(d.index, fill_value=0)
    detail["execution"] = e.index.to_series().shift(-1).reindex(d.index)
    detail.loc["2024-11":"2025-06"].to_csv(DEST / "daily.csv")
    equity = e.loc["2022":].groupby(lambda dt: dt.year).last()
    for bp in (8, 18):
        equity[f"gain_{bp}"] = equity[f"e16_{bp}"] - equity[f"reference_{bp}"]
    equity.to_csv(DEST / "balances.csv", index_label="year")


def plot(d, e):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 7.9), height_ratios=[2.5, 1.35, 1.45], layout="constrained")
    blue, teal, red = "#1e4566", "#008571", "#b44938"
    for a in [ax, bx, cx]:
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
        a.yaxis.set_major_formatter(PercentFormatter(1, 0))
    dates = pd.date_range("2024-12-01", periods=7, freq="MS")
    for a in (ax, bx):
        a.set_xlim(pd.Timestamp(START), pd.Timestamp("2025-06-30"))
        a.set_xticks(dates, ["Déc. 24", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"])
        for begin, end in [("2024-12-03", "2024-12-24"), ("2025-01-22", "2025-03-07")]:
            a.axvspan(pd.Timestamp(begin), pd.Timestamp(end), color="#f9e7df", zorder=-1)
    for arm, name, color in [("reference_8", "B29", blue), ("e16_8", "E16", teal)]:
        curve = e.loc[START:"2025-06", arm] / e.at[START, arm] - 1
        ax.plot(curve, color=color, label=name, lw=2, ls="--" if arm == "e16_8" else "-")
    ax.legend(loc="lower left", frameon=False, ncol=2)
    ax.set_title("Variation du portefeuille depuis le 27 novembre 2024", loc="left", weight="bold")
    risk = 1 - d.loc[START:"2025-06", "e16"]
    bx.bar(risk.index, risk, width=1.6, color=blue)
    bx.set_title("Réduction prévue par E16 sur les nouveaux achats du lendemain", loc="left", weight="bold")
    bx.set_yticks([0, 0.15, 0.3, 0.5])
    bx.set_ylim(0, 0.55)
    years = pd.read_csv(DOC / "returns_Y.csv")
    gain = years.e16_8 - years.reference_8
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gain * 100,
        color=[teal if v > 0 else red for v in gain],
        width=0.58,
    )
    cx.yaxis.set_major_formatter("{x:.0f}")
    cx.set_ylim(-7.3, 8.5)
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.bar_label(bars, labels=[f"{v * 100:+.2f}".replace(".", ",") for v in gain], padding=3)
    cx.set_title("Écart de rendement annuel entre E16 et B29, en points", loc="left", weight="bold", pad=9)
    fig.text(
        0.01,
        -0.025,
        "Zones colorées = épisodes difficiles identifiés après coup. Simulation à 0,08 % par côté. Fin le 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e16.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    d, x = check()
    DEST.mkdir(exist_ok=True)
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    placebo(d)
    summary(d, x, equity)
    plot(d, equity)
    files = [*DEST.glob("*.csv"), DEST / "e16.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
