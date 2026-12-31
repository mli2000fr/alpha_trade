"""E113. Size only tomorrow's virtual B29 entries from sealed Top 10 snapshots."""

import json

import numpy as np
import pandas as pd


def candidates(source):
    names = [t["symbol"] for t in json.loads(source["inputs"]["candidates"])]
    if len(names) > 10 or len(names) != len(set(names)):
        raise ValueError("Top 10 B29 invalide pour E113")
    return names


def correlation(prices, symbols):
    if len(symbols) < 2:
        return None
    cols = [prices.cols[s] for s in symbols]
    r = (1 + prices.ret[-60:, cols]) * prices.split[-60:, cols] - 1
    r[np.abs(r) >= 0.8] = np.nan
    matrix = pd.DataFrame(r).corr(min_periods=45).to_numpy()
    pairs = matrix[np.triu_indices(len(cols), 1)]
    return float(np.nanmean(pairs)) if np.isfinite(pairs).any() else None


def update(prior, dates, rho):
    """Use exchange sessions even if a publication was missed. No backfill."""
    window = [str(d) for d in dates[-25:]]
    history = prior["correlation"]["history"] if prior else {}
    if history and max(history) >= window[-1]:
        raise ValueError("Chronologie E113 invalide")
    history = {d: history.get(d) for d in window[:-1] if d in history}
    history[window[-1]] = rho
    values = pd.Series([history.get(d) for d in window], dtype=float)
    recent, past = values.iloc[-5:], values.iloc[:-5]
    ready = len(window) == 25 and window[0] >= (prior["correlation"]["start"] if prior else window[-1])
    delta = None
    if ready and recent.count() >= 3 and past.count() >= 12:
        delta = float(recent.mean() - past.mean())
    return {
        "start": prior["correlation"]["start"] if prior else window[-1],
        "history": history,
        "rho": rho,
        "recent": float(recent.mean()) if recent.count() >= 3 else None,
        "past": float(past.mean()) if past.count() >= 12 else None,
        "delta": delta,
        "factor": 0.5 if delta is not None and delta <= 0 else 1.0,
    }


def evaluate(source, prior, prices, dates, index):
    if prices.dates[-1] != pd.Timestamp(dates[-1]):
        raise ValueError("Clôture des prix E113 incompatible")
    if prior and source["inputs"]["batch"] != prior["inputs"]["batch"]:
        raise ValueError("Changement de modèle pendant E113")
    symbols = candidates(source)
    status = update(prior, dates, correlation(prices, symbols))
    decisions = {t["symbol"]: {"factor": status["factor"]} for t in source["targets"]}
    return decisions, {"correlation": status, "preparation": max(0, 24 - index), "candidates": symbols}
