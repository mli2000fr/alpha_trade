"""P2 joint probabilities. Historical research only, no broker, no SQL."""

import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
from lightgbm import LGBMClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

OUT = Path("artifacts/research/us_p2_joint/20261213-v1")
YEARS = range(2021, 2027)
HEADS = ("early", "win", "tail")
PLAN = {
    "period": ["2021-01-04", "2026-10-01"],
    "base": "P1-A low20_85, 5 slots fractional pilot mirrored to whole shares",
    "execution": "next open; SL5%, open11, no TP; no GPT",
    "targets": ["hit stop sessions 1-2", "net > 0 after SL or open11", "net > 20% after SL or open11"],
    "features": "EV30",
    "calibration": "logistic on last 126 past signal dates, purged open11",
    "score": "mean within B daily slate of centered percentile ranks: -early, win, tail. Scaled [-1,1]",
    "rank": "mean of T3 rank and joint score rank, ties T3; regenerate pilot",
    "size": "multiply P1-A by 1+0.20*score capped at original pilot weight",
    "rules": ["baseline", "rank", "size", "both"],
    "primary": "both",
    "capitals": [2000, 4000, 6000, 8000, 10000],
    "fees_bp": [8, 18],
    "aim": "4000: >250% return, intraday DD <27%, win >40%; DD <30% at 18bp. Compare paired across capitals.",
}


def joint_labels(g, calendar, breaks):
    from modelFactory.oracle_path.directional import Settings, labels

    contract = Settings(horizon_sessions=10)
    assert contract.stop_loss_pct == 0.05 and contract.fee_per_leg == 0.0008
    y = labels(g, calendar, contract, breaks, include_net=True)
    z = g.set_index("date").reindex(calendar)
    adj = z.adj_close.fillna(z.close) / z.close
    entry = (z.open * adj).shift(-1)
    low = z.low * adj
    early = np.minimum(low.shift(-1), low.shift(-2)) <= 0.95 * entry
    y["early"] = early.to_numpy()[: len(y)]
    y = y.loc[y.long.notna(), ["date", "available", "net", "long", "early"]].copy()
    y["win"] = y.net > 0
    y["tail"] = y.net > 0.20
    assert (y.win == y.long).all() and not (y.early & y.win).any()
    return y


def train(year):
    from scripts.research import us_b_ev_20261212 as ev

    folder = OUT / str(year)
    folder.mkdir(exist_ok=True)
    print("Preparing", year, flush=True)
    with patch.object(ev, "labels", joint_labels):
        past, test = ev.prepare(year)
    boundary = sorted(past.date.unique())[-126]
    fit = past.loc[past.available.lt(boundary)]
    val = past.loc[past.date.ge(boundary)]
    assert fit.available.max() < val.date.min() and val.available.max() < test.date.min()
    prior = json.loads((ev.ROOT / str(year) / "done.json").read_text())
    assert len(fit) == prior["train"] and len(val) == prior["check"] and fit.win.sum() == prior["wins"]
    info = {
        "year": year,
        "train": len(fit),
        "calibration": len(val),
        "known": str(fit.available.max()),
        "calibrated_to": str(val.available.max()),
        "start": str(test.date.min()),
        "features": ev.INPUTS,
    }
    keep = test.loc[test.keep_B].copy()
    models = {}
    for target in HEADS:
        model = LGBMClassifier(**ev.OPTIONS).fit(fit[ev.INPUTS], fit[target].astype(int))

        def raw(frame, m=model):
            return m.predict_proba(frame[ev.INPUTS], raw_score=True).reshape(-1, 1)

        pred = raw(val)
        cal = LogisticRegression().fit(pred, val[target].astype(int))
        models[target] = (model, cal)
        keep[target] = cal.predict_proba(raw(keep))[:, 1]
        info[target] = {
            "n": int(fit[target].sum()),
            "auc": float(roc_auc_score(val[target], pred)),
            "slope": float(cal.coef_[0, 0]),
            "mean": float(val[target].mean()),
        }
    assert np.isfinite(keep[list(HEADS)]).all().all()
    keep[ev.KEY + ["B", "oracle_rank", *HEADS]].to_parquet(folder / "probs.parquet", index=False)
    joblib.dump(models, folder / "models.joblib")
    info["sha"] = ev.digest(folder / "probs.parquet")
    ev.atomic_json(folder / "done.json", info)
    print("Done", year, len(fit), len(keep), flush=True)


if __name__ == "__main__":
    # Spawned training workers inherit limits before importing numerical libraries.
    for thread in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[thread] = "1"
    OUT.mkdir(exist_ok=True, parents=True)
    plan = OUT / "plan.json"
    if plan.exists():
        assert json.loads(plan.read_text()) == PLAN
    else:
        plan.write_text(json.dumps(PLAN, indent=2))
    todo = [y for y in YEARS if not (OUT / str(y) / "done.json").exists()]
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(train, todo))
