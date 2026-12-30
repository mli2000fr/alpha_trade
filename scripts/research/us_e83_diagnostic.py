"""Post-hoc E83 mechanism checks. No change to the selection criteria."""

import json
from functools import partial
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e83_replay as e


def reconstruct(nav):
    # Independent calculation. Rebuild returns from 20k sleeves, use only
    # observations through yesterday, and average tied peer ranks.
    returns = nav.pct_change(fill_method=None)
    returns.iloc[0] = nav.iloc[0] / e.CAPITAL - 1
    score = (returns.rank(axis=1) - 1) / 4
    smooth = sum(score.rolling(n, min_periods=1).mean() for n in (5, 10, 20, 60)) / 4
    trend = smooth + 0.5 * (score.rolling(5, min_periods=1).mean() - score.rolling(60, min_periods=1).mean())
    level = (nav / nav.shift(20, fill_value=e.CAPITAL)).rank(axis=1)
    result = {"C": 0.05 + 0.05 * level, "D": 0.15 + 0.1 * trend, "flat": 0.15 + 0.1 * smooth}
    for key, weights in result.items():
        result[key] = weights.shift(1)
        result[key].iloc[: 20 if key == "C" else 5] = 0.2
    return result


def simulate(m, dates, cut):
    def load(name):
        return pd.read_csv(e.DOC / f"{name}.csv", float_precision="round_trip")

    sleeves = load("sleeves")
    logs = load("voices")
    accounts = load("accounts")
    results = []
    for period, offset, days, plans in e.generate(m, dates, cut):
        joined = [e.merged(group) for group in zip(*(days[a] for a in e.SOLO), strict=True)]
        proposals = list(zip(*(plans[a] for a in e.SOLO), strict=True))
        for bp in e.engine.FEES:

            def subset(df, period=period, bp=bp, offset=offset):
                return df[(df.period == period) & (df.bp == bp) & (df.offset == offset)]

            nav = subset(sleeves).set_index("entry")[list(e.SOLO)]
            estimates = reconstruct(nav)
            actual = subset(logs)
            for a in "CD":
                frame = actual[actual.arm == a].set_index("entry")
                pd.testing.assert_index_equal(frame.index, nav.index)
                np.testing.assert_allclose(frame[list(e.SOLO)], estimates[a], atol=1e-12, rtol=0)
                if a == "D":
                    weights = frame[list(e.SOLO)].values
            identity = tuple(range(5))
            assignments = permutations(identity) if period != "window" else [identity]
            for perm in [None, *assignments]:
                if perm is None:
                    # Use exact rank fractions for tied score stability.
                    prior = np.vstack([np.full(5, e.CAPITAL), nav.values[:-1]])
                    rank = e.ranks(nav.values / prior - 1)
                    w = np.full_like(weights, 0.2)
                    for i in range(5, len(nav)):
                        smooth = np.mean([rank[max(0, i - n) : i].mean(axis=0) for n in (5, 10, 20, 60)], axis=0)
                        w[i] = 0.2 + 0.1 * (smooth - 0.5)
                    np.testing.assert_allclose(w, estimates["flat"], atol=1e-12, rtol=0)
                    label = "flat"
                else:
                    w = weights[:, perm]
                    label = "D" if perm == identity else "swapped"
                targets = [e.combine(p, v) for p, v in zip(proposals, w, strict=True)]
                storage = {name: [] for name in e.engine.FILES}
                e.engine.simulate(joined, targets, label, bp, period, offset, storage)
                row = storage["accounts"][0]
                if perm == identity:
                    ref = subset(accounts)
                    np.testing.assert_allclose(row["end"], ref[ref.arm == "D"].end.item(), atol=1e-6, rtol=0)
                results.append(dict(**row, assignment=" ".join(e.SOLO[i] for i in perm) if perm else ""))
    return pd.DataFrame(results)


def main():
    for path, sha in json.loads((e.DOC / "replay.json").read_bytes())["sha256"].items():
        if e.digest(Path(path)) != sha:
            raise ValueError(path)
    crossings = set()
    with (
        threadpool_limits(limits=1),
        patch.multiple(e.e62, OUT=e.e82.OUT, DOC=e.e82.OUT),
        patch.object(e.e62.replay, "OUT", e.e82.OUT),
        patch.object(e.e62.replay.e52, "days_for", partial(e.e82.runner.with_missing_opens, e.e62.replay.e52.days_for)),
    ):
        m, dates, cut = e.e62.market()
        e.e82.verified_zd(m.prices)
        with e.e62.audit_settlement(m, crossings):
            rows = simulate(m, dates, cut)
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    rows.to_csv(e.DOC / "diagnostic.csv", index=False)
    print(rows.groupby(["bp", "period", "arm"]).end.agg(["size", "median", "max"]))


if __name__ == "__main__":
    main()
