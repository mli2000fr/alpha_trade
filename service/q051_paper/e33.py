"""E33 simple. Apply trailing quarterly sales and operating margin caps on E26."""

import numpy as np

from . import e28_scores


def cap(growth, op_change):
    path = np.asarray([growth, op_change], dtype=float)
    if path.shape != (2, 3) or not np.isfinite(path).all():
        raise ValueError("Trajectoire trimestrielle E33 invalide")
    down = np.diff(path, axis=1) < 0
    if down[:, -1].all() or down.all(axis=1).any():
        return 0.5
    return 0.75 if down[:, -1].any() else 1.0


def evaluate(day, names, prices, bars, baseline):
    index = e28_scores.sec_index() if names else None
    recent = bars[bars.date.isin(prices.dates[-61:]) & bars.volume.gt(0)].groupby("symbol")
    complete = recent.date.nunique().eq(61) & recent.data_source.nunique().eq(1)
    decisions = {}
    for s in names:
        factor = baseline[s]["factor"]
        if factor not in (0.25, 0.75, 1.0):
            raise ValueError("Facteur E26 incohérent")
        a = {"factor": factor, "e26": factor, "reason": "PRICE_HISTORY"}
        decisions[s] = a
        if not complete.get(s, False) or e28_scores.correction(prices, s) is None:
            continue
        j = prices.cols[s]
        close = prices.close[-61:, j] * np.cumprod(prices.split[-61:, j])
        changes = [float(close[-1] / close[-1 - n] - 1) for n in (5, 20, 60)]
        a.update(returns=changes, reason="NOT_RISING")
        if sum(v > 0 for v in changes) < 2:
            continue
        a.update(e28_scores.filing(s, day, index, include_path=True))
        if a["reason"] == "SCORED":
            limit = cap(a["growth"], a["op_change"])
            a.update(cap=limit, factor=min(factor, limit))
    return decisions
