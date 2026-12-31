"""E61. Independent E49 pilots and five-minute accounts for every rule and launch date."""

from collections import defaultdict
from copy import copy
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e52_replay as e52
from scripts.research.us_e61_inputs import DOC, OUT, base, src
from scripts.research.us_e61_selection import ARMS


def spans(n, cut):
    yield "continuous", 0, n
    yield "reference", 0, cut
    yield "fresh", cut, n
    for i in range(1, 25):
        yield "offset", i, n
    for period, a, b in (("winter_spring", 0, cut), ("summer", cut, n)):
        for i in range(a, b - 40 + 1):
            yield period, i, i + 40


def prepare(market, arm, dates):
    with patch.object(e52, "OUT", OUT):
        days = e52.days_for(market, arm, dates[0], dates[-1])
    changes = {}
    for d in days:
        d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
        if not d.slate.allowed.all():
            changes[d.signal] = d.slate.set_index("symbol").p2_score.to_dict()
    return days, changes


def reset(days):
    # A fresh start resets the pilot, P4 memory, and holding-age indices.
    memory = {}
    result = []
    for j, d in enumerate(days):
        x = copy(d)
        x.j = j
        x.inputs = (d.day, j, *d.inputs[2:])
        memory, x.p4 = e52.evaluate(x.slate, memory, j, d.signal.date(), src.e49.BATCH)
        result.append(x)
    return result


def compare(rows):
    a = pd.DataFrame(rows)
    r = pd.read_csv(base.DOC / "runs.csv")
    r = r[(r.arm == "E49") & (r["mode"] == "single") & r.bp.isin([8, 18])]
    keys = ["period", "start", "last", "bp"]
    a = a[a.period.ne("offset")].copy()
    a["start"] = a.start.astype(str)
    a["last"] = a["last"].astype(str)
    merged = a.merge(r, on=keys, validate="1:1", how="left")
    for k in ("end", "dd", "exposure", "buys"):
        np.testing.assert_allclose(merged[k + "_x"], merged[k + "_y"], rtol=0, atol=1e-6)


def record(days, seq, arm, period, bp, offset):
    marks, orders = base.simulate(days, seq, base.TOTAL, bp)
    edges = np.cumsum([0] + [d.inputs[4] for d in days])
    row = {
        "arm": arm,
        "period": period,
        "start": days[0].day,
        "last": days[-1].day,
        "offset": offset,
        "bp": bp,
        "buys": sum(o["reason"] == "OPEN" for o in orders),
        **base.metrics(marks, edges, len(days)),
    }
    return row, orders, marks[edges[1:] - 1, 0]


def omissions(days, plans, orders):
    result = []
    for origin in ARMS:
        pnl = defaultdict(float)
        for t in orders[origin]:
            if "pnl" in t:
                pnl[t["symbol"]] += t["pnl"]
        exclude = sorted([s for s, v in pnl.items() if v > 0], key=lambda s: (-pnl[s], s))[:3]
        for arm, g in plans.items():
            seq = [{s: w for s, w in p.items() if s not in exclude} for p in g]
            for bp in (8, 18):
                marks, _ = base.simulate(days, seq, base.TOTAL, bp)
                result.append(
                    {"origin": origin, "excluded": " ".join(exclude), "arm": arm, "bp": bp, "end": marks[-1, 0]}
                )
    return result


def run_arm(arm, m, dates, cut, main_only):
    days, changes = prepare(m, arm, dates)
    rows, events, equity, targets = [], [], [], []
    cache = {}
    for period, first, last in spans(len(days), cut):
        if main_only and len(rows) >= 6:
            break
        if first not in cache:
            span = reset(days[first:last])
            guide = base.guides(span, changes)
            seq = [{s: w for s, (w, _) in g.items()} for g in guide]
            if first < 25 or first == cut:
                cache[first] = (span, seq)
        else:
            span, seq = cache[first]
        span, seq = span[: last - first], seq[: last - first]
        for bp in (8, 18) if period in ("continuous", "reference", "fresh") else (8,):
            row, orders, nav = record(span, seq, arm, period, bp, first)
            rows.append(row)
            if period == "continuous" and bp == 8:
                print(arm, round(row["end"]), row["buys"], flush=True)
                for d, proposal, v in zip(span, seq, nav, strict=True):
                    equity.append({"arm": arm, "date": d.day, "nav": v})
                    for s, w in proposal.items():
                        t = d.lookup[s]
                        targets.append(
                            {
                                "arm": arm,
                                "signal": d.signal.date(),
                                "entry": d.day,
                                "symbol": s,
                                "weight": w,
                                "new": t.new,
                                "score": t.long_probability,
                                "oracle_rank": t.oracle_rank,
                                "method": m.quality[str(d.day), s],
                            }
                        )
                events.extend(orders)
                main = seq
    if arm == "A":
        compare(rows)
    for name, data in (("runs", rows), ("equity", equity), ("proposals", targets), ("orders", events)):
        pd.DataFrame(data).assign(arm=arm).to_csv(OUT / f"{arm}_{name}.csv", index=False)
    print(arm, len(rows), "runs", flush=True)
    return days, main, events


def main(arms=ARMS, quick=False):
    base.verify_sources()
    with patch.object(e52, "OUT", OUT):
        m = e52.market()
    dates = pd.DatetimeIndex(pd.read_csv(DOC / "regimes.csv", parse_dates=["trade_date"]).trade_date)
    dates = dates.append(pd.DatetimeIndex([m.dates[m.dates.get_loc(dates[-1]) + 1]]))
    cut = dates.get_loc(pd.Timestamp(src.e49.END))
    if (len(dates) - 1, cut) != (198, 114):
        raise ValueError("Reference period")
    plans, orders = {}, {}
    for arm in arms:
        days, plans[arm], orders[arm] = run_arm(arm, m, dates, cut, quick)
    if len(arms) == len(ARMS):
        pd.DataFrame(omissions(days, plans, orders)).to_csv(DOC / "omissions.csv", index=False)


if __name__ == "__main__":
    import sys

    main(sys.argv[1:] if len(sys.argv) > 1 and "--quick" not in sys.argv else ARMS, "--quick" in sys.argv)
