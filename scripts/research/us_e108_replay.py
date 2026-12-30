"""E108. Size early replacement purchases from pre-selection histories only."""

import json
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e107_replay as prior
from scripts.research.us_e107_replay import e, engine, history, old

DOC = Path("doc/backtesting/us_e108_reapparition_20261230")
ARMS = tuple("ABCDU")
COUNTS = [f"p{i}" for i in range(10)]
ID = ["offset", "bp", "entry", "signal", "symbol", "rank"]


def read(name, folder=DOC):
    return prior.read(name, folder)


def factors(counts):
    """Most recent observation first. Missing values may only precede the launch."""
    if len(counts) != 10 or not 1 <= counts[0] <= 5:
        raise ValueError("Invalid shortlist history")
    known = []
    for j, x in enumerate(counts):
        if pd.isna(x):
            continue
        if j != len(known) or x not in range(6):
            raise ValueError("Incomplete shortlists")
        known.append(int(x))
    last = next((k for k in range(1, len(known)) if known[k]), None)
    ready = len(known) >= 7
    back = ready and last in range(3, 7)
    rising = back and known[0] > known[last]
    seen = sum(x > 0 for x in known)
    return {
        "observed": len(known),
        "present": seen,
        "gap": last - 1 if last else None,
        "prior_count": known[last] if last else None,
        "back": back,
        "stronger": rising,
        "size_A": 1.0,
        "size_B": 1.0 if not ready or back else 0.75,
        "size_C": 1.0 if len(known) < 10 or seen >= 5 else 0.875 if seen >= 3 else 0.75,
        "size_D": 1.0 if not ready or rising else 0.875 if back else 0.75,
        "size_U": 0.75 if ready else 1.0,
    }


def features(req, signals):
    v = read("votes", history.VOTES)
    selections = read("selections", history.SHORT)
    frame = history.history(req.copy(), signals, v, selections)
    frozen = read("requests", history.DOC)
    cols = ID + COUNTS + ["votes", "A"]
    pd.testing.assert_frame_equal(frame[cols], frozen[cols], check_exact=True)
    metrics = pd.DataFrame([factors(x) for x in frame[COUNTS].itertuples(index=False, name=None)])
    frame["U"] = frame.A
    return frame.join(metrics)


class SizedBook(prior.SelectiveBook):
    def __init__(self, *args, strategy, decisions, **kwargs):
        # All E107 replacement candidates remain eligible. Only sizing varies.
        super().__init__(*args, mode="A", **kwargs)
        self.strategy = strategy
        self.decisions = decisions

    def settle(self, day, i, prices, tape, n, dividends, targets):
        first = len(self.log)
        start = len(self.attempts)
        scaled = {}

        def sized():
            # Iterated by E107 after opening exits and mixed adjustments, one order at a time.
            for symbol, weight in targets.items():
                if self.pending and len(self.held) + len(self.pending) == self.config.positions:
                    factor = self.decisions[str(day), symbol]["size_" + self.strategy]
                    scaled[symbol] = factor
                    yield symbol, weight * factor
                else:
                    yield symbol, weight

        bought = super().settle(day, i, prices, tape, n, dividends, SimpleNamespace(items=sized))
        for row in self.log[first:]:
            row["arm"] = self.strategy
        for item in self.attempts[start:]:
            symbol = item["symbol"]
            factor = scaled[symbol]
            item.update(factor=factor, base_target=targets[symbol], adjusted=targets[symbol] * factor)
        if set(bought).intersection(scaled) != {a["symbol"] for a in self.attempts[start:] if a["filled"]}:
            raise ValueError("Scaled ordinary purchase")
        return bought


def replay(m, raw, signals, req, *, omit=frozenset(), exclude=frozenset()):
    simulate = e.engine.simulate
    log, locks, ledger, attempts = [], [], [], []
    support = {}
    decisions = {}
    for row in req.itertuples():
        k = row.offset, row.bp
        key = row.entry, row.symbol
        support.setdefault(k, {})[key] = row.votes, row.growing
        decisions.setdefault(k, {})[key] = {"size_" + arm: getattr(row, "size_" + arm) for arm in ARMS}

    def follower(days, plans, arm, bp, period, offset, data):
        kw = {"prices": m.prices, "log": log, "meta": {"bp": bp, "offset": offset, "arm": arm}}
        factory = partial(
            SizedBook,
            strategy=arm,
            support=support[offset, bp],
            decisions=decisions[offset, bp],
            locks=locks,
            ledger=ledger,
            attempts=attempts,
            **kw,
        )
        if omit or exclude:
            plans = [
                {s: w for s, w in plan.items() if s not in exclude and (str(d.day), s) not in omit}
                for d, plan in zip(days, plans, strict=True)
            ]
        with patch.object(e.engine, "Book", factory):
            return simulate(days, plans, arm, bp, period, offset, data)

    with patch.object(engine, "ARMS", ARMS), patch.object(e.engine, "simulate", follower):
        data = engine.replay(m, raw, signals, req)
    return {**data, "reviews": log, "locks": locks, "ledger": ledger, "attempts": attempts}


def verify(data):
    for name in ("daily", "orders", "plans", "accounts", "reviews", "attempts", "locks", "ledger"):
        actual = pd.DataFrame(data[name])
        ref = read(name, prior.DOC)
        ref = ref[ref.arm == "A"]

        def control(x):
            out = x[x.arm.eq("A")].reset_index(drop=True)
            for column in ("held", "previous", "excluded", "symbols", "replacement", "released", "timing"):
                if column in out:
                    out[column] = out[column].astype("string").fillna("")
            return out

        pd.testing.assert_frame_equal(control(actual)[ref.columns], control(ref), rtol=0, atol=1e-7)
    return int(pd.DataFrame(data["daily"]).arm.eq("A").sum())


def main():
    manifests = [prior.DOC / "manifest.json", history.DOC / "manifest.json"]
    files = [
        *manifests,
        Path("scripts/research/us_e107_replay.py"),
        Path("scripts/research/us_e100_replay.py"),
        DOC / "protocole.md",
        Path("scripts/research/us_e108_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = read("requests", prior.DOC)
    req = features(req, signals)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = replay(m, raw, signals, req)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "requests": req}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
