"""Audit E21 model calibration, paths, realised gains and displaced decisions."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
from sklearn.metrics import average_precision_score, roc_auc_score

from scripts.research.us_e19_review import periods
from scripts.research.us_e21_gagnants import (
    ARMS,
    DOC,
    FEATURES,
    KEY,
    LEVELS,
    OUT,
    TARGETS,
    audit,
    coherent,
    digest,
    hist,
    seal,
    strategies,
)

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for name, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different E21 result {name}")
    v = pd.read_parquet(OUT / "scores.parquet")
    panel = pd.read_parquet(hist.OUT / "candidates.parquet")
    for year in range(2022, 2027):
        train, test = hist.split(panel, year)
        assert train.available.max() < pd.Timestamp(year, 1, 1)
        z = v[v.date.dt.year.eq(year)].set_index(KEY)
        assert z.index.equals(test.set_index(KEY).index)
        for label, cols in FEATURES.items():
            raw = {}
            a = test[cols].to_numpy(dtype=np.float32)
            for target in TARGETS:
                model = lgb.Booster(model_file=str(OUT / f"{year}_{label}_{target}.txt"))
                raw[target] = model.predict(a, num_threads=4)
            adj = coherent(pd.DataFrame(raw, index=z.index)).where(z.valid, axis=0)
            np.testing.assert_allclose(z[adj.add_prefix(label + "_").columns], adj, atol=1e-10, rtol=0)
            if label == "path":
                np.testing.assert_allclose(z[strategies(adj).columns], strategies(adj), atol=1e-10, rtol=0)
    return v, panel


def positions(v):
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    orders = pd.read_csv(OUT / "orders.csv", parse_dates=["day", "entry"])
    buys = orders.loc[orders.reason.eq("OPEN"), ["day", "arm", "bp", "symbol", "qty", "price"]].rename(
        columns={"day": "entry"}
    )
    closed = orders.loc[
        orders.pnl.notna(), ["arm", "bp", "symbol", "reason", "day", "entry", "pnl", "initial_qty", "entry_price"]
    ]
    buys = buys.merge(closed, on=["arm", "bp", "symbol", "entry"], how="left", validate="1:1")
    buys["date"] = buys.entry.map(equity.index.to_series().shift(1))
    buys = buys.merge(v, on=KEY, how="left", validate="m:1")
    if buys.valid.isna().any():
        raise ValueError("Unmatched entry")
    buys["realized"] = buys.pnl / (buys.qty * buys.price)
    portfolio = pd.read_csv(DOC / "portfolios.csv").set_index(["arm", "bp"])
    rows = []
    for (arm, bp), b in buys.groupby(["arm", "bp"]):
        nav = equity[f"{arm}_{bp}"]
        stats = portfolio.loc[(arm, bp)]
        assert (
            len(b) == stats.buys
            and b.realized.notna().sum() == stats.closed
            and b.realized.ge(0.15).sum() == stats.large
        )
        for period, idx in periods(nav.index[nav.index > v.date.min()]):
            start = idx[0] if period in ("decline", "rebound", "cycle") else nav.index[nav.index.get_loc(idx[0]) - 1]
            z = b[b.entry.gt(start) & b.entry.le(idx[-1])]
            large = z.realized.ge(0.15)
            rows.append(
                {
                    "period": period,
                    "arm": arm,
                    "bp": bp,
                    "return": nav[idx[-1]] / nav[start] - 1,
                    "buys": len(z),
                    "closed": z.realized.notna().sum(),
                    "stops": z.reason.str.startswith("STOP", na=False).sum(),
                    **{f"realized{n}": int(z.realized.ge(n / 100).sum()) for n in LEVELS},
                    "pnl_large": z.pnl[large].sum(),
                    "pnl_other": z.pnl[~large].sum(),
                    "winner_symbols": z.loc[large, "symbol"].nunique(),
                    "pnl_top10": z.pnl.nlargest(10).sum(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)
    return equity, buys


def metrics(v, buys):
    touched = v.loc[
        v.valid & v.touch15.eq(1),
        [*KEY, "available", "net", "stop", "gain15", "touch25", "path_gain15", "path_touch15"],
    ]
    touched.to_csv(DEST / "touch15.csv", index=False)
    stats = []
    bins = []
    levels = []
    for scope, frame in [("selected", v), ("buys", buys.query("arm=='reference' and bp==8"))]:
        sample = frame[frame.valid & frame.net.notna()]
        for n in LEVELS:
            levels.append(
                {
                    "scope": scope,
                    "threshold": n,
                    "n": len(sample),
                    "gain": sample[f"gain{n}"].sum(),
                    "touch": sample[f"touch{n}"].sum(),
                    "upper": sample[f"upper{n}"].sum(),
                    "touch_stop": (sample[f"touch{n}"].eq(1) & sample.stop.eq(1)).sum(),
                }
            )
        for period, dates in periods(pd.DatetimeIndex(v.date.unique())):
            z = sample[sample.date.isin(dates)]
            for target in TARGETS if period == "all" else ["gain15", "gain25", "touch15", "stop"]:
                y = z[target]
                for label in ["base", "now", "path"]:
                    pred = z[label + "_" + target]
                    stats.append(
                        {
                            "period": period,
                            "scope": scope,
                            "target": target,
                            "model": label,
                            "n": len(y),
                            "actual": y.mean(),
                            "predicted": pred.mean(),
                            "brier": ((pred - y) ** 2).mean(),
                            "auc": roc_auc_score(y, pred) if y.nunique() == 2 else np.nan,
                            "ap": average_precision_score(y, pred) if y.nunique() == 2 else np.nan,
                        }
                    )
        # Same-day comparison excludes days without a choice. Do not rank using future availability.
        ranked = frame[frame.valid].copy()
        for col in ["path_gain15", "path_touch15", "path_gain25", "now_gain15", "e21", "long_probability"]:
            g = ranked.groupby("date")[col]
            size = g.transform("size")
            rank = g.rank(ascending=False, method="average")
            tail = np.ceil(size * 0.2)
            high = rank.le(tail)
            low = rank.gt(size - tail)
            highdates = ranked.date[high & size.ge(2) & ranked.net.notna()]
            lowdates = ranked.date[low & size.ge(2) & ranked.net.notna()]
            dates = set(highdates) & set(lowdates)
            for name, mask in [("first", high), ("last", low)]:
                z = ranked[mask & ranked.date.isin(dates) & ranked.net.notna()]
                daily = z.groupby("date")[["gain15", "gain25", "touch15", "net", "stop"]].mean()
                bins.append(
                    {
                        "scope": scope,
                        "score": col,
                        "group": name,
                        "days": len(daily),
                        "n": len(z),
                        **daily.mean().to_dict(),
                    }
                )
    pd.DataFrame(stats).to_csv(DEST / "metrics.csv", index=False)
    pd.DataFrame(bins).to_csv(DEST / "ranks.csv", index=False)
    pd.DataFrame(levels).to_csv(DEST / "thresholds.csv", index=False)


def profiles(panel):
    z = panel[panel.selected & panel.valid & panel.net.notna() & panel.date.dt.year.ge(2022)]
    rows = []
    for h in (5, 10, 20, 60):
        measures = [
            f"mean_absolute_{h}",
            f"mean_gap_{h}",
            f"mean_day_{h}",
            f"mean_low_{h}",
            f"mean_log_volume_{h}",
            f"relative_accel_{h}",
            f"vol_shift_{h}",
        ]
        for col in measures:
            g = z.groupby(["date", "large"])[col].mean().unstack().dropna()
            rows.append(
                {
                    "horizon": h,
                    "metric": col,
                    "days": len(g),
                    "winners": g[1].mean(),
                    "others": g[0].mean(),
                    "gap": (g[1] - g[0]).mean(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "profiles.csv", index=False)


def changes(v, buys):
    net = v.set_index(KEY).net.to_dict()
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


def retention(buys):
    results = []
    details = []
    for bp, group in buys.groupby("bp"):
        base = group[group.arm.eq("reference")].set_index(KEY)
        wins = base.index[base.realized.ge(0.15)]
        for arm, b in group.groupby("arm"):
            b = b.set_index(KEY)
            big = b.index[b.realized.ge(0.15)]
            if arm == "e21":
                ledger = base[["entry", "qty", "realized", "pnl"]].join(
                    b[["entry", "qty", "realized", "pnl"]], how="outer", lsuffix="_b29", rsuffix="_e21"
                )
                details.append(ledger.loc[wins.union(big)].assign(bp=bp))
            results.append(
                {
                    "bp": bp,
                    "arm": arm,
                    "b29_winners": len(wins),
                    "missed": len(wins.difference(b.index)),
                    "still_big": len(wins.intersection(big)),
                    "new_big": len(big.difference(base.index)),
                    "became_big": len(big.intersection(base.index).difference(wins)),
                }
            )
    pd.DataFrame(results).to_csv(DEST / "retention.csv", index=False)
    pd.concat(details).to_csv(DEST / "winners.csv")


def plot(equity):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.7), height_ratios=[2.5, 1.9, 1.35], layout="constrained")
    colors = ["#264667", "#9a6241", "#00836f", "#b74938"]
    labels = ["B29", "Gain ≥ 15 %", "Données du jour", "E21 complet"]
    for a in (ax, bx, cx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
    for arm, name, color in zip(("reference", "held15", "today", "e21"), labels, colors, strict=True):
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
    gap = (changes.e21_8 - changes.reference_8) * 100
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gap,
        width=0.58,
        color=[colors[2] if y > 0 else colors[3] for y in gap],
    )
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.set_ylim(gap.min() - 8, gap.max() + 8)
    cx.bar_label(bars, labels=[f"{v:+.2f}".replace(".", ",") for v in gap], padding=3)
    cx.set_title("Écart de rendement annuel entre E21 et B29, en points", loc="left", weight="bold")
    fig.text(
        0.01,
        -0.025,
        "Capital initial de 4 000 USD en 2021. Frais de 0,08 % par côté. Fin de simulation le 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e21.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    v, panel = check()
    DEST.mkdir(exist_ok=True)
    equity, buys = positions(v)
    metrics(v, buys)
    profiles(panel)
    changes(v, buys)
    retention(buys)
    plot(equity)
    files = [*DEST.glob("*.csv"), DEST / "e21.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )
