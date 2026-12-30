"""E25. Annual pooled models for corrections with comparable published statements."""

import json

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research.us_e25_sec import DOC, OUT, h

ACCOUNTS = ["sales_yoy", "margin", "margin_delta", "annual", "age"]
MODELS = {"path": h.FEATURES["path"], "accounts": ACCOUNTS, "combined": h.FEATURES["path"] + ACCOUNTS}
TARGETS = ["rebound", "large", "stop3"]


def attach(v, reports):
    r = reports.sort_values("filed").copy()
    r["ambiguous"] = r.duplicated(["symbol", "filed"], keep=False)
    z = pd.merge_asof(
        v.sort_values("date"),
        r,
        by="symbol",
        left_on="date",
        right_on="filed",
        allow_exact_matches=False,
        tolerance=pd.Timedelta(days=130),
    )
    z["annual"] = z.form.eq("10-K").astype(int)
    z["age"] = (z.date - z.filed).dt.days
    matched = z[ACCOUNTS].notna().all(axis=1) & z.ambiguous.eq(False)
    weak = (z.sales_yoy < 0) & (z.margin_delta < 0)
    solid = (z.sales_yoy >= 0) & (z.margin_delta >= 0)
    z["group"] = np.select([~matched, weak, solid], ["unknown", "weak", "solid"], "mixed")
    z["eligible"] = z.valid & z.correction & matched
    z["rule"] = z.eligible & weak
    return z


def alerts(score, dates):
    return score.groupby(dates).rank(method="average", pct=True).le(0.25)


def estimate():
    hashes = json.loads((h.DOC / "manifest.json").read_bytes())["hashes"]
    for path in (h.OUT / "candidates.parquet", h.OUT / "equity.csv"):
        if h.digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"E24 archive changed: {path}")
    v = attach(h.panel(), pd.read_parquet(OUT / "reports.parquet"))
    cols = [
        "date",
        "symbol",
        "valid",
        "correction",
        "selected",
        "net",
        "known",
        "group",
        "eligible",
        "rule",
        "filed",
        "accn",
        *ACCOUNTS,
        *TARGETS,
    ]
    out, log = [], []
    for year in h.YEARS:
        train, test = h.split(v, year)
        train &= v.eligible
        use = test & v.eligible
        z = v.loc[test, cols].copy()
        if v.loc[train, TARGETS].isna().any().any():
            raise ValueError("Missing label")
        for model, features in MODELS.items():
            a = v.loc[train, features].to_numpy(dtype=np.float32)
            b = v.loc[use, features].to_numpy(dtype=np.float32)
            for target in TARGETS:
                y = v.loc[train, target]
                fit = lgb.LGBMClassifier(**h.hist.OPTIONS).fit(a, y).booster_
                fit.save_model(str(OUT / f"{year}_{model}_{target}.txt"))
                z.loc[use, model + "_" + target] = fit.predict(b, num_threads=5)
                log.append(
                    {
                        "year": year,
                        "model": model,
                        "target": target,
                        "features": len(features),
                        "train": len(y),
                        "known": v.known[train].max(),
                        "symbols": v.symbol[train].nunique(),
                        "prior": y.mean(),
                        "scored": use.sum(),
                    }
                )
            z[model + "_score"] = z[model + "_rebound"] + z[model + "_large"] - z[model + "_stop3"]
            z[model] = alerts(z[model + "_score"], z.date)
        out.append(z)
        print(year, train.sum(), use.sum(), flush=True)
    table = pd.concat(out, ignore_index=True)
    keys = ["date", "symbol"]
    audit = keys + ["selected", "valid", "correction", "known", "net", *TARGETS]
    ref = pd.read_parquet(h.OUT / "candidates.parquet", columns=audit)
    pd.testing.assert_frame_equal(
        table[audit].sort_values(keys, ignore_index=True), ref.sort_values(keys, ignore_index=True)
    )
    table.to_parquet(OUT / "scores.parquet", index=False)
    pd.DataFrame(log).to_csv(DOC / "fits.csv", index=False)


if __name__ == "__main__":
    estimate()
