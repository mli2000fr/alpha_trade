"""Paired sensitivity to whole-share rounding, funds and costs after the initial experiment."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research.us_p2_joint_20261213_replay import OUT, guide, load_market, p1, st


def worker(rule, folder):
    m = load_market()
    g = pd.read_parquet(folder / ("ranked.parquet" if rule in ("both", "rank") else "original.parquet"))
    targets = guide(m, g, rule in ("size", "both"))
    records = []
    for bp in p1.FEES:
        with patch.object(st, "FEE", bp / 10000):
            for k in p1.CAPS:
                v, tr, bu, curve, daily, _ = st.simulate(m, "T3", k, "mirror5", targets)
                assert v["buys"] + v["misses"] == len(g)
                v.update(rule=rule, fee_bp=bp, **p1.stress.audit(m, bu, tr, daily, curve, k))
                records.append(v)
        print(rule, bp, len(records), flush=True)
        pd.DataFrame(records).to_csv(folder / f"sensitivity-{rule}.csv", index=False)
    return pd.DataFrame(records)


def main(folder=OUT):
    key = ["initial", "fee_bp"]
    metrics = ["final", "return_pct", "dd_pct", "win_pct", "day_low", "exposure_pct"]
    base = pd.read_csv(p1.OUT / "supplement/results.csv").query("rule=='low20_85'").copy()
    base["rule"] = "baseline"
    with ProcessPoolExecutor(max_workers=3) as pool:
        variants = list(pool.map(worker, ["size", "rank", "both"], [folder] * 3))
    x = pd.concat([base, *variants], ignore_index=True)
    assert len(x) == 588 and not x.duplicated(key + ["rule"]).any()
    initial = pd.read_csv(folder / "results.csv")
    check = x.merge(initial, on=key + ["rule"], validate="1:1")
    assert len(check) == 40
    for v in metrics:
        np.testing.assert_allclose(check[v + "_x"], check[v + "_y"], rtol=0, atol=1.0e-6)
    x = x.merge(base[key + metrics], on=key, suffixes=("", "_ref"), validate="m:1")
    for v in metrics:
        x["delta_" + v] = x[v] - x[v + "_ref"]
    x["better_both"] = (x.delta_return_pct > 0) & (x.delta_dd_pct > 0)
    x["pass30"] = x.dd_pct > -30
    x.to_csv(folder / "sensitivity.csv", index=False)
    z = x.groupby(["fee_bp", "rule"]).agg(
        median_return=("return_pct", "median"),
        worst_dd=("dd_pct", "min"),
        pass30=("pass30", "sum"),
        better_dd=("delta_dd_pct", lambda v: (v > 0).sum()),
        better_return=("delta_return_pct", lambda v: (v > 0).sum()),
        better_both=("better_both", "sum"),
        delta_ret=("delta_return_pct", "median"),
        delta_dd=("delta_dd_pct", "median"),
        worst_stress=("day_low", "min"),
    )
    z.to_csv(folder / "stress.csv")
    print(z.round(2).to_string())


if __name__ == "__main__":
    main()
