"""E36. Delayed LONG skill, faster signs of recovery and matched offline replays."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e35_alertes as e35
from scripts.research.us_e1_inputs import digest

base, prev = e35.base, e35.prev
DOC = Path("doc/backtesting/us_e36_competence_20261226")
OUT = prev.ROOT / "us_e36_competence/20261226-v1"
DAILY = prev.ROOT / "us_e10_suivi/20261223-v2/daily.csv"
CANDIDATES = prev.ROOT / "us_e15_fiabilite/20261223-v1/candidates.parquet"
SKILL = ["spread", "edge", "brier", "breadth"]
FAST = ["net1", "net3", "oracle_diff5"]
ARMS = ["E36", "background", "delay", "snapshot", "short", "long", "two", "four",
        *["drop_"+k for k in SKILL], "E35"]
HIGH, TROUGH, END = "2024-11-27", "2025-04-04", "2025-04-30"


def seal():
    e35.seal()
    sources = {
        e35.DOC / "manifest.json": [e35.OUT / "protocol.json", e35.OUT / "equity.csv",
                                    e35.DOC / "signals.csv", Path("scripts/research/us_e35_review.py")],
        DOC.parent / "us_e10_suivi_20261223/manifest.json": [DAILY],
        DOC.parent / "us_e15_fiabilite_20261223/manifest.json": [CANDIDATES],
    }
    files = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources]
    for manifest, paths in sources.items():
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        for p in paths:
            if digest(p) != expected[p]:
                raise ValueError(f"Changed archive {p}")
            files.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in files}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E36 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def breadth(p):
    bullish = p[p.long_probability > .5]
    misses = bullish.net.le(0).astype(float).where(bullish.net.notna())
    versions = misses.groupby([bullish.date, bullish.version]).mean()
    g = versions.groupby(level=0)
    n, valid = g.size(), g.count()
    rate = g.mean().where((n >= 3) & (valid >= .9*n))
    return pd.DataFrame(dict(versions=n, observed=valid, breadth=.5-rate))


def cohorts(daily, calendar):
    p = pd.read_parquet(CANDIDATES, columns=["date", "symbol", "version", "selected", "cal_end", "prior",
                                            "net", "available", "long_probability", "oracle_rank"])
    if (p.duplicated(["date", "symbol"]).any() or p.version.isna().any()
            or not p.cal_end.lt(p.date).all() or not p.prior.between(0, 1).all()
            or not p.long_probability.between(0, 1).all()):
        raise ValueError("Unknown model or invalid calibration")
    good = p.net.notna()
    t = calendar.get_indexer(p.date[good])
    if t.min() < 0 or not np.array_equal(calendar.get_indexer(p.available[good]), t+11):
        raise ValueError("Wrong maturity")
    p = p.sort_values(["date", "long_probability", "oracle_rank", "symbol"],
                      ascending=[True, False, True, True])
    y = p.net.gt(0).astype(float).where(good.reindex(p.index))
    p["skill"] = (p.prior-y)**2 - (p.long_probability-y)**2
    g = p.groupby("date")
    brier = g.skill.mean().where(g.skill.count() >= .9*g.size())
    np.testing.assert_allclose(brier, -daily.error_pool, atol=1e-12)

    def complete(part, size):
        ret = part.groupby("date").net
        return ret.mean().where(ret.count() == size).reindex(daily.index)

    pd.testing.assert_series_equal(g.selected.sum(), daily.k, check_names=False, check_dtype=False)
    basket = complete(p[p.selected], daily.k[daily.k.gt(0)])
    spread = complete(g.head(10), 10)-complete(g.tail(10), 10)
    np.testing.assert_allclose(spread, daily.spread, atol=1e-12)
    np.testing.assert_allclose(basket, daily.basket, atol=1e-12)
    np.testing.assert_allclose(basket-daily.oracle, daily.vs_oracle, atol=1e-12)
    result = pd.DataFrame(dict(spread=spread, edge=daily.vs_oracle, brier=brier)).join(breadth(p))
    result[["versions", "observed"]] = result[["versions", "observed"]].fillna(0).astype(int)
    return result


def average(x, n):
    return x.rolling(n, min_periods=int(np.ceil(.6*n))).mean()


def votes(mature, n=10):
    short = average(mature, n)
    previous = average(mature.shift(n), 4*n)
    persistent = average(mature, 2*n)
    return short.lt(0) & (short.lt(previous) | persistent.lt(0))


def signals(raw, fast):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing or not raw.index.equals(fast.index):
        raise ValueError("Session alignment")
    known = raw[SKILL].shift(11)
    recent = average(fast[FAST], 3)
    recovery = recent.gt(0).sum(axis=1).ge(2)
    v = votes(known)
    count = v.sum(axis=1)
    background = e35.persist(count.ge(3))
    a = pd.DataFrame(dict(votes=count, background=background, recovery=recovery,
                          suspended=background & recovery, E36=background & ~recovery))
    a["delay"] = a.E36.shift(1, fill_value=False)
    a["snapshot"] = known.lt(0).sum(axis=1).ge(3) & ~recovery
    for name, n in [("short", 5), ("long", 20)]:
        a[name] = e35.persist(votes(known, n).sum(axis=1).ge(3)) & ~recovery
    for name, threshold in [("two", 2), ("four", 4)]:
        a[name] = e35.persist(count.ge(threshold)) & ~recovery
    for k in SKILL:
        a["drop_"+k] = e35.persist((count-v[k].astype(int)).ge(3)) & ~recovery
    a["last_cohort"] = raw.index.to_series().shift(11)
    return pd.concat([a, v.add_prefix("vote_"), recent, known.add_prefix("known_"),
                      average(known, 10).add_prefix("avg10_")], axis=1)


def inputs():
    ref, prior, pool, daily = e35.inputs()
    archive = e35.read(DAILY, ["k", "oracle", "basket", "spread", "vs_oracle", "error_pool"])
    fast = e35.read(e35.FAST, FAST)
    calendar = archive.index.append(ref.index[-1:])
    if not calendar.is_monotonic_increasing or not archive.loc["2022":].index.equals(prior.index):
        raise ValueError("Calendar mismatch")
    np.testing.assert_allclose(archive.loc["2022":].basket, daily.basket, atol=1e-12)
    raw = cohorts(archive, calendar)
    a = signals(raw, fast).loc["2022":].join(prior[["E35", "proposals"]])
    return ref, a, pool, raw, daily


def outcomes(daily, raw, equity):
    out = daily.join(e35.labels(daily.basket, equity))
    for k in ["edge", "spread"]:
        out[k+"10"] = e35.labels(raw.loc[daily.index, k], equity).net10
    return out


def replay():
    seal()
    ref, a, pool, raw, daily = inputs()
    books, days, _ = prev.prepare(a, pool, pd.read_parquet(e35.old.SIGNALS))
    previous = pd.read_csv(e35.OUT / "equity.csv", index_col=0, parse_dates=True)
    raw.to_csv(DOC / "cohorts.csv", index_label="date")
    a.to_csv(DOC / "signals.csv", index_label="date")
    decisions = pool.join(a[["E36", "suspended"]], on="date", validate="m:1")
    decisions["factor"] = decisions.E26 * np.where(decisions.E36, .5, 1.)
    decisions.to_csv(DOC / "decisions.csv", index=False)
    print("verified", len(days), len(pool), flush=True)
    paths, rows, rotations = {}, [], []
    shifts = np.random.default_rng(36036).choice(np.arange(1, len(a)), 199, replace=False)
    for parent in ("E26", "B29", "trajectory"):
        guides = base.plan(pool, pool[parent], len(days))
        for bp in base.FEES:
            book = books[100000, bp]

            def run(arm, gate, offset=0):
                r, nav, events = base.follow(days, guides, book, bp, arm, np.where(gate, .5, 1.), offset)
                curve = pd.Series(np.r_[book.nav, nav], index=ref.index)
                r.update(parent=parent, stress=curve[e35.LOW]/curve[e35.PEAK]-1,
                         decline=curve[TROUGH]/curve[HIGH]-1, rebound=curve[END]/curve[TROUGH]-1,
                         proposals=int(a.proposals.to_numpy()[gate].sum()))
                if offset:
                    rotations.append(r)
                    return
                key = f"{parent}_{arm}_{bp}"
                if arm in ("reference", "E35"):
                    np.testing.assert_allclose(curve, previous[key], atol=1e-6, rtol=0)
                table = pd.DataFrame(events).assign(arm="account", capital=100000, bp=bp, mode="account")
                if base.reconcile(table) != r["closed"]:
                    raise ValueError("Unreconciled trades")
                paths[key] = curve
                rows.append(r)

            run("reference", np.zeros(len(a), dtype=bool))
            for name in ARMS if parent == "E26" else ["E36"]:
                run(name, a[name].to_numpy())
            print(parent, bp, flush=True)
            if parent == "E26":
                for shift in shifts:
                    run("rotation", np.roll(a.E36.to_numpy(), shift), int(shift))

    pd.DataFrame(rows).to_csv(DOC / "portfolios.csv", index=False)
    pd.DataFrame(rotations).to_csv(DOC / "rotations.csv", index=False)
    pd.DataFrame(paths).to_csv(OUT / "equity.csv", index_label="date")
    outcomes(daily, raw, ref.E26_100000_8).to_csv(DOC / "outcomes.csv", index_label="date")


if __name__ == "__main__":
    replay()
