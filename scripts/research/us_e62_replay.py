"""Run E62 with the E61 replay engine and isolated account state per launch."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_pilot_book import Book
from scripts.research import us_e61_replay as replay
from scripts.research.us_e62_selection import ARMS, DOC, OUT, inputs

SIP = Path(
    "artifacts/research/us_sip_daily_universe/audit-20260101-20260930-20261011-v1/diagnostic-raw-split-local.csv"
)


def align_snex(m):
    """Undo the splice only for settlement and held-book risk. Keep the archived eligibility guard."""
    p = m.prices
    j = p.cols["SNEX"]
    i = p.dates.get_loc(pd.Timestamp("2026-06-22"))
    raw = pd.read_csv(SIP, parse_dates=["date"])
    sample = raw[raw.symbol.eq("SNEX")].set_index("date").loc[p.dates[i - 3 : i + 5]]
    for field in ("open", "low", "close"):
        v = getattr(p, field)[:, j]
        np.testing.assert_allclose(v[i - 3 : i] * 1.5, sample[field + "_raw"].values[:3], atol=0.02, rtol=0.001)
        np.testing.assert_allclose(v[i : i + 5], sample[field + "_raw"].values[3:], atol=0.02, rtol=0.001)
        v[:i] *= 1.5
    p.ret[i, j] = p.close[i, j] / p.close[i - 1, j] - 1
    for day, tape in m.t.items():
        if day < "2026-06-22" and "SNEX" in tape:
            tape["SNEX"] = tape["SNEX"] * 1.5


def market():
    with patch.object(replay.e52, "OUT", OUT):
        m = replay.e52.market()
    align_snex(m)
    signals = pd.read_csv(DOC / "selections.csv", parse_dates=["trade_date"])
    dates = pd.DatetimeIndex(sorted(signals.trade_date.unique()))
    dates = dates.append(pd.DatetimeIndex([m.dates[m.dates.get_loc(dates[-1]) + 1]]))
    cut = dates.get_loc(pd.Timestamp(inputs.src.e49.END))
    if (len(dates), cut) != (199, 114) or not dates.equals(m.dates[m.dates.slice_indexer(dates[0], dates[-1])]):
        raise ValueError("Non-contiguous E49 calendar")
    return m, dates, cut


def audit_settlement(m, crossings):
    """Log any held security spanning an extreme close move, without changing decisions."""
    settle = Book.settle
    prices = m.prices
    rows, cols = np.where(np.abs(prices.ret) > 0.45)
    symbols = {index: name for name, index in prices.cols.items()}
    watch = {}
    for i, j in zip(rows, cols, strict=True):
        watch.setdefault(prices.dates[i].date(), set()).add(symbols[j])

    def checked(book, day, *args, **kwargs):
        if day in watch:
            for symbol in watch[day].intersection(book.held):
                crossings.add((str(day), symbol))
        return settle(book, day, *args, **kwargs)

    return patch.object(Book, "settle", checked)


def run_group(arms):
    with threadpool_limits(limits=1), patch.multiple(replay, OUT=OUT, ARMS=ARMS):
        m, dates, cut = market()
        data = {}
        for arm in arms:
            crossings = set()
            with audit_settlement(m, crossings):
                _, plans, events = replay.run_arm(arm, m, dates, cut, False)
            data[arm] = (plans, events, sorted(crossings))
        return data


def main():
    replay.base.verify_sources()
    results = {}
    with ProcessPoolExecutor(max_workers=3) as executor:
        for group in executor.map(run_group, ["AF", "BC", "DE"]):
            results.update(group)
    plans = {a: results[a][0] for a in ARMS}
    events = {a: results[a][1] for a in ARMS}
    with patch.multiple(replay, OUT=OUT, ARMS=ARMS):
        m, dates, _ = market()
        days, _ = replay.prepare(m, "A", dates)
        crossings = set()
        with audit_settlement(m, crossings):
            omitted = replay.omissions(days, plans, events)
    pd.DataFrame(omitted).to_csv(DOC / "omissions.csv", index=False)
    audit = {a: results[a][2] for a in ARMS}
    audit["omissions"] = sorted(crossings)
    print("Crossings", audit)
    pd.DataFrame([{"arm": a, "crossings": len(v), "details": str(v)} for a, v in audit.items()]).to_csv(
        DOC / "crossings.csv", index=False
    )


if __name__ == "__main__":
    main()
