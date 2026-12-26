"""E26. Fixed B29 pilot, independent account replays with different entry sizes."""

import numpy as np
import pandas as pd

from scripts.research.us_e25_portfolio import (
    ARGS,
    CFG,
    FEES,
    Book,
    advance,
    bootstrap,
    follow,
    guide_day,
    load,
    ranking,
    reconcile,
)
from scripts.research.us_e26_models import ARMS, BASES, DOC, OUT, coefficients, old


def shuffle(factors, groups, rng):
    values = factors.copy()
    for group in groups:
        values[group] = rng.permutation(values[group])
    return values


def plan(pool, factors, n):
    out = [{} for _ in range(n)]
    for j, s, w, f in zip(pool.j, pool.symbol, pool.weight, factors, strict=True):
        out[j][s] = w * f
    return out


def replay():
    scores = pd.read_parquet(OUT / "scores.parquet")
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    ref = pd.read_csv(old.OUT / "equity.csv", index_col=0, parse_dates=[0])
    assert dates.equals(ref.index) and dates[first - 1 : -1].equals(pd.to_datetime([d.signal for d in days]))
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    warm = {bp: [] for bp in FEES}
    proposals = []
    for i, d in enumerate(schedule):
        guide = guide_day(pilot, history, d, ranking(d, pilot)[0])
        if i < first:
            for bp, b in books.items():
                advance(b, d, guide)
                warm[bp].append(b.nav)
        else:
            proposals.extend((i - first, pd.Timestamp(d.signal), s, w) for s, w in guide.items())
    pilot_orders = pd.DataFrame(proposals, columns=["j", "date", "symbol", "weight"])
    candidates = scores[scores.selected]
    targets = candidates[["date", "symbol", "eligible", "ready"]].join(coefficients(candidates))
    pool = pilot_orders.merge(targets, how="left", on=["date", "symbol"], validate="1:1")
    if pool[ARMS].isna().any().any():
        raise ValueError("pilot order not on slate")
    pool.to_parquet(OUT / "pilot.parquet", index=False)
    paths, rows, receipts = {}, [], []
    for arm in ARMS:
        orders = plan(pool, pool[arm], len(days))
        for bp, account in books.items():
            row, nav, events = follow(days, orders, account, bp, arm, np.ones(len(days)), 0)
            for k in ("shift", "guides_scaled", "buys_scaled"):
                row.pop(k)
            closed = [o for o in events if "pnl" in o and o["entry"] >= str(days[0].day)]
            assert len(closed) == row["closed"]
            row["early"] = sum(o["reason"].startswith("STOP") and o["holding_days"] < 3 for o in closed)
            row["early_rate"] = row["early"] / row["closed"]
            rows.append(row)
            col = f"{arm}_{bp}"
            paths[col] = np.r_[warm[bp], nav]
            receipts.extend({"arm": arm, "bp": bp, **o} for o in events)
            if arm in ("reference", "e25"):
                name = "reference" if arm == "reference" else "accounts_half"
                np.testing.assert_allclose(paths[col], ref[f"{name}_{bp}"], rtol=0, atol=1e-6)
            print(col, round(row["end"], 2), flush=True)
    equity = pd.DataFrame(paths, index=dates)
    events = pd.DataFrame(receipts)
    portfolios = pd.DataFrame(rows)
    assert reconcile(events.assign(mode="account")) == portfolios.closed.sum()
    equity.to_csv(OUT / "equity.csv", index_label="date")
    events.to_csv(OUT / "orders.csv", index=False)
    portfolios.to_csv(DOC / "portfolios.csv", index=False)
    ret = equity.pct_change().iloc[first:]
    diff = pd.DataFrame({f"{base}_{bp}": ret[f"e26_{bp}"] - ret[f"{base}_{bp}"] for bp in FEES for base in BASES})
    pd.concat([bootstrap(diff, b) for b in (10, 20, 40)]).to_csv(DOC / "bootstrap.csv", index=False)
    purchases = pd.read_parquet(
        old.OUT / "purchases.parquet",
        columns=["bp", "date", "symbol", "qty", "pnl", "entry_price", "reason", "holding_days"],
    )
    bought = purchases.merge(pool, on=["date", "symbol"], how="left", validate="m:1")
    assert bought.e26.notna().all()
    bought.to_parquet(OUT / "purchases.parquet", index=False)
    rng = np.random.default_rng(260026)
    controls = []
    for arm, mask in [("e26", pool.ready), ("e25", pool.eligible), ("matched", pool.ready)]:
        sub = pool[mask]
        groups = list(sub.groupby(sub.date.dt.to_period("Q")).groups.values())
        for i in range(100):
            f = shuffle(pool[arm].to_numpy(), groups, rng)
            orders = plan(pool, f, len(days))
            for bp, account in books.items():
                row, _, _ = follow(days, orders, account, bp, arm, np.ones(len(days)), 0)
                controls.append({"trial": i, **row})
        print("controls", arm, flush=True)
    table = pd.DataFrame(controls)
    table.to_csv(OUT / "controls.csv", index=False)
    result = []
    for (arm, bp), g in table.groupby(["arm", "bp"]):
        a = portfolios.set_index(["arm", "bp"]).loc[(arm, bp)]
        result.append(
            {
                "arm": arm,
                "bp": bp,
                "actual": a.end,
                "median": g.end.median(),
                "ge": g.end.ge(a.end).sum(),
                "exposure": a.exposure,
                "median_exposure": g.exposure.median(),
                "median_dd": g.intraday_dd.median(),
            }
        )
    pd.DataFrame(result).to_csv(DOC / "controls.csv", index=False)


if __name__ == "__main__":
    replay()
