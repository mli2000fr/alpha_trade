"""Descriptive audit of E20, separate from the archived replay."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

from scripts.research.us_e20_portfolio import (
    ARGS,
    CFG,
    FEES,
    Book,
    advance,
    follow,
    guide_day,
    load,
    pilot_path,
    ranking,
    scores,
)
from scripts.research.us_e20_rebond import ARMS, DOC, E9, KEY, OUT, SEED, audit, digest, prev, seal

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E20 result {name}")
    v = pd.read_parquet(OUT / "candidates.parquet")
    # Bring in outcomes only after verifying the completed replay.
    old = pd.read_parquet(prev.OUT / "candidates.parquet", columns=[*KEY, "net", "available"])
    v = v.merge(old, on=KEY, how="left", validate="1:1")
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    idx = pd.DatetimeIndex(v.date.unique())
    assert idx.is_monotonic_increasing and equity.index[-len(idx) - 1 : -1].equals(idx)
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


def windows(v, e):
    buys = pd.read_csv(OUT / "orders.csv", parse_dates=["day"]).query("reason=='OPEN'").copy()
    buys["date"] = buys.day.map(e.index.to_series().shift(1))
    buys = buys.merge(
        v[v.selected][[*KEY, "group", "net", "stage", "e20", "complete", "long_probability"]],
        on=KEY,
        how="left",
        validate="m:1",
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
                    "bonus": z.e20.gt(0).sum(),
                    "full": z.complete.sum(),
                    **z.stage.value_counts().to_dict(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)
    return buys


def describe(v):
    index = pd.DatetimeIndex(v.date.unique())
    rows, matched, robust = [], [], []
    for name, frame in [
        ("oracle", v),
        ("scored", v[v.long_probability.notna()]),
        ("selected", v[v.selected]),
        ("e19", v[v.selected & v.group.eq("faded")]),
    ]:
        z = frame[frame.setup].copy()
        daily = z.groupby(["date", "stage"]).net.mean().unstack().reindex(index)
        gap = daily.confirmed - daily.falling
        for period, dates in periods(index):
            w = z[z.date.isin(dates)]
            pairs = daily.loc[dates, ["confirmed", "falling"]].dropna()
            dif = gap.loc[dates].dropna()
            matched.append(
                {
                    "scope": name,
                    "period": period,
                    "dates": len(dif),
                    "confirmed": pairs.confirmed.mean(),
                    "falling": pairs.falling.mean(),
                    "gap": dif.mean(),
                    "median": dif.median(),
                    "better": int(dif.gt(1e-10).sum()),
                }
            )
            for stage, g in [
                ("setup", w),
                ("complete", w[w.complete]),
                ("any_rebound", w[w.e20.gt(0)]),
                *w.groupby("stage"),
            ]:
                net = g.net.dropna()
                rows.append(
                    {
                        "scope": name,
                        "period": period,
                        "stage": stage,
                        "n": len(g),
                        "names": g.symbol.nunique(),
                        "dates": g.date.nunique(),
                        "measured": len(net),
                        "win": net.gt(0).mean(),
                        "net": net.mean(),
                        "median": net.median(),
                        "net_by_date": g.groupby("date").net.mean().mean(),
                        "LONG": g.long_probability.mean(),
                        "large": net.ge(0.15).sum(),
                    }
                )
        for metric in ("raw", "capped"):
            outcome = z.net if metric == "raw" else z.net.clip(-0.15, 0.15)
            groups = outcome.groupby([z.date, z.stage]).mean().unstack().reindex(index)
            diff = (groups.confirmed - groups.falling).to_numpy()
            rng = np.random.default_rng(SEED)
            vals = []
            for _ in range(100):
                starts = rng.integers(len(index), size=(100, (len(index) + 19) // 20))
                idx = (starts[:, :, None] + np.arange(20)).reshape(100, -1)[:, : len(index)] % len(index)
                values = diff[idx]
                count = np.isfinite(values).sum(axis=1)
                vals.extend(np.nansum(values, axis=1)[count > 0] / count[count > 0])
            low, high = np.quantile(vals, [0.025, 0.975]) if vals else (np.nan, np.nan)
            robust.append(
                {
                    "scope": name,
                    "metric": metric,
                    "draws": len(vals),
                    "gap": np.nanmean(diff) if vals else np.nan,
                    "low": low,
                    "high": high,
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "profiles.csv", index=False)
    pd.DataFrame(matched).to_csv(DEST / "matched.csv", index=False)
    pd.DataFrame(robust).to_csv(DEST / "sensitivity.csv", index=False)


def changes(v, buys):
    net = v[v.selected].set_index(KEY).net.to_dict()
    direct = pd.read_csv(OUT / "direct.csv", parse_dates=["date"], keep_default_na=False)
    for col in ("added", "removed"):
        direct[col + "_net"] = [
            np.mean([net[(t, s)] for s in symbols.split()]) if symbols else np.nan
            for t, symbols in zip(direct.date, direct[col], strict=True)
        ]
    direct.to_csv(DEST / "direct.csv", index=False)
    actual = buys.groupby(["bp", "date", "arm"]).symbol.agg(set).to_dict()
    rows = []
    for bp in (8, 18):
        for arm in ARMS[1:]:
            obs = direct[(direct.bp == bp) & (direct.arm == arm)]
            paired = obs.dropna(subset=["added_net", "removed_net"])
            added = removed = days_changed = 0
            for t in v.date.drop_duplicates():
                base = actual.get((bp, t, "reference"), set())
                other = actual.get((bp, t, arm), set())
                added += len(other - base)
                removed += len(base - other)
                days_changed += int(base != other)
            rows.append(
                {
                    "arm": arm,
                    "bp": bp,
                    "direct_days": len(obs),
                    "paired": len(paired),
                    "added_net": paired.added_net.mean(),
                    "removed_net": paired.removed_net.mean(),
                    "path_days": days_changed,
                    "path_added": added,
                    "path_removed": removed,
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "changes.csv", index=False)


def common_starts(v, e):
    """Post-hoc sensitivity only. Start each comparison on the same inherited B29 state."""
    schedule = load()
    index = pd.DatetimeIndex(v.date.unique())
    first = len(schedule) - len(index)
    days = schedule[first:]
    ranks = scores(v[v.selected], days)
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    windows = [(str(y), index[index.year == y]) for y in index.year.unique()]
    windows += [("rebound", index[(index >= END) & (index < "2025-06-30")])]
    result = []
    for i, d in enumerate(schedule):
        for label, idx in windows:
            if i - first != index.get_loc(idx[0]):
                continue
            offset = i - first
            group = days[offset : offset + len(idx)]
            for arm in ("reference", "dip", "bounce", "e20"):
                w = [{}] * len(idx) if arm == "reference" else ranks[arm][offset : offset + len(idx)]
                guides, _ = pilot_path(pilot, history, group, w, arm)
                for bp in FEES:
                    row, nav, _ = follow(group, guides, books[bp], bp, arm, np.ones(len(idx)), 0)
                    if arm == "reference":
                        np.testing.assert_allclose(nav, e[f"reference_{bp}"].iloc[i : i + len(idx)], rtol=0, atol=1e-6)
                    result.append(
                        {
                            "period": label,
                            "arm": arm,
                            "bp": bp,
                            "start": idx[0],
                            "last": group[-1].day,
                            "initial": row["initial"],
                            "end": row["end"],
                            "ret": row["ret"],
                            "buys": row["buys"],
                        }
                    )
        names, _ = ranking(d, pilot)
        guide = guide_day(pilot, history, d, names)
        for book in books.values():
            advance(book, d, guide)
    pd.DataFrame(result).to_csv(DEST / "common_starts.csv", index=False)


def plot(equity):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.7), height_ratios=[2.5, 1.9, 1.35], layout="constrained")
    colors = ["#264667", "#9a6241", "#00836f", "#b74938"]
    labels = ["B29", "Correction seule", "Reprise seule", "E20 complet"]
    for a in (ax, bx, cx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
    for arm, name, color in zip(("reference", "dip", "bounce", "e20"), labels, colors, strict=True):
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
    gap = (changes.e20_8 - changes.reference_8) * 100
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gap,
        width=0.58,
        color=[colors[2] if y > 0 else colors[3] for y in gap],
    )
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.set_ylim(gap.min() - 8, gap.max() + 8)
    cx.bar_label(bars, labels=[f"{v:+.2f}".replace(".", ",") for v in gap], padding=3)
    cx.set_title("Écart de rendement annuel entre E20 et B29, en points", loc="left", weight="bold")
    fig.text(
        0.01,
        -0.025,
        "Capital initial de 4 000 USD en 2021. Frais de 0,08 % par côté. Fin de simulation le 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e20.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    v, e = check()
    DEST.mkdir(exist_ok=True)
    v = complete_labels(v, e)
    describe(v)
    buys = windows(v, e)
    changes(v, buys)
    common_starts(v, e)
    plot(e)
    files = [*DEST.glob("*.csv"), DEST / "e20.png", Path(__file__), DOC / "manifest.json", E9 / "panel.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
