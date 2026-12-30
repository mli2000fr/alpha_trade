"""E66: causal reductions applied only to new proposals in offline replay books."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e65_capacity as cap
from scripts.research.us_e61_inputs import DOC as E61
from scripts.research.us_e63_selection import slope

DOC = Path("doc/backtesting/us_e66_allocation_20261228")
OUT = Path("artifacts/research/us_e66_allocation/20261228-v1")
ARMS = tuple("ABCDEFG")
REGIMES = E61 / "regimes.csv"


def verified(folder, files):
    hashes = json.loads((folder / "manifest.json").read_bytes())["sha256"]
    for path in files:
        if cap.source.digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"Different upstream file {path}")


def oracle_levels(pool, dates):
    """Retain the session spacing, not the last five appearances of a stock."""
    x = pool[pool.oracle_rank.le(179)].copy()
    wide = x.pivot(index="date", columns="symbol", values="oracle_rank").reindex(dates)
    matrix = np.pad(wide.to_numpy(dtype=float), ((4, 0), (0, 0)), constant_values=np.nan)
    i, j = np.where(np.isfinite(matrix[4:]))
    values = np.lib.stride_tricks.sliding_window_view(matrix, 5, axis=0)[i, j]
    loss = slope(values, 5)
    loss[i < 4] = np.nan
    result = {}
    for a, b, v in zip(i, j, loss, strict=True):
        level = 0 if not np.isfinite(v) else int(v > 1e-10) + int(v >= 5 - 1e-10) + int(v >= 10 - 1e-10)
        result.setdefault(dates[a], {})[wide.columns[b]] = (level, float(v))
    return result


def regime_levels(frame):
    if not frame.index.is_monotonic_increasing or not frame.index.is_unique:
        raise ValueError("Non-chronological regimes")
    result, streak = {}, 0
    for stamp, state in frame.regime.items():
        streak = streak + 1 if state == "inverted" else 0
        result[stamp] = {"normal": 0, "degraded": 1, "inverted": 2 + int(streak >= 5)}[state]
    return result


def market_level(closes):
    x = np.asarray(closes[-60:])
    if len(x) < 60:
        return 0
    if not np.isfinite(x).all() or x.min() <= 0:
        raise ValueError("Invalid benchmark")
    return int(x[-1] < x[-6]) + int(x[-1] < x[-20:].mean()) + int(x[-1] <= 0.95 * x.max())


def portfolio_level(nav):
    if len(nav) < 11:
        return 0
    return sum(nav[-1] <= nav[-11] * threshold for threshold in (0.98, 0.95, 0.92))


def multiplier(arm, oracle, reliability, account, market):
    levels = (oracle, reliability, account, market)
    if any(v not in range(4) for v in levels):
        raise ValueError("Invalid alert level")
    step = {"A": 0, "B": 1, "C": oracle, "D": reliability, "E": account, "F": market, "G": (sum(levels) + 2) // 4}[arm]
    return 1 - 0.25 * step


def prepare(days, pool, states, spy):
    dates = pd.DatetimeIndex([pd.Timestamp(d.signal) for d in days])
    if not dates.equals(states.index) or not dates.is_monotonic_increasing:
        raise ValueError("Signal date mismatch")
    levels = regime_levels(states)
    scores = oracle_levels(pool, dates)
    positions = spy.index.get_indexer(dates)
    if min(positions) < 0:
        raise ValueError("Missing signal closes")
    data = spy.to_numpy()
    for d, stamp, i in zip(days, dates, positions, strict=True):
        if pd.Timestamp(d.day) <= stamp:
            raise ValueError("Non-causal execution")
        d.regime = levels[stamp]
        d.market = market_level(data[max(0, i - 59) : i + 1])
        d.oracle = scores.get(stamp, {})


def modern_inputs(m, days, dates):
    states = pd.read_csv(REGIMES, usecols=["trade_date", "regime"], index_col=0, parse_dates=True)
    spy = pd.Series(m.prices.close[:, m.prices.cols["SPY"]], index=m.dates)
    ranks = pd.read_parquet(cap.source.prior.RANKS, columns=["date", "symbol", "oracle_rank"])
    prepare(days, ranks[ranks.date.isin(dates[:-1])], states, spy)


def run(days, guides, arm, bp, *, historical=False, fixed=None, trace=False):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not historical:
        book.mixed.observe(book, days[0].spy_open, {})
    nav, daily, decisions = [book.nav], [], []
    total = adjusted = 0.0
    proposed = reduced = 0
    for d, weights in zip(days, guides, strict=True):
        account = portfolio_level(nav)
        targets = {}
        for s, w in weights.items():
            state, loss = d.oracle[s]
            f = fixed if fixed is not None else multiplier(arm, state, d.regime, account, d.market)
            total += w
            adjusted += w * f
            proposed += 1
            reduced += int(f < 1)
            targets[s] = w * (f * book.mixed.factor)
            if trace:
                decisions.append(
                    {
                        "signal": str(pd.Timestamp(d.signal).date()),
                        "entry": str(d.day),
                        "symbol": s,
                        "oracle_loss": loss,
                        "oracle": state,
                        "reliability": d.regime,
                        "portfolio": account,
                        "market": d.market,
                        "base": w,
                        "multiplier": f,
                        "mixed": book.mixed.factor,
                        "target": targets[s],
                    }
                )
        if not historical:
            targets = {s: w for s, w in targets.items() if cap.qualified_open(d, s)}
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing holding price")
        bought = book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        nav.append(book.nav)
        if trace:
            daily.append(
                {
                    "date": str(d.day),
                    "nav": book.nav,
                    "positions": len(book.held),
                    "bought": len(bought),
                    "portfolio": account,
                    "market": d.market,
                    "reliability": d.regime,
                }
            )
    buys = [o for o in book.orders if o["reason"] == "OPEN"]
    closed = [o for o in book.orders if "pnl" in o]
    row = {
        "arm": arm,
        "bp": bp,
        "start": str(days[0].day),
        "last": str(days[-1].day),
        "end": book.nav,
        "dd": book.dd,
        "exposure": book.exposure / book.bars,
        "buys": len(buys),
        "closed": len(closed),
        "positive": book.wins,
        "large": sum(o["pnl"] >= 0.15 * o.get("initial_qty", o["qty"]) * o["entry_price"] for o in closed),
        "fees": book.fees,
        "factor": adjusted / total if total else 1.0,
        "proposed": proposed,
        "reduced": reduced,
    }
    return row, daily, decisions, book.orders


def comparison(days, guides, arm, bp, *, historical=False, trace=False, control=True):
    row, daily, decisions, orders = run(days, guides, arm, bp, historical=historical, trace=trace)
    if control:
        const = row
        if arm not in ("A", "B"):
            const = run(days, guides, arm, bp, historical=historical, fixed=row["factor"])[0]
        row.update(constant=const["end"], constant_dd=const["dd"], constant_exposure=const["exposure"])
    return row, daily, decisions, orders
