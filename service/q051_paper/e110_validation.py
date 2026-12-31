"""One pre-specified family of 31 comparisons against E98-B, tested once."""

import numpy as np

from . import e110

PROTOCOL = {
    "version": 3,
    "members": 32,
    "correlation_warmup": 24,
    "reference": e110.REFERENCE,
    "method": "Romano-Wolf basic StepM, one-sided, mean excess log growth",
    "block": 5,
    "draws": 9999,
    "seed": 110,
    "alpha": 0.05,
    "interim": 60,
    "final": 120,
}


def _stepdown(observed, centered):
    """Compare each ordered statistic with the maximum over remaining nulls."""
    order = np.argsort(-observed, kind="stable")
    maxima = np.maximum.accumulate(centered[:, order[::-1]], axis=1)[:, ::-1]
    exceed = np.count_nonzero(maxima >= observed[order] - 1e-14, axis=0)
    adjusted = np.empty_like(observed, dtype=float)
    adjusted[order] = np.maximum.accumulate((1 + exceed) / (1 + len(centered)))
    return adjusted


def _romano_wolf(excess):
    """Circular blocks preserve shared dates and short-run dependence across all books."""
    n, _ = excess.shape
    block, draws = PROTOCOL["block"], PROTOCOL["draws"]
    if n != PROTOCOL["final"] or n % block or not np.isfinite(excess).all():
        raise ValueError("Échantillon E110 incompatible avec le protocole.")
    observed = excess.mean(axis=0)
    centered = excess - observed
    blocks = centered[(np.arange(n)[:, None] + np.arange(block)) % n].mean(axis=1)
    rng = np.random.default_rng(PROTOCOL["seed"])
    starts = rng.integers(n, size=(draws, n // block))
    samples = blocks[starts].mean(axis=1)
    return _stepdown(observed, samples)


def validation_report(active, members):
    """The first prepared close is the baseline. Never test the interim report."""
    count = len(active) - 1
    final = count == PROTOCOL["final"]
    if (
        (not final and count != PROTOCOL["interim"])
        or len(set(members)) != PROTOCOL["members"]
        or len(members) != PROTOCOL["members"]
        or not {"E113", "E114-A"}.issubset(members)
        or members[0] != e110.REFERENCE
        or any(row["remaining"] or set(row["books"]) != set(members) for row in active)
    ):
        raise ValueError("La validation E110 exige les 32 comptes sur la période prévue.")
    nav = np.array([[row["books"][m]["nav"] for m in members] for row in active], dtype=float)
    if not np.isfinite(nav).all() or (nav <= 0).any():
        raise ValueError("Valeur de portefeuille E110 invalide.")
    report = e110.report(active, members)
    report["protocol"] = PROTOCOL.copy()
    report["stage"] = "final" if final else "interim"
    growth = np.diff(np.log(nav), axis=0)
    excess = growth[:, 1:] - growth[:, :1]
    adjusted = _romano_wolf(excess) if final else None
    # Close-to-close months, excluding the two potentially partial end months.
    ends = {}
    for i, row in enumerate(active):
        year, month = map(int, row["day"][:7].split("-"))
        ends[year * 12 + month] = i
    indices = list(ends.values())[:-1]
    monthly = np.diff(nav[indices], axis=0)[np.diff(list(ends)[:-1]) == 1]
    for j, mode in enumerate(members):
        stats = report["results"][mode]
        stats.update(
            months=len(monthly),
            positive_months=int((monthly[:, j] > 0).sum()),
            p_adjusted=None,
            verdict="Référence" if j == 0 else "Intermédiaire",
        )
        if not final or j == 0:
            continue
        series = excess[:, j - 1]
        if np.ptp(series) <= 1e-14:
            stats["verdict"] = "Écart constant · non concluant"
            continue
        p = float(adjusted[j - 1])
        stats["p_adjusted"] = p
        if stats["gap_pct"] <= 0 or p > PROTOCOL["alpha"]:
            stats["verdict"] = "Avantage non démontré"
        elif stats["return_pct"] <= 0:
            stats["verdict"] = "Avantage relatif · rendement non positif"
        else:
            stats["verdict"] = "Avantage significatif · gain net positif"
    return report
