"""Audit E84, pair strictly by launch, measure initial and sustained effects."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e84_replay import COMMON, DOC, EARLY, LAUNCHES, WARM, e, horizon

KEY = ["offset", "bp", "arm"]
SHORT = (5, 10, 20, 40)
REFS = ("A", *e.REF)


def read(name):
    return pd.read_csv(DOC / f"{name}.csv", float_precision="round_trip")


def checks():
    daily, accounts, orders, plans, weights, sleeves = map(
        read, ("daily", "accounts", "orders", "plans", "weights", "sleeves")
    )
    expected = {
        (i, bp, arm): horizon(i)
        for i in LAUNCHES
        for bp in e.engine.FEES
        for arm in [*e.REF, *WARM, "votes_B", "votes_C", "votes_D"]
        if WARM.get(arm.removeprefix("votes_"), 0) <= i
    }
    groups = daily.groupby(KEY)
    if (
        groups.size().to_dict() != expected
        or accounts.set_index(KEY, verify_integrity=True).sessions.to_dict() != expected
    ):
        raise ValueError("Missing or short account")
    if daily.duplicated([*KEY, "date"]).any() or not (daily.signal < daily.date).all():
        raise ValueError("Trading dates")
    if not groups.head(1).previous.isna().all():
        raise ValueError("Inherited positions")
    np.testing.assert_array_equal(groups.prior.first(), 100000)
    if plans.duplicated([*KEY, "entry", "symbol"]).any() or plans.groupby([*KEY, "entry"]).size().max() > 5:
        raise ValueError("Conflicting requests")
    if not ((orders.qty > 0) & (orders.qty % 1 == 0)).all() or daily.positions.max() > 5:
        raise ValueError("Position limits")
    fees = orders.assign(cost=orders.price * orders.qty * orders.bp / 10000).groupby(KEY).cost.sum()
    np.testing.assert_allclose(fees, groups.fees.sum(), atol=1e-6, rtol=0)
    np.testing.assert_array_equal(orders[orders.reason == "OPEN"].groupby(KEY).size(), groups.buys.sum())
    warm_groups = {k: v for k, v in expected.items() if k[-1] in WARM}
    if weights.groupby(KEY).size().to_dict() != warm_groups:
        raise ValueError("Voice coverage")
    np.testing.assert_array_equal(weights.observations, weights.groupby(KEY).cumcount() + weights.arm.map(WARM))
    if not weights[list(e.SOLO)].stack().between(0.1, 0.3).all():
        raise ValueError("Weight limits")
    np.testing.assert_allclose(weights[list(e.SOLO)].sum(axis=1), 1)
    if sleeves.groupby(KEY).size().to_dict() != {k: v + WARM[k[-1]] for k, v in warm_groups.items()}:
        raise ValueError("Warm-up length")
    # D on June 29 is a fresh investor observing the original E83 January pilots.
    old = pd.read_csv(e.DOC / "sleeves.csv")
    old = old[old.period == "continuous"]
    current = sleeves[(sleeves.offset == 120) & (sleeves.arm == "D")]

    def index(df):
        return df.set_index(["entry", "bp"], verify_integrity=True).sort_index()[list(e.SOLO)]

    pd.testing.assert_frame_equal(index(old), index(current), atol=1e-6, rtol=0)
    return daily


def prefixes(daily):
    rows = []
    for key, group in daily.groupby(KEY):
        records = group.to_dict("records")
        for n in sorted({*SHORT, len(records)}):
            metrics = e.engine.metrics(records[:n], e.engine.TOTAL)
            rows.append({**dict(zip(KEY, key, strict=True)), **metrics})
    return pd.DataFrame(rows)


def paired(frame, starts, n):
    subset = frame[(frame.sessions == n) & frame.offset.isin(starts)]
    if subset.groupby("offset").start.nunique().max() != 1 or subset.groupby("offset")["last"].nunique().max() != 1:
        raise ValueError("Dates differ")
    tab = subset.pivot(index="offset", columns="arm", values="end")
    if tuple(tab.index) != tuple(starts):
        raise ValueError("Unpaired launches")
    if min(starts) < 120:
        tab = tab.drop(columns=["D", "votes_D"], errors="ignore")
    if tab.isna().any().any():
        raise ValueError("Missing value")
    return tab


def gaps(a, b):
    diff = a - b
    return {
        "wins": int((diff > 0).sum()),
        "ties": int((diff == 0).sum()),
        "losses": int((diff < 0).sum()),
        "median_gap": diff.median(),
        "mean_gap": diff.mean(),
        "worst_gap": diff.min(),
        "best_gap": diff.max(),
    }


def gate(short, windows, long_gap, extra_dd, early=None, june=None):
    return bool(
        short > 0
        and windows["wins"] >= 20
        and windows["median_gap"] > 0
        and long_gap > 0
        and extra_dd <= 0.01
        and (early is None or (early >= 8 and june > 0))
    )


def compare(frame):
    pairs = []
    decisions = []
    for bp, f in frame.groupby("bp"):
        for calendar, dates in [("common", COMMON), ("extended", EARLY)]:
            for n in SHORT:
                tab = paired(f, dates, n)
                for arm in tab.columns:
                    for ref in REFS:
                        if arm == ref:
                            continue
                        pairs.append(
                            {
                                "bp": bp,
                                "calendar": calendar,
                                "sessions": n,
                                "arm": arm,
                                "ref": ref,
                                "count": len(tab),
                                "median_end": tab[arm].median(),
                                "below_start": int((tab[arm] < 100000).sum()),
                                **gaps(tab[arm], tab[ref]),
                            }
                        )
        first = paired(f, COMMON, 10)
        full = paired(f, COMMON, 40)
        early = paired(f, EARLY, 40)
        long = f[f.sessions == 78].set_index("arm", verify_integrity=True)
        june = f[f.sessions == 84].set_index("arm", verify_integrity=True)
        for arm in "BCD":
            short = (first[arm] - first.A).median()
            wins = gaps(early[arm], early.A)["wins"] if arm != "D" else None
            delta = june.loc[arm, "end"] - june.loc["A", "end"] if arm != "D" else None
            for ref in REFS:
                window = gaps(full[arm], full[ref])
                advantage = long.loc[arm, "end"] - long.loc[ref, "end"]
                risk = long.loc[ref, "dd"] - long.loc[arm, "dd"]
                decisions.append(
                    {
                        "arm": arm,
                        "bp": bp,
                        "ref": ref,
                        "median10_vs_A": short,
                        **window,
                        "long_gap": advantage,
                        "extra_dd": risk,
                        "wins15_vs_A": wins,
                        "june_gap_vs_A": delta,
                        "passed": gate(short, window, advantage, risk, wins, delta),
                    }
                )
    return pd.DataFrame(pairs), pd.DataFrame(decisions)


def main():
    from scripts.research.us_e84_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily = checks()
    frame = prefixes(daily)
    pairs, decisions = compare(frame)
    plot(daily, frame, DOC / "e84.png")
    for name, data in [("horizons", frame), ("comparisons", pairs), ("decision", decisions)]:
        data.to_csv(DOC / f"{name}.csv", index=False)
    qualified = decisions.groupby("arm").passed.all()
    report["eligible"] = qualified[qualified].index.tolist()
    report["portfolios"] = daily.groupby(KEY).ngroups
    report["diagnostics"] = daily[daily.arm.str.startswith("votes_")].groupby(KEY).ngroups
    for p in [DOC / n for n in ("replay.json", "horizons.csv", "comparisons.csv", "decision.csv")] + [
        Path("scripts/research/us_e84_review.py"),
        Path("scripts/research/us_e84_chart.py"),
        DOC / "e84.png",
        Path("tests/test_us_e84_preparation.py"),
    ]:
        report["sha256"][p.as_posix()] = e.digest(p)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["portfolios"], report["diagnostics"], report["eligible"])


if __name__ == "__main__":
    main()
