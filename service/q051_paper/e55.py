"""E55. Four independent E49 signal books propose trades for one virtual account."""

import json
from datetime import date
from math import isfinite

import pandas as pd

from common.p4_signal_decay import evaluate as decay

from . import pilot, virtual_p2
from .e53 import ACTIVE, OFFSETS, PROTOCOL
from .pilot_journal import read_record


def decisions_for(guides):
    """Average current P2/P4 weights, retain the best rank, count each pilot once."""
    proposals = {}
    for number, guide in enumerate(guides, 1):
        if not guide:
            continue
        for t in guide["targets"]:
            symbol = t["symbol"]
            weight = t["weight"] * t["coeff"]["P2"] * guide["decay"][symbol]
            rank = guide["ranking"].index(symbol) + 1
            by_guide = proposals.setdefault(symbol, {})
            if number in by_guide or not 0 < weight <= 0.2000000001:
                raise ValueError("Vote E55 invalide")
            by_guide[number] = (weight, rank, t["close"])
    decisions = {}
    for symbol, votes in proposals.items():
        count = len(votes)
        base = sum(t[0] for t in votes.values()) / count
        factor = {4: 1.0, 3: 0.5}.get(count, 0.0)
        decisions[symbol] = {
            "pilots": list(votes),
            "votes": count,
            "rank": min(t[1] for t in votes.values()),
            "base": base,
            "factor": factor,
        }
    ranking = sorted(decisions, key=lambda s: (-decisions[s]["votes"], decisions[s]["rank"], s))
    targets = [
        {
            "symbol": s,
            "weight": d["base"] * d["factor"],
            "factor": d["factor"],
            "close": next(iter(proposals[s].values()))[2],
        }
        for s in ranking
        if (d := decisions[s])["factor"]
    ]
    return decisions, targets, ranking


def evaluate(folder, day, source, prior, index, conn, sessions, prices, high):
    inputs = source["inputs"]
    if inputs["batch"] != ACTIVE or inputs["protocol_sha256"] != PROTOCOL:
        raise ValueError("E55 attend une sélection E49")
    # Use only the sealed pre-allocation scores. Never inherit the shared pilot's positions.
    frozen = read_record(folder.parent / "p2-signals-v1" / f"{day}.json")
    p2 = frozen["data"]
    if (
        frozen["sha256"] != inputs["source_sha256"]
        or source["entry"] != p2["entry"]
        or any(
            p2["inputs"][k] != inputs[k] for k in ("batch", "protocol_sha256", "candidates", "ev_sha256", "p2_sha256")
        )
    ):
        raise ValueError("Source P2 E55 incompatible")
    candidates = json.loads(inputs["candidates"])
    symbols = [t["symbol"] for t in candidates]
    frame = pd.read_parquet(folder / "selection.parquet").set_index("symbol", drop=False)
    slate = frame.loc[symbols].reset_index(drop=True)
    scores = p2["p2_scores"]
    ev = p2["expected_value"]
    if (
        len(symbols) > 10
        or slate.symbol.duplicated().any()
        or set(scores) != set(ev)
        or set(scores) != set(symbols) - set(p2["excluded"])
        or not all(isfinite(x) for x in ev.values())
        or any(
            t["oracle_rank"] != r.oracle_rank or abs(t["long_probability"] - r.long_probability) > 1e-12
            for t, r in zip(candidates, slate.itertuples(), strict=True)
        )
    ):
        raise ValueError("Classement E55 incohérent")
    scored = slate[slate.symbol.isin(scores)].copy()
    scored["ev"] = scored.symbol.map(ev)
    scored = scored.sort_values(["ev", "oracle_rank", "symbol"], ascending=[False, True, True])
    scored["rank"] = range(1, len(scored) + 1)
    old = prior["guides"] if prior else [None] * 4
    if prior and (
        prior["inputs"]["batch"] != ACTIVE
        or any(bool(g) != (prior["index"] >= offset) for g, offset in zip(old, OFFSETS, strict=True))
    ):
        raise ValueError("Historique E55 incompatible")
    guides = []
    for previous, offset in zip(old, OFFSETS, strict=True):
        if index < offset:
            guides.append(None)
            continue
        book, i, history, _ = pilot.advance(conn, previous, sessions, prices, high)
        history = [[d, v] for d, v in history if d >= str(prices.dates[-252].date())]
        forecast = pilot.forecast(
            book, i, prices, date.fromisoformat(source["entry"]), scored, history, p2_scores=scores
        )
        virtual_p2.adjust(forecast, scores)
        memory, checks = decay(slate, previous["p4_history"] if previous else {}, i, day, ACTIVE)
        guides.append(
            {
                "index": i,
                "entry": source["entry"],
                "state": pilot.snapshot(book),
                "history": history,
                "activated": previous["activated"] if previous else source["entry"],
                "ranking": forecast["ranking"],
                "targets": forecast["targets"],
                "p4_history": memory,
                "decay": {s: t["p4_factor"] for s, t in checks.items()},
            }
        )
    decisions, targets, ranking = decisions_for(guides)
    return (
        decisions,
        targets,
        {
            "guides": guides,
            "ranking": ranking,
            "excluded": p2["excluded"],
            "p2_sha256": inputs["p2_sha256"],
            "ev_sha256": inputs["ev_sha256"],
        },
    )
