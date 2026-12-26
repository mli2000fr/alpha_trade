"""E25. Veto or reduce new follower purchases on a common B29 pilot."""

import numpy as np
import pandas as pd

from scripts.research.us_e22_review import reconcile
from scripts.research.us_e24_portfolio import (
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
)
from scripts.research.us_e25_fondamentaux import DOC, MODELS, OUT, h

FILTERS = ["rule", *MODELS]


def apply(guide, flags, scale):
    return {s: w * scale if s in flags else w for s, w in guide.items() if scale or s not in flags}


def replay():
    scores = pd.read_parquet(OUT / "scores.parquet")
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    ref = pd.read_csv(h.OUT / "equity.csv", index_col=0, parse_dates=[0])
    assert dates.equals(ref.index) and dates[first - 1 : -1].equals(pd.to_datetime([d.signal for d in days]))
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    history = []
    guides = [guide_day(pilot, history, d, ranking(d, pilot)[0]) for d in schedule]
    slates = {str(t.date()): set(z.symbol) for t, z in scores[scores.selected].groupby("date")}
    for d, g in zip(days, guides[first:], strict=True):
        assert set(g) <= set(d.names) == slates.get(d.signal, set())
    plans = {"reference": guides[first:]}
    for name in FILTERS:
        alerts = {str(t.date()): set(z.symbol) for t, z in scores[scores.selected & scores[name]].groupby("date")}
        for scale, key in [(0, name), (0.5, name + "_half")]:
            plans[key] = [
                apply(g, alerts.get(d.signal, set()), scale) for d, g in zip(days, guides[first:], strict=True)
            ]
    paths, rows, receipts = {}, [], []
    for bp in FEES:
        account = Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual)
        warm = []
        for d, g in zip(schedule[:first], guides[:first], strict=True):
            advance(account, d, g)
            warm.append(account.nav)
        for arm, plan in plans.items():
            row, nav, orders = follow(days, plan, account, bp, arm, np.ones(len(days)), 0)
            for k in ("shift", "guides_scaled", "buys_scaled"):
                row.pop(k)
            closed = [o for o in orders if "pnl" in o and o["entry"] >= str(days[0].day)]
            assert len(closed) == row["closed"]
            row["early"] = sum(o["reason"].startswith("STOP") and o["holding_days"] < 3 for o in closed)
            row["early_rate"] = row["early"] / row["closed"]
            rows.append(row)
            col = f"{arm}_{bp}"
            paths[col] = np.r_[warm, nav]
            receipts.extend({"arm": arm, "bp": bp, **o} for o in orders)
            if arm == "reference":
                np.testing.assert_allclose(paths[col], ref[col], rtol=0, atol=1e-6)
            print(col, round(row["end"], 2), flush=True)
    equity = pd.DataFrame(paths, index=dates)
    orders = pd.DataFrame(receipts)
    portfolios = pd.DataFrame(rows)
    assert reconcile(orders.assign(mode="account")) == portfolios.closed.sum()
    equity.to_csv(OUT / "equity.csv", index_label="date")
    orders.to_csv(OUT / "orders.csv", index=False)
    portfolios.to_csv(DOC / "portfolios.csv", index=False)
    ret = equity.pct_change().iloc[first:]
    diff = pd.DataFrame(
        {f"{base}_{bp}": ret[f"combined_{bp}"] - ret[f"{base}_{bp}"] for bp in FEES for base in ("reference", "path")}
    )
    tests = pd.concat([bootstrap(diff, b) for b in (10, 20, 40)])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    link = pd.DataFrame({"date": dates[first - 1 : -1], "entry": dates[first:].strftime("%Y-%m-%d")})
    bought = orders.loc[orders.arm.eq("reference") & orders.reason.eq("OPEN"), ["day", "symbol", "bp", "qty"]].rename(
        columns={"day": "entry"}
    )
    exits = orders.loc[
        orders.arm.eq("reference") & orders.pnl.notna(),
        ["entry", "symbol", "bp", "pnl", "holding_days", "reason", "entry_price"],
    ]
    detail = (
        bought.merge(exits, how="left", on=["entry", "symbol", "bp"], validate="1:1")
        .merge(link, on="entry", validate="m:1")
        .merge(scores, on=["symbol", "date"], validate="m:1")
    )
    assert len(detail) == len(bought) and detail.selected.all()
    detail.to_parquet(OUT / "purchases.parquet", index=False)


if __name__ == "__main__":
    replay()
