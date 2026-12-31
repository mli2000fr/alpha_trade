"""Prospective E53. Four fresh hybrid pilots, one atomic virtual journal, no orders."""

import json
from datetime import date
from hashlib import sha256

import numpy as np
import pandas as pd

from common.p4_signal_decay import evaluate
from common.virtual_portfolios import MIXED

from . import pilot, virtual_p2

ACTIVE = "model-factory-20261227104347-f84316"
PREVIOUS = "model-factory-20261213163023-2320eb"
PROTOCOL = "0be6c8496c98f494b9c7cddf9531dd7f2a7995713793c3018619565ad2d09c35"
OLD_PROTOCOL = "2209e5cbbd7c0bccf1a9f5e8a20a9e5605d0ded653e494b5e61964d8b4ad8a5d"
OFFSETS = (0, 5, 10, 15)


def hybrid_scores(engine, root, day, slate):
    old = root.parent.parent / PREVIOUS / "oracle_path"
    if root.parent.name != ACTIVE or sha256((root / "protocol.json").read_bytes()).hexdigest() != PROTOCOL:
        raise ValueError("E53 exige le protocole E49")
    if sha256((old / "protocol.json").read_bytes()).hexdigest() != OLD_PROTOCOL:
        raise ValueError("Protocole hybride E53 incompatible")
    ev = pilot.weights_file(old, PREVIOUS, day)
    weights = virtual_p2.resolve_model(old, day)
    candidates = slate[["symbol", "rank", "oracle_rank", "long_probability"]].copy()
    candidates["trade_date"] = pd.Timestamp(day)
    if candidates.empty:
        candidates["ev"] = np.nan
    else:
        candidates = pilot.rescore(engine, old, PREVIOUS, candidates, {}, None, return_inputs=True)
    scores = virtual_p2.predict(candidates, day, weights=weights)
    if ev != pilot.weights_file(old, PREVIOUS, day):
        raise ValueError("Espérance E53 modifiée")
    return candidates, scores, {"batch": PREVIOUS, "ev_sha256": ev, "p2_sha256": weights[1]}


def sleeve(conn, previous, sessions, prices, high, capital, day, entry, slate, scored, scores):
    old = previous["guide"] if previous else None
    guide, i, history, _ = pilot.advance(conn, old, sessions, prices, high)
    history = [[d, v] for d, v in history if d >= str(prices.dates[-252].date())]
    forecast = pilot.forecast(guide, i, prices, entry, scored, history, p2_scores=scores)
    virtual_p2.adjust(forecast, scores)
    memory, checks = evaluate(slate, old["p4_history"] if old else {}, i, day, ACTIVE)
    account, index, _, trace = pilot.advance(conn, previous, sessions, prices, high, simulation=MIXED, capital=capital)
    if index != i:
        raise ValueError("Pilote E53 décalé")
    from .virtual_followups import _targets

    return {
        "activated": previous["activated"] if previous else str(entry),
        "index": i,
        "entry": str(entry),
        "state": pilot.snapshot(account),
        "transactions": account.orders,
        "settlements": trace,
        "targets": _targets("E53", forecast["targets"], account, {}, checks),
        "guide": {
            "index": i,
            "entry": str(entry),
            "history": history,
            "state": pilot.snapshot(guide),
            "ranking": forecast["ranking"],
            "p4_history": memory,
            "targets": forecast["targets"],
        },
    }


def build(engine, root, folder, day, source, prior, sessions, dates, inputs):
    if inputs["batch"] != ACTIVE or source["inputs"]["protocol_sha256"] != PROTOCOL:
        raise ValueError("E53 attend une sélection E49")
    entry = date.fromisoformat(source["entry"])
    index = prior["index"] + len(sessions) if prior else 0
    old = prior["sleeves"] if prior else [None] * 4
    if prior and (
        prior["inputs"]["batch"] != ACTIVE
        or prior["model"]["batch"] != PREVIOUS
        or any(bool(part) != (prior["index"] >= offset) for part, offset in zip(old, OFFSETS, strict=True))
    ):
        raise ValueError("Historique E53 incompatible")
    frame = pd.read_parquet(folder / "selection.parquet")
    candidates = json.loads(source["inputs"]["candidates"])
    slate = frame.set_index("symbol", drop=False).loc[[t["symbol"] for t in candidates]].reset_index(drop=True)
    if (
        len(candidates) > 10
        or slate.symbol.duplicated().any()
        or any(
            t["oracle_rank"] != r.oracle_rank or abs(t["long_probability"] - r.long_probability) > 1e-12
            for t, r in zip(candidates, slate.itertuples(), strict=True)
        )
    ):
        raise ValueError("Sélection LONG E53 incohérente")
    slate["rank"] = [t["rank"] for t in candidates]
    names = {"SPY", *slate.symbol}
    for part in old:
        if part:
            for book in (part, part["guide"]):
                names.update(book["state"]["held"])
                names.update(t["symbol"] for t in book["targets"])
    labels = sorted(names)
    parts = []
    total = inputs["capital"]
    base, cents = divmod(round(total * 100), 4)
    state = {"nav": 0.0, "cash": 0.0, "held": {}}
    transactions, targets = [], []
    with engine.connect() as conn:
        bars = pilot.daily_bars(conn, labels, dates[0], day)
        daily = {
            k: bars.pivot(index="date", columns="symbol", values=k)
            .astype(float)
            .reindex(index=pd.DatetimeIndex(dates), columns=labels)
            for k in ("open", "low", "high", "close")
        }
        prices = pilot.Prices(daily)
        excluded = []
        for symbol in slate.symbol:
            returns = prices.ret[-60:, prices.cols[symbol]]
            if len(returns) != 60 or not np.isfinite(returns).all() or np.max(np.abs(returns)) > 0.45:
                excluded.append(symbol)
        scored, scores, model = hybrid_scores(engine, root, day, slate[~slate.symbol.isin(excluded)])
        for k, offset in enumerate(OFFSETS):
            capital = (base + int(k < cents)) / 100
            if index < offset:
                parts.append(None)
                state["nav"] += capital
                state["cash"] += capital
                continue
            part = sleeve(
                conn, old[k], sessions, prices, daily["high"].values, capital, day, entry, slate, scored, scores
            )
            parts.append(part)
            for key in ("nav", "cash"):
                state[key] += part["state"][key]
            for symbol, lot in part["state"]["held"].items():
                state["held"][f"P{k + 1} · {symbol}"] = lot
            transactions.extend(dict(t, sleeve=k + 1) for t in part["transactions"])
            targets.extend(dict(t, sleeve=k + 1) for t in part["targets"])
    return {
        "index": index,
        "model": model,
        "sleeves": parts,
        "state": state,
        "targets": targets,
        "transactions": transactions,
        "excluded": excluded,
        "decisions": scores,
        "expected_value": dict(zip(scored.symbol, scored.ev, strict=True)),
    }
