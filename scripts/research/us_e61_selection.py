"""E61 slates. Only prior realized outcomes enter the control regime."""

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research import us_e60_regimes as e60
from scripts.research.us_e61_inputs import DOC, KEY, OUT, ranks, src

ARMS = ("A", "B", "C", "D", "E", "R")
RESERVE = {"normal": 0, "degraded": 1, "inverted": 2}


def monitor(pool):
    dates = pd.DatetimeIndex(sorted(pool.date.unique()))
    bars = pd.read_parquet(OUT / "labels_bars.parquet")
    prices, _ = src.price_panel(bars, dates, sorted(pool.symbol.unique()))
    scored = pool[pool.long_probability.notna()].sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    )
    grouped = scored.groupby("date")
    ends = pd.concat([grouped.head(10).assign(side="top"), grouped.tail(10).assign(side="bottom")])
    labels = []
    breaks = load_security_discontinuities()
    for s, b in bars[bars.symbol.isin(ends.symbol)].groupby("symbol"):
        f = src.directional.labels(
            b, dates, src.directional.Settings(horizon_sessions=10), breaks.get(s, ()), include_net=True
        )
        labels.append(f.assign(symbol=s))
    x = pd.concat(labels, ignore_index=True)
    if not np.array_equal(dates.get_indexer(x.available), dates.get_indexer(x.date) + 11):
        raise ValueError("Maturities")
    g = ends.merge(x, on=["date", "symbol"], how="left", validate="1:1").groupby(["date", "side"]).net
    v = g.mean().where(g.count() == 10).unstack()
    raw = pd.DataFrame({"spread": v.top - v.bottom}, index=dates)
    return e60.monitor(raw, e60.fast_spread(ends, prices, 1), e60.fast_spread(ends, prices, 3))


def select(pool, regime):
    ranked = pool.sort_values(["long_probability", "oracle_rank", "symbol"], ascending=[False, True, True])
    eligible = ranked[ranked.long_probability.notna() & ranked.long_auc.ge(0.5)]
    usual = ranked[ranked.selected].symbol.tolist()
    k = len(usual)
    if k > 10 or not set(usual) <= set(eligible.symbol) or not ranked[ranked.selected].long_probability.gt(0.5).all():
        raise ValueError("Invalid E49 list")

    def blend(group, oracle_weight):
        if len(group) < k:
            raise ValueError("Not enough candidates")
        x = group.assign(
            blend=group.oracle_rank.rank() * oracle_weight + np.arange(1, len(group) + 1) * (1 - oracle_weight)
        )
        return x.sort_values(["blend", "oracle_rank", "symbol"]).symbol.tolist()[:k]

    excluded = eligible[~eligible.symbol.isin(usual)].sort_values(["oracle_rank", "symbol"]).symbol.tolist()

    def replace(n):
        n = min(n, k, len(excluded))
        return usual[: k - n] + excluded[:n]

    b = blend(eligible[eligible.long_probability.gt(0.5)], 0.5)
    c = blend(eligible, 0.5)
    r = {"normal": usual, "degraded": c, "inverted": blend(eligible, 0.75)}[regime]
    return {"A": usual, "B": b, "C": c, "D": replace(2), "E": replace(RESERVE[regime]), "R": r}


def prepare():
    pool = ranks()
    states = monitor(pool).iloc[:-1]
    states.to_csv(DOC / "regimes.csv", index_label="trade_date")
    rows = []
    for stamp, g in pool[pool.date.isin(states.index)].groupby("date", sort=True):
        regime = states.at[stamp, "regime"]
        plans = select(g, regime)
        for arm, names in plans.items():
            if len(set(names)) != len(plans["A"]):
                raise ValueError("Quota")
            for priority, s in enumerate(names, 1):
                rows.append([stamp, s, arm, priority, regime, s not in plans["A"]])
    selected = pd.DataFrame(rows, columns=[*KEY, "arm", "priority", "regime", "new"])
    orig = pool.rename(columns={"date": "trade_date"})[KEY + ["oracle_rank", "long_probability", "long_auc"]]
    result = selected.merge(orig, on=KEY, validate="m:1")
    if len(result) != len(selected) or not result.long_auc.ge(0.5).all():
        raise ValueError("Invalid inputs")
    result.to_csv(DOC / "selections.csv", index=False)
    print(states.regime.value_counts(), result.groupby("arm").new.agg(["size", "sum"]), flush=True)


if __name__ == "__main__":
    prepare()
