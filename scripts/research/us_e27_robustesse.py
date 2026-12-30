"""E27. Stress the frozen E26 matched strategy without changing its training or pilot."""

import json
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e26_portfolio as prior
from scripts.research.us_e26_models import h
from scripts.research.us_e26_portfolio import (
    ARGS,
    CFG,
    FEES,
    Book,
    advance,
    follow,
    guide_day,
    load,
    plan,
    ranking,
    reconcile,
    shuffle,
)

DOC = Path("doc/backtesting/us_e27_robustesse_20261226")
OUT = prior.OUT.parents[1] / "us_e27_robustesse/20261226-v1"
SECTOR = prior.OUT.parents[1] / "us_batch_long_20261220/sector.parquet"
REGIMES = prior.OUT.parents[1] / "us_e12_regimes/20261223-v1/regimes.csv"
SPY = h.E9 / "benchmark.parquet"
GROUPS = ["symbol", "sector", "first_sector", "regime", "breadth"]
CENTRE = (0.125, 0.25, 0.25, 0.75)
GRID = list(product([0.10, 0.125, 0.15], [0.20, 0.25, 0.30], [0.15, 0.25, 0.35], [0.65, 0.75, 0.85]))


def verify():
    hashes = json.loads((prior.DOC / "manifest.json").read_bytes())["hashes"]
    for p in (
        prior.DOC / "exploratory.csv",
        *[prior.OUT / name for name in ("pilot.parquet", "purchases.parquet", "equity.csv", "scores.parquet")],
    ):
        if h.digest(p) != hashes[str(p)]:
            raise ValueError(f"Changed E26 file: {p}")
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = [prior.DOC / "manifest.json", DOC / "protocole.md", SECTOR, REGIMES, SPY]
    spec = {str(p): h.digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes()) != spec:
            raise ValueError("Changed E27 inputs")
    else:
        lock.write_text(json.dumps(spec, indent=2), encoding="utf-8")


def sizes(r, lo, hi, small, medium):
    return np.select([r.le(lo), r.le(hi)], [small, medium], default=1.0)


def regime(close):
    ma = close.rolling(200).mean()
    vol = close.pct_change(fill_method=None).rolling(20).std() * np.sqrt(252)
    trend = pd.Series(np.where(close >= ma, "above", "below"), index=close.index)
    return (trend + np.where(vol >= 0.20, "_high", "_low")).where(ma.notna() & vol.notna())


def sectors(frame):
    x = frame.sort_values(["t", "d", "run_id"]).dropna(subset=["sector"])
    x = x.assign(
        sector=x.sector.replace(
            {"Consumer Cyclical": "Consumer Discretionary", "Consumer Defensive": "Consumer Staples"}
        )
    )
    return pd.concat(
        [
            x.drop_duplicates("symbol", keep=k).set_index("symbol").sector.rename(c)
            for k, c in [("first", "first_sector"), ("last", "sector")]
        ],
        axis=1,
    )


def inputs():
    pool = pd.read_parquet(prior.OUT / "pilot.parquet")
    ranks = pd.read_parquet(prior.OUT / "scores.parquet", columns=["date", "symbol", "matched_rank"])
    pool = pool.merge(ranks, on=["date", "symbol"], how="left", validate="1:1")
    if not pool.matched_rank.notna().equals(pool.ready):
        raise ValueError("Missing or unexpected rank")
    np.testing.assert_array_equal(sizes(pool.matched_rank, *CENTRE), pool.matched)
    pool = pool.join(sectors(pd.read_parquet(SECTOR)), on="symbol", validate="m:1")
    # Unclassified stocks outside the eligible pool stay in the B29 account.
    for key in ("sector", "first_sector"):
        pool.loc[~pool.ready & pool[key].isna(), key] = "Unknown"
    b = pd.read_parquet(SPY).set_index("date", verify_integrity=True).sort_index()
    close = b.adj_close.fillna(b.close).where(b.is_filled.eq(0))
    pool["regime"] = pool.date.map(regime(close))
    groups = pd.read_csv(REGIMES, index_col=0, parse_dates=[0])
    pool["breadth"] = pool.date.map(groups.breadth.str.split("_").str[0])
    if pool[GROUPS].isna().any().any():
        raise ValueError("Incomplete diagnostic groups")
    pool.to_parquet(OUT / "proposals.parquet", index=False)
    return pool


def books_and_days(pool):
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    ref = pd.read_csv(prior.OUT / "equity.csv", index_col=0, parse_dates=[0])
    if not dates.equals(ref.index) or not dates[first - 1 : -1].equals(pd.to_datetime([d.signal for d in days])):
        raise ValueError("Unexpected calendar")
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    history = []
    original = plan(pool, pool.reference, len(days))
    for j, d in enumerate(schedule):
        guide = guide_day(pilot, history, d, ranking(d, pilot)[0])
        if j < first:
            for bp, b in books.items():
                advance(b, d, guide)
                assert abs(b.nav - ref[f"reference_{bp}"].iloc[j]) < 1e-6
        elif list(guide.items()) != list(original[j - first].items()):
            raise ValueError("Different pilot")
    return books, days, ref.iloc[first:]


def mask(factors, inside, only):
    return np.where(inside if only else ~inside, factors, 1.0)


def replay():
    verify()
    pool = inputs()
    books, days, ref = books_and_days(pool)
    rows = []

    def run(factors, kind, label, **params):
        guides = plan(pool, factors, len(days))
        ends = {}
        for bp, book in books.items():
            row, nav, events = follow(days, guides, book, bp, kind, np.ones(len(days)), 0)
            for key in ("shift", "guides_scaled", "buys_scaled"):
                row.pop(key)
            if kind in ("reference", "matched"):
                np.testing.assert_allclose(nav, ref[f"{kind}_{bp}"], atol=1e-6, rtol=0)
                assert reconcile(pd.DataFrame(events).assign(arm=kind, mode="account", bp=bp)) == row["closed"]
            ends[bp] = row["end"]
            rows.append(
                {
                    **row,
                    "label": label,
                    "changed": int(np.sum(factors < 1)),
                    "moves": int(np.sum(factors != pool.matched)),
                    **params,
                }
            )
        return ends

    f = pool.matched.to_numpy()
    run(pool.reference, "reference", "B29")
    main = run(f, "matched", "E26")
    for i, params in enumerate(GRID):
        run(
            sizes(pool.matched_rank, *params),
            "grid",
            str(i),
            **dict(zip(["low", "high", "small", "medium"], params, strict=True)),
        )
    print("grid", len(rows), flush=True)
    impact = {}
    for col in GROUPS:
        for value in sorted(pool[col].unique()):
            inside = pool[col].eq(value).to_numpy()
            if col == "symbol" and not np.any(inside & (f < 1)):
                continue
            end = run(mask(f, inside, False), "off_" + col, value)
            if col == "symbol":
                impact[value] = main[8] - end[8]
            else:
                run(mask(f, inside, True), "only_" + col, value)
    top = sorted(impact, key=lambda s: (-impact[s], s))
    for n in (3, 5, 10):
        run(mask(f, pool.symbol.isin(top[:n]).to_numpy(), False), "top", ",".join(top[:n]), n=n)
    pd.DataFrame(rows).to_csv(OUT / "stress.csv", index=False)
    print("stress", len(rows), flush=True)
    rng = np.random.default_rng(270027)
    eligible = pool[pool.ready]
    groups = list(eligible.groupby(["sector", eligible.date.dt.to_period("Q")]).groups.values())
    for i in range(200):
        run(shuffle(f, groups, rng), "random", str(i))
    pd.DataFrame(rows).to_csv(OUT / "runs.csv", index=False)
    print("runs", len(rows), flush=True)


if __name__ == "__main__":
    replay()
