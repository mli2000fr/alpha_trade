"""E69. Partial sizing until two simultaneous confirmations, in offline accounts."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e68_confirmations as prior
from scripts.research.us_e68_confirmations import WAIT, base, cap

DOC = Path("doc/backtesting/us_e69_reprise_20261228")
OUT = Path("artifacts/research/us_e69_reprise/20261228-v1")
WINDOWS = (3, 5, 10, 20)
HYBRIDS = ("A", *(f"S{h}" for h in WINDOWS), "M")
REFERENCES = tuple("NRIBC")
ARMS = REFERENCES + HYBRIDS


def indicators(spy):
    if (
        not spy.index.is_monotonic_increasing
        or not spy.index.is_unique
        or not np.isfinite(spy).all()
        or (spy <= 0).any()
    ):
        raise ValueError("Invalid benchmark")
    out = pd.DataFrame({"spy": spy, "A": spy.diff().gt(0)})
    for h in WINDOWS:
        t = np.arange(h) - (h - 1) / 2.0
        slope = spy.rolling(h, min_periods=h).apply(lambda x, t=t: float(t @ (x - x[0]) / (t @ t)), raw=True)
        out[f"slope{h}"] = slope
        out[f"S{h}"] = slope.gt(1e-12)
    out["M"] = out["slope20"].notna() & out[[f"S{h}" for h in WINDOWS]].sum(axis=1).ge(3)
    return out


def attach(days, selection):
    x = pd.read_csv(prior.DOC / "signals.csv", parse_dates=["signal"])
    x = x[x.selection == selection].set_index("signal")
    dates = pd.DatetimeIndex([pd.Timestamp(d.signal) for d in days])
    if not x.index.equals(dates) or any(pd.Timestamp(d.day) <= date for d, date in zip(days, dates, strict=True)):
        raise ValueError("Invalid signal calendar")
    info = indicators(x.spy)
    if not info.A.equals(x.market_up):
        raise ValueError("SPY returns differ from E68")
    for d, flags in zip(days, info[list(HYBRIDS)].to_dict("records"), strict=True):
        d.trends = flags
        d.flags = (flags["A"], False, False)
    return info


def votes(arm, streak, trends):
    return int(streak >= 3) + int(streak > 0 and trends[arm])


@dataclass
class Hybrid:
    previous: int = 0
    defense: int = 0
    remaining: int = 0

    def advance(self, arm, level, streak, trends):
        if level not in range(4) or arm not in (*HYBRIDS, "C"):
            raise ValueError("Unknown combination or risk")
        before = self.previous
        self.previous = level
        if level > before:
            self.defense = level
            self.remaining = 0
            return "risk", level
        if level < before and self.defense and not self.remaining:
            self.remaining = WAIT
        if not self.remaining:
            return "hold", self.defense
        # The sensitivity control uses the original E68-C rule this month.
        n = 2 * int(streak > 0 and trends["A"]) if arm == "C" else votes(arm, streak, trends)
        if n == 2:
            self.defense = self.remaining = 0
            return "confirmed", 0
        self.remaining -= 1
        if self.remaining == 0:
            self.defense = level
            return ("partial_expired", 1) if n == 1 else ("expired", level)
        if n == 1:
            return "partial", 1
        return "wait", self.defense


def run(days, guides, arm, bp, legacy, trace, *, control_month=None):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not legacy:
        book.mixed.observe(book, days[0].spy_open, {})
    gate = prior.Gate() if arm in REFERENCES else Hybrid()
    partial = 0
    nav, daily, decisions = [book.nav], [], []
    total = adjusted = 0.0
    proposed = reduced = streak = confirmed = expired = waiting = 0
    for d, weights in zip(days, guides, strict=True):
        level = base.portfolio_level(nav)
        streak = streak + 1 if len(nav) > 1 and nav[-1] > nav[-2] else 0
        if arm in REFERENCES:
            status = gate.advance(arm, level, streak, d.flags)
            cut = gate.cut
        else:
            mode = "C" if control_month and str(d.day).startswith(control_month) else arm
            status, cut = gate.advance(mode, level, streak, d.trends)
        partial += status.startswith("partial")
        confirmed += status == "confirmed"
        expired += status.endswith("expired")
        waiting += status == "wait"
        factor = 1.0 - cut * 0.25
        targets = {}
        if trace:
            info = {
                "signal": str(pd.Timestamp(d.signal).date()),
                "level": level,
                "cut": cut,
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
        "partial": partial,
    }
    return row, daily, decisions, book.orders
