"""E31. Frozen filings and price trajectories, offline only."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e30_trajectoires as prev
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e7_report import bootstrap

base = prev.base
DOC = Path("doc/backtesting/us_e31_divergences_20261226")
OUT = prev.ROOT / "us_e31_divergences/20261226-v1"
QUARTERS = base.prior.OUT / "quarters.parquet"
SCORES = base.prior.OUT / "scores.parquet"
SPLITS = base.h.prev.data.SPLITS
BARS = sorted((base.h.E9 / "bars").glob("*.parquet"))
REF = prev.OUT / "equity.csv"
KEYS = ["date", "symbol"]
METRICS = ["growth", "op_change", "cash_change"]
FIELDS = [s + suffix for s in METRICS for suffix in ("", "_lag1", "_lag2")]
HORIZONS = (5, 20, 60)
ARMS = ["B29", "E26", "E31", "restore", "cap", "cap_B29", "relative", "snapshot", "both_down"]
GROUPS = ["improving_down", "weakening_up", "improving_up", "weakening_down"]


def verify():
    sources = {
        base.h.OUT / "protocol.json": [SPLITS, base.SPY, *BARS],
        base.prior.DOC / "manifest.json": [prev.PILOT, prev.EQUITY, SCORES, QUARTERS],
        prev.DOC / "manifest.json": [REF],
    }
    inputs = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources,
              Path(prev.__file__).resolve().relative_to(Path.cwd())]
    for manifest, files in sources.items():
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        if manifest == base.h.OUT / "protocol.json" and set(BARS) != {p for p in expected if p.parent == base.h.E9 / "bars"}:
            raise ValueError("Missing or unexpected price archive")
        for p in files:
            if digest(p) != expected[p]:
                raise ValueError(f"Changed archive {p}")
            inputs.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E31 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def price_paths(bars, selected, cal, splits):
    """Only take T-60 ... T. Keep sessions with real prices and a consistent instrument."""
    names = pd.Index(selected.symbol.unique())
    index = pd.MultiIndex.from_product([names, cal], names=["symbol", "date"])
    g = bars.set_index(["symbol", "date"]).reindex(index)
    close = g.adj_close.fillna(g.close)
    op = g.open * close / g.close
    good = g.is_filled.eq(0) & g.volume.gt(0) & g.close.gt(0) & close.gt(0) & op.gt(0)
    match = pd.Series(True, index=index)
    for col in ("instrument_id", "data_source", "data_adjustment"):
        good &= g[col].notna()
        match &= g[col].eq(g[col].shift()).fillna(False)
    ratios = np.ones(len(g))
    for row in splits[splits.symbol.isin(names)].itertuples():
        key = (row.symbol, pd.Timestamp(row.event_ex_date))
        if key in index:
            pos = index.get_loc(key)
            if pos % len(cal) and abs(op.iat[pos] * row.split_ratio / close.iat[pos-1] - 1) < .15:
                ratios[pos] = row.split_ratio
    scaled = close.to_numpy() * ratios.reshape(len(names), -1).cumprod(axis=1).ravel()
    t = cal.get_indexer(selected.date)
    if t.min() < 60:
        raise ValueError("Missing price window")
    pos = names.get_indexer(selected.symbol) * len(cal) + t
    history = pos[:, None] - np.arange(61)
    ok = good.to_numpy(dtype=bool)[history].all(axis=1) & match.to_numpy(dtype=bool)[history[:, :-1]].all(axis=1)
    result = selected[KEYS].copy()
    for n in (1, *HORIZONS):
        result[f"price{n}"] = np.where(ok, scaled[pos] / scaled[pos-n] - 1, np.nan)
    return result


def prices(selected):
    x = pd.read_parquet(base.SPY).set_index("date", verify_integrity=True).sort_index()
    spy = x.adj_close.fillna(x.close).where(x.is_filled.eq(0))
    if not (spy.loc["2021":] > 0).all():
        raise ValueError("Missing benchmark")
    splits = pd.read_csv(SPLITS).drop_duplicates(["symbol", "event_ex_date"])
    chunks = []
    for path in BARS:
        bars = pd.read_parquet(path)
        part = selected[selected.symbol.isin(bars.symbol.unique())]
        if not part.empty:
            chunks.append(price_paths(bars, part, spy.index, splits))
    changes = pd.concat(chunks, ignore_index=True)
    if len(changes) != len(selected):
        raise ValueError("Incomplete price panel")
    for n in HORIZONS:
        changes[f"relative{n}"] = changes[f"price{n}"] - changes.date.map(spy.pct_change(n, fill_method=None))
    return changes


def direction(values):
    """Two signs out of three, with no silent imputation."""
    return (values.gt(0).sum(axis=1).ge(2).astype(int) -
            values.lt(0).sum(axis=1).ge(2).astype(int)).where(np.isfinite(values).all(axis=1))


def groups(fund, price):
    return np.select([(fund == a) & (price == b) for a, b in [(1, -1), (-1, 1), (1, 1), (-1, -1)]],
                     GROUPS, default="unchanged")


def classify(z):
    x = z.copy()
    ok = x[FIELDS].notna().all(axis=1)
    timing = ((x.filed_lag2 < x.filed_lag1) & (x.filed_lag1 < x.filed)
              & (x.date - x.filed).dt.days.between(1, 130))
    if (ok & ~timing).any():
        raise ValueError("Invalid publication order or age")
    for key in METRICS:
        x[f"delta_{key}"] = x[key] - (x[key + "_lag1"] + x[key + "_lag2"]) / 2
    x["fund"] = direction(x[[f"delta_{key}" for key in METRICS]])
    x["price"] = direction(x[[f"price{n}" for n in HORIZONS]])
    x["group"] = groups(x.fund, x.price)
    relative = direction(x[[f"relative{n}" for n in HORIZONS]])
    x["rel_group"] = groups(x.fund, relative)
    x["day_group"] = groups(direction(x[METRICS]).where(ok), np.sign(x.price1))
    return x


def signals():
    selected = pd.read_parquet(SCORES, columns=[*KEYS, "filed", "accn", "selected", "matched_rank"],
                               filters=[("selected", "==", True)])
    q = pd.read_parquet(QUARTERS, columns=["symbol", "filed", "accn", "filed_lag1", "filed_lag2", *FIELDS])
    z = selected.merge(q, how="left", on=["symbol", "filed", "accn"], validate="m:1")
    z = classify(z.merge(prices(selected), on=KEYS, how="left", validate="1:1"))
    pool = pd.read_parquet(prev.PILOT, columns=[*KEYS, "j", "weight", "reference", "matched"])
    pool = pool.merge(z, how="left", on=KEYS, validate="1:1")
    if not pool.selected.eq(True).all() or not pool.reference.eq(1).all():
        raise ValueError("Pilot slate")
    np.testing.assert_array_equal(base.sizes(pool.matched_rank, *base.CENTRE), pool.matched)
    return z, pool


def sizing(pool):
    out = pd.DataFrame({"B29": pool.reference, "E26": pool.matched})

    def combine(group, restore=True, cap=True):
        return np.select([group.eq("improving_down") & restore, group.eq("weakening_up") & cap],
                         [1., np.minimum(pool.matched, .5)], default=pool.matched)

    out["E31"] = combine(pool.group)
    out["restore"] = combine(pool.group, cap=False)
    out["cap"] = combine(pool.group, restore=False)
    out["cap_B29"] = np.where(pool.group.eq("weakening_up"), .5, 1.)
    out["relative"] = combine(pool.rel_group)
    out["snapshot"] = combine(pool.day_group)
    out["both_down"] = np.where(pool.group.eq("weakening_down"), np.minimum(pool.matched, .5), pool.matched)
    return out[ARMS]


def randomizations(pool, weights, n=100):
    rng = np.random.default_rng(310031)
    sub = pool[pool.group.isin(GROUPS)]
    strata = list(sub.groupby([sub.date.dt.year, "matched"]).groups.values())
    for i in range(n):
        yield i, base.shuffle(weights.to_numpy(), strata, rng)

def replay():
    verify()
    selected, pool = signals()
    masks = sizing(pool)
    selected.to_parquet(OUT / "signals.parquet", index=False)
    pd.concat([pool, masks], axis=1).to_csv(DOC / "decisions.csv", index=False)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, selected)
    print("verified", len(days), len(pool), pool.group.value_counts().to_dict(), flush=True)
    paths, rows, orders = {}, [], []
    for arm, coefficients in masks.items():
        guides = base.plan(pool, coefficients, len(days))
        for (c, bp), book in books.items():
            r, nav, events = base.follow(days, guides, book, bp, arm, np.ones(len(days)), 0)
            for k in ("shift", "guides_scaled", "buys_scaled"):
                del r[k]
            receipts = pd.DataFrame(events).assign(arm=arm, capital=c, bp=bp, mode="account")
            assert base.reconcile(receipts) == r["closed"]
            orders.append(receipts)
            rows.append(dict(r, capital=c, reduced=int(coefficients.lt(1).sum()),
                             changed=int(coefficients.ne(pool.matched).sum())))
            key = f"{arm}_{c}_{bp}"
            paths[key] = np.r_[book.nav, nav]
            if arm in ("B29", "E26"):
                np.testing.assert_allclose(paths[key], ref[key], atol=1e-6, rtol=0)
        print(arm, [round(r["end"], 2) for r in rows[-4:]], flush=True)
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    pd.DataFrame(rows).to_csv(DOC / "portfolios.csv", index=False)
    equity = pd.DataFrame(paths, index=ref.index)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    ret = equity.pct_change(fill_method=None).iloc[1:]
    diff = pd.DataFrame({f"{a}_{b}": 10000 * (ret[f"E31_100000_{b}"] - ret[f"{a}_100000_{b}"])
                         for b in base.FEES for a in ("B29", "E26")})
    pd.concat([bootstrap(diff, n) for n in (10, 20, 40)]).to_csv(DOC / "bootstrap.csv", index=False)
    controls = []
    for i, factors in randomizations(pool, masks.E31):
        guides = base.plan(pool, factors, len(days))
        for bp in base.FEES:
            r, _, _ = base.follow(days, guides, books[100000, bp], bp, "random", np.ones(len(days)), i)
            controls.append(dict(trial=i, bp=bp, end=r["end"], intraday_dd=r["intraday_dd"]))
        if (i + 1) % 25 == 0:
            print("controls", i+1, flush=True)
    pd.DataFrame(controls).to_csv(DOC / "controls.csv", index=False)


if __name__ == "__main__":
    replay()
