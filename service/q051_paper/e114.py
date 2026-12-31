"""E114-A combines two sealed sizing decisions with its own book's protection."""

from common.virtual_portfolios import journal

from .pilot_journal import read_record


def inputs_for(base, run_id, day, entry, inputs):
    records = {}
    for mode in ("E33", "E113"):
        receipt = read_record(journal(base, mode, inputs["capital"]) / f"{day}.json")
        row = receipt["data"]
        expected = dict(inputs, mode=mode)
        if (
            row["run_id"] != run_id
            or row["entry"] != entry
            or any(row["inputs"].get(k) != v for k, v in expected.items())
        ):
            raise ValueError(f"Sélection {mode} incompatible avec E114-A")
        records[mode] = receipt
    return records


def evaluate(records, proposed):
    sales = records["E33"]["data"]["decisions"]
    corr = records["E113"]["data"]
    factor = corr["correlation"]["factor"]
    names = {t["symbol"] for t in proposed}
    if set(sales) != names or set(corr["decisions"]) != names or factor not in (0.5, 1.0):
        raise ValueError("Décisions incomplètes pour E114-A")
    decisions = {}
    for s in sorted(names):
        limit = sales[s]["factor"]
        if not 0 < limit <= 1 or corr["decisions"][s]["factor"] != factor:
            raise ValueError(f"Montant incohérent pour E114-A sur {s}")
        decisions[s] = {"e33": limit, "e113": factor, "factor": limit * factor}
    return decisions, {"correlation": corr["correlation"], "preparation": corr["preparation"]}
