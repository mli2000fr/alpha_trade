"""Forward outcomes for assessment only. Never imported by the replay."""

import numpy as np
import pandas as pd

from scripts.research.us_e96_replay import DAY, GROUP

FLAGS = {"B": "divided", "C": "widening", "D": "early"}
MEASURES = ["change", "loss", "dip"]


def outcomes(signals, daily):
    ref = daily[daily.arm == "A"].rename(columns={"date": "entry"})
    x = signals.merge(ref[DAY + ["signal", "prior", "nav"]], on=DAY + ["signal"], how="left", validate="one_to_one")
    if len(x) != len(ref) or x[["nav", "prior"]].isna().any().any():
        raise ValueError("Incomplete control")
    x = x.sort_values(GROUP + ["entry"])
    if not x.completed.eq(x.groupby(GROUP).cumcount()).all():
        raise ValueError("Unordered signals")
    nav = x.groupby(GROUP).nav
    result = []
    path = []
    for h in range(1, 11):
        path.append(nav.shift(1 - h))
        if h not in (1, 5, 10):
            continue
        ready = x.completed.ge(10) & path[-1].notna()
        z = x.loc[ready, DAY + ["signal", "completed", "collective", "spread", *FLAGS.values()]].copy()
        z["horizon"] = h
        z["change"] = (path[-1] / x.prior - 1).loc[ready]
        z["loss"] = z.change < 0
        z["dip"] = (pd.concat(path, axis=1).min(axis=1) <= 0.98 * x.prior).loc[ready]
        result.append(z)
    return pd.concat(result, ignore_index=True)


def spaced(group, horizon):
    indices = []
    first = 0
    for i, t in zip(group.index, group.completed, strict=True):
        if t >= first:
            indices.append(i)
            first = t + horizon
    return group.loc[indices]


def summarize(panel):
    rows = []
    for (bp, h), group in panel.groupby(["bp", "horizon"]):
        for arm, flag in FLAGS.items():
            applicable = group[group.collective >= 0] if arm == "D" else group
            for active in (True, False):
                x = applicable[applicable[flag].eq(active)]
                main = x[x.offset == 20]
                other = x[(x.offset != 20) & (x.completed + h <= 40)]
                by_date = other.groupby("entry")[MEASURES].mean()
                for sample, values in [("main", main), ("spaced", spaced(main, h)), ("other_dates", by_date)]:
                    rows.append(
                        dict(
                            bp=bp,
                            horizon=h,
                            arm=arm,
                            alert=active,
                            sample=sample,
                            n=len(values),
                            **{k: float(values[k].mean()) if len(values) else np.nan for k in MEASURES},
                        )
                    )
    return pd.DataFrame(rows)
