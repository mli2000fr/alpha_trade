"""E53. Replay staggered whole-share followers using only sealed E52 files."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book
from scripts.research.us_e50_replay import CFG, guide
from scripts.research.us_e52_replay import DOC as E52
from scripts.research.us_e52_replay import FEES, days_for, intervals, market

DOC = Path("doc/backtesting/us_e53_decalage_20261227")
TOTAL = 100_000
OFFSETS = {
    "single": (0,),
    "same": (0, 0, 0, 0),
    "shared": (0, 5, 10, 15),
    "four": (0, 5, 10, 15),
    "two": (0, 10),
    "five": (0, 1, 2, 3, 4),
}
FULL = max(OFFSETS["four"])
HORIZON = 40


def verify_sources():
    hashes = json.loads((E52 / "manifest.json").read_bytes())["sha256"]
    for file, digest in hashes.items():
        with Path(file).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"E52 file changed: {file}")


def simulate(days, plans, amount, bp):
    """One independent follower, including the actual five-minute marks from Book."""
    book = Book("account", CFG, amount, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    bars = []
    for day, plan in zip(days, plans, strict=True):
        if set(book.held) - day.tape.keys():
            raise ValueError(f"Incomplete marks on {day.day}")
        book.settle(*day.inputs, {s: w * book.mixed.factor for s, w in plan.items()})
        book.mixed.observe(book, day.spy, {s: day.tape[s][-1, 2] for s in book.held})
        equity = book.last_equity.copy()
        equity[-1] -= book.last_interest
        bars.append(np.column_stack((equity, book.last_gross)))
    return np.concatenate(bars), book.orders


def combine(parts, offsets, edges):
    """edges are session boundaries, including zero and the final exclusive endpoint."""
    amount = TOTAL / len(offsets)
    result = np.zeros((edges[-1], 2))
    for part, offset in zip(parts, offsets, strict=True):
        start = edges[offset]
        if part.shape != (edges[-1] - start, 2):
            raise ValueError("Unaligned bars")
        result[:start, 0] += amount
        result[start:] += part
    return result


def metrics(bars, edges, length):
    if length <= FULL:
        raise ValueError("At least one session after the last activation is required")
    equity, gross = bars[: edges[length]].T
    peak = np.maximum.accumulate(np.maximum(equity, TOTAL))
    base = equity[edges[FULL] - 1]
    return {
        "end": equity[-1],
        "dd": (equity / peak - 1).min(),
        "exposure": (gross / equity).mean(),
        "before": base,
        "after": TOTAL * equity[-1] / base,
        "exposure_after": (gross[edges[FULL] :] / equity[edges[FULL] :]).mean(),
    }


def experiment(m, arm, period, bounds):
    first, last = bounds
    dates = m.dates[(m.dates >= first) & (m.dates <= last)]
    starts = range(1) if period == "continuous" else range(len(dates) - HORIZON)
    rows, curves, trades = [], [], []

    @lru_cache(maxsize=20)
    def pilot(start):
        days = days_for(m, arm, dates[start], last)
        if [d.day for d in days] != list(dates[start + 1 :].date):
            raise ValueError("Wrong pilot calendar")
        return days, guide(days)

    @lru_cache(maxsize=240)
    def follower(start, delay, amount, bp):
        days, plans = pilot(start)
        return simulate(days[delay:], plans[delay:], amount, bp)

    for i in starts:
        days, _ = pilot(i)
        edges = np.cumsum([0] + [d.inputs[4] for d in days])
        horizons = {period: len(days)} if i == 0 else {}
        if period == "fresh":
            horizons.update(fixed=HORIZON, common=len(days))
        elif period == "reference":
            horizons.update(winter_spring=HORIZON)
        for bp in FEES:
            for name, offsets in OFFSETS.items():
                parts = []
                meta = {"arm": arm, "bp": bp, "mode": name}
                for k, shift in enumerate(offsets):
                    start, delay = (i, shift) if name == "shared" else (i + shift, 0)
                    part, orders = follower(start, delay, TOTAL // len(offsets), bp)
                    parts.append(part)
                    if i == 0 and bp == 8 and name in ("four", "shared"):
                        trades.extend(
                            dict(period=period, **meta, sleeve=k + 1, activated=days[shift].day, **o) for o in orders
                        )
                bars = combine(parts, offsets, edges)
                for window, length in horizons.items():
                    rows.append(
                        dict(
                            **meta,
                            window=window,
                            start=days[0].day,
                            last=days[length - 1].day,
                            sessions=length,
                            **metrics(bars, edges, length),
                        )
                    )
                if i == 0:
                    nav = bars[edges[1:] - 1, 0]
                    if name == "single":
                        ref = pd.read_csv(E52 / f"{period}_equity.csv", index_col="date")
                        if list(ref.index) != [str(d.day) for d in days]:
                            raise ValueError("E52 dates")
                        np.testing.assert_allclose(nav, ref[f"{arm}_{bp}"], atol=1e-6, rtol=0)
                    curves.extend(
                        dict(**meta, period=period, date=d.day, nav=v) for d, v in zip(days, nav, strict=True)
                    )
        if i % 10 == 0:
            print(arm, period, days[0].day, flush=True)
    return rows, curves, trades


def main():
    verify_sources()
    windows = intervals(pd.read_csv(E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    m = market()
    rows, curves, trades = [], [], []
    for arm in ("E49", "hybrid"):
        for period in ("continuous", "fresh", "reference"):
            r, c, t = experiment(m, arm, period, windows[period])
            rows.extend(r)
            curves.extend(c)
            trades.extend(t)
    frame = pd.DataFrame(rows)
    previous = pd.read_csv(E52 / "starts.csv", parse_dates=["start"]).set_index(["arm", "bp", "start"]).sort_index()
    check = frame.query("window=='common' and mode=='single' and bp!=30").copy()
    check["start"] = pd.to_datetime(check.start)
    check = check.set_index(["arm", "bp", "start"]).sort_index()
    pd.testing.assert_index_equal(check.index, previous.index)
    np.testing.assert_allclose(check[["end", "dd"]], previous[["end", "dd"]], atol=1e-6, rtol=0)
    frame.to_csv(DOC / "runs.csv", index=False)
    pd.DataFrame(curves).to_csv(DOC / "equity.csv", index=False)
    pd.DataFrame(trades).to_csv(DOC / "orders.csv", index=False)


if __name__ == "__main__":
    main()
