"""E60. One independent five-slot daily book for each pre-open ranking."""

import json
from functools import cache

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book
from scripts.research.us_e1_inputs import CFG
from scripts.research.us_e60_regimes import DOC, FEE, MODES, OUT, market


def split(book, s, ratio):
    if ratio == 1 or s not in book.held:
        return
    if ratio <= 0 or int(ratio) != ratio:
        raise ValueError("Non-integer split")
    lot = book.held[s]
    for k in ("qty", "trimmed"):
        if k in lot:
            lot[k] *= int(ratio)
    for k in ("stop", "price"):
        lot[k] /= ratio
    if s in book.mixed.pending:
        book.mixed.pending[s] *= int(ratio)


def run():
    data = json.loads((OUT / "plans.json").read_bytes())
    dates = pd.to_datetime(data["dates"])
    prices = market()
    indices = prices.dates.get_indexer(dates) + 1
    if not (np.diff(indices) == 1).all() or indices.min() < 1:
        raise ValueError("Signal calendar")
    executions = prices.dates[indices]
    spy = prices.close[:, prices.cols["SPY"]]
    jumps = set()

    @cache
    def bar(i, s):
        j = prices.cols[s]
        o, low, c = prices.open[i, j], prices.low[i, j], prices.close[i, j]
        gap = o * prices.split[i, j] / prices.close[i - 1, j] - 1
        if not np.isfinite([o, low, c, gap]).all() or min(o, low, c) <= 0 or low > min(o, c) + 1e-6:
            raise ValueError(f"Unqualified bar {prices.dates[i]} {s} {o, low, c}")
        return np.array([[o, low, c]]), gap, prices.split[i, j]

    curves, rows, receipts = {}, [], []
    sensitivity = []

    def simulate(mode, bp, period="full", offset=0, *, start=0, exclude=(), extra=False):
        book = Book("account", CFG, 100000, bp / 10000, 0.065)
        ids = np.arange(len(indices)) if period == "full" else np.flatnonzero(executions.year == period)
        ids = ids[start:]
        book.mixed.observe(book, spy[indices[ids[0]] - 1], {})
        nav = [book.nav]
        changed = swaps = 0
        for t in ids:
            i = indices[t]
            regime = data["regimes"][(t - offset) % len(indices)]
            plans = data["plans"][t][regime]
            if mode in ("fixed50", "fixed75"):
                fixed = "degraded" if mode == "fixed50" else "inverted"
                names = data["plans"][t][fixed]["gradual"]
            else:
                names = plans[mode]
            if len(set(names)) != len(names) or len(names) != len(plans["usual"]):
                raise ValueError("Daily quota")
            changed += int(names != plans["usual"])
            swaps += len(set(names) - set(plans["usual"]))
            names = [s for s in names if s not in exclude]
            tape = {}
            for s in set(names) | set(book.held):
                tape[s], gap, ratio = bar(i, s)
                if abs(gap) > 0.45 or ratio != 1:
                    jumps.add((str(executions[t].date()), s, float(gap), float(ratio), s in book.held))
                split(book, s, ratio)
            px = {s: float(tape[s][0, 0]) for s in names}
            book.settle(executions[t].date(), int(t), px, tape, 1, [], dict.fromkeys(names, 0.2 * book.mixed.factor))
            book.mixed.observe(book, spy[i], {s: tape[s][0, 2] for s in book.held})
            nav.append(book.nav)
        curve = pd.Series(nav, index=[dates[ids[0]], *executions[ids]])
        if extra:
            sensitivity.append(
                {
                    "mode": mode,
                    "bp": bp,
                    "start": start,
                    "date": executions[ids[0]].date(),
                    "excluded": " ".join(exclude),
                    "end": book.nav,
                    "dd": (curve / curve.cummax() - 1).min(),
                }
            )
            return
        main = period == "full" and offset == 0
        if main:
            curves[f"{mode}_{bp}"] = curve
            receipts.extend({**o, "mode": mode, "bp": bp} for o in book.orders)
        rows.append(
            {
                "period": period,
                "mode": mode,
                "bp": bp,
                "offset": offset,
                "end": book.nav,
                "dd": (curve / curve.cummax() - 1).min(),
                "exposure": book.exposure / book.bars,
                "stress": curve["2025-04-08"] / curve["2024-11-27"] - 1 if main else None,
                "buys": sum(o["reason"] == "OPEN" for o in book.orders),
                "changed": changed,
                "replacements": swaps,
                "open": len(book.held),
            }
        )

    for mode in (*MODES, "always_oracle", "always_reverse"):
        for bp in FEE:
            simulate(mode, bp)
        for year in sorted(set(executions.year)):
            simulate(mode, 8, period=year)
        print(mode, flush=True)
    for mode in MODES[1:]:
        for offset in range(40, 1190, 40):
            simulate(mode, 8, offset=offset)
        print("controls", mode, flush=True)
    receipts_frame = pd.DataFrame(receipts)
    omitted = receipts_frame.query('mode=="gradual" and bp==8').groupby("symbol").pnl.sum().nlargest(3).index.tolist()
    for mode in ("usual", "gradual", "fixed50", "fixed75"):
        for start in range(25):
            simulate(mode, 8, start=start, extra=True)
        simulate(mode, 18, extra=True)
        for bp in FEE:
            simulate(mode, bp, extra=True, exclude=omitted)
    pd.DataFrame(sensitivity).to_csv(DOC / "sensitivity.csv", index=False)
    pd.DataFrame(rows).to_csv(DOC / "accounts.csv", index=False)
    pd.DataFrame(curves).to_csv(DOC / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    pd.DataFrame(sorted(jumps), columns=["date", "symbol", "gap", "ratio", "held"]).to_csv(
        DOC / "jumps.csv", index=False
    )


if __name__ == "__main__":
    run()
