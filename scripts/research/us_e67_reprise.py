"""E67. Causal recovery states on the frozen E66 guides, offline only."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e66_allocation as base
from scripts.research import us_e66_history as history
from scripts.research.us_e66_allocation import cap, slope

DOC = Path("doc/backtesting/us_e67_reprise_20261228")
OUT = Path("artifacts/research/us_e67_reprise/20261228-v1")
ARMS = ("N", *(risk + rule for risk in "ED" for rule in "RABC"))
REFERENCES = {"N": "A", "ER": "E", "DR": "D"}
CANDIDATES = history.old.prev.CANDIDATES


@dataclass
class Recovery:
    previous: int = 0
    cut: int = 0
    recovering: bool = False

    def advance(self, level, rule):
        if level not in range(4) or rule not in ("R", "A", "B", "C"):
            raise ValueError("Invalid rule or risk level")
        if rule == "R" or level > self.previous:
            self.cut = level
            self.recovering = False
        else:
            if level < self.previous:
                self.recovering = True
            if self.recovering:
                self.cut = max(0, self.cut - 1) if rule == "B" else 0
                self.recovering = self.cut > 0
        self.previous = level
        return self.cut


def trajectories(data, dates):
    dates = pd.DatetimeIndex(dates)
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Unordered sessions")
    z = data[data.date.isin(dates) & data.oracle_rank.le(179) & data.long_probability.notna()].copy()
    if z.version.isna().any() or z.duplicated(["date", "symbol"]).any() or not z.long_probability.between(0, 1).all():
        raise ValueError("Invalid model data")
    z["i"] = dates.get_indexer(z.date)
    z = z.sort_values(["symbol", "i"]).reset_index(drop=True)
    windows = [np.full((len(z), 5), np.nan) for _ in range(2)]
    # Only the last five observations can be in a five-session window.
    by_symbol = z.groupby("symbol", sort=False)
    for lag in range(5):
        old = by_symbol[["i", "version", "oracle_rank", "long_probability"]].shift(lag)
        gap = z.i - old.i
        mask = gap.between(0, 4) & old.version.eq(z.version)
        rows = np.flatnonzero(mask)
        col = 4 - gap.iloc[rows].to_numpy(dtype=int)
        for window, key in zip(windows, ("oracle_rank", "long_probability"), strict=True):
            window[rows, col] = old[key].to_numpy()[rows]
    z["oracle_gain"] = -slope(windows[0], 5)
    z["prob_gain"] = slope(windows[1], 5)
    z.loc[z.i < 4, ["oracle_gain", "prob_gain"]] = np.nan
    return {k: {t.symbol: (t.oracle_gain, t.prob_gain) for t in g.itertuples()} for k, g in z.groupby("i")}


def attach(days, legacy):
    fields = ["date", "symbol", "oracle_rank", "long_probability"]
    if legacy:
        pool = pd.read_parquet(CANDIDATES, columns=[*fields, "version"])
    else:
        pool = pd.read_parquet(cap.source.prior.RANKS, columns=[*fields, "long_model_sha256"]).rename(
            columns={"long_model_sha256": "version"}
        )
    signals = trajectories(pool, [pd.Timestamp(d.signal) for d in days])
    for i, d in enumerate(days):
        d.changes = signals.get(i, {})


def early(rule, cut, gains):
    return rule == "C" and cut > 0 and all(np.isfinite(v) and v > 1e-12 for v in gains)


def run(days, guides, arm, bp, legacy, trace, *, baseline_dates=frozenset()):
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not legacy:
        book.mixed.observe(book, days[0].spy_open, {})
    state = Recovery()
    nav, daily, decisions = [book.nav], [], []
    total = adjusted = 0.0
    proposed = overrides = reduced = 0
    rule = arm[-1] if arm != "N" else "R"
    for d, weights in zip(days, guides, strict=True):
        level = base.portfolio_level(nav) if arm.startswith("E") else d.regime if arm.startswith("D") else 0
        cut = state.advance(level, rule)
        # Post-hoc sensitivity only. Keep the state alive even on baseline dates.
        use_baseline = d.day in baseline_dates
        if use_baseline:
            cut = level
        targets = {}
        for s, w in weights.items():
            gains = d.changes.get(s, (np.nan, np.nan))
            override = not use_baseline and early(rule, cut, gains)
            factor = 1.0 if override else 1.0 - cut * 0.25
            total += w
            adjusted += factor * w
            proposed += 1
            overrides += int(override)
            reduced += int(factor < 1)
            targets[s] = w * (factor * book.mixed.factor)
            if trace:
                decisions.append(
                    {
                        "signal": str(pd.Timestamp(d.signal).date()),
                        "entry": str(d.day),
                        "symbol": s,
                        "oracle_gain": gains[0],
                        "prob_gain": gains[1],
                        "level": level,
                        "cut": cut,
                        "override": override,
                        "base": w,
                        "multiplier": factor,
                        "mixed": book.mixed.factor,
                        "target": targets[s],
                    }
                )
        if not legacy:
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
                    "signal": str(pd.Timestamp(d.signal).date()),
                    "nav": book.nav,
                    "positions": len(book.held),
                    "bought": len(bought),
                    "level": level,
                    "cut": cut,
                }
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
        "overrides": overrides,
    }
    return row, daily, decisions, book.orders


def simulate(days, guides, selection, period, offset, storage):
    legacy = selection == "B29"
    main = legacy or period in ("continuous", "reference", "fresh")
    trace = legacy or period == "continuous"
    for arm in ARMS:
        for bp in (8, 18) if main else (8,):
            row, daily, proposals, orders = run(days, guides, arm, bp, legacy, trace)
            if main:
                row["constant"] = (
                    row["end"]
                    if row["factor"] == 1
                    else base.run(days, guides, "A", bp, historical=legacy, fixed=row["factor"])[0]["end"]
                )
            if legacy:
                nav = {d["date"]: d["nav"] for d in daily}
                row["stress"] = nav[history.LOW] / nav.get(history.HIGH, cap.TOTAL) - 1
                row["early"] = nav[history.MID] / nav.get(history.HIGH, cap.TOTAL) - 1
            storage["accounts"].append({"period": period, "offset": offset, **row})
            if trace:
                for name, part in (("equity", daily), ("decisions", proposals), ("orders", orders)):
                    storage[name].extend({**v, "period": period, "arm": arm, "bp": bp} for v in part)
