"""E42. Pool B29 selections and freeze sizing decisions in expanding quarterly folds."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from scripts.research import us_e41_tailles as e41
from scripts.research.us_e40_degradation import D39, LABELS, REF, digest, freeze

DOC = Path("doc/backtesting/us_e42_risque_20261227")
OUT = Path("artifacts/research/us_e42_risque/20261227-v1")
D31 = DOC.parent / "us_e31_divergences_20261226"
SIGNALS = OUT.parents[1] / "us_e31_divergences/20261226-v1/signals.parquet"
RANKS = OUT.parents[1] / "us_q051_feature_groups/20261116-lot1/variants/B/rankings.parquet"
GROUPS = {
    "long": ["current", "long_auc", *(f"{k}{n}" for n in (3, 5, 10, 20) for k in ("loss", "down"))],
    "versions": ["spread", "disagree", "prior5", "prior10"],
    "oracle": ["oracle_rank", "shift5", "shift20"],
    "market": [
        "price1",
        "price5",
        "price20",
        "price60",
        "relative5",
        "relative20",
        "log_volume",
        "mean_log_volume_5",
        "mean_log_volume_20",
        "price_volume_5",
        "price_volume_20",
    ],
    "reports": ["growth", "op_change", "growth_step", "op_change_step", "growth_prev", "op_change_prev"],
    "breadth": [f"{k}_{n}" for k in ("net", "loss", "large") for n in (5, 20, 60)],
}
FULL = sum(GROUPS.values(), [])
MODELS = {
    "E42": FULL,
    "today": [
        "current",
        "long_auc",
        "spread",
        "disagree",
        "oracle_rank",
        "price1",
        "log_volume",
        "growth",
        "op_change",
    ],
    **{"no_" + g: [c for c in FULL if c not in cols] for g, cols in GROUPS.items()},
}
ARMS = [*MODELS, "loss_only", "uniform"]
KEY = ["date", "symbol"]
START = pd.Timestamp("2023-01-01")


def seal():
    e41.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    sources = [
        (D31 / "manifest.json", SIGNALS),
        (e41.DOC / "manifest.json", e41.DOC / "proposals.csv"),
        (LABELS.parent / "protocol.json", RANKS),
        (e41.e40.A39 / "protocol.json", LABELS),
    ]
    for spec, path in sources:
        if digest(path) != json.loads(spec.read_bytes())["hashes"][path.as_posix()]:
            raise ValueError(f"Different source {path}")
    freeze(
        OUT / "protocol.json",
        [
            DOC / "protocole.md",
            Path("scripts/research/us_e42_risque.py"),
            e41.OUT / "protocol.json",
            *[p for _, p in sources],
        ],
    )


def matured(p, calendar):
    """The basket outcome enters the trailing history on the session after maturity."""
    valid = p.net.notna()
    if not p.loc[valid, "available"].notna().all():
        raise ValueError("Missing maturity")
    v = p.loc[valid, ["date", "available", "net", "large"]].copy()
    i = calendar.get_indexer(v.date)
    j = calendar.get_indexer(v.available)
    if (i < 0).any() or (j != i + 11).any():
        raise ValueError("Incorrect J+11")
    v["loss"] = v.net.lt(0).astype(float)
    if not v.large.eq(v.net.ge(0.15)).all():
        raise ValueError("Outcome mismatch")
    baskets = v.groupby("available")[["net", "loss", "large"]].mean().reindex(calendar).shift()
    return pd.concat(
        [baskets.rolling(n, min_periods=(n + 1) // 2).mean().add_suffix(f"_{n}") for n in (5, 20, 60)], axis=1
    )


def fundamentals(p):
    z = p.copy()
    ok = (
        z[["growth", "growth_lag1", "growth_lag2", "op_change", "op_change_lag1", "op_change_lag2"]].notna().all(axis=1)
    )
    valid = z.filed_lag2.lt(z.filed_lag1) & z.filed_lag1.lt(z.filed) & (z.date - z.filed).dt.days.between(1, 130)
    if (ok & ~valid).any():
        raise ValueError("Future or stale report")
    for k in ("growth", "op_change"):
        z[k + "_step"] = z[k] - z[k + "_lag1"]
        z[k + "_prev"] = z[k + "_lag1"] - z[k + "_lag2"]
    z.loc[~ok, GROUPS["reports"]] = np.nan
    return z


def panel():
    e41.panel()
    ranks = pd.read_parquet(RANKS, columns=[*KEY, "oracle_rank"])
    dates = pd.DatetimeIndex(ranks.date.unique()).sort_values()
    ref = pd.DatetimeIndex(pd.read_csv(REF, usecols=["date"], parse_dates=["date"]).date)
    if not dates[dates >= ref[0]].equals(ref[:-1]):
        raise ValueError("Oracle calendar mismatch")
    calendar = dates.append(ref[-1:])
    paths = ranks.pivot(index="date", columns="symbol", values="oracle_rank").reindex(calendar)
    cols = [
        *KEY,
        "selected",
        "net",
        "large",
        "available",
        "long_probability",
        "identity",
        "long_auc",
        "oracle_rank",
        "version",
        "cal_end",
        *GROUPS["market"][6:],
    ]
    all_long = pd.read_parquet(LABELS, columns=cols, filters=[("selected", "==", True)])
    collective = matured(all_long, calendar)
    q = pd.read_csv(D39 / "choices.csv", parse_dates=["date", "cal_end"], float_precision="round_trip")
    features = pd.read_csv(e41.e40.DOC / "choices.csv", parse_dates=["date"], float_precision="round_trip")
    match = [*KEY, "identity", "long_auc", "oracle_rank", "version", "cal_end", "long_probability"]
    p = all_long.merge(q[match + ["old", "current", "prior5", "prior10"]], on=match, validate="1:1")
    p = p.merge(features[KEY + GROUPS["long"][2:]], on=KEY, validate="1:1")
    p["spread"] = p.current - p.old
    p["disagree"] = p.old.le(0.5).astype(float).where(p.old.notna())
    i = calendar.get_indexer(p.date)
    j = paths.columns.get_indexer(p.symbol)
    if (i < 20).any() or (j < 0).any() or not np.array_equal(paths.values[i, j], p.oracle_rank):
        raise ValueError("Oracle ranks mismatch")
    for n in (5, 20):
        p[f"shift{n}"] = p.oracle_rank - paths.values[i - n, j]
    signals = fundamentals(pd.read_parquet(SIGNALS))
    p = p.merge(
        signals[KEY + GROUPS["market"][:6] + GROUPS["reports"] + ["filed", "filed_lag1", "filed_lag2"]],
        on=KEY,
        validate="1:1",
    )
    p = p.join(collective, on="date", validate="m:1")
    if len(p) != len(q) or not p.cal_end.lt(p.date).all() or np.isinf(p[FULL].to_numpy()).any():
        raise ValueError("Incomplete panel")
    return p.sort_values(KEY).reset_index(drop=True)


def transform(train, test):
    """Fit the entire preprocessing step on mature training samples only."""
    low = train.quantile(0.01)
    high = train.quantile(0.99)
    center = train.median().fillna(0)

    def fill(x):
        return x.clip(low, high, axis=1).fillna(center)

    a = fill(train)
    mean = a.mean()
    scale = a.std(ddof=0).replace(0, 1)

    def build(x):
        return np.column_stack([((fill(x) - mean) / scale).to_numpy(), x.isna().to_numpy(dtype=float)])

    return build(train), build(test)


def sizes(risk, train):
    lo, hi = np.quantile(train, [0.75, 0.90])
    if not np.isfinite([lo, hi]).all() or lo >= hi or not np.isfinite(risk).all():
        raise ValueError("Invalid training cutoffs")
    return np.select([risk >= hi, risk >= lo], [0.50, 0.75], default=1.0), lo, hi


def fit(train, test, cols):
    x, y = transform(train[cols], test[cols])
    w = 1 / train.groupby("date").date.transform("size")
    preds = []
    for target in (train.net.lt(0), train.large.astype(bool)):
        model = LogisticRegression(C=0.02, max_iter=1000, tol=1e-8)
        model.fit(x, target, sample_weight=w / w.mean())
        if model.n_iter_[0] >= 1000:
            raise ValueError("Unconverged fit")
        preds.append((model.predict_proba(x)[:, 1], model.predict_proba(y)[:, 1]))
    return preds


def split(p, period):
    train = p.loc[p.net.notna() & p.available.lt(period.start_time)]
    test = p.loc[p.date.dt.to_period("Q").eq(period)]
    if train.empty or test.empty or train.date.max() >= test.date.min() or not train.date.lt(train.available).all():
        raise ValueError("Invalid temporal split")
    return train, test


def train_models(p):
    results, records = [], []
    previous = None
    for period in pd.period_range(START, p.date.max(), freq="Q"):
        train, test = split(p, period)
        z = test[KEY].copy()
        z["quarter"] = str(period)
        for name, cols in MODELS.items():
            (loss, loss_test), (large, large_test) = fit(train, test, cols)
            for arm, cost in [(name, 2), ("loss_only", 0)] if name == "E42" else [(name, 2)]:
                risk = loss_test - cost * large_test
                factor, lo, hi = sizes(risk, loss - cost * large)
                z[arm] = factor
                if arm == "E42":
                    z["p_loss"] = loss_test
                    z["p_large"] = large_test
                    z["risk"] = risk
                    z["loss_prior"] = train.net.lt(0).mean()
                    z["large_prior"] = train.large.mean()
                    z["uniform"] = (
                        previous if previous is not None else sizes(loss - 2 * large, loss - 2 * large)[0].mean()
                    )
                    previous = factor.mean()
                records.append(
                    [
                        str(period),
                        arm,
                        len(train),
                        train.symbol.nunique(),
                        train.available.max(),
                        test.date.min(),
                        len(test),
                        lo,
                        hi,
                        int((factor == 0.75).sum()),
                        int((factor == 0.5).sum()),
                    ]
                )
        results.append(z)
    log = pd.DataFrame(
        records,
        columns=[
            "quarter",
            "arm",
            "training",
            "symbols",
            "mature",
            "first",
            "predictions",
            "q75",
            "q90",
            "reduced75",
            "reduced50",
        ],
    )
    return pd.concat(results, ignore_index=True), log


def main():
    seal()
    p = panel()
    with threadpool_limits(limits=1):
        choices, log = train_models(p)
    choices.to_csv(DOC / "choices.csv", index=False)
    log.to_csv(DOC / "training.csv", index=False)
    p.to_parquet(OUT / "panel.parquet", index=False)
    print(log.query("arm=='E42'").iloc[[0, -1]].to_string(index=False), len(choices), flush=True)


if __name__ == "__main__":
    main()
