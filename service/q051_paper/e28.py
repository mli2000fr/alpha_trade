"""Prospective E28 pair. One atomic, non-tradable publication after a sealed step 10."""

import hashlib
import json
import logging
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from common.virtual_portfolios import MIXED, journal, pair_directory, settings

from . import e28_scores
from .pilot_journal import read_record

LOG = logging.getLogger(__name__)
LABELS = {"E28-B29": "E28 · B29 témoin", "E28-E26": "E28 · E26 cinq indicateurs"}


def enabled():
    return settings().e28_enabled is True


def selection(folder, capital):
    report_bytes = (folder / "selection.json").read_bytes()
    r = json.loads(report_bytes)
    file = folder / "selection.parquet"
    if (
        r["status"] != "COMPLETED"
        or r["stage"] != "predict"
        or r["run_id"] != folder.name
        or hashlib.sha256(report_bytes).hexdigest() != json.loads((folder / "seal.json").read_bytes())["report_sha256"]
        or hashlib.sha256(file.read_bytes()).hexdigest() != r["selection_sha256"]
    ):
        raise ValueError("Sélection non scellée")
    day = date.fromisoformat(r["trade_date"])
    src = read_record(journal(folder.parent, "P2-P4", capital) / f"{day}.json")
    data = src["data"]
    inputs = data["inputs"]
    if (
        inputs["mode"] != "P2-P4"
        or inputs["batch"] != r["batch_id"]
        or inputs["protocol_sha256"] != r["protocol_sha256"]
    ):
        raise ValueError("Source P2-P4 incompatible")
    ranked = pd.read_parquet(file)
    if ranked.symbol.duplicated().any() or not pd.to_datetime(ranked.date).dt.date.eq(day).all():
        raise ValueError("Population Oracle incohérente")
    if "selected_before_pilot" in ranked:
        # A retry cannot combine the old P2-P4 book with a different LONG slate.
        original = (
            ranked.loc[ranked.selected_before_pilot, ["date", "symbol", "b_rank", "long_probability", "oracle_rank"]]
            .rename(columns={"date": "trade_date", "b_rank": "rank"})
            .sort_values("rank")
        )
        if original.to_json(orient="records", double_precision=15) != inputs["candidates"]:
            raise ValueError("Classement B29 incompatible avec la sélection")
    names = ranked.loc[ranked.oracle_rank.le(r["policy"]["oracle_top_n"]) & ranked.long_probability.notna(), "symbol"]
    targets = [t["symbol"] for t in data["targets"]]
    if len(set(targets)) != len(targets) or not set(targets) <= set(names):
        raise ValueError("Cibles B29 hors population")
    return day, sorted(names), src, r["selection_sha256"]


def propose(source, book, decisions, mode):
    result = []
    for target in source["targets"]:
        s = target["symbol"]
        a = decisions[s]
        size = a["factor"] if mode == "E28-E26" else 1.0
        weight = float(target["weight"]) * book.mixed.factor
        if not 0 < weight <= 0.20 + 1e-10 or size not in (0.25, 0.75, 1.0):
            raise ValueError("Poids E28 incohérent")
        result.append(
            {
                "symbol": s,
                "weight": weight * size,
                "base_weight": weight,
                "factor": size,
                "close": target["close"],
                "rank": a.get("rank"),
                "reason": a["reason"],
            }
        )
    return result


def publish_pair(engine, folder, *, now=None):
    from . import pilot

    cfg = settings()
    if "P2-P4" not in cfg.enabled:
        raise ValueError("E28 requiert le suivi virtuel P2 brut + P4")
    day, names, source, selection_hash = selection(folder, cfg.capital)
    data = source["data"]
    base = folder.parent / pair_directory(cfg.capital)
    base.mkdir(exist_ok=True)
    path = base / f"{day}.json"
    latest = max(base.glob("????-??-??.json"), default=None)
    previous = read_record(latest) if latest else None
    prior = previous["data"] if previous else None
    if prior and prior["inputs"]["capital"] != cfg.capital:
        raise ValueError("Capital initial E28 incompatible avec le journal")
    inputs = {
        "batch": data["inputs"]["batch"],
        "source_sha256": source["sha256"],
        "capital": cfg.capital,
        "models": e28_scores.HEADS,
        "population": names,
    }
    if latest == path:
        if prior["inputs"] != inputs:
            raise ValueError("Autre sélection E28 déjà figée")
        return previous
    if latest and latest > path:
        raise ValueError("Retour dans le temps interdit")
    start = date.fromisoformat(prior["day"]) if prior else day
    calendar = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [
        s
        for s in calendar.sessions(min(day - timedelta(days=140), start - timedelta(days=14)), day + timedelta(days=15))
        if s.is_open
    ]
    dates = [s.session_date for s in grid]
    i = dates.index(day)
    entry = grid[i + 1]

    def guard():
        stamp = now or datetime.now(UTC)
        if str(entry.session_date) != data["entry"] or not grid[i].close_at_utc < stamp < entry.open_at_utc:
            raise ValueError("E28 exige une décision entre la clôture et la prochaine ouverture")
        return stamp.isoformat()

    guard()
    symbols = set(names) | {"SPY"}
    if prior:
        for mode in LABELS:
            last = prior["books"][mode]
            symbols.update(last["state"]["held"])
            symbols.update(t["symbol"] for t in last["targets"])
    labels = sorted(symbols)
    books = {}
    with engine.connect() as conn:
        bars = pilot.daily_bars(conn, labels, dates[0], day)
        daily = {
            k: bars.pivot(index="date", columns="symbol", values=k)
            .astype(float)
            .reindex(index=pd.DatetimeIndex(dates[: i + 1]), columns=labels)
            for k in ("open", "low", "high", "close")
        }
        prices = pilot.Prices(daily)
        sessions = grid[dates.index(start) + 1 : i + 1]
        for mode in LABELS:
            last = prior["books"][mode] if prior else None
            book, index, _, trace = pilot.advance(
                conn, last, sessions, prices, daily["high"].values, simulation=MIXED, capital=cfg.capital
            )
            books[mode] = (book, index, trace)
    decisions = e28_scores.evaluate(day, names, prices, bars)
    records = {}
    for mode, (book, index, trace) in books.items():
        records[mode] = {
            "day": str(day),
            "entry": data["entry"],
            "index": index,
            "inputs": {**inputs, "mode": mode},
            "state": pilot.snapshot(book),
            "transactions": book.orders,
            "settlements": trace,
            "targets": propose(data, book, decisions, mode),
        }
    if len({v["index"] for v in records.values()}) != 1:
        raise ValueError("Désynchronisation E28")
    row = {
        "version": 1,
        "day": str(day),
        "entry": data["entry"],
        "index": index,
        "parent": previous["sha256"] if previous else None,
        "inputs": inputs,
        "run_id": folder.name,
        "selection_sha256": selection_hash,
        "decisions": decisions,
        "books": records,
        "frozen_at": guard(),
    }
    return pilot.publish(path, row)


def observe(engine, folder):
    if enabled():
        record = publish_pair(engine, folder)
        LOG.info(
            "E28 virtuel %s · %d cibles communes · aucun ordre",
            record["data"]["day"],
            len(record["data"]["books"]["E28-B29"]["targets"]),
        )
