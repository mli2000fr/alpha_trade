"""Exploratory cross-check on a fixed E49 selection. No model promotion."""

import numpy as np
import pandas as pd

from scripts.research.us_e50_inputs import OLD, OUT, REPORT
from scripts.research.us_e50_replay import FEES, follow, guide, load


def cross():
    keys = ["trade_date", "symbol"]
    joint = pd.read_parquet(OLD / "oracle.parquet").set_index(keys).sort_index()
    newer = pd.read_parquet(OUT / "scores.parquet").set_index(keys).sort_index()
    newer_ev = pd.read_parquet(OLD / "ev.parquet").set_index(keys).sort_index()
    pd.testing.assert_index_equal(joint.index, newer.index)
    pd.testing.assert_index_equal(joint.index, newer_ev.index)
    np.testing.assert_allclose(newer.ev, newer_ev.ev, atol=1.0e-12, rtol=0)
    np.testing.assert_allclose(joint.p2_score, newer_ev.p2_score, atol=1.0e-12, rtol=0)
    for k in ("long_probability", "oracle_rank", "long_model_sha256", "fold_start"):
        pd.testing.assert_series_equal(joint[k], newer[k], check_dtype=False)
    for k in ("p2_score", "p2_sha256"):
        joint[k] = newer[k]
    joint.reset_index().to_parquet(OLD / "p2.parquet", index=False)


def main():
    cross()
    cases = {
        "oracle": "Anciennes EV et P2",
        "ev": "Nouvelle EV, ancien P2",
        "p2": "Ancienne EV, nouveau P2",
        "new": "E49",
    }
    curves = pd.DataFrame(index=pd.read_csv(OUT / "equity.csv").date)
    monthly = []
    summary = []
    excluded = pd.read_csv(REPORT / "omissions.csv").set_index("excluded")
    for key in cases:
        days = load(OUT, OLD / (key + ".parquet") if key != "new" else None)
        targets = guide(days)
        for bp in FEES:
            row, path, _ = follow(days, targets, "B29", bp)
            if key != "p2":
                expected = pd.read_csv(REPORT / "accounts.csv").query("arm==@key and bp==@bp").end.item()
                np.testing.assert_allclose(row["end"], expected, atol=1.0e-6, rtol=0)
            summary.append(dict(row, arm=key))
            curves[f"{key}_{bp}"] = path
        if key != "new":
            for name in excluded.index:
                excluded.loc[name, key] = follow(days, guide(days, False, name), "B29", 8)[0]["end"]
        print(key, flush=True)
    curves.to_csv(REPORT / "cross_equity.csv")
    curves.index = pd.to_datetime(curves.index)
    monthly = curves.resample("ME").last()
    (monthly / monthly.shift().fillna(100000) - 1).to_csv(REPORT / "cross_monthly.csv")
    excluded.to_csv(REPORT / "cross_omissions.csv")
    pd.DataFrame(summary).to_csv(REPORT / "cross.csv", index=False)


if __name__ == "__main__":
    main()
