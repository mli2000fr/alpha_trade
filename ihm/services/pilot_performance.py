"""Read the published virtual book. Do not mix in broker, replay or P5 values."""

import math
from datetime import date
from pathlib import Path

import pandas as pd

from common.virtual_portfolios import DEFAULT_CAPITAL, E74, E80, E83, E98, journal, pair_directory, settings
from service.q051_paper.pilot_journal import read_record

BASE = Path(__file__).resolve().parents[2] / "artifacts" / "q051_paper"
E28_REASONS = {
    "SCORED": "Correction classée",
    "PRICE_HISTORY": "Historique de prix insuffisant",
    "NO_CORRECTION": "Hors correction",
    "NO_CIK": "Identité SEC indisponible",
    "NO_CACHE": "Fichier SEC absent",
    "NO_FILING": "Aucun dépôt exploitable",
    "STALE": "Dépôt de plus de 130 jours",
    "INCOMPARABLE": "Rapports non comparables",
    "INCOMPLETE_SERIES": "Série trimestrielle incomplète",
}


def load_virtual_history(mode, capital):
    if mode in E98:
        return load_e98(capital)[mode]
    if mode in E83:
        return load_e83(capital)[mode]
    if mode in E74 or mode in E80:
        return _group(capital, E74 if mode in E74 else E80)[mode]
    return load_pilot_history(journal(BASE, mode, capital))


def load_e74(capital):
    return _group(capital, E74)


def load_e80(capital):
    return _group(capital, E80)


def load_e83(capital):
    return _prepared(_group(capital, E83), ("E87-B", "E96-C"))


def load_e98(capital):
    return _prepared(_group(capital, E98), E98)


def _prepared(books, modes):
    for mode in modes:
        frame, latest = books[mode]
        if latest and not latest["preparation"]:
            # Start comparison only after the cash-only preparation.
            start = latest["index"] - latest["local_index"]
            books[mode] = frame.loc[frame["index"] >= start].copy(), latest
    return books


def _group(capital, modes):
    folder = journal(BASE, next(iter(modes)), capital)
    paths = sorted(folder.glob("????-??-??.json"))
    records = {p: read_record(p) for p in paths}
    for record in records.values():
        row = record["data"]
        if row["inputs"]["capital"] != capital or set(row["books"]) != set(modes):
            raise ValueError("Groupe virtuel incomplet")
        for mode, book in row["books"].items():
            if book["inputs"]["mode"] != mode or any(book[k] != row[k] for k in ("day", "entry", "index")):
                raise ValueError("Séances virtuelles incompatibles")
    return {mode: _history(paths, records, mode) for mode in modes}


def load_b_history():
    return load_virtual_history("B", DEFAULT_CAPITAL)


def load_pilot_history(directory: Path = None):
    if directory is None:
        directory = journal(BASE, "T3", DEFAULT_CAPITAL)
    return _history(sorted(directory.glob("????-??-??.json")))


def load_e28(directory=None, *, capital=None, period=None):
    from service.q051_paper.e28 import LABELS

    if capital is None:
        capital = settings().capital
    paths = sorted((directory or BASE / pair_directory(capital)).glob("????-??-??.json"))
    if period:
        paths = [path for path in paths if path.stem <= str(period[1])]
    records = {path: read_record(path) for path in paths}
    pairs = {mode: _history(paths, records, mode) for mode in LABELS}
    decisions = []
    factors = {}
    avoided = sacrificed = 0.0
    closed = 0
    for record in records.values():
        data = record["data"]
        b, e = (data["books"][m] for m in LABELS)
        if data["inputs"]["capital"] != capital or any(
            x["day"] != data["day"] or x["index"] != data["index"] or x["entry"] != data["entry"] for x in (b, e)
        ):
            raise ValueError("Clôtures E28 incohérentes")
        for ref, target in zip(b["targets"], e["targets"], strict=True):
            s = target["symbol"]
            if s != ref["symbol"]:
                raise ValueError("Cibles E28 désynchronisées")
            factors[data["entry"], s] = target["factor"]
            if period and data["day"] < str(period[0]):
                continue
            decisions.append(
                {
                    "Signal": data["day"],
                    "Ouverture": data["entry"],
                    "Titre": s,
                    "Poids B29 (%)": 100 * ref["weight"],
                    "Poids E26 (%)": 100 * target["weight"],
                    "Taille conservée (%)": 100 * target["factor"],
                    "Rang relatif (%)": 100 * target["rank"] if target["rank"] is not None else None,
                    "Motif": E28_REASONS.get(target["reason"], target["reason"]),
                }
            )
        for t in b["transactions"]:
            if period and t["day"] <= str(period[0]):
                continue
            if t.get("pnl") is not None:
                delta = (factors.get((t["entry"], t["symbol"]), 1.0) - 1) * t["pnl"]
                avoided += max(delta, 0.0)
                sacrificed += max(-delta, 0.0)
                closed += 1
    latest = records[paths[-1]]["data"] if paths else {}
    return pairs, pd.DataFrame(decisions), latest, (closed, avoided, sacrificed)


def _history(paths, records=None, mode=None):
    rows = []
    transactions = []
    previous = None
    latest = None
    for path in paths:
        try:
            record = read_record(path) if records is None else records[path]
            row = record["data"]
            data = row if mode is None else row["books"][mode]
            day = date.fromisoformat(data["day"])
            index = data["index"]
            state = data["state"]
            nav, cash = float(state["nav"]), float(state["cash"])
            if (
                row["parent"] != previous
                or type(index) is not int
                or (index <= rows[-1]["index"] if rows else index != 0)
                or not math.isfinite(nav)
                or nav <= 0
                or not math.isfinite(cash)
                or not isinstance(state["held"], dict)
                or not isinstance(data["targets"], list)
            ):
                raise ValueError("État ou enchaînement invalide")
            rows.append(
                {
                    "day": day,
                    "index": index,
                    "nav": nav,
                    "cash": cash,
                    "positions": len(state["held"]),
                    "proposals": len(data["targets"]),
                }
            )
            transactions.extend(data.get("transactions", []))
            previous = record["sha256"]
            latest = data
        except (KeyError, ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"Journal du pilote incomplet ou incohérent au {path.stem}.") from exc
    frame = pd.DataFrame(rows)
    if rows:
        frame["return_pct"] = (frame.nav / frame.nav.iloc[0] - 1) * 100
        frame["dd_pct"] = (frame.nav / frame.nav.cummax() - 1) * 100
    frame.attrs["transactions"] = transactions
    if paths:
        frame.attrs["directory"] = paths[0].parent
    return frame, latest


def common_period(books):
    """Keep actual closing balances, rebase performance and drawdown at the first shared close."""
    days = set.intersection(*(set(frame.day) for frame, _ in books.values())) if books else set()
    if not days:
        return {}
    start, end = min(days), max(days)
    result = {}
    for mode, (frame, latest) in books.items():
        if frame.day.iloc[-1] != end:
            row = read_record(frame.attrs["directory"] / f"{end}.json")["data"]
            latest = row["books"][mode] if "books" in row else row
        visible = frame.loc[frame.day.isin(days)].copy().reset_index(drop=True)
        visible["index"] -= visible["index"].iloc[0]
        visible["return_pct"] = 100 * (visible.nav / visible.nav.iloc[0] - 1)
        visible["dd_pct"] = 100 * (visible.nav / visible.nav.cummax() - 1)
        visible.attrs["transactions"] = [
            t for t in frame.attrs.get("transactions", []) if str(start) < t["day"] <= str(end)
        ]
        result[mode] = visible, latest
    return result
