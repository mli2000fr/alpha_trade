"""E109. Reconcile price signals, replacement sizes and performance against both controls."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e107_review as audit107
from scripts.research.us_e107_replay import KEY
from scripts.research.us_e107_review import check, impact, previous, ref
from scripts.research.us_e109_signals import ARMS, DOC, FEATURES, FLAGS, KEYS, e, old, prior, read

PAIRS = ("RT", "AT", "BT", "CT", "DT", "AR", "BR", "CR", "DR", "AU", "BU", "CU", "DU", "RU", "TU")


def replacements(z, orders):
    attempts = read("attempts")
    keys = [*KEY, "date", "symbol"]
    if attempts.duplicated(keys).any() or not (attempts.held + attempts.pending == 5).all():
        raise ValueError("Ordinary slot filtered")
    req = read("requests").rename(columns={"entry": "date"})
    k = ["offset", "bp", "date", "symbol", "rank", "votes", "growing"]
    obs = attempts.merge(
        req[k + ["signal", "observed", "present", "gap", "prior_count", "back", "stronger", *prior.COUNTS, *FEATURES]],
        on=k,
        how="left",
        validate="many_to_one",
    )
    if obs.signal.isna().any() or not (obs.signal < obs.date).all():
        raise ValueError("Absent vote record")
    if not obs.allowed.all():
        raise ValueError("Unexpected filter")
    for row in obs.itertuples():
        counts = [getattr(row, c) for c in prior.COUNTS]
        valid = [x for x in counts if pd.notna(x)]
        hits = [i for i, x in enumerate(valid) if x > 0]
        if not hits or hits[0] != 0 or row.present != len(hits) or row.observed != len(valid):
            raise ValueError("Invalid history")
        lag = hits[1] if len(hits) > 1 else None
        back = bool(lag and len(valid) >= 7 and 2 <= lag - 1 <= 5)
        improved = back and counts[lag] < counts[0]
        if (row.back, row.stronger) != (back, improved):
            raise ValueError("Invalid return signal")
        full = row.arm == "T" or len(valid) < 7 or (back and (row.arm == "R" or getattr(row, FLAGS[row.arm])))
        level = 1.0 if full else 0.75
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


def validate_prices(p):
    rows = read("requests").query("back").drop_duplicates(KEYS)
    for r in rows.itertuples():
        j = p.dates.get_loc(pd.Timestamp(r.signal))
        i = j - int(r.gap) - 1
        if str(p.dates[i].date()) != r.anchor or str(p.dates[j + 1].date()) != r.entry:
            raise ValueError("Invalid signal window")

        def move(a, b, s):
            col = p.cols[s]
            return p.close[b, col] / p.close[a, col] * np.prod(p.split[a + 1 : b + 1, col]) - 1

        u = move(i, j - 1, r.symbol)
        v = move(j - 2, j - 1, r.symbol)
        w = move(j - 1, j, r.symbol)
        x = move(i, j - 1, "SPY")
        y = move(j - 1, j, "SPY")
        prev = ((1 + u) / (1 + x)) ** (1 / r.gap) - 1
        now = (w - y) / (1 + y)
        np.testing.assert_allclose(
            [u, v, w, x, y, prev, now],
            [r.absence, r.eve, r.today, r.spy_absence, r.spy_today, r.rel_before, r.rel_today],
            rtol=0,
            atol=1e-12,
        )
        a, b, c = u < -1e-12, v <= 1e-12 and w > 1e-12, now > max(0, prev) + 1e-12
        if (a, b, c, a and b and c) != (r.correction, r.turn, r.relative, r.combined):
            raise ValueError("Invalid price tests")
    return len(rows)


def compare(frame, *, uniform=True):
    arms = ARMS
    comparisons = tuple(k for k in PAIRS if not k.endswith("U"))
    if uniform:
        frame = pd.concat([frame, read("horizons", prior.DOC).query("arm=='U'")], ignore_index=True)
        arms = (*ARMS, "U")
        comparisons = PAIRS
    equity = frame.pivot(index=["offset", "sessions", "bp", "start", "last"], columns="arm", values="end")
    if equity.isna().any().any():
        raise ValueError("Different horizons")
    with patch.multiple(impact, PAIRS=comparisons, ARMS=arms):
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
            report["price_windows"] = validate_prices(m.prices)
            checks = audit107.verify(z, m, orders)
            frame = check.prior.base.prefixes(daily)
    pairs, disjoint, effects = compare(frame)
    attempts = replacements(z, orders)
    # The common scorecard and top ten attribution use A as the reference label.
    alias = {"T": "A", "A": "T"}
    rename = {"arm": alias, "ref": alias}
    retention = check.contributions(orders.replace({"arm": alias}))
    with patch.object(previous.review, "ARMS", tuple(alias.get(a, a) for a in ARMS)):
        results = previous.review.decision(pairs.replace(rename), retention)
    results = results.replace(rename)
    retention = retention.replace(rename)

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
    for path in (DOC / "replay.json", Path("scripts/research/us_e109_review.py")):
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
