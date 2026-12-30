"""E83. Compare five independent whole-share sleeves with three shared books."""

import json
from contextlib import nullcontext
from copy import copy
from functools import partial
from math import fsum
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e82_replay as e82
from scripts.research.us_e82_selection import SOLO, digest

engine = e82.runner.engine
e62 = engine.e62
DOC = Path("doc/backtesting/us_e83_pilotes_20261229")
REF = {"E82-A": "A", "E82-B": "B"}
CAPITAL = engine.TOTAL / len(SOLO)


def ranks(values):
    """Fraction of peers beaten, splitting ties. Last axis contains the pilots."""
    x = np.asarray(values, dtype=float)
    if x.shape[-1] != len(SOLO) or not np.isfinite(x).all():
        raise ValueError("Invalid pilot panel")
    delta = x[..., :, None] - x[..., None, :]
    return 0.5 + np.sign(delta).sum(axis=-1) / 8


def voices(history):
    """history contains only returns marked as of the signal close."""
    equal = np.full(5, 0.2)
    recent = trend = equal
    if len(history) >= 5:
        r = np.asarray(history[-60:])
        rank = ranks(r)
        rates = [rank[-n:].mean(axis=0) for n in (5, 10, 20, 60)]
        trend = equal + 0.1 * (np.mean(rates, axis=0) + 0.5 * (rates[0] - rates[-1]) - 0.5)
        if len(r) >= 20:
            recent = 0.1 + 0.2 * ranks((1 + r[-20:]).prod(axis=0))
    return {"B": equal, "C": recent, "D": trend}


def combine(today, weights):
    """Score by total support. Size by the weighted mean among proponents."""
    if (
        len(today) != 5
        or len(weights) != 5
        or abs(sum(weights) - 1) > 1e-10
        or not all(0.099999 <= w <= 0.300001 for w in weights)
    ):
        raise ValueError("Invalid allocation")
    support = {}
    for plan, voice in zip(today, weights, strict=True):
        for s, w in plan.items():
            if not np.isfinite(w) or w < 0:
                raise ValueError("Invalid request")
            support.setdefault(s, []).append((voice, w))
    scores = {s: fsum(v * w for v, w in votes) for s, votes in support.items()}
    ordered = sorted(scores, key=lambda s: (-scores[s], s))[:5]
    return {s: scores[s] / fsum(v for v, _ in support[s]) for s in ordered}


def merged(group):
    # All pilots see the same tape. Use the same execution open as the proposing pilot.
    day = copy(group[0])
    px = day.inputs[2].copy()
    for other in group:
        if other.day != day.day or other.tape is not day.tape or day.j != other.j:
            raise ValueError("Misaligned days")
        for symbol in other.lookup:
            px[symbol] = other.inputs[2][symbol]
    day.inputs = (*day.inputs[:2], px, *day.inputs[3:])
    return day


def aggregate(books):
    equity = np.sum([b.last_equity for b in books], axis=0)
    equity[-1] -= sum(b.last_interest for b in books)
    gross = np.sum([b.last_gross for b in books], axis=0)
    if abs(equity[-1] - sum(b.nav for b in books)) > 1e-6 or np.min(equity) <= 0:
        raise ValueError("Sleeve reconciliation")
    return {
        "low": equity.min(),
        "high": equity.max(),
        "intraday": (equity / np.maximum.accumulate(equity) - 1).min(),
        "bars": len(equity),
        "exposed": (gross / equity).sum(),
    }


def split(paths, plans, bp, period, offset, storage, exclude=()):
    books = [engine.Book("account", engine.CFG, CAPITAL, bp / 10000, 0.065) for _ in SOLO]
    for book, path in zip(books, paths, strict=True):
        book.mixed.observe(book, path[0].spy_open, {})
    meta = {"arm": "A", "period": period, "bp": bp, "offset": offset}
    rows, history = [], []
    pooled = {a: [] for a in "BCD"}
    for i, group in enumerate(zip(*paths, strict=True)):
        d = group[0]
        stamp = {"signal": str(d.signal.date()), "entry": str(d.day)}
        if not exclude:
            for a, vec in voices(history).items():
                pooled[a].append(combine([p[i] for p in plans], vec))
                storage["voices"].append(
                    dict(**dict(meta, arm=a), **stamp, observations=i, **dict(zip(SOLO, vec, strict=True)))
                )
        prior = np.array([b.nav for b in books])
        previous = sorted(set().union(*(b.held for b in books)))
        fees = sum(b.fees for b in books)
        buys = 0
        for leg, book, day, plan in zip(SOLO, books, group, plans, strict=True):
            if set(book.held) - day.tape.keys():
                raise ValueError((leg, d.day, set(book.held) - day.tape.keys()))
            targets = {s: w * book.mixed.factor for s, w in plan[i].items() if s not in exclude}
            storage["plans"].extend(dict(**meta, leg=leg, **stamp, symbol=s, target=w) for s, w in targets.items())
            buys += len(book.settle(*day.inputs, targets))
            book.mixed.observe(book, day.spy, {s: day.tape[s][-1, 2] for s in book.held})
        nav = np.array([b.nav for b in books])
        history.append(nav / prior - 1)
        storage["sleeves"].append(dict(**meta, **stamp, **dict(zip(SOLO, nav, strict=True))))
        held = sorted(set().union(*(b.held for b in books)))
        rows.append(
            dict(
                **meta,
                date=stamp["entry"],
                signal=stamp["signal"],
                prior=prior.sum(),
                nav=nav.sum(),
                cash=sum(b.cash for b in books),
                previous=" ".join(previous),
                held=" ".join(held),
                positions=len(held),
                lots=sum(len(b.held) for b in books),
                buys=buys,
                fees=sum(b.fees for b in books) - fees,
                **aggregate(books),
            )
        )
    orders = [dict(**meta, leg=leg, **o) for leg, b in zip(SOLO, books, strict=True) for o in b.orders]
    storage["orders"].extend(orders)
    storage["daily"].extend(rows)
    storage["accounts"].append(dict(**meta, **engine.metrics(rows, engine.TOTAL), excluded=" ".join(exclude)))
    if period == "continuous":
        for label, start, sub in (("reference", 0, rows[:114]), ("ongoing", 114, rows[114:])):
            storage["accounts"].append(
                dict(**dict(meta, period=label, offset=start), **engine.metrics(sub, sub[0]["prior"]), excluded="")
            )
    return orders, pooled


def generate(m, dates, cut):
    raw = {a: e62.replay.prepare(m, a, dates)[0] for a in (*SOLO, *REF.values())}
    for period, first, last in [
        ("continuous", 0, 198),
        ("fresh", cut, 198),
        *(("window", i, i + 40) for i in engine.STARTS),
    ]:
        days = {a: e62.replay.reset(path[first:last]) for a, path in raw.items()}
        plans = {}
        for arm, path in days.items():
            with e82.documented_move() if arm == "R85" else nullcontext():
                plans[arm] = engine.proposals(path)
        yield period, first, days, plans


def verify(control):
    expected = pd.read_csv(e82.DOC / "daily.csv")
    keys = ["arm", "period", "offset", "bp", "date"]
    cols = ["prior", "nav", "cash", "buys", "fees", "low", "high", "intraday", "exposed", "held"]

    def index(df):
        return df.fillna({"held": ""}).set_index(keys, verify_integrity=True).sort_index()[cols]

    keep = expected.arm.isin([*SOLO, *REF.values()]) & expected.period.isin(["continuous", "fresh", "window"])
    pd.testing.assert_frame_equal(index(pd.DataFrame(control)), index(expected[keep]), rtol=0, atol=1e-6)


def replay(m, dates, cut):
    storage = {f: [] for f in (*engine.FILES, "voices", "sleeves")}
    control = []
    for period, offset, days, plans in generate(m, dates, cut):
        print(period, offset, flush=True)
        paths = [days[a] for a in SOLO]
        guides = [plans[a] for a in SOLO]
        joined = [merged(group) for group in zip(*paths, strict=True)]
        for bp in engine.FEES:
            check = {f: [] for f in engine.FILES}
            for arm in SOLO:
                engine.simulate(days[arm], plans[arm], arm, bp, period, offset, check)
            control.extend(check["daily"])
            orders, pooled = split(paths, guides, bp, period, offset, storage)
            trades = {"A": orders}
            for arm in (*REF, *pooled):
                path, plan = (days[REF[arm]], plans[REF[arm]]) if arm in REF else (joined, pooled[arm])
                start = len(storage["daily"])
                trades[arm] = engine.simulate(path, plan, arm, bp, period, offset, storage)
                if arm in REF:
                    control.extend(dict(r, arm=REF[arm]) for r in storage["daily"][start:])
            if period == "continuous":
                if bp == 8:
                    best = {a: engine.most_profitable(o) for a, o in trades.items()}
                for label in ("omit_common", "omit_own"):
                    for arm in trades:
                        excluded = best[arm if label == "omit_own" else "E82-B"]
                        if arm == "A":
                            split(paths, guides, bp, label, 0, storage, excluded)
                        else:
                            path, plan = (days[REF[arm]], plans[REF[arm]]) if arm in REF else (joined, pooled[arm])
                            engine.simulate(path, plan, arm, bp, label, 0, storage, excluded)
    verify(control)
    return storage, len(control)


def main():
    source = e82.DOC / "manifest.json"
    hashes = json.loads(source.read_bytes())["sha256"]
    for path, sha in hashes.items():
        if digest(Path(path)) != sha:
            raise ValueError(path)
    crossings = set()
    with (
        threadpool_limits(limits=1),
        patch.multiple(e62, OUT=e82.OUT, DOC=e82.OUT),
        patch.object(e62.replay, "OUT", e82.OUT),
        patch.object(e62.replay.e52, "days_for", partial(e82.runner.with_missing_opens, e62.replay.e52.days_for)),
    ):
        m, dates, cut = e62.market()
        e82.verified_zd(m.prices)
        with e62.audit_settlement(m, crossings):
            storage, matched = replay(m, dates, cut)
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    files = [
        source,
        DOC / "protocole.md",
        Path("scripts/research/us_e83_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
        Path("scripts/research/us_e54_consensus.py"),
    ]
    for name, data in storage.items():
        frame = pd.DataFrame(data)
        if name == "daily":
            frame["lots"] = frame.lots.fillna(frame.positions).astype(int)
        path = DOC / f"{name}.csv"
        frame.to_csv(path, index=False)
        files.append(path)
    meta = {"matched": matched, "crossings": sorted(crossings), "sha256": {p.as_posix(): digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
