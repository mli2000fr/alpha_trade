"""Descriptive checks and reporting after the locked E17 experiment."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e17_portfolio import schedules
from scripts.research.us_e17_propagation import ARMS, DOC, MODELS, OUT, audit, digest, seal

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E17 result {name}")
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
    spans = [d.index.slice_indexer(r.start, r.end) for r in episodes.query("arm=='e17' and not censored").itertuples()]
    rows = []
    for arm, factors, offset in schedules(d):
        if not offset and arm != "e17":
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
    detail = d[["e16", "e17", "h3", "speed", "fixed", "paths", "p_e17", "basket"]].join(
        x.filter(regex="^(top_loss_3|fixed_)")
    )
    detail["buys"] = buys.query("arm=='e17' and bp==8").groupby("date").size().reindex(d.index, fill_value=0)
    detail["execution"] = e.index.to_series().shift(-1).reindex(d.index)
    detail.loc["2024-11":"2025-06"].to_csv(DEST / "daily.csv")
    equity = e.loc["2022":].groupby(lambda dt: dt.year).last()
    for bp in (8, 18):
        equity[f"gain_{bp}"] = equity[f"e17_{bp}"] - equity[f"reference_{bp}"]
        equity[f"gain_vs_e16_{bp}"] = equity[f"e17_{bp}"] - equity[f"e16_{bp}"]
    equity.to_csv(DEST / "balances.csv", index_label="year")


def classify(before, after):
    delta = (after - before).round(12)
    return pd.Series(
        np.select([delta.ge(0.1), delta.le(-0.1)], ["rising", "falling"], default="flat"), index=after.index
    ).where(delta.notna())


def bands(value):
    percent = (100 * value).round(10)
    return np.searchsorted(np.arange(5, 100, 10), percent, side="left") * 10 + 10 * percent.eq(65)


def uncertainty(z, index, group):
    """Descriptive paired calendar block intervals. Keep days outside the band on the grid."""
    data = z.loc[z.band.eq(70)].reindex(index)
    rows = []
    for block in (10, 20, 40):
        rng = np.random.default_rng(20261223 + block)
        rising = data.direction.eq("rising").to_numpy()
        falling = data.direction.eq("falling").to_numpy()
        y = data.loss.fillna(0).to_numpy()
        n = len(index)
        draws = []
        for _ in range(100):
            starts = rng.integers(n, size=(100, (n + block - 1) // block))
            idx = (starts[:, :, None] + np.arange(block)).reshape(100, -1)[:, :n] % n
            with np.errstate(invalid="ignore"):
                rates = [(mask * y)[idx].sum(axis=1) / mask[idx].sum(axis=1) for mask in (rising, falling)]
            draws.extend(rates[0] - rates[1])
        low, high = np.nanquantile(draws, [0.025, 0.975])
        rows.append(
            {
                "group": group,
                "block": block,
                "draws": np.isfinite(draws).sum(),
                "gap": y[rising].mean() - y[falling].mean(),
                "low": low,
                "high": high,
            }
        )
    return rows


def compare(d, x):
    pairs = {
        "successive": (x.top_loss_3.shift(3), x.top_loss_3),
        "fixed": (x.fixed_3_still + x.fixed_3_recovered, x.fixed_3_still + x.fixed_3_new),
    }
    rows = []
    intervals = []
    for group, (before, after) in pairs.items():
        z = (
            d[["loss", "forward", "basket"]]
            .join(pd.DataFrame({"start": before, "end": after, "direction": classify(before, after)}))
            .dropna(subset=["loss", "direction"])
        )
        # Centre 70 includes both endpoints. Remaining bins do not overlap.
        value = z.end.round(12)
        z["band"] = bands(value)
        assert z.band.eq(70).equals(value.between(0.65, 0.75))
        z.to_csv(DEST / f"{group}_days.csv")
        intervals.extend(uncertainty(z, d.index, group))
        for (band, direction), g in z.groupby(["band", "direction"]):
            rows.append(
                {
                    "group": group,
                    "band": int(band),
                    "direction": direction,
                    "dates": len(g),
                    "years": g.index.year.nunique(),
                    **g[["start", "end", "loss", "forward", "basket"]].mean().to_dict(),
                }
            )
    pd.DataFrame(intervals).to_csv(DEST / "intervals.csv", index=False)
    result = pd.DataFrame(rows)
    result.to_csv(DEST / "direction.csv", index=False)
    return result[result.band.eq(70)]


def differences(d, e):
    # Descriptive comparison of the two decisions on the same calendar.
    rows = []
    for period, v in [
        ("all", d),
        ("dec", d.loc["2024-12"]),
        ("q1", d.loc["2025-01":"2025-03"]),
        ("q2", d.loc["2025-04":"2025-06"]),
    ]:
        for side, mask in [("smaller", v.e17 < v.e16), ("equal", v.e17 == v.e16), ("larger", v.e17 > v.e16)]:
            z = v[mask]
            rows.append(
                {
                    "period": period,
                    "e17": side,
                    "dates": len(z),
                    "measured": z.basket.count(),
                    "profit": int(z.basket.gt(0).sum()),
                    "basket": z.basket.mean(),
                    "loss": z.loss.mean(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "changes.csv", index=False)
    diff = e.e17_8 - e.e16_8
    print("Gap at the end of 2025 and at the end of the simulation", diff.loc["2025"].iloc[-1], diff.iloc[-1])


def plot(d, e, contrast):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.2), height_ratios=[2.5, 1.3, 1.7], layout="constrained")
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
        for begin, end in [("2024-12-03", "2024-12-24"), ("2025-01-22", "2025-03-07")]:
            a.axvspan(pd.Timestamp(begin), pd.Timestamp(end), color="#f9e7df", zorder=-1)
    for arm, name, color, style in [
        ("reference_8", "B29", blue, "-"),
        ("e16_8", "E16", red, "--"),
        ("e17_8", "E17", teal, ":"),
    ]:
        curve = e.loc[START:"2025-06", arm] / e.at[START, arm] - 1
        ax.plot(curve, color=color, label=name, lw=2.3, ls=style)
    ax.legend(loc="lower left", frameon=False, ncol=3)
    ax.set_title("Variation des portefeuilles depuis le 27 novembre 2024", loc="left", weight="bold")
    gap = (d.e17 - d.e16).loc[START:"2025-06"]
    bx.bar(gap.index, gap, width=1.6, color=np.where(gap > 0, teal, red))
    bx.axhline(0, color="#71808b", lw=0.8)
    bx.set_title("Écart de taille cible des nouveaux achats entre E17 et E16, en points", loc="left", weight="bold")
    bx.yaxis.set_major_formatter(lambda y, _: f"{100 * y:.0f}")
    bx.set_ylim(-0.4, 0.4)
    bx.set_yticks([-0.3, -0.15, 0, 0.15, 0.3])
    for delta, direction, name, color in [
        (-0.17, "rising", "Part perdante en hausse", red),
        (0.17, "falling", "Part perdante en baisse", teal),
    ]:
        bars = contrast[contrast.direction == direction].set_index("group").loc[["successive", "fixed"]]
        b = cx.bar(np.arange(2) + delta, bars.loss, width=0.31, color=color, label=name)
        cx.bar_label(
            b,
            labels=[f"{r.loss:.1%} ({r.dates} dates)".replace(".", ",") for r in bars.itertuples()],
            padding=4,
            fontsize=9,
        )
    cx.set_ylim(0, 1)
    cx.set_xticks([0, 1], ["Groupes successifs", "Mêmes titres"])
    cx.legend(loc="upper center", frameon=False, ncol=2)
    cx.set_title(
        "Fréquence de perte sur les cinq paniers suivants quand 65 à 75 % des titres perdent",
        loc="left",
        weight="bold",
        fontsize=12,
    )
    fig.text(
        0.01,
        -0.025,
        "Zones colorées = épisodes identifiés après coup. En bas, décisions de 2022 à 2026, panier du jour inclus. Frais de 0,08 % par côté.",
        fontsize=9,
        color="#314456",
    )
    fig.savefig(DEST / "e17.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    d, x = check()
    DEST.mkdir(exist_ok=True)
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    placebo(d)
    summary(d, x, equity)
    differences(d, equity)
    plot(d, equity, compare(d, x))
    files = [*DEST.glob("*.csv"), DEST / "e17.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
