"""Frozen E26 matched scoring. Only the local SEC cache and prices through J are read."""

import hashlib
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import orjson
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "artifacts/sec_cache"
ARCHIVE = Path(__file__).resolve().parent / "models/e28"
HEADS = {
    "rebound": "cad0445132b38133e2e80b240f4bcb4a10a0fe9823b33853564b25387463e257",
    "large": "291ac4b2734a20a4dafa6d7c308936fbe998b51429010b8717527c16e959b505",
    "stop3": "a6307253eabf8d67f9fd27948b75e50d557a4e5c5877abde983e4ddd9c7eed08",
}
FEATURES = ["sales_yoy", "margin", "margin_delta", "annual", "age"]


def predict(frame):
    from lightgbm import Booster

    values = frame[FEATURES].to_numpy(dtype=np.float32)
    if not np.isfinite(values).all():
        raise ValueError("Variables E26 invalides")
    scores = pd.DataFrame(index=frame.index)
    for name, digest in HEADS.items():
        raw = (ARCHIVE / f"2026_matched_{name}.txt").read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Modèle E26 modifié")
        model = Booster(model_str=raw.decode("utf-8"))
        scores[name] = model.predict(values, num_threads=1)
    scores["score"] = scores.rebound + scores.large - scores.stop3
    if not np.isfinite(scores.score).all():
        raise ValueError("Score E26 invalide")
    scores["rank"] = scores.score.rank(method="average", pct=True)
    scores["factor"] = np.select([scores["rank"].le(0.125), scores["rank"].le(0.25)], [0.25, 0.75], 1.0)
    return scores


def statement(facts, day, floor, symbol, *, include_path=False):
    # Reuse the comparison and continuity checks of the offline training set.
    from scripts.research.us_e25_sec import comparisons
    from scripts.research.us_e26_quarters import cumulative, trajectories

    rows = [r for r in comparisons(facts, floor) if r["filed"] < day.isoformat()]
    if not rows:
        return {"reason": "NO_FILING"}
    r = pd.DataFrame(rows).sort_values(["filed", "accn"])
    r["symbol"] = symbol
    r["duplicate"] = r.filed.duplicated(keep=False)
    r["filed"] = pd.to_datetime(r.filed)
    last = r.iloc[-1]
    age = (day - last.filed.date()).days
    meta = {"filed": str(last.filed.date()), "accn": last.accn, "age": age}
    if age > 130:
        return {**meta, "reason": "STALE"}
    if last.duplicate or pd.isna(last.get("tag")):
        return {**meta, "reason": "INCOMPARABLE"}
    reports = list(r.itertuples())
    quarters = list(trajectories(reports, dict(cumulative(facts, reports, floor))))
    if not quarters or quarters[-1]["accn"] != last.accn or "accn_lag2" not in quarters[-1]:
        return {**meta, "reason": "INCOMPLETE_SERIES"}
    series = {}
    if include_path:
        for key in ("growth", "op_change"):
            series[key] = [float(quarters[-1][key + lag]) for lag in ("_lag2", "_lag1", "")]
    return {
        **meta,
        **series,
        "reason": "SCORED",
        "annual": int(last.form == "10-K"),
        "sales_yoy": float(last.sales_yoy),
        "margin": float(last.margin),
        "margin_delta": float(last.margin_delta),
        "prior_filings": [quarters[-1]["accn_lag1"], quarters[-1]["accn_lag2"]],
    }


def correction(prices, symbol):
    j = prices.cols[symbol]
    c = prices.close[-61:, j]
    o = prices.open[-61:, j]
    f = prices.split[-61:, j]
    if len(c) < 61 or not np.isfinite([c, o, f]).all() or np.min([c, o, f]) <= 0:
        return None
    if (np.abs(c[1:] / c[:-1] * f[1:] - 1) >= 0.8).any() or (np.abs(o[1:] / c[:-1] * f[1:] - 1) >= 0.8).any():
        return None
    adj = c[-6:] * np.cumprod(f[-6:])
    return float(adj[-1] / adj[:-1].max() - 1)


def sec_index():
    from modelFactory.oracle.security_continuity import load_security_discontinuities

    ciks = defaultdict(set)
    for x in orjson.loads((CACHE / "company_tickers.json").read_bytes()).values():
        ciks[x["ticker"]].add(int(x["cik_str"]))
    return ciks, load_security_discontinuities()


def filing(s, day, index, *, include_path=False):
    ciks, breaks = index
    if len(ciks[s]) != 1:
        return {"reason": "NO_CIK"}
    cik = next(iter(ciks[s]))
    path = CACHE / f"companyfacts/CIK{cik:010d}.json"
    if not path.is_file():
        return {"reason": "NO_CACHE"}
    raw = path.read_bytes()
    facts = orjson.loads(raw)
    if int(facts["cik"]) != cik:
        raise ValueError("Identité SEC incorrecte")
    floor = breaks[s][-1].first_successor_date.date().isoformat() if s in breaks else "1900-01-01"
    values = statement(facts["facts"].get("us-gaap", {}), day, floor, s, include_path=include_path)
    return {"cik": cik, "sha256": hashlib.sha256(raw).hexdigest(), **values}


def evaluate(day, names, prices, bars):
    if day < date(2026, 1, 1) or prices.dates[-1].date() != day:
        raise ValueError("Date hors périmètre E28")
    index = sec_index()
    recent = bars[bars.date.isin(prices.dates[-61:]) & bars.volume.gt(0)].groupby("symbol")
    # The canonical feed changed in October 2026. Preserve 61 valid sessions
    # and keep the E24 correction window entirely on a single adjusted feed.
    window = bars[bars.date.isin(prices.dates[-35:])].groupby("symbol")
    valid = recent.date.nunique().eq(61) & window.data_source.nunique().eq(1)
    decisions = {}
    for s in sorted(names):
        drop = correction(prices, s) if valid.get(s, False) else None
        a = {"factor": 1.0, "drop": drop, "reason": "PRICE_HISTORY" if drop is None else "NO_CORRECTION"}
        decisions[s] = a
        if drop is None or drop > -0.03 + 1e-12:
            continue
        a.update(filing(s, day, index))
    ready = {s: a for s, a in decisions.items() if a["reason"] == "SCORED"}
    if ready:
        for s, values in predict(pd.DataFrame.from_dict(ready, orient="index")).to_dict("index").items():
            decisions[s].update(values)
    return decisions
