"""Reprice single decisions and count overlapping launches without pooling trade P&L."""

import pandas as pd

from scripts.research.us_e91_replay import e

PAIRS = ("CA", "CB", "DC")


def sensitivity(m, raw, daily, req, events):
    rows = []
    paths = [e.e62.replay.reset(raw[a][20:]) for a in e.SOLO]
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    crossings = set()
    with e.e62.audit_settlement(m, crossings):
        for bp in e.engine.FEES:
            r = req[(req.offset == 20) & (req.bp == bp)]
            by_day = dict(tuple(r.sort_values("rank").groupby("entry")))
            final = daily[(daily.offset == 20) & (daily.bp == bp)].groupby("arm").nav.last()
            for a, b in PAIRS:
                g = events[
                    (events.offset == 20)
                    & (events.bp == bp)
                    & (events.arm == a)
                    & (events.ref == b)
                    & (events.shares != 0)
                ]
                for omit in [None, *g.itertuples()]:
                    plans = []
                    n = 0
                    for day in days:
                        stamp = str(day.day)
                        slate = by_day.get(stamp)
                        target = {} if slate is None else dict(zip(slate.symbol, slate[a], strict=True))
                        if omit and stamp == omit.entry:
                            target[omit.symbol] = slate.loc[slate.symbol == omit.symbol, b].item()
                            n += 1
                        plans.append(target)
                    data = {k: [] for k in e.engine.FILES}
                    e.engine.simulate(days, plans, a, bp, "launch", 20, data)
                    end = data["accounts"][0]["end"]
                    if omit is None:
                        if abs(end - final[a]) > 1e-6:
                            raise ValueError("Unmatched control")
                    else:
                        if n != 1:
                            raise ValueError("Missing intervention")
                        rows.append(
                            {
                                "bp": bp,
                                "arm": a,
                                "ref": b,
                                "entry": omit.entry,
                                "symbol": omit.symbol,
                                "original_gap": final[a] - final[b],
                                "without": end,
                                "gap": end - final[b],
                                "effect": final[a] - end,
                            }
                        )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(rows)


def drop_date(frame, events):
    rows = []
    for bp in e.engine.FEES:
        f = frame[(frame.bp == bp) & (frame.sessions == 40)].pivot(index="offset", columns="arm", values="end")
        for a, b in PAIRS:
            g = events[
                (events.bp == bp)
                & (events.arm == a)
                & (events.ref == b)
                & (events.completed < 40)
                & (events.shares != 0)
            ]
            gap = f[a] - f[b]
            for date, block in g.groupby("entry"):
                left = gap.drop(block.offset.unique())
                rows.append(
                    {
                        "bp": bp,
                        "arm": a,
                        "ref": b,
                        "entry": date,
                        "excluded": len(gap) - len(left),
                        "wins": int((left > 0).sum()),
                        "ties": int((left == 0).sum()),
                        "losses": int((left < 0).sum()),
                        "mean": left.mean(),
                    }
                )
    return pd.DataFrame(rows)
