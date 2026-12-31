"""Prospective E110 validation of all 32 virtual books on one shared calendar."""

import hashlib
import logging
import math
from collections import defaultdict
from datetime import date

from common.q051_paper import ROOT
from common.virtual_portfolios import MIXED, MODES, TRACKED, journal, pair_directory

from . import e28, e110, e110_validation
from .pilot_journal import fingerprint, read_record

LOG = logging.getLogger(__name__)
MEMBERS = tuple(dict.fromkeys((*e110.MODES, *MODES.values(), *e28.LABELS, *TRACKED)))
MEMBERS_31 = tuple(m for m in MEMBERS if m != "E114-A")
LEGACY_MEMBERS = tuple(m for m in MEMBERS_31 if m != "E113")
EXTRA_RULES = (
    "e110",
    "e110_panel",
    "e110_validation",
    "virtual_b",
    "virtual_p2",
    "virtual_p3b",
    "e28",
    "e28_scores",
    "e33",
    "e37",
    "e42",
    "e53",
    "e55",
    "e56",
    "e113",
    "e114",
    "virtual_followups",
)


def enabled(cfg):
    return len(MEMBERS) == 32 and cfg.e28_enabled and set(MEMBERS) == {*cfg.enabled, *cfg.followups, *e28.LABELS}


def directory(base, capital):
    return base / f"e110-validation-v3-{round(capital * 100)}c"


def history_31(base, capital):
    return e110.load_history(base / f"e110-validation-v2-{round(capital * 100)}c", capital, MEMBERS_31)


def legacy_history(base, capital):
    folder = base / f"e110-validation-v1-{round(capital * 100)}c"
    return e110.load_history(folder, capital, LEGACY_MEMBERS)


def sources(base, capital):
    by_folder = defaultdict(list)
    for mode in MEMBERS:
        folder = base / pair_directory(capital) if mode in e28.LABELS else journal(base, mode, capital)
        by_folder[folder].append(mode)
    return by_folder


def history(base, capital):
    return e110.load_history(directory(base, capital), capital, MEMBERS)


def signature(root, group):
    return fingerprint(
        {
            "core": e110.signature(root, group),
            "members": MEMBERS,
            "protocol": e110_validation.PROTOCOL,
            "rules": {
                k: hashlib.sha256(
                    (ROOT / "service/q051_paper" / f"{k}.py").read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                for k in EXTRA_RULES
            },
        }
    )


def _book(record, mode):
    return record["books"][mode] if "books" in record else record


def _snapshot(chain, mode, previous, capital):
    current = chain[-1]
    account = _book(current, mode)
    nav = float(account["state"]["nav"])
    if not math.isfinite(nav) or nav <= 0:
        raise ValueError(f"Clôture invalide pour {mode}.")
    transactions = []
    fallback = []
    for record in chain:
        book = _book(record, mode)
        inputs = book["inputs"]
        if (
            book["day"] != record["day"]
            or book["index"] != record["index"]
            or book["entry"] != record["entry"]
            or (mode != "B" and (inputs["mode"] != mode or inputs["capital"] != capital))
        ):
            raise ValueError(f"Compte incompatible pour {mode}.")
        for t in book["transactions"]:
            if t["day"] > book["day"] or (previous and t["day"] <= previous["day"]):
                raise ValueError("Transaction hors période.")
            transactions.append(
                {k: t.get(k) for k in ("day", "symbol", "qty", "price", "reason", "pnl", "sleeve", "leg")}
            )
        parts = [s for s in book["sleeves"] if s] if mode == "E53" else [book]
        fallback.extend(s["date"] for part in parts for s in part["settlements"] if s["daily_fallback"])
    return {"nav": nav, "transactions": transactions, "fallback": fallback}


def observe(base, root, day, cfg):
    """Call after publication under the same lock. Never substitute data for an absent book."""
    if not enabled(cfg):
        return None
    from .pilot import publish

    date.fromisoformat(day)
    capital = cfg.capital
    folder = directory(base, capital)
    rows = history(base, capital)
    previous = rows[-1] if rows else None
    if previous and previous["sessions"] >= e110.MILESTONES[-1]:
        return previous
    groups = sources(base, capital)
    missing = [mode for path, modes in groups.items() if not (path / f"{day}.json").is_file() for mode in modes]
    if missing:
        LOG.warning("E110 · validation en attente le %s pour %s", day, ", ".join(missing))
        return None
    frozen = {path: read_record(path / f"{day}.json") for path in groups}
    seals = {path.name: r["sha256"] for path, r in frozen.items()}
    pilots = frozen[journal(base, "E87-B", capital)]
    anchor = pilots["data"]
    pair = frozen[journal(base, e110.REFERENCE, capital)]["data"]
    if pair["inputs"]["e83_sha256"] != pilots["sha256"] or pair["pilot_index"] != anchor["index"]:
        raise ValueError("Pilotes E110 non synchronisés.")
    stamp = signature(root, anchor)
    if previous:
        if stamp != previous["signature"]:
            raise ValueError("Version de stratégie modifiée pendant le suivi des 32 comptes.")
        if day == previous["day"] and seals == previous["sources"]:
            return previous
        if day <= previous["day"] or anchor["index"] <= previous["index"]:
            raise ValueError("Publication antérieure ou déjà figée.")
    batch = anchor["inputs"]["batch"]
    source = seals[journal(base, "P2-P4", capital).name]
    books = {}
    warm = pair["books"][e110.REFERENCE]["preparation"]
    corr = frozen[journal(base, "E113", capital)]["data"]
    variant = frozen[journal(base, "E114-A", capital)]["data"]
    for mode in ("E33", "E113"):
        if variant["inputs"][mode.lower() + "_sha256"] != frozen[journal(base, mode, capital)]["sha256"]:
            raise ValueError(f"Source incompatible pour E114-A et {mode}.")
    remaining = max(warm, corr["preparation"])
    if corr["preparation"] != max(0, 24 - corr["index"]):
        raise ValueError("Préparation E113 incohérente.")
    if warm < 0 or (previous and remaining > previous["remaining"]):
        raise ValueError("Préparation incohérente.")
    for path, modes in groups.items():
        current = frozen[path]["data"]
        info = current["inputs"]
        if current["entry"] != anchor["entry"] or info["batch"] != batch:
            raise ValueError(f"Sélection incompatible dans {path.name}.")
        if (modes[0] in TRACKED or modes[0] in e28.LABELS) and (
            info["source_sha256"] != source
            or current["run_id"] != anchor["run_id"]
            or info["capital"] != capital
            or current.get("selection_sha256", info.get("selection_sha256")) != anchor["inputs"]["selection_sha256"]
        ):
            raise ValueError(f"Source incompatible dans {path.name}.")
        chain = (
            e110.since(path, current, previous["day"], previous["sources"][path.name], capital)
            if previous
            else [current]
        )
        for mode in modes:
            if mode in e110.MODES and _book(current, mode)["preparation"] != warm:
                raise ValueError("Préparation E83 et E98 désynchronisée.")
            books[mode] = _snapshot(chain, mode, previous, capital)
    # A mixed account stores SPY closes with its equity. Only prior closes define the regime.
    spy = float(frozen[journal(base, MIXED, capital)]["data"]["state"]["mixed"]["closes"][-1][1])
    if not math.isfinite(spy) or spy <= 0:
        raise ValueError("Clôture SPY invalide.")
    quotes = {r["index"]: r["spy"] for r in rows}
    idx = anchor["index"]
    declining = quotes[idx - 1] / quotes[idx - 21] < 0.98 if idx - 1 in quotes and idx - 21 in quotes else None
    row = {
        "day": day,
        "version": 1,
        "index": idx,
        "remaining": remaining,
        "capital": capital,
        "batch": batch,
        "sources": seals,
        "parent": fingerprint(previous) if previous else None,
        "signature": stamp,
        "books": books,
        "spy": spy,
        "declining": declining,
    }
    active = [r for r in [*rows, row] if r["remaining"] == 0]
    row["sessions"] = max(0, len(active) - 1)
    if not previous:
        row["protocol"] = e110_validation.PROTOCOL.copy()
    if row["sessions"] in e110.MILESTONES:
        row["report"] = e110_validation.validation_report(active, MEMBERS)
    folder.mkdir(exist_ok=True)
    published = publish(folder / f"{day}.json", row)["data"]
    LOG.info("Validation E110 · 32 portefeuilles · %s · %d séances communes", day, row["sessions"])
    return published
