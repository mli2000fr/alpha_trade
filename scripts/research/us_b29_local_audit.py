"""Reproduce the B29 score audit from the local E3 and feature-group archives."""

import json
from hashlib import sha256
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "artifacts/research/us_q051_feature_groups/20261116-lot1/variants/B"
PANEL = ROOT / "artifacts/research/us_e3_tails/20261222-v2/panel.parquet"
OUT = ROOT / "doc/audit/us_b29_local_20261223"


def load_panel():
    cols = ["date", "symbol", "long_probability", "long_auc", "oracle_rank", "selected"]
    panel = pd.read_parquet(PANEL, columns=cols + ["long", "net", "category"])
    original = pd.read_parquet(
        ARCHIVE / "rankings.parquet", columns=cols + ["long_model_sha256"], filters=[("oracle_rank", "<=", 179)]
    )
    keys = ["date", "symbol"]
    a = panel.set_index(keys, verify_integrity=True).sort_index()
    b = original.set_index(keys, verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(a[cols[2:]], b[cols[2:]], check_dtype=False, check_exact=True)
    a["model"] = b.long_model_sha256
    assert a.groupby(level=0).size().eq(179).all()
    assert a.model.isna().equals(a.long_probability.isna())
    valid = a.net.notna()
    assert a.loc[valid, "net"].gt(0).eq(a.loc[valid, "long"]).all()
    return a.reset_index()


def coefficients():
    # Only use the project’s own serialized weights with matching archive digests.
    result = []
    for batch in json.loads((ARCHIVE / "models.json").read_text()).values():
        for name, digest in batch["research_model_files"].items():
            path = ROOT / name.replace(chr(92), "/")
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Different B29 archive: {path}")
            fit = joblib.load(path)["calibrator"]
            result.append({"model": digest, "slope": fit.coef_.item(), "intercept": fit.intercept_.item()})
    weights = pd.DataFrame(result).drop_duplicates().set_index("model", verify_integrity=True)
    records = []
    for path in (ARCHIVE.parents[1] / "jobs").glob("*/models.json"):
        for r in json.loads(path.read_text())["models"]:
            if r["variant"] == "B":
                records.append(
                    {
                        "model": r["sha256"],
                        "prior": r["calibration"]["positive_rate"],
                        "available": pd.Timestamp(r["available"]),
                        "auc": r["calibration"]["auc"],
                        "fit_rows": r["fit_rows"],
                        "cal_rows": r["calibration_rows"],
                    }
                )
    prior = pd.DataFrame(records).drop_duplicates().set_index("model", verify_integrity=True)
    assert set(weights.index) == set(prior.index)
    return weights.join(prior)


def summarize(g):
    observed = g[g.net.notna()]
    return {
        "n": len(g),
        "qualified": len(observed),
        "dates": g.date.nunique(),
        "symbols": g.symbol.nunique(),
        "wins": int(observed.long.sum()),
        "stops": int(observed.category.isin([0, 1]).sum()),
        "score": observed.long_probability.mean() if observed.long_probability.notna().all() else np.nan,
        "win": observed.long.mean(),
        "net": observed.net.mean(),
        "stop": observed.category.isin([0, 1]).mean(),
        "big": observed.category.eq(3).mean(),
    }


def comparisons(x):
    # Set ranks and membership before removing missing outcomes. Never refill.
    scored = x[x.long_probability.notna()].sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    )
    groups = scored.groupby("date")
    top = scored[groups.cumcount() < 10]
    bottom = scored[groups.cumcount(ascending=False) < 10]
    assert groups.size().min() >= 20
    assert set(top.index[top.long_probability.gt(0.5) & top.long_auc.ge(0.5)]) == set(x.index[x.selected])
    arms = {"oracle": x, "scored": scored, "top10": top, "bottom10": bottom, "B29": scored[scored.selected]}
    for name, sign in [("negative", -1), ("positive", 1)]:
        arm = scored[scored.slope.mul(sign).gt(0)]
        arms["B29_" + name] = arm[arm.selected]
    return arms


def daily_differences(arms):
    daily = pd.DataFrame(index=pd.Index(sorted(arms["oracle"].date.unique()), name="date"))
    for name, x in arms.items():
        for metric in ["net", "long"]:
            daily[name + "_" + metric] = x.groupby("date")[metric].mean()
    y = arms["scored"].dropna(subset=["net"])
    for score, suffix in [("long_probability", ""), ("raw", "_raw"), ("prior", "_prior")]:
        ranks = y.groupby("date")[[score, "net"]].rank()
        centered = ranks - ranks.groupby(y.date).transform("mean")
        products = centered.prod(axis=1).groupby(y.date).sum()
        daily["spearman" + suffix] = products / centered.pow(2).groupby(y.date).sum().prod(axis=1).pow(0.5)
        daily["brier" + suffix] = (y[score] - y.long).pow(2).groupby(y.date).mean()
    daily["delta_brier"] = daily.brier - daily.brier_raw
    daily["vs_prior"] = daily.brier - daily.brier_prior
    for col in ["net", "long"]:
        daily["spread_" + col] = daily["top10_" + col] - daily["bottom10_" + col]
        daily["edge_" + col] = daily["B29_" + col] - daily["scored_" + col]
    return daily


def interval(values, block=20):
    """Descriptive circular block bootstrap. Keep whole sessions together."""
    data = values.to_numpy()
    rng = np.random.default_rng(20261223)
    n = len(data)
    if n < 3 * block:
        return (np.nan, np.nan)
    means = []
    for _ in range(50):
        starts = rng.integers(n, size=(100, (n + block - 1) // block))
        idx = (starts[:, :, None] + np.arange(block)).reshape(100, -1)[:, :n] % n
        means.extend(np.nanmean(data[idx], axis=1))
    return np.quantile(means, [0.025, 0.975])


def main():
    x = load_panel()
    slopes = coefficients()
    assert set(x.model.dropna()) == set(slopes.index)
    x = x.join(slopes, on="model")
    assert (x.model.isna() | x.available.lt(x.date)).all()
    np.testing.assert_allclose(x.long_auc, x.auc)
    # Invert the archived logistic calibration, independently of any realized outcome.
    from scipy.special import expit, logit

    assert slopes.slope.abs().min() > 1e-8
    x["raw"] = expit((logit(x.long_probability) - x.intercept) / x.slope)
    np.testing.assert_allclose(expit(x.intercept + x.slope * logit(x.raw)), x.long_probability, atol=1e-12)
    arms = comparisons(x)
    daily = daily_differences(arms)
    periods = {"all": daily.index, "Q1_2025": daily.loc["2025-01":"2025-03"].index}
    for freq in ["Y", "M"]:
        for key, frame in daily.groupby(daily.index.to_period(freq)):
            periods[str(key)] = frame.index
    summary, contrasts, counts = [], [], []
    for period, dates in periods.items():
        for name, arm in arms.items():
            summary.append(dict(period=period, arm=name, **summarize(arm[arm.date.isin(dates)])))
        row = {"period": period, "sessions": len(dates)}
        for metric in [
            "spread_net",
            "spread_long",
            "edge_net",
            "edge_long",
            "spearman",
            "spearman_raw",
            "delta_brier",
            "spearman_prior",
            "vs_prior",
        ]:
            v = daily.loc[dates, metric]
            row[metric] = v.mean()
            row[metric + "_n"] = v.count()
            row[metric + "_low"], row[metric + "_high"] = interval(v)
        for metric in ["brier", "brier_raw", "brier_prior"]:
            row[metric] = daily.loc[dates, metric].mean()
        contrasts.append(row)
        z = x[x.date.isin(dates) & x.model.notna()]
        models = z.drop_duplicates("model")
        counts.append(
            {
                "period": period,
                "models": len(models),
                "negative": models.slope.lt(0).sum(),
                "fit_median": models.fit_rows.median(),
                "cal_median": models.cal_rows.median(),
                "negative_auc_pass": (models.slope.lt(0) & models.long_auc.ge(0.5)).sum(),
                "scored": len(z),
                "above_half": z.long_probability.gt(0.5).sum(),
                "negative_scored": z.slope.lt(0).sum(),
                "selected": z.selected.sum(),
                "negative_selected": (z.slope.lt(0) & z.selected).sum(),
            }
        )
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in [("signals", summary), ("contrasts", contrasts), ("calibration", counts)]:
        pd.DataFrame(rows).to_csv(OUT / (name + ".csv"), index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
