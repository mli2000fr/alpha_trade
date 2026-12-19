"""Post-hoc sensitivity: rankings before logistic calibration. No new target or threshold."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd

from scripts.research import us_p2_joint_20261213_replay as runner
from scripts.research import us_p2_joint_20261213_report as report
from scripts.research import us_p2_joint_20261213_stress as stress


def raw_probabilities(base, table):
    source = Path("artifacts/research/us_q051_b_early_sl/20261116-v1")
    plan = json.loads((source / "protocol.json").read_text())
    frames = []
    for year in runner.YEARS:
        model = joblib.load(base / str(year) / "models.joblib")
        meta = json.loads((base / str(year) / "done.json").read_text())
        cols = meta["features"]
        year_rows = table.loc[table.date.dt.year.eq(year) & table.early.notna()].copy()
        tasks = [t["key"] for t in plan["tasks"] if t["year"] == year]
        test = pd.concat(
            [
                pd.read_parquet(source / "jobs" / task / "testing.parquet", columns=["date", "symbol", *cols[:-1]])
                for task in tasks
            ]
        )
        full = year_rows.merge(test, on=["date", "symbol"], validate="1:1")
        assert len(full) == len(year_rows)
        for h in runner.HEADS:
            m, c = model[h]
            logs = m.predict_proba(full[cols], raw_score=True)
            probs = c.predict_proba(logs[:, None])[:, 1]
            np.testing.assert_allclose(probs, full[h], atol=1.0e-12, rtol=0.0)
            full[h] = m.predict_proba(full[cols])[:, 1]
        frames.append(full[table.columns])
    return pd.concat([*frames, table.loc[table.early.isna()]], ignore_index=True)


def run():
    base = runner.OUT
    dest = base / "uncalibrated-order"
    dest.mkdir(exist_ok=True)
    table = pd.read_parquet(base / "signals.parquet")
    # A strictly monotone calibrator leaves the exact order unchanged up to sign.
    # This is an ordering comparison only. Never pass a reversed score as a probability.
    ranked = table.groupby("date")[list(runner.HEADS)].rank(method="average")
    n = table.groupby("date").symbol.transform("size")
    for year in runner.YEARS:
        model = json.loads((base / str(year) / "done.json").read_text())
        mask = table.date.dt.year.eq(year)
        for col in runner.HEADS:
            assert model[col]["slope"] != 0 and table.loc[mask, col].dropna().between(0, 1, inclusive="neither").all()
            if model[col]["slope"] < 0:
                ranked.loc[mask, col] = 1 + n[mask] - ranked.loc[mask, col]
    table["score"] = runner.joint_score(ranked, n)
    assert table.score.between(-1, 1).all()
    original = table.set_index(["date", "symbol"]).score.sort_index()
    raw = raw_probabilities(base, table)
    rank = raw.groupby("date")[list(runner.HEADS)].rank(method="average")
    n = raw.groupby("date").symbol.transform("size")
    raw["score"] = runner.joint_score(rank, n)
    np.testing.assert_allclose(raw.set_index(["date", "symbol"]).score.sort_index(), original, rtol=0, atol=1.0e-12)
    raw.to_parquet(dest / "signals.parquet", index=False)
    (dest / "plan.json").write_text(json.dumps(runner.PLAN, indent=2))
    (dest / "scope.txt").write_text(
        "Post-hoc uncalibrated ranking. Models and training plan in parent folder; original probabilities rechecked."
    )
    with patch.object(runner, "OUT", dest), patch.object(runner, "signal_frame", lambda m: raw):
        runner.run()
    with patch.object(report, "OUT", dest):
        report.audit()
        report.chart()


if __name__ == "__main__":
    if "stress" in sys.argv:
        stress.main(runner.OUT / "uncalibrated-order")
    else:
        run()
