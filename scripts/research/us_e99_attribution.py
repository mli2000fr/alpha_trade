"""Reprice every subset of the six E98-B exceptions on the main path, always in date order."""

from math import comb, fsum

import numpy as np
import pandas as pd

from scripts.research.us_e99_replay import e


def shapley(ends, n):
    if n < 1 or len(ends) != 1 << n or not np.isfinite(ends).all():
        raise ValueError("Incomplete simulation grid")
    values = []
    for i in range(n):
        bit = 1 << i
        values.append(
            fsum((ends[s | bit] - ends[s]) / (n * comb(n - 1, s.bit_count())) for s in range(1 << n) if not s & bit)
        )
    np.testing.assert_allclose(fsum(values), ends[-1] - ends[0], rtol=0, atol=1e-7)
    return values


def subsets(m, raw, r, daily, orders):
    paths = [e.e62.replay.reset(raw[a][20:]) for a in e.SOLO]
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    crossings = set()
    trials = []
    effects = []
    with e.e62.audit_settlement(m, crossings):
        for bp in e.engine.FEES:
            x = r[(r.offset == 20) & (r.bp == bp)]
            exceptions = x[x.A != x.B].sort_values("entry")
            if len(exceptions) != 6 or not exceptions.entry.is_unique:
                raise ValueError("Unexpected exception calendar")
            buys = orders[(orders.offset == 20) & (orders.bp == bp) & (orders.reason == "OPEN")]
            qty = buys.set_index(["arm", "day", "symbol"], verify_integrity=True).qty
            dates = exceptions.entry.tolist()
            bits = {d: 1 << i for i, d in enumerate(dates)}
            plans = {
                arm: {
                    day: dict(zip(s.symbol, s[arm], strict=True)) for day, s in x.sort_values("rank").groupby("entry")
                }
                for arm in "AB"
            }
            ends = []
            for mask in range(1 << len(dates)):
                targets = [plans["A" if mask & bits.get(str(d.day), 0) else "B"].get(str(d.day), {}) for d in days]
                data = {k: [] for k in e.engine.FILES}
                e.engine.simulate(days, targets, "B", bp, "launch", 20, data)
                out = data["accounts"][0]
                ends.append(out["end"])
                trials.append(
                    {
                        "bp": bp,
                        "mask": mask,
                        "exceptions": " ".join(d for d in dates if mask & bits[d]),
                        "end": out["end"],
                        "dd": out["dd"],
                        "buys": out["buys"],
                    }
                )
                if mask in [0, (1 << len(dates)) - 1]:
                    ref = daily[(daily.offset == 20) & (daily.bp == bp) & (daily.arm == ("A" if mask else "B"))]
                    actual = pd.DataFrame(data["daily"])
                    np.testing.assert_array_equal(actual.date, ref.date)
                    np.testing.assert_allclose(actual.nav, ref.nav, atol=1.0e-6, rtol=0)
            for row, value in zip(exceptions.itertuples(), shapley(ends, len(dates)), strict=True):
                bit = bits[row.entry]
                effects.append(
                    {
                        "bp": bp,
                        "entry": row.entry,
                        "signal": row.signal,
                        "symbol": row.symbol,
                        "votes": row.votes,
                        "qty_A": qty.get(("A", row.entry, row.symbol), 0),
                        "qty_B": qty.get(("B", row.entry, row.symbol), 0),
                        "alone": ends[bit] - ends[0],
                        "last": ends[-1] - ends[(len(ends) - 1) ^ bit],
                        "contribution": value,
                    }
                )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(trials), pd.DataFrame(effects)
