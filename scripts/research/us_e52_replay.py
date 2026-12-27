"""E52. Paired, whole-share followers. The guide always has $100k and pays 8bp."""

import sys
from collections import defaultdict
from types import SimpleNamespace

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book
from common.p4_signal_decay import evaluate
from scripts.research.us_e50_inputs import REPORT, price_panel
from scripts.research.us_e50_replay import CFG, dividends, guide
from scripts.research.us_e52_inputs import ARMS, grid
from scripts.research.us_e52_oracle import DATES, DOC, OUT, e49

CAPITALS = (2000, 4000, 10000, 25000, 50000, 100000)
FEES = (8, 18, 30)


def intervals(coverage):
    """Stop the fresh trial at the end of the first new continuous block."""
    valid = coverage.eligible.loc[coverage.index >= pd.Timestamp(e49.END)]
    if not valid.any():
        raise ValueError("No second window")
    first = valid[valid].index[0]
    later = valid.loc[first:]
    block = later.loc[: later[~later].index[0]].iloc[:-1] if (~later).any() else later
    if len(block) < 2:
        raise ValueError("No second window")
    return {
        "reference": (pd.Timestamp(e49.SIGNAL), pd.Timestamp(e49.END)),
        "fresh": (first, block.index[-1]),
        "continuous": (DATES[0], block.index[-1]),
        "runoff": (DATES[0], DATES[-1]),
    }


def market():
    sessions = grid()
    dates = pd.DatetimeIndex([s.session_date for s in sessions])
    bars = pd.read_parquet(OUT / "bars.parquet")
    p, _ = price_panel(bars, dates, sorted(bars.symbol.unique()))
    t = defaultdict(dict)
    with np.load(OUT / "tape.npz", allow_pickle=False) as archive:
        for key in archive.files:
            label, s = key.split("_", 1)
            t[label][s] = archive[key]
    return SimpleNamespace(
        sessions=sessions,
        dates=dates,
        prices=p,
        div=dividends(OUT),
        t=t,
        quality=pd.read_csv(OUT / "quality.csv").set_index(["entry", "symbol"]).method.to_dict(),
    )


def days_for(m, arm, first, last):
    dates = m.dates
    prices = m.prices
    scores = pd.read_parquet(OUT / (arm + ".parquet")).sort_values(["trade_date", "rank"])
    slates = dict(tuple(scores.groupby("trade_date")))
    spy = prices.cols["SPY"]
    days = []
    memory = {}
    for j, i in enumerate(range(dates.get_loc(first) + 1, dates.get_loc(last) + 1)):
        signal, day = dates[i - 1], dates[i].date()
        slate = slates.get(signal, scores.iloc[:0])
        memory, details = evaluate(slate, memory, j, signal.date(), e49.BATCH)
        t = m.t[str(day)]
        missing = set(slate.symbol) - set(t)
        if missing:
            raise ValueError(f"{day}: missing candidate prices {missing}")
        px = {s: float(a[0, 0]) for s, a in t.items()}
        px.update({s: float(prices.open[i, prices.cols[s]]) for s in slate.symbol})
        session = m.sessions[i]
        n = int((session.close_at_utc - session.open_at_utc).total_seconds() / 300)
        if any(len(a) != n for a in t.values()):
            raise ValueError("Wrong length")
        last60 = prices.close[i - 60 : i, spy]
        if len(last60) != 60 or not np.isfinite(last60).all():
            raise ValueError("SPY")
        days.append(
            SimpleNamespace(
                j=j,
                i=i,
                signal=signal,
                day=day,
                slate=slate,
                lookup={r.symbol: r for r in slate.itertuples()},
                prices=prices,
                p4=details,
                spy_open=prices.open[i, spy],
                spy=prices.close[i, spy],
                spy20=last60[-1] / last60[-21] - 1,
                spy60=last60[-1] / max(last60) - 1,
                inputs=(day, j, px, t, n, m.div[day]),
                tape=t,
            )
        )
    return days


def follow(m, days, targets, capital, bp, *, audit=False):
    book = Book("account", CFG, capital, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    nav = []
    counts = defaultdict(int)
    for d, proposal in zip(days, targets, strict=True):
        prior = set(book.held)
        if prior - set(d.tape):
            raise ValueError(f"{d.day}: missing held prices {prior - set(d.tape)}")
        weights = {s: w * book.mixed.factor for s, w in proposal.items()}
        bought = book.settle(*d.inputs, weights)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        nav.append(book.nav)
        if audit:
            for s in prior | set(bought):
                counts[m.quality[str(d.day), s]] += 1
    closed = [o for o in book.orders if "pnl" in o]
    for o in closed:
        o["net_return"] = o["pnl"] / (o.get("initial_qty", o["qty"]) * o["entry_price"])
    summary = {
        "capital": capital,
        "bp": bp,
        "end": book.nav,
        "ret": book.nav / capital - 1,
        "dd": book.dd,
        "fees": book.fees,
        "buys": sum(o["reason"] == "OPEN" for o in book.orders),
        "closed": len(closed),
        "wins": book.wins,
        "win_rate": book.wins / len(closed) if closed else np.nan,
        "large": sum(o["net_return"] >= 0.15 for o in closed),
        "held": len(book.held),
        "stops": book.stops,
        "full": counts["FULL"] + counts["SCALED"],
        "partial": counts["PARTIAL"] + counts["PARTIAL_SCALED"],
        "scaled": counts["SCALED"] + counts["PARTIAL_SCALED"],
        "daily": sum(v for k, v in counts.items() if k.startswith("DAILY")),
    }
    return summary, nav, book.orders


def trial(m, period, bounds):
    rows, orders, plans = [], [], []
    curves = pd.DataFrame()
    for arm in ARMS:
        days = days_for(m, arm, *bounds)
        targets = guide(days)
        if curves.empty:
            curves = pd.DataFrame(
                [
                    {
                        "date": d.day,
                        "signal": d.signal,
                        "spy": d.spy,
                        "spy20": d.spy20,
                        "spy60": d.spy60,
                        "selections": len(d.slate),
                    }
                    for d in days
                ]
            ).set_index("date")
        for d, proposal in zip(days, targets, strict=True):
            for s, w in proposal.items():
                plans.append({"arm": arm, "signal": d.signal, "date": d.day, "symbol": s, "weight": w})
        for capital in CAPITALS:
            for bp in FEES:
                summary, path, events = follow(m, days, targets, capital, bp, audit=True)
                rows.append(dict(summary, arm=arm, period=period, sessions=len(days)))
                if capital == 100000:
                    curves[f"{arm}_{bp}"] = path
                    if bp == 8:
                        orders.extend(dict(o, arm=arm) for o in events)
    if period == "reference":
        ref = pd.read_csv(REPORT / "cross_equity.csv", index_col="date")
        if list(map(str, curves.index)) != ref.index.tolist():
            raise ValueError("Dates E51")
        for arm, key in ARMS.items():
            for bp in (8, 18):
                np.testing.assert_allclose(curves[f"{arm}_{bp}"], ref[f"{key}_{bp}"], atol=1.0e-6, rtol=0)
    summary = pd.DataFrame(rows)
    print(period, curves.index[0], curves.index[-1], len(curves), flush=True)
    print(
        summary.query("capital==100000 and bp==8")[["arm", "end", "dd", "large", "buys", "daily"]]
        .round(5)
        .to_string(index=False),
        flush=True,
    )
    for label, frame in [("accounts", summary), ("orders", pd.DataFrame(orders)), ("plans", pd.DataFrame(plans))]:
        frame.to_csv(DOC / f"{period}_{label}.csv", index=False)
    curves.to_csv(DOC / f"{period}_equity.csv")


def omissions(m, bounds):
    paths = {a: days_for(m, a, *bounds) for a in ("E49", "hybrid")}
    names = sorted({s for d in paths["E49"] for s in d.lookup})
    results = []
    for i, name in enumerate(names):
        row = {"excluded": name}
        for arm, days in paths.items():
            plan = guide(days, exclude=name)
            row[arm] = follow(m, days, plan, 100000, 8)[0]["end"]
        results.append(row)
        if i % 20 == 0:
            print("Exclusions", i, len(names), flush=True)
    result = pd.DataFrame(results)
    result["delta"] = result.hybrid - result.E49
    result.to_csv(DOC / "omissions.csv", index=False)


def starts(m, bounds):
    results = []
    dates = DATES[(bounds[0] <= DATES) & (bounds[1] >= DATES)]
    for first in dates[:-40]:
        for arm in ("E49", "hybrid"):
            days = days_for(m, arm, first, bounds[1])
            targets = guide(days)
            for bp in (8, 18):
                summary, _, _ = follow(m, days, targets, 100000, bp, audit=True)
                results.append(dict(summary, arm=arm, start=days[0].day, sessions=len(days)))
    pd.DataFrame(results).to_csv(DOC / "starts.csv", index=False)


def transition(m, windows):
    """Keep the original pilot decisions but start the follower in cash in June."""
    first, last = windows["fresh"]
    rows = []
    for arm in ("E49", "hybrid"):
        days = days_for(m, arm, *windows["continuous"])
        targets = guide(days)
        i = next(i for i, d in enumerate(days) if d.signal == first)
        if days[-1].day != last.date():
            raise ValueError("Mismatched end date")
        for bp in FEES:
            row, _, _ = follow(m, days[i:], targets[i:], 100000, bp, audit=True)
            rows.append(dict(row, arm=arm))
    pd.DataFrame(rows).to_csv(DOC / "warm_guide.csv", index=False)


def main():
    windows = intervals(pd.read_csv(DOC / "coverage.csv", parse_dates=["date"], index_col="date"))
    m = market()
    for period, bounds in windows.items():
        if not sys.argv[1:] or period in sys.argv[1:]:
            trial(m, period, bounds)
    if not sys.argv[1:] or "omissions" in sys.argv[1:]:
        omissions(m, windows["fresh"])
    if not sys.argv[1:] or "starts" in sys.argv[1:]:
        starts(m, windows["fresh"])
    if not sys.argv[1:] or "transition" in sys.argv[1:]:
        transition(m, windows)


if __name__ == "__main__":
    main()
