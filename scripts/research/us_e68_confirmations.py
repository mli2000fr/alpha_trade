"""E68. Confirmation after a drop in ten-session loss severity, offline only."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research import us_e61_inputs as inputs
from scripts.research.us_e67_reprise import base, cap, history

DOC = Path("doc/backtesting/us_e68_confirmations_20261228")
OUT = Path("artifacts/research/us_e68_confirmations/20261228-v1")
BARS = inputs.OUT / "labels_bars.parquet"
ARMS = tuple("NRIVABCDE")
REFERENCES = {"N": "N", "R": "ER", "I": "EA"}
WAIT = 5


def breadth(pool, prices, dates, breaks):
    """Measure today's returns on yesterday's positive, eligible forecasts."""
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Unordered calendar")
    pos = prices.dates.get_indexer(dates)
    if min(pos) < 0 or not np.all(np.diff(pos) == 1):
        raise ValueError("Non-contiguous sessions")
    z = pool[
        pool.date.isin(dates[:-1])
        & pool.oracle_rank.le(179)
        & pool.long_probability.gt(0.5)
        & pool.long_auc.ge(0.5)
        & ~pool.symbol.isin(["SATS", "EXPI"])
    ].copy()
    if z.duplicated(["date", "symbol"]).any():
        raise ValueError("Repeated symbol")
    if "long_auc_available_date" in z and not pd.to_datetime(z.long_auc_available_date).lt(z.date).all():
        raise ValueError("Future calibration")
    i = prices.dates.get_indexer(z.date)
    col = np.array([prices.cols.get(s, -1) for s in z.symbol], dtype=int)
    start = prices.close[i, col]
    end = prices.close[i + 1, col]
    opening = prices.open[i + 1, col]
    valid = (col >= 0) & (start > 0) & (end > 0) & (opening > 0) & (prices.split[i + 1, col] == 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        valid &= (np.abs(end / start - 1) <= 0.45) & (np.abs(opening / start - 1) <= 0.45)
    z["signal"] = prices.dates[i + 1]
    valid &= np.fromiter(
        (not any(b.crosses(t.date, t.signal) for b in breaks.get(t.symbol, ())) for t in z.itertuples()),
        bool,
        count=len(z),
    )
    z["up"] = (end > start) & valid
    z["valid"] = valid
    daily = (
        z.groupby("signal")
        .agg(pool=("symbol", "size"), valid=("valid", "sum"), up=("up", "sum"))
        .reindex(dates, fill_value=0)
    )
    daily["share"] = (daily.up / daily.valid).where(daily.valid.ge(5) & daily.valid.ge(0.8 * daily.pool))
    return daily


def attach(days, market=None):
    legacy = market is None
    dates = pd.DatetimeIndex([pd.Timestamp(d.signal) for d in days])
    fields = ["date", "symbol", "oracle_rank", "long_probability", "long_auc"]
    if legacy:
        pool = pd.read_parquet(history.old.PANEL, columns=fields)
        prices = benchmark = history.old.market()
        source = history.old.DOC / "daily.csv"
    else:
        pool = pd.read_parquet(cap.source.prior.RANKS, columns=[*fields, "long_auc_available_date"])
        bars = pd.read_parquet(BARS)
        bars["date"] = pd.to_datetime(bars.date)
        bars = bars[bars.is_filled.eq(0)]
        prices, _ = inputs.src.price_panel(bars, dates, sorted(bars.symbol.unique()))
        benchmark = market.prices
        source = base.REGIMES
    x = breadth(pool, prices, dates, load_security_discontinuities())
    health = pd.read_csv(source, index_col=0, parse_dates=True, usecols=[("date" if legacy else "trade_date"), "fast3"])
    if not health.index.equals(dates):
        raise ValueError("Regime dates differ")
    x["fast3"] = health.fast3
    x["reliability_up"] = x.fast3.diff().gt(1e-12)
    spy = pd.Series(benchmark.close[:, benchmark.cols["SPY"]], index=benchmark.dates)
    x["spy"] = spy.reindex(dates)
    if x.spy.isna().any():
        raise ValueError("Missing SPY")
    x["market_up"] = x.spy.diff().gt(0)
    x["majority"] = x.share.gt(0.5)
    for d, s in zip(days, x.itertuples(), strict=True):
        if pd.Timestamp(d.day) <= s.Index:
            raise ValueError("Non-causal decision")
        d.flags = (s.market_up, s.reliability_up, s.majority)
    return x


def qualifies(rule, streak, flags):
    if rule in "VAB":
        return streak >= "VAB".index(rule) + 1
    if rule in "CDE":
        return streak > 0 and flags["CDE".index(rule)]
    raise ValueError("Unknown confirmation")


@dataclass
class Gate:
    previous: int = 0
    cut: int = 0
    remaining: int = 0

    def advance(self, rule, level, streak, flags):
        if level not in range(4) or rule not in ARMS:
            raise ValueError("Invalid rule or risk level")
        before = self.previous
        self.previous = level
        if rule == "N":
            return "normal"
        if rule == "R" or level > before:
            self.cut = level
            self.remaining = 0
            return "risk"
        if level < before and self.cut and not self.remaining:
            self.remaining = WAIT
        if not self.remaining:
            return "hold"
        if rule == "I" or qualifies(rule, streak, flags):
            self.cut = self.remaining = 0
            return "confirmed"
        self.remaining -= 1
        if self.remaining == 0:
            self.cut = level
            return "expired"
        return "wait"


def run(days, guides, arm, bp, legacy, trace, *, immediate_month=None):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not legacy:
        book.mixed.observe(book, days[0].spy_open, {})
    gate = Gate()
    nav, daily, decisions = [book.nav], [], []
    total = adjusted = 0.0
    proposed = reduced = streak = confirmed = expired = waiting = 0
    for d, weights in zip(days, guides, strict=True):
        level = base.portfolio_level(nav)
        streak = streak + 1 if len(nav) > 1 and nav[-1] > nav[-2] else 0
        mode = "I" if immediate_month and str(d.day).startswith(immediate_month) else arm
        status = gate.advance(mode, level, streak, d.flags)
        confirmed += status == "confirmed"
        expired += status == "expired"
        waiting += status == "wait"
        factor = 1.0 - gate.cut * 0.25
        targets = {}
        if trace:
            info = {
                "signal": str(pd.Timestamp(d.signal).date()),
                "level": level,
                "cut": gate.cut,
                "status": status,
                "streak": streak,
                "multiplier": factor,
                "mixed": book.mixed.factor,
            }
        for s, w in weights.items():
            total += w
            adjusted += factor * w
            proposed += 1
            reduced += int(factor < 1)
            targets[s] = w * (factor * book.mixed.factor)
            if trace:
                decisions.append({**info, "entry": str(d.day), "symbol": s, "base": w, "target": targets[s]})
        if not legacy:
            targets = {s: w for s, w in targets.items() if cap.qualified_open(d, s)}
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing holding price")
        bought = book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        nav.append(book.nav)
        if trace:
            daily.append(
                {**info, "date": str(d.day), "nav": book.nav, "positions": len(book.held), "bought": len(bought)}
            )
    row = {
        "arm": arm,
        "bp": bp,
        "start": str(days[0].day),
        "last": str(days[-1].day),
        "end": book.nav,
        "dd": book.dd,
        "exposure": book.exposure / book.bars,
        "buys": sum(o["reason"] == "OPEN" for o in book.orders),
        "fees": book.fees,
        "factor": adjusted / total if total else 1.0,
        "proposed": proposed,
        "reduced": reduced,
        "confirmed": confirmed,
        "expired": expired,
        "waiting": waiting,
    }
    return row, daily, decisions, book.orders
