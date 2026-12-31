"""Paired, session-level comparisons for E7. All picks are fixed before evaluation."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e7_calibration import ARMS, CHALLENGERS, DOC, OUT, digest

SEED = 20261223
ALL = [*ARMS, "no_auc"]


def daily_results(x):
    days = pd.DataFrame({"k": x.groupby("date").selected.sum()})
    days["full"] = (x.net.notna() | x.long_auc.lt(0.5)).groupby(x.date).all() & days.k.gt(0)
    stats = {}
    for arm in ALL:
        p = x[x["pick_" + arm]]
        g = p.groupby("date")
        daily = g[["net", "net18", "long", "selected"]].mean()
        daily["qualified"] = g.net.count()
        daily["stops"] = p.category.isin([0, 1]).groupby(p.date).sum()
        daily["big"] = p.net.ge(0.15).groupby(p.date).sum()
        daily["wins"] = g.long.sum()
        daily["overlap"] = g.selected.sum()
        if arm != "no_auc":
            daily["score"] = g[arm].mean()
        stats[arm] = daily.reindex(days.index)
    days["comparable"] = days.k.gt(0)
    for arm in ARMS:
        days["comparable"] &= stats[arm].qualified.eq(days.k)
    days["auc_pair"] = days.comparable & stats["no_auc"].qualified.eq(days.k)
    return days, stats


def periods(index):
    yield "all", index
    for year in index.year.unique():
        yield str(year), index[index.year == year]
    for quarter in [1, 2]:
        yield f"2025Q{quarter}", index[(index.year == 2025) & (index.quarter == quarter)]
    for month in range(1, 7):
        yield f"2025-{month:02d}", index[(index.year == 2025) & (index.month == month)]


def summaries(x, days, stats):
    quality = {}
    for arm in ARMS:
        quality[arm] = (
            pd.DataFrame({"brier": (x[arm] - x.long).pow(2), "prob": x[arm].where(x.long.notna()), "win": x.long})
            .groupby(x.date)
            .mean()
        )
    rows, briers = [], []
    for period, dates in periods(days.index):
        for arm in ARMS:
            q = quality[arm].loc[dates].dropna()
            briers.append({"period": period, "arm": arm, "days": len(q), **q.mean().to_dict()})
        for scope, arms in [("comparable", ARMS), ("full", ARMS), ("auc_pair", ["b29", "no_auc"])]:
            idx = dates[days.loc[dates, scope]]
            count = days.loc[idx, "k"].sum()
            for arm in arms:
                v = stats[arm].loc[idx]
                b = stats["b29"].loc[idx]
                rows.append(
                    {
                        "period": period,
                        "scope": scope,
                        "arm": arm,
                        "days": len(v),
                        "picks": count,
                        "net": v.net.mean(),
                        "delta": (v.net - b.net).mean(),
                        "net18": v.net18.mean(),
                        "delta18": (v.net18 - b.net18).mean(),
                        "win": v.wins.sum() / count,
                        "score": v.score.mean() if arm != "no_auc" else np.nan,
                        "stops": v.stops.sum(),
                        "big": v.big.sum(),
                        "overlap": v.overlap.sum(),
                        "changed_days": int(v.overlap.lt(days.loc[idx, "k"]).sum()),
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(briers)


def bootstrap(diff, block, reps=10000):
    """Keep the original calendar and resample all four arms with the same indices."""
    data = diff.to_numpy()
    n = len(data)
    observed = np.nanmean(data, axis=0)
    rng = np.random.default_rng(SEED + block)
    means = []
    for offset in range(0, reps, 100):
        count = min(reps - offset, 100)
        starts = rng.integers(n, size=(count, (n + block - 1) // block))
        idx = (starts[:, :, None] + np.arange(block)).reshape(count, -1)[:, :n] % n
        means.append(np.nanmean(data[idx], axis=1))
    errors = np.vstack(means) - observed
    p = (1 + (errors >= observed).sum(axis=0)) / (reps + 1)
    order = np.argsort(p, kind="stable")
    adjusted = 0.0
    accepted = True
    rows = []
    for rank, j in enumerate(order):
        remaining = len(order) - rank
        adjusted = max(adjusted, min(1.0, p[j] * remaining))
        lower = observed[j] - np.quantile(errors[:, j], 1 - 0.05 / remaining)
        accepted = bool(accepted and adjusted < 0.05 and lower > 0)
        rows.append(
            {
                "arm": diff.columns[j],
                "block": block,
                "delta": observed[j],
                "p": p[j],
                "holm": adjusted,
                "step_alpha": 0.05 / remaining,
                "step_lower": lower,
                "passed": accepted,
            }
        )
    return pd.DataFrame(rows)


def placebo(x, dates, draws=500):
    """Random baskets with exactly the same Oracle x volatility counts as B29."""
    rng = np.random.default_rng(SEED)
    pool = x[x.date.isin(dates) & x.long_auc.ge(0.5)].sort_values(["date", "symbol"]).copy()
    if pool.net.isna().any():
        raise ValueError("Unobservable placebo candidate")
    group = pool.groupby("date")
    pool["band"] = (pool.oracle_rank - 1) // 60
    pool["vol"] = ((group.vol20.rank(method="first") - 1) * 3 // group.vol20.transform("size")).astype(int)
    samples = np.zeros((len(dates), draws))
    matched = pool.groupby(["date", "band", "vol"]).selected.transform("sum").gt(0)
    for (date, _, _), g in pool[matched].groupby(["date", "band", "vol"]):
        k = int(g.selected.sum())
        r = rng.random((draws, len(g)))
        pos = np.argpartition(r, k - 1, axis=1)[:, :k]
        samples[dates.get_loc(date)] += g.net.to_numpy()[pos].sum(axis=1)
    samples /= group.selected.sum().reindex(dates).to_numpy()[:, None]
    b = pool[pool.selected].groupby("date").net.mean().reindex(dates)
    if not np.isfinite(samples).all() or b.isna().any():
        raise ValueError("Incomplete placebo")
    rows = []
    for label, idx in periods(dates):
        net = samples[dates.get_indexer(idx)].mean(axis=0)
        ref = b.loc[idx].mean()
        rows.append(
            {
                "period": label,
                "days": len(idx),
                "b29": ref,
                "random": net.mean(),
                "draws": draws,
                "p05": np.quantile(net, 0.05),
                "p95": np.quantile(net, 0.95),
                "at_least_b29": int((net >= ref).sum()),
            }
        )
    return pd.DataFrame(rows)


def stability(panel):
    x = panel[panel.long.notna()].copy()
    x["year"] = x.date.dt.year
    groups = x.groupby(["symbol", "year"])
    x["rank_win"] = groups.raw.rank() * x.long
    g = groups.agg(n=("symbol", "size"), wins=("long", "sum"), total=("rank_win", "sum")).reset_index()
    g = g[(g.n >= 20) & (g.wins > 0) & (g.wins < g.n)].copy()
    g["auc"] = (g.total - g.wins * (g.wins + 1) / 2) / (g.wins * (g.n - g.wins))
    g = g[g.auc.ne(0.5)]
    pairs = g.merge(g.assign(year=g.year + 1), on=["symbol", "year"], suffixes=("", "_prev"), validate="one_to_one")
    pairs["stable"] = pairs.auc.gt(0.5).eq(pairs.auc_prev.gt(0.5))
    return pairs


def report(panel, x):
    days, stats = daily_results(x)
    results, quality = summaries(x, days, stats)
    diff = pd.DataFrame({arm: (stats[arm].net - stats["b29"].net).where(days.comparable) for arm in CHALLENGERS})
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]], ignore_index=True)
    main = results[results.scope.eq("comparable")]
    years = main[main.period.str.fullmatch(r"202[2-6]")].copy()
    positive = years.delta.gt(0).groupby(years.arm).sum()
    tests["positive_years"] = tests.arm.map(positive)
    tests["delta18"] = tests.arm.map(main[main.period.eq("all")].set_index("arm").delta18)
    tests["admit"] = tests.block.eq(20) & tests.passed & tests.positive_years.ge(3) & tests.delta18.gt(0)
    random = placebo(x, days.index[days.full])
    pairs = stability(panel)
    pairs.to_csv(OUT / "paired_auc.csv", index=False)
    signs = pairs.groupby("year").agg(pairs=("stable", "size"), same=("stable", "sum"), fraction=("stable", "mean"))
    signs.reset_index(inplace=True)
    ledger = days.join(pd.concat([v.add_prefix(k + "_") for k, v in stats.items()], axis=1))
    ledger.to_csv(OUT / "daily.csv")
    for name, frame in [
        ("results", results),
        ("brier", quality),
        ("bootstrap", tests),
        ("placebo", random),
        ("stability", signs),
    ]:
        frame.to_csv(DOC / (name + ".csv"), index=False, float_format="%.10f")
    decision = {
        "admitted": tests.loc[tests.admit, "arm"].tolist(),
        "days": len(days),
        "scored": len(x),
        "qualified": int(x.net.count()),
        "selected": int(x.selected.sum()),
        "selected_qualified": int(x[x.selected].net.count()),
        "k_zero": int(days.k.eq(0).sum()),
        "comparable": int(days.comparable.sum()),
        "fully_covered": int(days.full.sum()),
    }
    files = [
        *DOC.glob("*.csv"),
        OUT / "protocol.json",
        OUT / "daily.csv",
        OUT / "predictions.parquet",
        OUT / "paired_auc.csv",
    ]
    decision["hashes"] = {p.name: digest(p) for p in files}
    (DOC / "manifest.json").write_text(json.dumps(decision, indent=2), encoding="utf-8")
    print(json.dumps(decision, indent=2))
