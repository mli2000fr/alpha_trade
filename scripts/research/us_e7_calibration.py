"""E7. Annual, delayed-label calibration of the archived US B29 candidates."""

import json
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logit

from scripts.research import us_b29_local_audit as audit

OUT = audit.ROOT / "artifacts/research/us_e7_calibration/20261223-v1"
DOC = audit.ROOT / "doc/backtesting/us_e7_calibration_20261223"
YEARS = range(2022, 2027)
PENALTIES = (100, 10, 1)
KEY = ["date", "symbol"]
CHALLENGERS = ["prior", "raw", "common", "shared"]
ARMS = ["b29", *CHALLENGERS]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [
        DOC / "protocole.md",
        audit.PANEL,
        audit.ARCHIVE / "models.json",
        audit.ARCHIVE / "rankings.parquet",
        Path(audit.__file__),
        Path(__file__),
        Path(__file__).with_name("us_e7_report.py"),
    ]
    paths += sorted((audit.ARCHIVE.parents[1] / "jobs").glob("*/models.json"))
    spec = {p.relative_to(audit.ROOT).as_posix(): digest(p) for p in paths}
    path = OUT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["sha256"] != spec:
            raise ValueError("E7 inputs or protocol changed")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump({"utc": datetime.now(UTC).isoformat(), "sha256": spec}, file, indent=2)


def inputs():
    full = audit.load_panel()
    meta = audit.coefficients().rename(columns={"available": "known"})
    scored = audit.comparisons(full.join(meta, on="model"))["scored"].copy()
    if len(scored) != 182863 or scored.selected.sum() != 10492:
        raise ValueError("Unexpected B29 population")
    extra = pd.read_parquet(audit.PANEL, columns=[*KEY, "available", "vol20"])
    x = scored.merge(extra, on=KEY, validate="one_to_one")
    if not (x.known < x.date).all() or not (x.slope.abs() > 1e-8).all():
        raise ValueError("Invalid local calibration")
    np.testing.assert_allclose(x.long_auc, x.auc)
    x["b29"] = x.long_probability
    x["raw_logit"] = (logit(x.b29) - x.intercept) / x.slope
    x["raw"] = expit(x.raw_logit)
    np.testing.assert_allclose(expit(x.intercept + x.slope * logit(x.raw)), x.b29, atol=1e-12)
    if not np.isfinite(x[["raw_logit", "prior", "vol20"]]).all().all():
        raise ValueError("Missing signal inputs")
    if not (x.net.isna() | (x.available > x.date)).all() or not x.net.isna().equals(x.long.isna()):
        raise ValueError("Invalid outcome dates")
    # Recover the gross exit / entry ratio from the exact daily E3 label.
    x["net18"] = (1 + x.net) * (1 + 0.0008) / (1 - 0.0008) * (1 - 0.0018) / (1 + 0.0018) - 1
    return x.loc[x.date.ge("2021-01-01")].sort_values(KEY).reset_index(drop=True)


def mature(x, boundary):
    return x.loc[(x.date < boundary) & (x.available < boundary) & x.long.notna()]


def predict(train, test, penalty):
    """Penalized logit with a global fit and optional title-specific deviations."""
    weight = 10 / train.groupby("date").symbol.transform("size").to_numpy()
    center = np.average(train.raw_logit, weights=weight)
    scale = np.sqrt(np.average((train.raw_logit - center) ** 2, weights=weight))
    z = (train.raw_logit.to_numpy() - center) / scale
    y = train.long.to_numpy()
    i, symbols = pd.factorize(train.symbol, sort=True)
    n = len(symbols) if penalty else 0

    def objective(beta):
        linear = beta[0] + beta[1] * z
        if n:
            linear += beta[2 + i] + z * beta[2 + n + i]
        loss = np.sum(weight * (np.logaddexp(0, linear) - y * linear))
        residual = weight * (expit(linear) - y)
        gradient = np.empty_like(beta)
        gradient[:2] = residual.sum(), (residual * z).sum()
        if n:
            loss += penalty * 0.5 * np.sum(beta[2:] ** 2)
            gradient[2 : 2 + n] = np.bincount(i, weights=residual)
            gradient[2 + n :] = np.bincount(i, weights=residual * z)
            gradient[2:] += penalty * beta[2:]
        return loss, gradient

    result = minimize(
        objective,
        np.zeros(2 + 2 * n),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-12, "gtol": 1e-7, "maxiter": 500},
    )
    if not result.success:
        raise ValueError(result.message)
    beta = result.x
    zz = (test.raw_logit.to_numpy() - center) / scale
    linear = beta[0] + beta[1] * zz
    j = symbols.get_indexer(test.symbol)
    known = j >= 0
    if n:
        linear[known] += beta[2 + j[known]] + zz[known] * beta[2 + n + j[known]]
    return expit(linear), {
        "intercept": beta[0],
        "slope": beta[1],
        "center": center,
        "scale": scale,
        "unseen": int((~known).sum()),
        "iterations": result.nit,
    }


def select(x):
    """No outcomes used in ranking. The archived screen fixes K even at zero."""
    k = x.groupby("date").selected.transform("sum")
    eligible = x.long_auc.ge(0.5)
    for arm in [*ARMS, "no_auc"]:
        score = arm if arm != "no_auc" else "b29"
        pool = x if arm == "no_auc" else x[eligible]
        order = pool.sort_values(["date", score, "oracle_rank", "symbol"], ascending=[True, False, True, True])
        chosen = order.groupby("date").cumcount().lt(k.loc[order.index])
        x["pick_" + arm] = x.index.isin(order.index[chosen])
        if not x.groupby("date")["pick_" + arm].transform("sum").equals(k):
            raise ValueError("Mismatched daily K")
    if not x.pick_b29.equals(x.selected):
        raise ValueError("B29 ordering or screen changed")
    return x


def walk(x):
    tuning, folds, predictions = [], [], []
    for year in YEARS:
        end = pd.Timestamp(year, 1, 1)
        start = pd.Timestamp(year - 1, 7 if year == 2022 else 1, 1)
        train = mature(x, start)
        history = mature(x, end)
        val = history.loc[history.date.ge(start)]
        for penalty in PENALTIES:
            prob, _ = predict(train, val, penalty)
            brier = (val.long - prob).pow(2).groupby(val.date).mean()
            tuning.append(
                {
                    "year": year,
                    "start": start,
                    "penalty": penalty,
                    "train_max": train.available.max(),
                    "validation_max": val.available.max(),
                    "days": len(brier),
                    "sum": brier.sum(),
                    "brier": brier.mean(),
                }
            )
        scores = pd.DataFrame(tuning).groupby("penalty", sort=False)[["sum", "days"]].sum()
        best = int((scores["sum"] / scores.days).idxmin())
        test = x[x.date.dt.year.eq(year)].copy()
        for arm, penalty in [("common", 0), ("shared", best)]:
            test[arm], info = predict(history, test, penalty)
            folds.append(
                {
                    "year": year,
                    "arm": arm,
                    "penalty": penalty,
                    "train": len(history),
                    "train_max": history.available.max(),
                    "first": test.date.min(),
                    "last": test.date.max(),
                    "test": len(test),
                    "symbols": history.symbol.nunique(),
                    **info,
                }
            )
        predictions.append(select(test))
    return pd.concat(predictions, ignore_index=True), pd.DataFrame(folds), pd.DataFrame(tuning)


if __name__ == "__main__":
    from scripts.research.us_e7_report import report

    seal()
    panel = inputs()
    predictions, folds, tuning = walk(panel)
    predictions.to_parquet(OUT / "predictions.parquet", index=False)
    folds.to_csv(DOC / "folds.csv", index=False)
    tuning.to_csv(DOC / "tuning.csv", index=False)
    report(panel, predictions)
