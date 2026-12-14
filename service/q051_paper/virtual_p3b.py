"""Annual lost holding time adjustment for the independent virtual P1-A + P3-B pilot."""
import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "artifacts/virtual_models/p3b-v1"
HASHES = {
    2026: "e2215def229e4c7b6be73e3fe8182371990b80f0b3686c309426f15a099a073e",
    2027: "0110f83928f3b02551606853c5939b2ed10a853018585e7fbf7f7db5b2d4cad7",
}


def model_id(day):
    if day.year not in HASHES:
        raise ValueError(f"P3-B virtuel indisponible pour les signaux {day.year}")
    return HASHES[day.year]


def adjust(frame, day):
    """Discount positive EV before marginal-risk ranking. Keep raw EV and estimates for audit."""
    from lightgbm import Booster
    from modelFactory.oracle_path.expected_value import INPUTS

    expected = model_id(day)
    payload = (ROOT / f"{day.year}.json").read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError("Empreinte invalide du modèle P3-B")
    data = json.loads(payload)
    if data["year"] != day.year or date.fromisoformat(data["known"]) >= day or data["inputs"] != INPUTS:
        raise ValueError("Contrat P3-B incompatible")
    if frame.empty:
        return frame, {}
    if (frame.symbol.duplicated().any() or len(frame) > 10 or not frame.trade_date.dt.date.eq(day).all()
            or not np.isfinite(frame.ev).all() or not np.isfinite(frame.oracle_rank).all()
            or (frame.oracle_rank < 1).any()):
        raise ValueError("Sélection B incompatible avec P3-B")
    model = Booster(model_str=data["lost"])
    if model.feature_name() != INPUTS:
        raise ValueError("Variables P3-B incompatibles")
    pred = model.predict(frame[INPUTS], num_threads=1, validate_features=True)
    if not np.isfinite(pred).all():
        raise ValueError("Durée P3-B invalide")
    lost = pred.clip(0, 10)
    ev = frame.ev.to_numpy(float)
    adjusted = np.where(ev > 0, ev / (1 + lost), ev)
    audit = {s: dict(lost=float(d), raw_ev=float(v), adjusted_ev=float(w))
             for s, d, v, w in zip(frame.symbol, lost, ev, adjusted, strict=True)}
    return frame.assign(ev=adjusted), audit

