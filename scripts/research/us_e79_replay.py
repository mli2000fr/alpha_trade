"""E79. Replay the E62 selection controls, including inherited and cold-start books."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_pilot_book import Book
from scripts.research.us_e53_replay import CFG, TOTAL
from scripts.research.us_e79_selection import ARMS, DOC, OUT, STARTS, e62, inputs, panel

FILES = ("accounts", "daily", "orders", "plans")
FEES = (8, 18)


def provenance():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Selection inputs changed")
    files = [
        OUT / "inputs.json",
        DOC / "estimates.csv",
        DOC / "selections.csv",
        DOC / "scores.csv",
        Path(__file__).resolve().relative_to(Path.cwd()),
        *(OUT / f"{a}.parquet" for a in ARMS),
    ]
    return {f.as_posix(): panel.old.digest(f) for f in files}


def proposals(days):
    changes = {d.signal: d.slate.set_index("symbol").p2_score.to_dict() for d in days if not d.slate.allowed.all()}
    plans = e62.replay.base.guides(days, changes)
    return [{s: w for s, (w, _) in p.items()} for p in plans]


def metrics(rows, initial):
    peak = initial
    dd = 0.0
    for r in rows:
        dd = min(dd, r["low"] / peak - 1, r["intraday"])
        peak = max(peak, r["high"])
    return {
        "start": rows[0]["date"],
        "last": rows[-1]["date"],
        "sessions": len(rows),
        "initial": initial,
        "end": rows[-1]["nav"],
        "ret": rows[-1]["nav"] / initial - 1,
        "dd": dd,
        "exposure": sum(r["exposed"] for r in rows) / sum(r["bars"] for r in rows),
        "fees": sum(r["fees"] for r in rows),
        "buys": sum(r["buys"] for r in rows),
        "max_positions": max(r["positions"] for r in rows),
    }


def most_profitable(orders):
    pnl = {}
    for o in orders:
        if "pnl" in o:
            pnl[o["symbol"]] = pnl.get(o["symbol"], 0.0) + o["pnl"]
    best = sorted((s for s, v in pnl.items() if v > 0), key=lambda s: (-pnl[s], s))
    if len(best) < 3:
        raise ValueError("Insufficient control winners")
    return best[:3]


def simulate(days, plans, arm, bp, period, offset, storage, exclude=()):
    book = Book("account", CFG, TOTAL, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    meta = {"arm": arm, "bp": bp, "period": period, "offset": offset}
    start = offset if period == "fork" else 0
    rows = []
    for i, (d, plan) in enumerate(zip(days, plans, strict=True)):
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing position mark")
        if i == start:
            initial = book.nav
            book.orders.clear()
        before = book.fees
        prior = book.nav
        count = len(book.orders)
        held = " ".join(sorted(book.held))
        targets = {s: w * book.mixed.factor for s, w in plan.items() if s not in exclude}
        if i >= start:
            for s, w in targets.items():
                storage["plans"].append(dict(**meta, signal=str(d.signal.date()), entry=str(d.day), symbol=s, target=w))
        bought = book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        if i < start:
            continue
        equity = book.last_equity.copy()
        equity[-1] -= book.last_interest
        if abs(equity[-1] - book.nav) > 1e-6 or len(book.held) > 5:
            raise ValueError("Invalid NAV")
        positions = len(book.held) + sum(
            o["reason"] in ("STOP", "STOP_GAP") and (o["minute"] > 0 or o["entry"] == str(d.day))
            for o in book.orders[count:]
        )
        if positions > 5:
            raise ValueError("More than five opening positions")
        rows.append(
            dict(
                **meta,
                date=str(d.day),
                signal=str(d.signal.date()),
                prior=prior,
                nav=book.nav,
                cash=book.cash,
                previous=held,
                held=" ".join(sorted(book.held)),
                positions=len(book.held),
                buys=len(bought),
                fees=book.fees - before,
                low=equity.min(),
                high=equity.max(),
                intraday=(equity / np.maximum.accumulate(equity) - 1).min(),
                bars=len(equity),
                exposed=(book.last_gross / equity).sum(),
            )
        )
    storage["daily"].extend(rows)
    storage["orders"].extend(dict(**meta, **o) for o in book.orders)
    storage["accounts"].append(dict(**meta, **metrics(rows, initial), excluded=" ".join(exclude)))
    if period == "continuous":
        for period2, sub, first in (("reference", rows[:114], 0), ("ongoing", rows[114:], 114)):
            storage["accounts"].append(
                dict(**dict(meta, period=period2, offset=first), **metrics(sub, sub[0]["prior"]), excluded="")
            )
    return book.orders


def job(arm, omit):
    storage = {f: [] for f in FILES}
    with threadpool_limits(limits=1):
        m, dates, cut = e62.market()
        with patch.object(e62.replay, "OUT", OUT):
            days, _ = e62.replay.prepare(m, arm, dates)
            control, _ = e62.replay.prepare(m, "A", dates)
        crossings = set()
        with e62.audit_settlement(m, crossings):
            full = e62.replay.reset(days)
            plans = proposals(full)
            for bp in FEES:
                orders = simulate(full, plans, arm, bp, "continuous", 0, storage)
                if arm == "A":
                    omit[bp] = most_profitable(orders)
                simulate(full, plans, arm, bp, "omit", 0, storage, omit[bp])
            for period, first, last in [
                ("fork", cut, 198),
                ("fresh", cut, 198),
                *(("window", i, i + 40) for i in STARTS),
            ]:
                span = e62.replay.reset(control[:first] + days[first:] if period == "fork" else days[first:last])
                plans = proposals(span)
                for bp in FEES:
                    simulate(span, plans, arm, bp, period, first, storage)
        if crossings:
            raise ValueError(f"Unqualified moves {crossings}")
    rows = pd.DataFrame(storage["accounts"])
    if arm in ("A", "F"):
        archive = pd.read_csv(e62.DOC / "accounts.csv")
        subset = archive[(archive.arm == arm) & archive.period.isin(["continuous", "fresh", "reference"])]

        def match(x):
            return x.set_index(["period", "bp"], verify_integrity=True).sort_index()[["end", "dd", "exposure", "buys"]]

        pd.testing.assert_frame_equal(match(rows[rows.period.isin(subset.period)]), match(subset), rtol=0, atol=1e-6)
    for name, data in storage.items():
        pd.DataFrame(data).to_csv(OUT / f"{arm}_{name}.csv", index=False)
    print(arm, len(rows), rows[rows.period == "continuous"].end.round(2).tolist(), flush=True)
    return omit


def main():
    (OUT / "replay.json").write_text(json.dumps(provenance(), indent=2), encoding="utf-8")
    omit = job("A", {})
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(job, ARMS[1:], [omit] * (len(ARMS) - 1)))


if __name__ == "__main__":
    main()
