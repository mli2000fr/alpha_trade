"""Prospective E110 observation. Consume sealed virtual books only, never predict or place orders."""

import hashlib
import logging
import math
from collections import Counter
from datetime import date
from statistics import mean, stdev

from common.q051_paper import ROOT
from common.virtual_portfolios import journal, settings
from service.q051_paper.pilot_journal import fingerprint, read_record

LOG = logging.getLogger(__name__)
REFERENCE = "E98-B"
MODES = (REFERENCE, "E105-B", "E96-C", "E87-B")
MILESTONES = (60, 120)
FEE = 0.0008
RULES = (
    "service/q051_paper/e83.py",
    "service/q051_paper/e96.py",
    "service/q051_paper/e98.py",
    "service/q051_paper/e80.py",
    "service/q051_paper/e74.py",
    "service/q051_paper/pilot.py",
    "backtesting/winner_pilot_book.py",
    "backtesting/winner_mixed.py",
)


def directory(base, capital):
    return base / f"e110-observation-v1-{round(capital * 100)}c"


def signature(root, group):
    # Both annual model sets are already declared in the sealed batch. A scheduled
    # year change under the same manifests is distinct from changing a strategy.
    files = ("protocol.json", "directional/manifest.json", "expected_value/manifest.json", "p2/manifest.json")
    return fingerprint(
        {
            "batch": group["inputs"]["batch"],
            "model": group["model"],
            "rules": {k: hashlib.sha256((ROOT / k).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for k in RULES},
            "manifests": {k: hashlib.sha256((root / k).read_bytes()).hexdigest() for k in files},
            "fee": FEE,
            "reference": REFERENCE,
            "modes": MODES,
            "thresholds": MILESTONES,
        }
    )


def history(base, capital):
    return load_history(directory(base, capital), capital, MODES)


def load_history(folder, capital, modes):
    rows = []
    previous = None
    for path in sorted(folder.glob("????-??-??.json")):
        record = read_record(path)
        row = record["data"]
        if (
            row["parent"] != previous
            or row["capital"] != capital
            or set(row["books"]) != set(modes)
            or (rows and row["signature"] != rows[0]["signature"])
        ):
            raise ValueError("Historique E110 incohérent.")
        rows.append(row)
        previous = record["sha256"]
    return rows


def _metrics(active, mode):
    start = active[0]["day"]
    values = [row["books"][mode]["nav"] for row in active]
    peak = values[0]
    dd = 0.0
    for value in values:
        peak = max(peak, value)
        dd = min(dd, value / peak - 1)
    fills = [t for row in active[1:] for t in row["books"][mode]["transactions"] if t["day"] > start]
    # Separate executions by several sleeves can concern the same symbol at one open.
    buys = Counter()
    for t in fills:
        if t["reason"] == "OPEN":
            buys[t["day"], t["symbol"]] += t["qty"]
    fees = sum(t["price"] * t["qty"] * FEE for t in fills)
    closed = [t["pnl"] for t in fills if t.get("pnl") is not None]
    gains = sorted((v for v in closed if v > 0), reverse=True)
    daily = []
    declining = []
    for i, row in enumerate(active[1:], 1):
        if row["index"] != active[i - 1]["index"] + 1:
            continue
        change = values[i] / values[i - 1] - 1
        daily.append(change)
        if row.get("declining") is True:
            declining.append(change)
    vol = stdev(daily) if len(daily) > 1 else 0
    stats = {
        "start": values[0],
        "end": values[-1],
        "gain": values[-1] - values[0],
        "return_pct": 100 * (values[-1] / values[0] - 1),
        "dd_pct": dd * 100,
        "fees": fees,
        "buys": len(buys),
        "fills": len(fills),
        "closed": len(closed),
        "win_pct": 100 * len(gains) / len(closed) if closed else None,
        "daily_count": len(daily),
        "sharpe": math.sqrt(252) * mean(daily) / vol if vol else None,
        "down_count": len(declining),
        "down_pct": 100 * (math.prod(1 + r for r in declining) - 1) if declining else None,
        "winners": len(gains),
        "top3_pct": 100 * sum(gains[:3]) / sum(gains) if gains else None,
        "fallback_days": len({d for row in active[1:] for d in row["books"][mode]["fallback"] if d > start}),
    }
    return stats, buys


def report(active, modes=MODES):
    """The first shared, prepared close establishes the baseline, not a daily return."""
    results = {}
    ref, base = _metrics(active, REFERENCE)
    for mode in modes:
        stats, orders = _metrics(active, mode)
        results[mode] = {
            **stats,
            "gap_pct": stats["return_pct"] - ref["return_pct"],
            "fee_gap": stats["fees"] - ref["fees"],
            "different_entries": len(orders.keys() ^ base.keys()),
            "different_qty": sum(orders[k] != base[k] for k in orders.keys() & base.keys()),
        }
    return {
        "start": active[0]["day"],
        "end": active[-1]["day"],
        "sessions": len(active) - 1,
        "unpublished": active[-1]["index"] - active[0]["index"] - (len(active) - 1),
        "results": results,
    }


def _since(base, mode, current, previous, capital):
    """Include actual fills from intermediate publications even if the other group was late."""
    if not previous:
        return [current]
    expected = previous["e98" if mode == REFERENCE else "e83"]
    return since(journal(base, mode, capital), current, previous["day"], expected, capital)


def since(folder, current, last_day, expected, capital):
    """Verify every intervening link, including journals of the legacy B witness."""
    records = [current]
    if current["parent"] != expected:
        paths = sorted(p for p in folder.glob("????-??-??.json") if last_day < p.stem < current["day"])
        for path in reversed(paths):
            entry = read_record(path)
            data = entry["data"]
            if (
                entry["sha256"] != records[0]["parent"]
                or data["inputs"].get("capital", capital) != capital
                or data["inputs"]["batch"] != current["inputs"]["batch"]
            ):
                raise ValueError("Publication intermédiaire incompatible.")
            records.insert(0, data)
        if records[0]["parent"] != expected:
            raise ValueError("Rupture du journal source E110.")
    return records


def build(base, a, b, previous, capital, signature_id):
    x, y = a["data"], b["data"]
    day = x["day"]
    date.fromisoformat(day)
    if (
        y["day"] != day
        or y["inputs"]["e83_sha256"] != a["sha256"]
        or x["index"] != y["pilot_index"]
        or x["entry"] != y["entry"]
        or x["run_id"] != y["run_id"]
        or x["inputs"]["capital"] != capital
        or any(x["inputs"][k] != y["inputs"][k] for k in ("capital", "batch", "source_sha256", "selection_sha256"))
    ):
        raise ValueError("Les quatre comptes ne partagent pas la même sélection.")
    if previous:
        if signature_id != previous["signature"]:
            raise ValueError("Règles ou modèles modifiés. Suivi E110 suspendu.")
        if day <= previous["day"] or x["index"] <= previous["index"]:
            raise ValueError("Chronologie E110 incohérente.")
    books = {}
    warm = y["books"][REFERENCE]["preparation"]
    if warm < 0 or (previous and previous["remaining"] < warm):
        raise ValueError("Préparation E110 incohérente.")
    sources = {"E83": _since(base, "E87-B", x, previous, capital), "E98": _since(base, REFERENCE, y, previous, capital)}
    for mode in MODES:
        source = sources["E98" if mode in (REFERENCE, "E105-B") else "E83"]
        parent = source[-1]
        book = parent["books"][mode]
        nav = float(book["state"]["nav"])
        if (
            not math.isfinite(nav)
            or nav <= 0
            or book["day"] != day
            or book["inputs"]["mode"] != mode
            or book["inputs"]["capital"] != capital
            or book["preparation"] != warm
            or book["index"] != parent["index"]
        ):
            raise ValueError(f"Clôture invalide pour {mode}.")
        transactions = []
        for t in (t for rec in source for t in rec["books"][mode]["transactions"]):
            if t["day"] > day or (previous and t["day"] <= previous["day"]):
                raise ValueError("Transaction hors période.")
            transactions.append({k: t.get(k) for k in ("day", "symbol", "qty", "price", "reason", "pnl")})
        books[mode] = {
            "nav": nav,
            "transactions": transactions,
            "fallback": [s["date"] for rec in source for s in rec["books"][mode]["settlements"] if s["daily_fallback"]],
        }
    return {
        "day": day,
        "version": 1,
        "signature": signature_id,
        "capital": capital,
        "batch": x["inputs"]["batch"],
        "index": x["index"],
        "remaining": warm,
        "books": books,
        "parent": fingerprint(previous) if previous else None,
        "e83": a["sha256"],
        "e98": b["sha256"],
    }


def observe(base, root, day, cfg):
    """Under the publication lock. Replaying a day never rewrites an existing record."""
    from .pilot import publish

    if not set(MODES).issubset(cfg.followups):
        return None
    capital = cfg.capital
    folder = directory(base, capital)
    records = history(base, capital)
    if records and records[-1]["sessions"] >= MILESTONES[-1]:
        return records[-1]
    a, b = (read_record(journal(base, m, capital) / f"{day}.json") for m in ("E87-B", REFERENCE))
    stamp = signature(root, a["data"])
    if records and day == records[-1]["day"]:
        old = records[-1]
        if (old["signature"], old["e83"], old["e98"]) != (stamp, a["sha256"], b["sha256"]):
            raise ValueError("La clôture E110 publiée est différente.")
        return old
    row = build(base, a, b, records[-1] if records else None, capital, stamp)
    active = [r for r in [*records, row] if r["remaining"] == 0]
    row["sessions"] = max(0, len(active) - 1)
    if row["sessions"] in MILESTONES:
        row["report"] = report(active)
    folder.mkdir(exist_ok=True)
    published = publish(folder / f"{day}.json", row)["data"]
    LOG.info("E110 · %s · %d séances communes · préparation restante %d", day, row["sessions"], row["remaining"])
    return published


def initialize():
    """Seal only the latest shared close, using the same protocol as step 10."""
    from common.q051_paper import settings as policy

    from . import e110_panel
    from .virtual_reset import BASE, exclusive

    with exclusive(BASE):
        cfg = settings()
        config = policy()
        if not e110_panel.enabled(cfg):
            raise ValueError("La validation E110 exige les 30 portefeuilles actifs.")
        folders = e110_panel.sources(BASE, cfg.capital)
        day = max((p.stem for folder in folders for p in folder.glob("????-??-??.json")), default="")
        if not day or not all((folder / f"{day}.json").is_file() for folder in folders):
            raise ValueError("La dernière clôture est incomplète.")
        root = ROOT / config["artifacts_dir"] / config["model_batch_id"] / "oracle_path"
        row = e110_panel.observe(BASE, root, day, cfg)
        if row:
            print(row["day"], row["remaining"], row["sessions"], {m: v["nav"] for m, v in row["books"].items()})


if __name__ == "__main__":
    initialize()
