"""E96-C, sized from the five fresh E87 pilot accounts after the close."""

import numpy as np


def signal(marks):
    x = np.asarray(marks[-11:], dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Historique des pilotes E96 invalide")
    status = {"remaining": 11 - len(x), "spread": None, "previous": None, "alert": False, "ease": False, "recent": None}
    if len(x) < 11:
        return status
    total = x.sum(axis=1)
    now = x[-1] / x[-6] - 1
    before = x[-6] / x[-11] - 1
    spread = float(np.ptp(now))
    previous = float(np.ptp(before))
    weak = total[-1] < min(total[-6], total[-11])
    earlier = total[-2] / total[-3] - 1
    last = total[-1] / total[-2] - 1
    status.update(
        spread=spread,
        previous=previous,
        alert=bool(now.min() < 0 < now.max() and spread >= 0.05 - 1e-12 and spread > previous + 1e-12),
        ease=bool(weak and earlier < last < 0),
        recent=float(total[-1] / total[-3] - 1),
    )
    return status


def confirms(prices, symbol, recent):
    j = prices.cols[symbol]
    closes = prices.close[-5:, j]
    splits = prices.split[-4:, j]
    if (
        len(closes) != 5
        or not np.isfinite(closes).all()
        or not np.isfinite(splits).all()
        or min(closes) <= 0
        or min(splits) <= 0
    ):
        return False
    before = closes[2] / closes[0] * splits[:2].prod() - 1
    last = closes[4] / closes[2] * splits[2:].prod() - 1
    return bool(last > before and last > recent)


def adjust(prices, marks, reduced, normal):
    """Recreate E91-C from E87-B, then apply the group cut before mixed protection."""
    if list(reduced) != list(normal):
        raise ValueError("Classements E96 incompatibles")
    status = signal(marks)
    restored = []
    sizes = {}
    for symbol, size in reduced.items():
        if status["ease"] and normal[symbol] > size and confirms(prices, symbol, status["recent"]):
            size += 0.25 * (normal[symbol] - size)
            restored.append(symbol)
        sizes[symbol] = size * (0.75 if status["alert"] else 1.0)
    return sizes, dict(status, restored=restored)
