"""One causal rule shared by PAPER, the independent virtual P4 account and replay."""

from math import isfinite

WINDOW = 5
REDUCTION = 0.5


def evaluate(slate, previous, index, day, batch):
    """Compare complete B slates before pilot exclusions. Index counts exchange sessions."""
    history = {s: v for s, v in previous.items() if 1 <= index - v["index"] <= WINDOW}
    details = {}
    for row in slate.itertuples(index=False):
        symbol = row.symbol
        score, rank = float(row.long_probability), float(row.oracle_rank)
        if symbol in details or not 0 <= score <= 1 or not isfinite(rank) or rank < 1 or not rank.is_integer():
            raise ValueError("Sélection B invalide pour la dégradation individuelle")
        fold = str(row.fold_start)[:10]
        long_model = str(row.long_model_sha256)
        model = str(getattr(row, "oracle_batch_id", batch))
        # The annual study has neutral observations at its year boundaries.
        usable = getattr(row, "entry_year", day.year) == day.year
        if any(value in ("", "None", "nan", "NaT", "<NA>") for value in (model, fold, long_model)):
            raise ValueError("Identité du modèle P4 manquante")
        key = [model, fold, long_model] if usable else None
        last = history.get(symbol)
        compare = bool(key and last and last["key"] == key)
        reduce = compare and score < last["score"] and rank > last["rank"]
        details[symbol] = {
            "p4_previous_date": last["day"] if compare else None,
            "p4_previous_long": last["score"] if compare else None,
            "p4_previous_rank": last["rank"] if compare else None,
            "p4_factor": REDUCTION if reduce else 1.0,
        }
        history[symbol] = {"day": str(day), "index": int(index), "key": key, "score": score, "rank": int(rank)}
    return history, details
