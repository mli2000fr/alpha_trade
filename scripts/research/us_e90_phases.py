"""Exploratory attribution. Split each rule at the sign change of its own return horizon."""

from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e84_review import prefixes
from scripts.research.us_e90_replay import old, previous, slowdown, source


def phases(nav):
    signals = slowdown(nav)
    for arm, metric in [("C", "ret1"), ("D", "recent2")]:
        signals[arm + "_early"] = signals[arm].where(signals[metric] < 0, 0.0)
        signals[arm + "_rebound"] = signals[arm].where(signals[metric] >= 0, 0.0)
    return signals


def split_replay(pilots, daily):
    arms = ("C", "D", "C_early", "D_early", "C_rebound", "D_rebound")
    books = previous.previous.requests(pd.read_csv(source.DOC / "requests.csv", float_precision="round_trip"))
    with threadpool_limits(limits=1), patch.multiple(previous, recovery=phases, ARMS=arms):
        m, raw = old.r.inputs()
        data = previous.replay(m, raw, dict(tuple(pilots.groupby(["offset", "bp"]))), books)
    actual = pd.DataFrame(data["daily"])
    keys = ["bp", "offset", "arm", "date"]

    def original(table):
        subset = table[table.arm.isin(["C", "D"])]
        return subset.set_index(keys, verify_integrity=True).nav.sort_index()

    pd.testing.assert_series_equal(original(actual), original(daily), atol=1e-6, rtol=0)
    joined = pd.concat([actual, daily[daily.arm == "A"]], ignore_index=True)
    metrics = prefixes(joined)
    metrics = metrics[metrics.sessions >= 40]
    keys = ["bp", "offset", "sessions"]
    reference = metrics.loc[metrics.arm == "A", [*keys, "end", "dd"]]
    result = metrics[metrics.arm != "A"].merge(reference, on=keys, suffixes=("", "_ref"), validate="many_to_one")
    result["gap"] = result.end - result.end_ref
    result["dd_gain"] = result.dd - result.dd_ref
    if len(result) != len(reference) * len(arms) or not np.isfinite(result.gap).all():
        raise ValueError("Phase calendar mismatch")
    return result
