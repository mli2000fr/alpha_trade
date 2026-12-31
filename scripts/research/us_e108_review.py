"""E108. Verify histories, fills, releases and comparisons with E105-B and flat sizing."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e107_review as audit107
from scripts.research.us_e107_replay import KEY
from scripts.research.us_e107_review import check, impact, previous, ref
from scripts.research.us_e108_replay import ARMS, COUNTS, DOC, e, old, prior, read

PAIRS = ("BA", "CA", "DA", "UA", "BU", "CU", "DU", "BC", "BD", "CD")


def replacements(z, orders):
    attempts = read("attempts")
    keys = [*KEY, "date", "symbol"]
    if attempts.duplicated(keys).any() or not (attempts.held + attempts.pending == 5).all():
        raise ValueError("Ordinary slot filtered")
    req = read("requests").rename(columns={"entry": "date"})
    k = ["offset", "bp", "date", "symbol", "rank", "votes", "growing"]
    obs = attempts.merge(
        req[k + ["signal", "observed", "present", "gap", "prior_count", "back", "stronger", *COUNTS]],
        on=k,
        how="left",
        validate="many_to_one",
    )
    if obs.signal.isna().any() or not (obs.signal < obs.date).all():
        raise ValueError("Absent vote record")
    if not obs.allowed.all():
        raise ValueError("Unexpected filter")
    for row in obs.itertuples():
        counts = [getattr(row, c) for c in COUNTS]
        valid = [x for x in counts if pd.notna(x)]
        hits = [i for i, x in enumerate(valid) if x > 0]
        if not hits or hits[0] != 0 or row.present != len(hits) or row.observed != len(valid):
            raise ValueError("Invalid history")
        lag = hits[1] if len(hits) > 1 else None
        back = bool(lag and len(valid) >= 7 and 2 <= lag - 1 <= 5)
        improved = back and counts[lag] < counts[0]
        if (row.back, row.stronger) != (back, improved):
            raise ValueError("Invalid return signal")
        level = 1.0
        if len(valid) >= 7:
            if row.arm == "U" or (row.arm in "BD" and not back):
                level = 0.75
            if row.arm == "D" and back and not improved:
                level = 0.875
            if row.arm == "C" and len(valid) == 10:
                level = 0.75 + 0.125 * (len(hits) > 2) + 0.125 * (len(hits) > 4)
        if level != row.factor or abs(row.adjusted - row.base_target * level) > 1e-12:
            raise ValueError("Incorrect sizing")
    locks = (
        read("locks")
        .query("timing=='filled'")
        .rename(columns={"released": "date", "symbol": "origin", "replacement": "symbol"})
    )
    pair = keys + ["origin", "entry"]
    if (
        set(map(tuple, locks[pair].values)) != set(map(tuple, obs[obs.filled][pair].values))
        or len(locks) != obs.filled.sum()
    ):
        raise ValueError("Unmatched released slots")
    fills = z.rename(columns={"entry": "date"})[keys + ["shares", "pnl", "exit", "reason"]]
    result = obs.merge(fills, on=keys, how="left", validate="one_to_one")
    np.testing.assert_array_equal(result.filled, result.shares.notna())
    # Reconcile the post-rounding weights of all actual buys against pre-open plans.
    buys = orders[orders.reason == "OPEN"].rename(columns={"day": "date"})
    plan = read("plans").rename(columns={"entry": "date"})
    actual = buys[keys + ["qty", "price", "weight"]].merge(
        plan[keys + ["target"]], on=keys, how="left", validate="one_to_one"
    )
    actual = actual.merge(result[keys + ["factor", "base_target"]], on=keys, how="left", validate="one_to_one")
    if actual.target.isna().any() or (actual.target - actual.base_target).abs().max() > 1e-12:
        raise ValueError("Missing or different opening instructions")
    wanted = actual.target * actual.factor.fillna(1.0)
    if (actual.weight > wanted + 1e-12).any():
        raise ValueError("Weight above adjusted instruction")
    # The book records executed weight as (qty * price) / equity at this purchase.
    under = (wanted * actual.qty / actual.weight - actual.qty) >= 1 + 1e-8
    if (under & actual.factor.notna()).any():
        raise ValueError("Unexpected sizing constraint on a replacement")
    return result


def compare(frame):
    equity = frame.pivot(index=["offset", "sessions", "bp", "start", "last"], columns="arm", values="end")
    if equity.isna().any().any():
        raise ValueError("Different horizons")
    with patch.multiple(impact, PAIRS=PAIRS, ARMS=ARMS):
        pairs = impact.paired(frame)
        disjoint = impact.paired(frame[frame.offset.isin(old.STARTS[::40]) & (frame.sessions == 40)])
    return pairs, disjoint, equity.reset_index()


def main():
    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with patch.multiple(audit107, ARMS=ARMS, read=read, prior=prior):
        daily, orders = audit107.audit()
        z = ref.lots(daily, orders)
        with threadpool_limits(limits=1):
            m, _ = old.r.inputs()
            checks = audit107.verify(z, m, orders)
            frame = check.prior.base.prefixes(daily)
    pairs, disjoint, effects = compare(frame)
    attempts = replacements(z, orders)
    retention = check.contributions(orders)
    with patch.object(previous.review, "ARMS", ARMS):
        results = previous.review.decision(pairs, retention)

    holdings = z.pivot(index=["offset", "bp", "entry", "symbol"], columns="arm", values="shares").reset_index()
    outputs = {
        "horizons": frame,
        "paired": pairs,
        "disjoint": disjoint,
        "contributions": retention,
        "decision": results,
        "replacements": attempts,
        "effects": effects,
        "lots": z,
        "entries": holdings,
        "shadow": checks,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in (DOC / "replay.json", Path("scripts/research/us_e108_review.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = results.groupby("arm").passed.all()
    report.update(
        accounts=daily.groupby(KEY).ngroups,
        purchases=len(z),
        preferred=passed[passed].index.tolist(),
        checked_stops=len(checks),
    )
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(len(z), len(checks), results)


if __name__ == "__main__":
    main()
