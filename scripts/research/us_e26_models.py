"""Annual E26 probabilities and prospective sizing rules on a matched population."""

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research.us_e25_fondamentaux import ACCOUNTS, TARGETS, attach, h
from scripts.research.us_e26_quarters import DELTAS, DOC, FIELDS, KEYS, LAGS, OUT, old, verify

FULL = ["age", "q", *FIELDS, *LAGS, *DELTAS]
MODELS = {
    "matched": ACCOUNTS,
    "single": ["age", "q", *FIELDS],
    "no_cash": [k for k in FULL if "cash" not in k],
    "e26": FULL,
}
EXPLORATORY = ["e25_steps", "restricted", "reranked", "matched_half"]
ARMS = [
    "reference",
    "e25",
    *MODELS,
    "quarter",
    "half",
    "three_quarters",
    "volume",
    "uniform25",
    "uniform26",
    *EXPLORATORY,
]
BASES = ["reference", "e25", "single"]


def sizes(rank):
    return np.select([rank.le(0.125), rank.le(0.25)], [0.25, 0.75], default=1.0)


def rank(values, dates):
    return values.groupby(dates).rank(method="average", pct=True)


def coefficients(z):
    w = pd.DataFrame(index=z.index)
    w["reference"] = 1.0
    w["e25"] = np.where(z.accounts, 0.5, 1.0)
    for model in MODELS:
        w[model] = sizes(z[model + "_rank"])
    for k, f in [("quarter", 0.25), ("half", 0.5), ("three_quarters", 0.75)]:
        w[k] = np.where(z.e26_rank.le(0.25), f, 1.0)
    w["volume"] = sizes(z.volume_rank)
    w["uniform25"] = np.where(z.eligible, 0.875, 1.0)
    w["uniform26"] = np.where(z.ready, 0.875, 1.0)
    w["e25_steps"] = sizes(z.original_rank)
    w["restricted"] = np.where(z.ready, w.e25_steps, 1.0)
    w["reranked"] = sizes(z.new_rank)
    w["matched_half"] = np.where(z.matched_rank.le(0.25), 0.5, 1.0)
    return w


def panel():
    v = attach(h.panel(), pd.read_parquet(old.OUT / "reports.parquet"))
    q = pd.read_parquet(OUT / "quarters.parquet")
    keep = [*KEYS, *FULL[1:], "filed_lag1", "filed_lag2"]
    v = v.merge(q[keep], on=KEYS, how="left", validate="m:1")
    v["ready"] = v.eligible & v[FULL].notna().all(axis=1)
    g = v[v.ready]
    if not ((g.filed_lag2 < g.filed_lag1) & (g.filed_lag1 < g.filed) & (g.filed < g.date)).all():
        raise ValueError("publication order")
    return v


def estimate():
    verify()
    v = panel()
    logs, results = [], []
    for year in h.YEARS:
        train, test = h.split(v, year)
        train &= v.ready
        use = test & v.ready
        z = v.loc[
            test,
            [
                "date",
                "symbol",
                "selected",
                "correction",
                "eligible",
                "ready",
                "known",
                "net",
                *KEYS[1:],
                *TARGETS,
                *FULL,
            ],
        ].copy()
        z["volume_rank"] = rank(v.loc[use, "mean_log_volume_20"], v.loc[use, "date"])
        for name, features in MODELS.items():
            a = v.loc[train, features].to_numpy(dtype=np.float32)
            b = v.loc[use, features].to_numpy(dtype=np.float32)
            for target in TARGETS:
                y = v.loc[train, target]
                if not y.notna().all():
                    raise ValueError("target")
                model = lgb.LGBMClassifier(**h.hist.OPTIONS).fit(a, y).booster_
                model.save_model(str(OUT / f"{year}_{name}_{target}.txt"))
                z.loc[use, name + "_" + target] = model.predict(b, num_threads=5)
                logs.append(
                    {
                        "year": year,
                        "model": name,
                        "features": len(features),
                        "target": target,
                        "n": len(y),
                        "known": v.known[train].max(),
                        "scored": use.sum(),
                        "prior": y.mean(),
                    }
                )
            score = z[name + "_rebound"] + z[name + "_large"] - z[name + "_stop3"]
            z[name + "_rank"] = rank(score, z.date)
        results.append(z)
        print(year, train.sum(), use.sum(), flush=True)
    table = pd.concat(results, ignore_index=True)
    audit = ["date", "symbol", "selected", "correction", "eligible", "known", "net", *TARGETS]
    ref = pd.read_parquet(old.OUT / "scores.parquet", columns=[*audit, "accounts", "accounts_score"])
    for frame in [table, ref]:
        frame.sort_values(["date", "symbol"], inplace=True, ignore_index=True)
    pd.testing.assert_frame_equal(table[audit], ref[audit])
    table["accounts"] = ref.accounts
    table["original_rank"] = rank(ref.accounts_score, ref.date)
    table["new_rank"] = rank(ref.accounts_score.where(table.ready), ref.date)
    assert table.original_rank.le(0.25).equals(table.accounts)
    assert table.e26_rank.notna().equals(table.ready)
    table.to_parquet(OUT / "scores.parquet", index=False)
    pd.DataFrame(logs).to_csv(DOC / "fits.csv", index=False)


if __name__ == "__main__":
    estimate()
