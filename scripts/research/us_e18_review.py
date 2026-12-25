"""Audit E18 with the same observation dates as E16 and E17."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e18_etats import ARMS, DOC, OUT, SIZES, VARIANTS, audit, digest, inputs, seal, signals, trace
from scripts.research.us_e18_portfolio import schedules

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E18 result {name}")
    d = pd.read_csv(OUT / "daily.csv", index_col=0, parse_dates=[0]).loc["2022":]
    raw, features = inputs()
    original = signals(raw.loc["2022":], features.loc["2022":])
    pd.testing.assert_frame_equal(original, d[original.columns], check_dtype=False)
    for arm, (fast, ramp) in VARIANTS.items():
        state = trace(original, fast=fast, ramp=ramp)
        np.testing.assert_array_equal(state.state, d[arm + "_state"])
        np.testing.assert_array_equal(state.factor, d[arm])
        np.testing.assert_array_equal(state.quiet, d[arm + "_quiet"])
    assert d.e18.le(d.instant).all()
    return d


def placebo(d):
    # Descriptive control. At the same alert frequency, how often are episodes hit anyway?
    episodes = pd.read_csv(DOC / "episodes.csv", parse_dates=["start", "end"])
    spans = [d.index.slice_indexer(r.start, r.end) for r in episodes.query("arm=='e18' and not censored").itertuples()]
    rows = []
    for arm, factors, offset in schedules(d):
        if not offset and arm != "e18":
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


def summary(d, e):
    orders = pd.read_csv(OUT / "orders.csv", parse_dates=["day"])
    buys = orders.loc[orders.reason.eq("OPEN"), ["day", "symbol", "arm", "bp", "qty"]].copy()
    buys["date"] = buys.day.map(e.index.to_series().shift(1))
    assert buys.date.isin(d.index).all()
    spans = {
        "dec": ("2024-12-01", "2024-12-31"),
        "q1": ("2025-01-01", "2025-03-31"),
        "q2": ("2025-04-01", "2025-06-30"),
        "decline": (START, END),
        "rebound": (END, "2025-06-30"),
        "cycle": (START, "2025-06-30"),
        "dec_episode": ("2024-12-03", "2024-12-24"),
        "winter_episode": ("2025-01-22", "2025-03-07"),
    }
    results = []
    for (arm, bp), b in buys.groupby(["arm", "bp"]):
        nav = e[f"{arm}_{bp}"]
        f = d[arm] if arm in ARMS else pd.Series(d.e18.mean() if arm == "uniform" else 1.0, index=d.index)
        for period, (start, end) in spans.items():
            w = f.loc[start:end]
            if period in ("decline", "rebound", "cycle"):
                w = w.iloc[:-1]
            alerts = w[w.lt(1)]
            selected = b[b.date.isin(w.index)]
            changed = selected[selected.date.isin(alerts.index)]
            ret = (
                nav.loc[end if end in nav.index else nav.loc[:end].index[-1]]
                / (
                    nav.loc[start]
                    if period in ("decline", "rebound", "cycle")
                    else nav.loc[nav.index < pd.Timestamp(start)].iloc[-1]
                )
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
    detail = d.copy()
    detail["buys"] = buys.query("arm=='e18' and bp==8").groupby("date").size().reindex(d.index, fill_value=0)
    detail["execution"] = e.index.to_series().shift(-1).reindex(d.index)
    detail.loc["2024-11":"2025-06"].to_csv(DEST / "daily.csv")
    equity = e.loc["2022":].groupby(lambda dt: dt.year).last()
    for bp in (8, 18):
        equity[f"gain_{bp}"] = equity[f"e18_{bp}"] - equity[f"reference_{bp}"]
        equity[f"gain_vs_e16_{bp}"] = equity[f"e18_{bp}"] - equity[f"e16_{bp}"]
    equity.to_csv(DEST / "balances.csv", index_label="year")

    e18 = buys.query("arm=='e18' and bp==8")
    n = e18.groupby("date").size().reindex(d.index, fill_value=0)
    assert n[d.e18.lt(1)].sum() == pd.read_csv(DOC / "portfolios.csv").query("bp==8 and arm=='e18'").buys_scaled.item()
    scenario = np.select(
        [d.instant.eq(1) & d.e18.lt(1), d.instant.lt(1) & d.e18.lt(d.instant)], ["extended", "stronger"], default="same"
    )
    sample = d.assign(buys=n, change=scenario)
    rows = []
    for period, v in [
        ("all", sample),
        ("dec", sample.loc["2024-12"]),
        ("q1", sample.loc["2025-01":"2025-03"]),
        ("q2", sample.loc["2025-04":"2025-06"]),
    ]:
        for column in ["e18_state", "change"]:
            for key, part in v.groupby(column):
                rows.append(
                    {
                        "period": period,
                        "group": column,
                        "name": key,
                        "dates": len(part),
                        "buys": part.buys.sum(),
                        "measured": part.basket.count(),
                        "profitable": part.basket.gt(0).sum(),
                        "basket": part.basket.mean(),
                        "loss": part.loss.mean(),
                    }
                )
    pd.DataFrame(rows).to_csv(DEST / "states.csv", index=False)
    runs = []
    for arm in ("instant", "e18", "e16", "e17"):
        active = d[arm].lt(1)
        for _, v in d[active].groupby(active.ne(active.shift()).cumsum()):
            runs.append(
                {"arm": arm, "start": v.index[0], "last": v.index[-1], "sessions": len(v), "mean_factor": v[arm].mean()}
            )
    pd.DataFrame(runs).to_csv(DEST / "runs.csv", index=False)


def plot(d, e):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.2), height_ratios=[2.6, 1.35, 1.45], layout="constrained")
    blue, teal, red = "#25466a", "#007e70", "#b84936"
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
        a.axvline(pd.Timestamp(END), color="#888888", ls=":", lw=1)
    for arm, name, color, style in [
        ("reference_8", "B29", blue, "-"),
        ("instant_8", "Sans mémoire", red, "--"),
        ("e18_8", "E18", teal, "-"),
    ]:
        curve = e.loc[START:"2025-06", arm] / e.at[START, arm] - 1
        ax.plot(curve, color=color, label=name, lw=2, ls=style)
    ax.legend(loc="lower left", frameon=False, ncol=3)
    ax.text(pd.Timestamp(END), 0.92, " 8 avril", transform=ax.get_xaxis_transform(), color="#445565")
    ax.set_title("Portefeuilles simulés depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    colors = {"normal": blue, "watch": "#d89425", "protect": red, "recover": teal}
    labels = ["Normal", "Vigilance", "Protection", "Reprise"]
    s = d.loc[START:"2025-06"]
    for state, label in zip(SIZES, labels, strict=True):
        z = s[s.e18_state == state]
        bx.scatter(z.index, z.e18, label=label, s=16, color=colors[state])
    bx.set_ylim(0.64, 1.16)
    bx.set_yticks([0.7, 0.85, 1.0])
    bx.legend(ncol=4, frameon=False, loc="upper left", fontsize=9)
    bx.set_title("Taille des nouveaux achats prévue à chaque clôture par E18", loc="left", weight="bold")
    years = pd.read_csv(DOC / "returns_Y.csv")
    gain = years.e18_8 - years.reference_8
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gain * 100,
        color=[teal if v > 0 else red for v in gain],
        width=0.58,
    )
    cx.yaxis.set_major_formatter("{x:.0f}")
    cx.set_ylim(gain.min() * 100 - 4, gain.max() * 100 + 4)
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.bar_label(bars, labels=[f"{v * 100:+.2f}".replace(".", ",") for v in gain], padding=3)
    cx.set_title("Écart de rendement annuel entre E18 et B29, en points", loc="left", weight="bold", pad=9)
    fig.text(
        0.01,
        -0.025,
        "Frais de 0,08 % par côté. Le témoin sans mémoire utilise les mêmes signaux. Simulation jusqu’au 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e18.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    d = check()
    DEST.mkdir(exist_ok=True)
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    placebo(d)
    summary(d, equity)
    plot(d, equity)
    files = [*DEST.glob("*.csv"), DEST / "e18.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
