"""Audit classification, selection and realised portfolio paths after the E19 replay."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

from scripts.research.us_e19_portfolio import (
    ARGS,
    CFG,
    FEES,
    Book,
    advance,
    fork,
    guide_day,
    load,
    order,
    ranking,
    scores,
)
from scripts.research.us_e19_rotation import ARMS, DOC, E9, KEY, OUT, audit, digest, seal

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E19 result {name}")
    v = pd.read_parquet(OUT / "candidates.parquet")
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    idx = pd.DatetimeIndex(v.date.unique())
    assert idx.is_monotonic_increasing and equity.index[-len(idx) - 1 : -1].equals(idx)
    assert v.loc[v.net.notna(), "available"].gt(v.loc[v.net.notna(), "date"]).all()
    for bp in FEES:
        early = equity.loc[: v.loc[v.selected & v.etf.notna(), "date"].min()]
        np.testing.assert_allclose(early[f"rotation_{bp}"], early[f"e19_{bp}"])
    return v, equity


def complete_labels(v, equity):
    """Evaluate only. E10's enriched labels are never passed to the E19 simulation."""
    parts = []
    for item in json.loads((E9 / "panel.json").read_bytes()):
        file = E9 / "panels" / (item["number"] + ".parquet")
        if digest(file) != item["sha256"]:
            raise ValueError("Changed E9 outcomes")
        parts.append(pd.read_parquet(file, columns=[*KEY, "available", "net"], filters=[("date", ">=", v.date.min())]))
    x = v.rename(columns={"net": "original_net", "available": "original_available"}).merge(
        pd.concat(parts), on=KEY, how="left", validate="1:1"
    )
    old = x.original_net.notna()
    np.testing.assert_allclose(x.loc[old, "net"], x.loc[old, "original_net"], rtol=0, atol=1e-10)
    obs = x[x.net.notna()]
    np.testing.assert_array_equal(equity.index[equity.index.get_indexer(obs.date) + 11], obs.available)
    x.groupby("selected").agg(
        rows=("date", "size"), original=("original_net", "count"), extended=("net", "count")
    ).to_csv(DEST / "coverage.csv")
    return x


def periods(dates):
    yield "all", dates
    for year in dates.year.unique():
        yield str(year), dates[dates.year == year]
    for name, start, end in [
        ("dec", "2024-12-01", "2024-12-31"),
        ("q1", "2025-01-01", "2025-03-31"),
        ("q2", "2025-04-01", "2025-06-30"),
        ("decline", START, END),
        ("rebound", END, "2025-06-30"),
        ("cycle", START, "2025-06-30"),
    ]:
        yield name, dates[(dates >= start) & (dates <= end)]


def sensitivity(v):
    """Descriptive checks on same-day comparisons, separate from the portfolio tests."""
    data = v[v.selected & v.group.isin(["new", "faded"])].copy()
    data["capped"] = data.net.clip(-0.15, 0.15)
    index = pd.DatetimeIndex(v.date.unique())
    rows = []
    for metric in ("net", "original_net", "capped"):
        paired = data.groupby(["date", "group"])[metric].mean().unstack().reindex(index)
        gap = paired.new - paired.faded
        rng = np.random.default_rng(20261223)
        draws = []
        for _ in range(100):
            starts = rng.integers(len(index), size=(100, (len(index) + 19) // 20))
            idx = (starts[:, :, None] + np.arange(20)).reshape(100, -1)[:, : len(index)] % len(index)
            draws.extend(np.nanmean(gap.to_numpy()[idx], axis=1))
        low, high = np.quantile(draws, [0.025, 0.975])
        rows.append(
            {
                "metric": metric,
                "days": gap.count(),
                "mean": gap.mean(),
                "median": gap.median(),
                "low": low,
                "high": high,
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "sensitivity.csv", index=False)


def leaders(v):
    index = pd.DatetimeIndex(v.date.unique())
    summaries = []
    pairs = []
    for scope, frame in [("oracle", v), ("scored", v[v.long_probability.notna()]), ("selected", v[v.selected])]:
        daily = frame.groupby(["date", "group"]).net.mean().unstack()
        for period, dates in periods(index):
            w = frame[frame.date.isin(dates)]
            paired = daily.reindex(dates)[["new", "faded"]].dropna()
            diff = paired.new - paired.faded
            pairs.append(
                {
                    "scope": scope,
                    "period": period,
                    "matched_days": len(paired),
                    "new": paired.new.mean(),
                    "faded": paired.faded.mean(),
                    "gap": diff.mean(),
                    "new_better": diff.gt(0).sum(),
                }
            )
            for group, x in w.groupby("group"):
                net = x.net.dropna()
                summaries.append(
                    {
                        "scope": scope,
                        "period": period,
                        "group": group,
                        "n": len(x),
                        "titles": x.symbol.nunique(),
                        "share": len(x) / len(w),
                        "selected": x.selected.sum(),
                        "selection_rate": x.selected.mean(),
                        "mean_LONG": x.long_probability.mean(),
                        "measured": len(net),
                        "win": net.gt(0).mean(),
                        "net": net.mean(),
                        "daily": daily[group].reindex(dates).mean(),
                        "ETF_coverage": x.etf.notna().mean(),
                    }
                )
    pd.DataFrame(summaries).to_csv(DEST / "leaders.csv", index=False)
    pd.DataFrame(pairs).to_csv(DEST / "matched.csv", index=False)
    sectors = pd.read_csv(DOC / "sectors.csv", index_col=0, parse_dates=[0]).dropna()
    rows = []
    for month, x in sectors.groupby(sectors.index.to_period("M")):
        best = x.iloc[-1].sort_values(ascending=False)
        z = v[v.selected & v.date.dt.to_period("M").eq(month)]
        rows.append(
            {
                "month": str(month),
                "date": x.index[-1],
                "first": best.index[0],
                "second": best.index[1],
                "last": best.index[-1],
                "picks": len(z),
                "linked": z.etf.notna().sum(),
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "monthly_etf.csv", index=False)


def matched_trades(v, equity, buys):
    """Fork the B29 books for one session at a time to separate direct from subsequent changes."""
    days = load()
    index = pd.DatetimeIndex(v.date.unique())
    first = len(days) - len(index)
    ranks = scores(v[v.selected], days[first:])
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    net = v.set_index(KEY).net.to_dict()
    records = []
    paths = {bp: [] for bp in FEES}
    for i, d in enumerate(days):
        names, total = ranking(d, pilot)
        variants = {}
        if i >= first:
            for arm in ARMS[1:]:
                ordered = order(names, ranks[arm][i - first]) if total else names
                if ordered != names:
                    variants[arm] = guide_day(fork(pilot), history.copy(), d, ordered)
        base = guide_day(pilot, history, d, names)
        for bp, b in books.items():
            alternatives = {arm: set(advance(fork(b), d, guide)) for arm, guide in variants.items()}
            bought = set(advance(b, d, base))
            paths[bp].append(b.nav)
            if i < first:
                continue
            t = pd.Timestamp(d.signal)
            for arm in ARMS[1:]:
                other = alternatives.get(arm, bought)
                added, removed = sorted(other - bought), sorted(bought - other)

                def outcome(tickers, t=t):
                    return np.mean([net[(t, s)] for s in tickers]) if tickers else np.nan

                records.append(
                    {
                        "date": t,
                        "arm": arm,
                        "bp": bp,
                        "changed": other != bought,
                        "added": " ".join(added),
                        "removed": " ".join(removed),
                        "n_added": len(added),
                        "n_removed": len(removed),
                        "new_net": outcome(added),
                        "old_net": outcome(removed),
                        "sector_change": alternatives.get("rotation", bought) != other if arm == "e19" else False,
                    }
                )
    for bp, path in paths.items():
        np.testing.assert_allclose(path, equity[f"reference_{bp}"], atol=1e-6, rtol=0)
    detail = pd.DataFrame(records)
    detail[detail.changed | detail.sector_change].to_csv(DEST / "direct.csv", index=False)
    actual = buys.groupby(["bp", "date", "arm"]).symbol.agg(set).to_dict()
    rows = []
    for (bp, arm), obs in detail.groupby(["bp", "arm"]):
        added = removed = days_changed = 0
        for t in obs.date:
            base = actual.get((bp, t, "reference"), set())
            other = actual.get((bp, t, arm), set())
            added += len(other - base)
            removed += len(base - other)
            days_changed += int(base != other)
        paired = obs.dropna(subset=["old_net", "new_net"])
        rows.append(
            {
                "arm": arm,
                "bp": bp,
                "direct_days": obs.changed.sum(),
                "direct_added": obs.n_added.sum(),
                "direct_removed": obs.n_removed.sum(),
                "sector_only_days": obs.sector_change.sum(),
                "paired": len(paired),
                "new_net": paired.new_net.mean(),
                "old_net": paired.old_net.mean(),
                "path_days": days_changed,
                "path_added": added,
                "path_removed": removed,
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "changes.csv", index=False)


def windows(v, e):
    buys = pd.read_csv(OUT / "orders.csv", parse_dates=["day"]).query("reason=='OPEN'").copy()
    buys["date"] = buys.day.map(e.index.to_series().shift(1))
    buys = buys.merge(
        v[v.selected][[*KEY, "group", "net", "etf", "long_probability"]], on=KEY, how="left", validate="m:1"
    )
    if buys.group.isna().any():
        raise ValueError("Unmatched entry")
    rows = []
    for (arm, bp), b in buys.groupby(["arm", "bp"]):
        nav = e[f"{arm}_{bp}"]
        for period, idx in periods(nav.index[nav.index > v.date.min()]):
            start = idx[0] if period in ("decline", "rebound", "cycle") else nav.index[nav.index.get_loc(idx[0]) - 1]
            z = b[b.day.gt(start) & b.day.le(idx[-1])]
            rows.append(
                {
                    "arm": arm,
                    "bp": bp,
                    "period": period,
                    "start": start,
                    "end": idx[-1],
                    "return": nav[idx[-1]] / nav[start] - 1,
                    "buys": len(z),
                    "scored": z.net.count(),
                    "mean_label": z.net.mean(),
                    "LONG": z.long_probability.mean(),
                    "linked": z.etf.notna().sum(),
                    **z.group.value_counts().to_dict(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)
    return buys


def plot(equity):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.7), height_ratios=[2.5, 1.9, 1.35], layout="constrained")
    colors = ["#264667", "#9a6241", "#00836f", "#b74938"]
    labels = ["B29", "Force seule", "Rotation du titre", "E19 avec ETF"]
    for a in (ax, bx, cx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
    for arm, name, color in zip(ARMS, labels, colors, strict=True):
        nav = equity[f"{arm}_8"]
        ax.plot(nav.loc["2022":], color=color, label=name, lw=1.6)
        bx.plot(nav.loc[START:"2025-06"] / nav.at[START] - 1, color=color, lw=1.9)
    ax.legend(loc="upper left", frameon=False, ncol=2)
    ax.set_title("Capital simulé en dollars à partir de la première décision de 2022", loc="left", weight="bold")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xticks(pd.date_range("2022-01-01", periods=5, freq="YS"), ["2022", "2023", "2024", "2025", "2026"])
    bx.set_title("Variation depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    bx.set_xticks(
        pd.date_range("2024-12-01", periods=7, freq="MS"),
        ["Déc. 24", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"],
    )
    bx.axvline(pd.Timestamp(END), color="#748090", ls=":")
    bx.text(pd.Timestamp(END), 0.90, " 8 avril", transform=bx.get_xaxis_transform())
    bx.yaxis.set_major_formatter(PercentFormatter(1, 0))
    changes = pd.read_csv(DOC / "returns_Y.csv")
    gap = (changes.e19_8 - changes.reference_8) * 100
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gap,
        width=0.58,
        color=[colors[2] if y > 0 else colors[3] for y in gap],
    )
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.set_ylim(gap.min() - 8, gap.max() + 8)
    cx.bar_label(bars, labels=[f"{v:+.2f}".replace(".", ",") for v in gap], padding=3)
    cx.set_title("Écart de rendement annuel entre E19 et B29, en points", loc="left", weight="bold")
    fig.text(
        0.01,
        -0.025,
        "Capital initial de 4 000 USD en 2021. Frais de 0,08 % par côté. Fin de simulation le 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e19.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    v, e = check()
    DEST.mkdir(exist_ok=True)
    v = complete_labels(v, e)
    sensitivity(v)
    leaders(v)
    buys = windows(v, e)
    matched_trades(v, e, buys)
    plot(e)
    files = [*DEST.glob("*.csv"), DEST / "e19.png", Path(__file__), DOC / "manifest.json", E9 / "panel.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
