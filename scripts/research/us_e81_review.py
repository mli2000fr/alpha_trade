"""Evaluate the frozen E81 rules against both A and the pooled B control."""

import json
from pathlib import Path
from unittest.mock import patch

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research import us_e79_review as baseline
from scripts.research import us_e80_review as check
from scripts.research.us_e81_chart import draw
from scripts.research.us_e81_replay import provenance, replay
from scripts.research.us_e81_train import ARMS, DOC, KEY, OUT, base, choose, digest


def predictive(x, s):
    profile = pd.read_csv(DOC / "families.csv", index_col="symbol")
    if (
        len(profile) != 1788
        or not profile.index.is_unique
        or not profile.family.value_counts().sort_index().equals(profile.shuffled.value_counts().sort_index())
    ):
        raise ValueError("Membership")
    f = pd.read_parquet(base.src.OUT / "features.parquet")
    y = x.merge(f[[*KEY, *base.p.BASE]].assign(trade_date=f.trade_date.astype(str)), on=KEY, validate="1:1")
    if len(y) != 31079:
        raise ValueError("Missing features")
    for group, arm in [("family", "C"), ("shuffled", "E")]:
        if not y.symbol.map(profile[group]).equals(y[group]):
            raise ValueError("Wrong family")
        for j, g in y.groupby(group):
            pred = lgb.Booster(model_file=str(OUT / f"{arm}{j}.txt")).predict(g[base.p.BASE], num_threads=2)
            np.testing.assert_allclose(pred, g[arm], rtol=0, atol=1e-12)
    np.testing.assert_allclose(x.D, x.groupby("t")[["B", "C"]].rank(pct=True).mean(axis=1), rtol=0, atol=1e-12)
    pd.testing.assert_frame_equal(s, choose(x, pd.read_csv(base.DOC / "selections.csv")))
    rows = []
    for day, g in x.dropna(subset=["y"]).groupby("trade_date"):
        for arm in "ABCDE":
            rows.append(
                {
                    "signal": day,
                    "arm": arm,
                    "auc": roc_auc_score(g.y, g[arm]),
                    "brier": ((g[arm] - g.y) ** 2).mean() if arm != "D" else np.nan,
                }
            )
    daily = pd.DataFrame(rows)
    daily.to_csv(DOC / "skill_daily.csv", index=False)
    skill = daily.groupby("arm").mean(numeric_only=True)
    skill.to_csv(DOC / "skill.csv")
    details = s.merge(x, on=KEY, validate="m:1")
    details.groupby("arm").agg(
        known=("net", "count"),
        positive=("y", "mean"),
        mean_net=("net", "mean"),
        large=("net", lambda v: (v >= 0.2).sum()),
        symbols=("symbol", "nunique"),
        new=("new", "sum"),
    ).to_csv(DOC / "signals.csv")
    pd.crosstab(details.arm, details.family).to_csv(DOC / "mix.csv")
    return skill


def compare(accounts):
    out, summary = baseline.evaluate(accounts)
    # Swap names to reuse exactly the E79 eligibility rules against B.
    rename = {"A": "B", "B": "A"}
    temp = accounts.replace({"arm": rename})
    other, second = baseline.evaluate(temp)
    other = other.replace({"arm": rename})
    second = second.replace({"arm": rename})
    assert other[baseline.ID].equals(out[baseline.ID])
    for name in ("gain", "dd_pts", "ret_pts"):
        out[name + "_B"] = other[name + "_A"]
    summary = summary.rename(columns={"passed": "pass_A", "both_fees": "both_A"})
    summary = summary.merge(
        second[["arm", "bp", "wins_A", "median_A", "passed", "both_fees"]].rename(
            columns={"wins_A": "wins_B", "median_A": "median_B", "passed": "pass_B", "both_fees": "both_B"}
        ),
        on=["arm", "bp"],
        validate="1:1",
    )
    summary["eligible"] = summary.arm.isin(["C", "D"]) & summary.both_A & summary.both_B
    return out, summary


def main():
    if provenance() != json.loads((OUT / "replay.json").read_bytes()):
        raise ValueError("Changed inputs")
    x = pd.read_csv(DOC / "predictions.csv", float_precision="round_trip")
    s = pd.read_csv(DOC / "selections.csv")
    skill = predictive(x, s)
    data = {}
    for name in replay.engine.FILES:
        data[name] = pd.concat([pd.read_csv(OUT / f"{arm}_{name}.csv") for arm in ARMS], ignore_index=True)
        data[name].to_csv(DOC / f"{name}.csv", index=False)
    with patch.object(baseline, "DOC", DOC):
        baseline.audit(**data, slate=s)
    daily = data["daily"]
    with patch.multiple(check, OUT=OUT, DOC=DOC, ARMS=ARMS):
        check.coverage(daily, data["orders"])

    def reference(df):
        return (
            df[df.arm.isin(list("ABF"))]
            .set_index([*baseline.ID, "date"], verify_integrity=True)
            .sort_index()[["nav", "fees", "buys"]]
        )

    pd.testing.assert_frame_equal(reference(daily), reference(pd.read_csv(base.DOC / "daily.csv")), atol=1e-6, rtol=0)
    out, summary = compare(data["accounts"])
    out.to_csv(DOC / "comparisons.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    draw(daily, skill, DOC / "e81.png")
    files = set()
    for name in ("train", "replay"):
        f = OUT / f"{name}.json"
        files.add(f)
        for key, sha in json.loads(f.read_bytes()).items():
            if digest(Path(key)) != sha:
                raise ValueError(key)
            files.add(Path(key))
    for root, pattern in (
        (DOC, "*.csv"),
        (DOC, "*.md"),
        (OUT, "*.csv"),
        (OUT / "diagnostics", "*.txt"),
        (Path("scripts/research"), "us_e81_*.py"),
    ):
        files.update(root.glob(pattern))
    files.update(
        [
            DOC / "e81.png",
            Path("tests/test_us_e81_familles.py"),
            Path("scripts/research/us_e79_review.py"),
            Path("scripts/research/us_e80_review.py"),
        ]
    )
    checks = {"runs": daily.groupby(baseline.ID).ngroups, "eligible": summary[summary.eligible].arm.unique().tolist()}
    (DOC / "manifest.json").write_text(
        json.dumps({"checks": checks, "sha256": {f.as_posix(): digest(f) for f in sorted(files)}}, indent=2)
    )
    print(checks)


if __name__ == "__main__":
    main()
