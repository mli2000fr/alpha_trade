"""E37 virtual only. Rank the original B29 slate by within-version rarity."""

import hashlib
import json

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits


def percentile(scores):
    """Previous 126 sessions, half weight for ties. Keep the E37 completeness gates."""
    scores = np.asarray(scores, dtype=float)[-127:]
    prior = scores[:-1]
    prior = prior[np.isfinite(prior)]
    if len(prior) < 20 or not np.isfinite(scores[-15:]).all():
        return None
    return float(((prior < scores[-1]).sum() + 0.5 * (prior == scores[-1]).sum()) / len(prior))


def prioritize(names, rarity):
    known = pd.Series({s: rarity[s] for s in names if rarity.get(s) is not None}, dtype=float)
    if not known.between(0, 1).all():
        raise ValueError("Percentile E37 invalide")
    ranks = known.rank(ascending=False, method="average") - 1
    slots = [i for i, s in enumerate(names) if s in ranks]
    chosen = [names[i] for i in slots]
    order = sorted(range(len(chosen)), key=lambda i: 3 * i + 2 * ranks[chosen[i]])
    result = list(names)
    for slot, j in zip(slots, order, strict=True):
        result[slot] = chosen[j]
    return result


def evaluate(engine, root, slate, day, report):
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle_path.directional import ModelSelector, load_manifest, panels
    from modelFactory.oracle_path.directional_metrics import predict
    from modelFactory.oracle_path.labels import load_bars

    if slate.empty:
        return {}
    raw = (root / "protocol.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != report["protocol_sha256"]:
        raise ValueError("Protocole E37 incompatible")
    manifest, checksum = load_manifest(root)
    if (
        checksum != report["directional_manifest_sha256"]
        or manifest["contract"]["feature_mode"] != "compact_volatility"
    ):
        raise ValueError("Modèles LONG E37 incompatibles")
    selector = ModelSelector(manifest)
    cfg = json.loads(raw)["training_config"]["data"]
    start = pd.Timestamp(cfg["training_start_date"]).date()
    calendar = pd.DatetimeIndex(nyse_sessions(start, day))
    bench = load_benchmark_bars(
        engine, benchmark_symbol=cfg["benchmark_symbol"], start_date=str(start), end_date=str(day)
    )
    bars = load_bars(engine, sorted(slate.symbol), str(start), str(day))
    decisions = {}
    with threadpool_limits(limits=1):
        for row in slate.itertuples():
            s = row.symbol
            model = selector.select(s, "long", day)
            if not model or model["sha256"] != row.long_model_sha256 or pd.Timestamp(model["available"]).date() >= day:
                raise ValueError(f"Version LONG incompatible pour {s}")
            dates = calendar[(calendar.year == day.year) & (calendar > pd.Timestamp(model["available"]))][-127:]
            history = bars[bars.symbol.eq(s)]
            decisions[s] = {
                "score": float(row.long_probability),
                "model": model["sha256"],
                "percentile": None,
                "reason": "HISTORY",
                "observations": 0,
            }
            if history.empty or dates.empty or dates[-1].date() != day:
                continue
            frame = panels(history, bench, calendar, feature_mode="compact_volatility")
            frame = frame[frame.date.isin(dates)]
            if frame.empty:
                continue
            weights = joblib.load(root / model["file"])
            if weights["features"] != manifest["features"]:
                raise ValueError("Variables E37 incompatibles")
            scores = pd.Series(predict(weights, frame), index=frame.date).reindex(dates)
            current = scores.iloc[-1]
            if not np.isfinite(current) or abs(current - row.long_probability) > 1e-8:
                decisions[s]["reason"] = "MISMATCH"
                continue
            scores.iloc[-1] = row.long_probability
            pct = percentile(scores)
            decisions[s].update(
                percentile=pct,
                observations=int(scores.iloc[:-1].count()),
                reason="SCORED" if pct is not None else "HISTORY",
            )
    return decisions
