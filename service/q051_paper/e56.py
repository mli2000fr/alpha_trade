"""E56. Size E55's sealed proposals without running another set of pilots."""

from . import e55
from .pilot_journal import read_record


def agreement(row):
    guides = row["guides"]
    if len(guides) != 4 or any(
        bool(g) != (row["index"] >= offset) for g, offset in zip(guides, e55.OFFSETS, strict=True)
    ):
        raise ValueError("Pilotes E55 incohérents")
    decisions, targets, ranking = e55.decisions_for(guides)
    if decisions != row["decisions"] or ranking != row["ranking"]:
        raise ValueError("Votes E55 incohérents")
    value = sum(d["votes"] for d in decisions.values()) / (4 * len(decisions)) if all(guides) and decisions else None
    return value, targets


def scale(current, history):
    valid = [v for v in history[-5:] if v is not None]
    mean = sum(valid) / len(valid) if valid else None
    rising = current is not None and current >= 0.75 and len(valid) >= 2 and current > mean
    return {"current": current, "mean": mean, "count": len(valid), "multiplier": 1.0 if rising else 0.5}


def evaluate(base, row, dates):
    current, targets = agreement(row)
    history = []
    parent = row["parent"]
    for gap, day in enumerate(reversed(dates[-5:]), 1):
        path = base / f"{day}.json"
        if not path.exists():
            history.append(None)
            continue
        record = read_record(path)
        old = record["data"]
        if (
            record["sha256"] != parent
            or old["index"] != row["index"] - gap
            or any(old["inputs"][k] != row["inputs"][k] for k in ("capital", "mode", "batch"))
        ):
            raise ValueError("Historique E55 incompatible")
        history.append(agreement(old)[0])
        parent = old["parent"]
    stats = scale(current, history[::-1])
    mult = stats["multiplier"]
    decisions = {s: dict(d, factor=d["factor"] * mult) for s, d in row["decisions"].items()}
    proposed = [dict(t, weight=t["weight"] * mult, factor=t["factor"] * mult) for t in targets]
    return (
        decisions,
        proposed,
        {"agreement": stats, "ranking": row["ranking"], "active_guides": sum(map(bool, row["guides"]))},
    )
