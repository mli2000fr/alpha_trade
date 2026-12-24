"""Fit E9 from per-security cross products. No supplier, broker or database access."""

import json
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_b29_local_audit as audit
from scripts.research.us_e9_panel import DOC, FEATURES, ROOT, digest

YEARS = range(2022, 2027)
LOCAL = ["return_5d", "vol_ratio_20_60", "relative_strength_20"]
IDX = np.array([1 + FEATURES.index(name) for name in LOCAL])
ARMS = ["common", "hierarchy", "individual"]
KEY = ["date", "symbol"]


def seal():
    files = [
        ROOT / "panel.json",
        ROOT / "sources.json",
        ROOT / "benchmark.parquet",
        DOC / "protocole.md",
        audit.PANEL,
        audit.ARCHIVE / "rankings.parquet",
        Path("config/data_quality/security_discontinuities.json"),
        Path("modelFactory/features.py"),
        Path("modelFactory/factor_features.py"),
        Path("modelFactory/oracle_path/directional.py"),
        Path("modelFactory/oracle_path/directional_features.py"),
    ]
    files += [
        Path("scripts/research") / (n + ".py")
        for n in (
            "us_e9_panel",
            "us_e9_hierarchy",
            "us_e9_report",
            "us_e7_report",
            "us_b29_local_audit",
            "us_q051_feature_groups_20261116",
            "us_q051_features173_sip_replay_20261116",
        )
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    path = ROOT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["hashes"] != hashes:
            raise ValueError("E9 inputs changed")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, file, indent=2)


def bucket(symbol):
    return int(sha256(symbol.encode()).hexdigest(), 16) % 5


def training_mask(frame, year):
    cutoff = pd.Timestamp(year, 1, 1)
    return (
        frame.date.ge(pd.Timestamp(year - 7, 1, 1))
        & frame.date.lt(cutoff)
        & frame.available.lt(cutoff)
        & frame.long.notna()
    )


def collect():
    baseline = audit.load_panel()
    baseline = baseline[baseline.date.dt.year.isin(YEARS)].copy()
    pool = baseline.set_index(KEY).index
    cross = {year: [] for year in YEARS}
    candidates = []
    receipts = []
    deltas = [col for col in FEATURES if col.endswith("_delta5")]
    for r in json.loads((ROOT / "panel.json").read_bytes()):
        file = ROOT / "panels" / (r["number"] + ".parquet")
        if digest(file) != r["sha256"]:
            raise ValueError("Changed E9 feature chunk")
        x = pd.read_parquet(file)
        x[deltas] = x[deltas].fillna(0.0)
        x = x[np.isfinite(x[FEATURES]).all(axis=1)].reset_index(drop=True)
        if not (x.long.isna() | ((x.date < x.available) & x.long.eq(x.net.gt(0)))).all():
            raise ValueError("Invalid training label")
        recent = x[x.date.dt.year.isin(YEARS)]
        candidates.append(recent[recent.set_index(KEY).index.isin(pool)])
        matrix = np.column_stack([np.ones(len(x)), x[FEATURES].to_numpy(), x.long])
        groups = x.groupby("identity", sort=False).indices
        for year in YEARS:
            mask = training_mask(x, year)
            ok = mask.to_numpy()
            receipts.append((year, int(ok.sum()), x.loc[mask, "available"].max()))
            for identity, indices in groups.items():
                ids = indices[ok[indices]]
                if len(ids):
                    a = matrix[ids]
                    cross[year].append((identity, x.symbol.iat[ids[0]], a.T @ a))
    f = pd.concat(candidates, ignore_index=True).rename(columns={"net": "check_net", "long": "check_long"})
    panel = baseline.merge(f, on=KEY, how="left", validate="1:1")
    if panel.loc[panel.long_probability.notna(), "identity"].isna().any():
        raise ValueError("E9 coverage missing for B29")
    q = panel.net.notna()
    np.testing.assert_allclose(panel.loc[q, "net"], panel.loc[q, "check_net"], atol=1e-10, rtol=0)
    if not panel.loc[q, "long"].eq(panel.loc[q, "check_long"]).all():
        raise ValueError("Target mismatch")
    timing = (
        pd.DataFrame(receipts, columns=["year", "rows", "known"]).groupby("year").agg({"rows": "sum", "known": "max"})
    )
    return panel, cross, timing


def standardize(raw):
    # Columns are [1, 29 predictors, y]. Transform the moments, leaving y untouched.
    total = raw.sum(axis=0)
    center = total[0, 1:-1] / total[0, 0]
    var = total.diagonal()[1:-1] / total[0, 0] - center**2
    scale = np.sqrt(np.where(var > 1e-12, var, 1.0))
    transform = np.diag(np.r_[1.0, 1 / scale, 1.0])
    transform[0, 1:-1] = -center / scale
    return transform.T @ raw @ transform, center, scale


def solve(moments, individual=True):
    """Eliminate the three local coefficients per name by a Schur complement."""
    m, center, scale = standardize(moments)
    gram = m[:, :-1, :-1]
    xy = m[:, :-1, -1]
    design = gram.sum(axis=0)
    penalty = np.eye(design.shape[0])
    penalty[0, 0] = 0
    lhs = design + 0.01 * design[0, 0] * penalty
    rhs = xy.sum(axis=0)
    common = np.linalg.solve(lhs, rhs)
    link = gram[:, :, IDX]
    local = gram[:, IDX][:, :, IDX] + 252 * np.eye(len(IDX))
    projection = np.linalg.solve(local, link.transpose(0, 2, 1)).transpose(0, 2, 1)
    shared = np.linalg.solve(
        lhs - (projection @ link.transpose(0, 2, 1)).sum(axis=0),
        rhs - (projection @ xy[:, IDX, None]).sum(axis=0).ravel(),
    )
    deviations = np.linalg.solve(local, (xy[:, IDX] - link.transpose(0, 2, 1) @ shared)[..., None])[..., 0]
    single = np.linalg.solve(gram + 252 * penalty, xy[..., None])[..., 0] if individual else None
    return {
        "center": center,
        "scale": scale,
        "common": common,
        "shared": shared,
        "local": deviations,
        "single": single,
        "base": rhs[0] / design[0, 0],
    }


def predict(fit, identities, test):
    ids = identities.get_indexer(test.identity)
    known = ids >= 0
    a = np.column_stack([np.ones(len(test)), (test[FEATURES].to_numpy() - fit["center"]) / fit["scale"]])
    values = {"common": a @ fit["common"], "hierarchy": a @ fit["shared"], "base": np.full(len(test), fit["base"])}
    values["hierarchy"][known] += (a[known][:, IDX] * fit["local"][ids[known]]).sum(axis=1)
    if fit["single"] is not None:
        values["individual"] = values["base"].copy()
        values["individual"][known] = (a[known] * fit["single"][ids[known]]).sum(axis=1)
    return pd.DataFrame(values, index=test.index).clip(0, 1)


def walk(panel, cross, timing):
    folds = []
    predictions = []
    for y in YEARS:
        names, symbols, matrices = zip(*cross[y], strict=True)
        identities = pd.Index(names)
        groups = np.array([bucket(s) for s in symbols])
        raw = np.stack(matrices)
        if (
            not identities.is_unique
            or raw[:, 0, 0].sum() != timing.loc[y, "rows"]
            or timing.loc[y, "known"] >= pd.Timestamp(y, 1, 1)
        ):
            raise ValueError("Invalid training chronology or duplicated economic identity")
        test = panel[panel.date.dt.year.eq(y) & panel.identity.notna()].copy()
        test["history"] = test.identity.map(pd.Series(raw[:, 0, 0], index=identities)).fillna(0).astype(int)
        test["bucket"] = test.symbol.map(bucket)
        test["b29"] = test.long_probability
        test["net18"] = (1 + test.net) * (1 + 0.0008) / (1 - 0.0008) * (1 - 0.0018) / (1 + 0.0018) - 1
        for group in [-1, 0, 1, 2, 3, 4]:
            keep = groups != group
            fit = solve(raw[keep], individual=group == -1)
            target = test if group == -1 else test[test.bucket.eq(group)]
            if group != -1 and set(np.array(symbols)[keep]).intersection(target.symbol):
                raise ValueError("Transfer split contaminated")
            score = predict(fit, identities[keep], target)
            if group != -1:
                score = score.add_prefix("excluded_")
            else:
                np.savez_compressed(ROOT / f"model-{y}.npz", **fit, names=np.array(names))
            test.loc[score.index, list(score)] = score
            folds.append(
                {
                    "year": y,
                    "excluded": group,
                    "rows": int(raw[keep, 0, 0].sum()),
                    "identities": int(keep.sum()),
                    "known_by": timing.loc[y, "known"],
                    "first": target.date.min(),
                    "test": len(target),
                    "test_symbols": target.symbol.nunique(),
                    "baseline": fit["base"],
                }
            )
        if test[[*ARMS, "excluded_hierarchy", "excluded_common", "excluded_base"]].isna().any().any():
            raise ValueError("Incomplete predictions")
        predictions.append(test.drop(columns=FEATURES))
    return pd.concat(predictions, ignore_index=True), pd.DataFrame(folds)


def run():
    from threadpoolctl import threadpool_limits

    from scripts.research.us_e9_report import report

    seal()
    with threadpool_limits(limits=1):
        panel, cross, timing = collect()
        print(timing, flush=True)
        predictions, folds = walk(panel, cross, timing)
    folds.to_csv(DOC / "folds.csv", index=False)
    report(predictions)


if __name__ == "__main__":
    run()
