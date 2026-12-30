"""Paired selection results and out-of-symbol diagnostics for E9."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap, periods
from scripts.research.us_e9_hierarchy import ARMS, DOC, ROOT, digest


def choose(frame):
    p = frame[frame.long_probability.notna() & frame.long_auc.ge(0.5)].copy()
    k = frame.groupby("date").selected.sum()
    if not p.groupby("date").selected.sum().equals(k):
        raise ValueError("Invalid B29 pool")
    p["pick_b29"] = p.selected
    for arm in ARMS:
        order = p.sort_values(["date", arm, "oracle_rank", "symbol"], ascending=[True, False, True, True])
        p["pick_" + arm] = order.groupby("date").cumcount().lt(order.date.map(k)).reindex(p.index)
        if not p.groupby("date")["pick_" + arm].sum().equals(k):
            raise ValueError("Changed K")
    return p, k


def probabilities(x):
    rows = []
    bands = pd.cut(x.history, [-1, 251, 755, 1259, np.inf], labels=["0-251", "252-755", "756-1259", "1260+"])
    for scope, mask in [("oracle", x.net.notna()), ("covered", x.net.notna() & x.b29.notna())]:
        for label in ["all", *bands.cat.categories]:
            g = x[mask if label == "all" else mask & bands.eq(label)]
            if g.empty:
                continue
            arms = [
                "base",
                "common",
                "hierarchy",
                "individual",
                "excluded_base",
                "excluded_common",
                "excluded_hierarchy",
            ]
            if scope == "covered":
                arms.append("b29")
            for arm in arms:
                err = (g[arm] - g.long).pow(2)
                rows.append(
                    {
                        "scope": scope,
                        "history": label,
                        "arm": arm,
                        "n": len(g),
                        "symbols": g.symbol.nunique(),
                        "days": g.date.nunique(),
                        "brier": err.groupby(g.date).mean().mean(),
                        "pred": g.groupby("date")[arm].mean().mean(),
                        "win": g.groupby("date").long.mean().mean(),
                    }
                )
    return pd.DataFrame(rows)


def report(x):
    prob = probabilities(x)
    prob.to_csv(DOC / "brier.csv", index=False)
    p, k = choose(x)
    picks = {arm: p[p["pick_" + arm]] for arm in ["b29", *ARMS]}
    comparable = k.gt(0)
    for g in picks.values():
        comparable &= g.groupby("date").net.count().reindex(k.index, fill_value=0).eq(k)
    full = comparable & p.groupby("date").net.count().eq(p.groupby("date").size())
    net = pd.DataFrame({arm: g.groupby("date").net.mean() for arm, g in picks.items()}, index=k.index)
    diff = net[ARMS].sub(net.b29, axis=0).where(comparable, axis=0)
    rows = []
    for period, dates in periods(k.index):
        for scope, mask in [("primary", comparable), ("full", full)]:
            idx = dates[mask.loc[dates]]
            if len(idx) == 0:
                continue
            for arm, g in picks.items():
                v = g[g.date.isin(idx)]
                rows.append(
                    {
                        "period": period,
                        "scope": scope,
                        "arm": arm,
                        "days": len(idx),
                        "n": len(v),
                        "net": net.loc[idx, arm].mean(),
                        "delta": (net.loc[idx, arm] - net.loc[idx, "b29"]).mean(),
                        "net18": v.groupby("date").net18.mean().mean(),
                        "per_signal": v.net.mean(),
                        "wins": int(v.long.sum()),
                        "win": v.long.mean(),
                        "stops": v.category.le(1).sum(),
                        "big": v.net.ge(0.15).sum(),
                        "big_rate": v.net.ge(0.15).mean(),
                        "b29_overlap": v.selected.sum(),
                        "common_overlap": v.pick_common.sum(),
                    }
                )
    result = pd.DataFrame(rows)
    main = result[result.scope.eq("primary")]
    annual = main[main.period.str.fullmatch("202[2-6]")]
    tests = pd.concat([bootstrap(diff, n) for n in [10, 20, 40]], ignore_index=True)
    tests["years_up"] = tests.arm.map(annual.delta.gt(0).groupby(annual.arm).sum())
    total = main[main.period.eq("all")].set_index("arm").net18
    tests["delta18"] = tests.arm.map(total - total.b29)
    tests["admit"] = tests.block.eq(20) & tests.passed & tests.years_up.ge(3) & tests.delta18.gt(0)
    result.to_csv(DOC / "results.csv", index=False)
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    x.join(p.filter(regex="^pick_")).to_parquet(ROOT / "scores.parquet", index=False)
    net.assign(k=k, comparable=comparable, full=full).to_csv(ROOT / "daily.csv")
    paths = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        *ROOT.glob("*.json"),
        *ROOT.glob("*.npz"),
        ROOT / "daily.csv",
        ROOT / "scores.parquet",
    ]
    summary = {
        "approved": tests.loc[tests.admit, "arm"].tolist(),
        "sessions": len(k),
        "k_zero": int(k.eq(0).sum()),
        "picks": int(k.sum()),
        "scored": len(x),
        "covered": int(x.b29.count()),
        "qualified": int(x.net.count()),
        "comparable": int(comparable.sum()),
        "full": int(full.sum()),
        "hashes": {str(f): digest(f) for f in paths},
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(result.loc[result.period.eq("all")].to_string(index=False))
    print(tests.loc[tests.block.eq(20)].to_string(index=False))
