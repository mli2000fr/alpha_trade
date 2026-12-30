"""E10 offline. Outcomes enter the monitor only at their common J+11 maturity."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_b29_local_audit as audit
from scripts.research.us_e1_inputs import OUT as E1
from scripts.research.us_e1_inputs import data, digest
from scripts.research.us_e9_panel import ROOT as E9

DOC = Path("doc/backtesting/us_e10_suivi_20261223")
OUT = data.RESEARCH / "us_e10_suivi/20261223-v2"
KEY = ["date", "symbol"]
FEE = 0.0008
METRICS = ["basket", "vs_oracle", "vs_prior", "error_pool", "error_basket", "spread", "early_gap"]


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [
        DOC / "protocole.md",
        audit.PANEL,
        audit.ARCHIVE / "rankings.parquet",
        audit.ARCHIVE / "models.json",
        E9 / "panel.json",
        E1 / "verified.json",
        E1 / "equity.csv",
        data.SPLITS,
        data.P2_SIGNALS,
        data.CACHE / "cache.json",
        data.EV / "RERANK.parquet",
        Path("backtesting/winner_pilot_hashes.json"),
        Path("backtesting/winner_mixed.py"),
        Path("common/p4_signal_decay.py"),
        Path("common/mixed_protection.py"),
        Path("service/q051_paper/virtual_p2.py"),
        Path("risk_management/concentration.py"),
        *Path("backtesting").glob("winner_pilot*.py"),
    ]
    paths += sorted((audit.ARCHIVE.parents[1] / "jobs").glob("*/models.json"))
    paths += [data.DATA / f"{k}.parquet" for k in ("open", "low", "close", "volume", "signals-B")]
    paths += [
        Path("scripts/research") / (k + ".py")
        for k in (
            "us_e10_suivi",
            "us_e10_portfolio",
            "us_e8_portfolio",
            "us_e8_collectif",
            "us_e7_report",
            "us_b29_local_audit",
            "us_e1_b29",
            "us_e1_inputs",
            "us_e2_capacity",
        )
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in paths}
    path = OUT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["hashes"] != hashes:
            raise ValueError("E10 source or protocol changed")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, file, indent=2)


def inputs():
    baseline = audit.load_panel()
    audit.comparisons(baseline.assign(slope=1))
    baseline = baseline[baseline.date.ge("2021-01-01")].rename(columns={"net": "old_net"})
    meta = audit.coefficients()[["available", "prior", "auc"]].rename(columns={"available": "known"})
    parts = []
    for r in json.loads((E9 / "panel.json").read_bytes()):
        file = E9 / "panels" / (r["number"] + ".parquet")
        if digest(file) != r["sha256"]:
            raise ValueError("Changed E9 input")
        parts.append(
            pd.read_parquet(
                file, columns=[*KEY, "available", "net"], filters=[("date", ">=", pd.Timestamp("2021-01-01"))]
            )
        )
    x = baseline.merge(pd.concat(parts), on=KEY, how="left", validate="1:1").join(meta, on="model")
    s = x.long_probability.notna()
    if not (x.loc[s, "known"] < x.loc[s, "date"]).all() or x.loc[s, "prior"].isna().any():
        raise ValueError("Future or missing prior")
    np.testing.assert_allclose(x.auc, x.long_auc)
    original = x.old_net.notna()
    np.testing.assert_allclose(x.loc[original, "old_net"], x.loc[original, "net"], atol=1e-10, rtol=0)
    op, lo = [pd.read_parquet(data.DATA / f"{k}.parquet") for k in ("open", "low")]
    if not op.index.equals(lo.index) or not op.columns.equals(lo.columns):
        raise ValueError("Price matrix alignment")
    dates = pd.DatetimeIndex(sorted(x.date.unique()))
    if not op.loc[dates.min() : dates.max()].index.equals(dates):
        raise ValueError("Incomplete session calendar")
    q = x[x.net.notna()]
    i, j = op.index.get_indexer(q.date), op.columns.get_indexer(q.symbol)
    if min(i.min(), j.min()) < 0 or not np.array_equal(op.index[i + 11], q.available):
        raise ValueError("Incorrect maturity or symbol")
    opens, lows = op.to_numpy(), lo.to_numpy()
    entry = opens[i + 1, j]
    stop = entry * 0.95
    px = opens[i + 11, j].copy()
    for h in range(10, 0, -1):
        px = np.where(lows[i + h, j] <= stop, np.minimum(opens[i + h, j], stop), px)
    np.testing.assert_allclose(px / entry * (1 - FEE) / (1 + FEE) - 1, q.net, rtol=0, atol=1e-10)
    x.loc[q.index, "early"] = (np.minimum(lows[i + 1, j], lows[i + 2, j]) <= stop).astype(float)
    x["long"] = x.net.gt(0).astype(float).where(x.net.notna())
    return x


def complete_mean(frame, col, total):
    g = frame.groupby("date")[col]
    return g.mean().reindex(total.index).where(g.count().reindex(total.index).eq(total) & total.gt(0))


def outcomes(x):
    g = x.groupby("date")
    v = pd.DataFrame({"k": g.selected.sum(), "qualified": g.net.count(), "oracle": g.net.mean()})
    v["oracle"] = v.oracle.where(v.qualified.ge(162))
    pool = (
        x[x.long_probability.notna()]
        .sort_values(["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True])
        .copy()
    )
    pool["error"] = (pool.long_probability - pool.long) ** 2 - (pool.prior - pool.long) ** 2
    basket = pool[pool.selected]
    prior = pool[pool.long_auc.ge(0.5)].sort_values(
        ["date", "prior", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    )
    prior = prior[prior.groupby("date").cumcount().lt(prior.date.map(v.k))]
    covered = pool.groupby("date")
    enough = covered.net.count().ge(0.9 * covered.size())
    v["basket"] = complete_mean(basket, "net", v.k)
    v["prior_net"] = complete_mean(prior, "net", v.k)
    v["vs_oracle"] = v.basket - v.oracle
    v["vs_prior"] = v.basket - v.prior_net
    v["error_pool"] = covered.error.mean().where(enough)
    v["error_basket"] = complete_mean(basket, "error", v.k)
    v["early"] = complete_mean(basket, "early", v.k)
    v["early_gap"] = v.early - covered.early.mean().where(enough)
    ten = pd.Series(10, index=v.index)
    v["spread"] = complete_mean(covered.head(10), "net", ten) - complete_mean(covered.tail(10), "net", ten)
    v["big"] = basket.net.ge(0.15).groupby(basket.date).sum().where(v.basket.notna())
    v["wins"] = basket.long.groupby(basket.date).sum().where(v.basket.notna())
    # Stability is a description of today's inputs, never a delayed outcome or a vote.
    p = pool.pivot(index="date", columns="symbol", values="long_probability")
    a = p.where(p.shift().notna()).rank(axis=1)
    b = p.shift().where(p.notna()).rank(axis=1)
    v["stability"] = a.corrwith(b, axis=1)
    return v


def vote(mean):
    votes = pd.DataFrame(
        {
            "loss": mean.basket.lt(0),
            "lags": mean.vs_oracle.lt(0) & mean.vs_prior.lt(0),
            "error": mean.error_pool.gt(0) & mean.error_basket.gt(0),
            "inverted": mean.spread.lt(0),
            "stops": mean.early_gap.ge(0.05),
        }
    )
    votes["ready"] = mean[METRICS].notna().all(axis=1)
    votes["count_signs"] = votes.iloc[:, :5].sum(axis=1).where(votes.ready)
    votes["factor"] = votes.count_signs.map({3: 0.85, 4: 0.70, 5: 0.50}).fillna(1.0)
    votes["alert"] = votes.factor.lt(1)
    return votes


def monitor(v):
    # Rolling window is in exchange sessions, retaining missing observations on the grid.
    mean = v[METRICS].shift(11).rolling(20, min_periods=12).mean()
    z = vote(mean)
    z["most_recent_signal"] = v.index.to_series().shift(11)
    return z.join(mean.add_prefix("mature_"))


def calculate():
    seal()
    x = inputs()
    v = outcomes(x)
    watch = monitor(v)
    old = x.copy()
    old.loc[old.old_net.isna(), ["net", "long", "early"]] = np.nan
    legacy = monitor(outcomes(old))
    daily = watch.join(v).assign(legacy=legacy.factor)
    daily.to_csv(OUT / "daily.csv", index_label="date")
    # Separate diagnostic. No realized outcome is consumed by the trading rule.
    oracle = x[x.long_probability.notna() & x.net.notna() & x.date.ge("2022-01-01")].copy()
    weight = oracle.date.map(watch.factor)
    probs = {
        "b29": oracle.long_probability,
        "prior": oracle.prior,
        "fixed": (oracle.long_probability + oracle.prior) / 2,
        "adaptive": weight * oracle.long_probability + (1 - weight) * oracle.prior,
    }
    rows = []
    for population, mask in [("covered", oracle.net.notna()), ("selected", oracle.selected)]:
        for arm, p in probs.items():
            err = (p - oracle.long) ** 2
            a = err[mask].groupby(oracle.date).mean()
            rows.append(
                {
                    "population": population,
                    "arm": arm,
                    "n": int(mask.sum()),
                    "days": len(a),
                    "brier": a.mean(),
                    "alert_brier": a[watch.alert.reindex(a.index)].mean(),
                }
            )
    pd.DataFrame(rows).to_csv(DOC / "brier.csv", index=False)
    print("Verified", x.net.count(), "labels, including", int((x.net.notna() & x.old_net.isna()).sum()), "restored.")
    return daily.loc["2022":]
