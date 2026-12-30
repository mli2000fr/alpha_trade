"""E85. Pair whole-share accounts by launch date, not by their final trades."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e84_review as base
from scripts.research.us_e85_replay import DOC, DURATIONS, LONG, STARTS, e, horizon, r

KEY = base.KEY
CALENDARS = {
    "all": STARTS,
    "additional": tuple(sorted(set(STARTS) - set(r.LAUNCHES))),
    "previous": tuple(r.LAUNCHES),
    "common": r.COMMON,
    "extended": r.EARLY,
    "disjoint": STARTS[::40],
}


def read(name):
    return pd.read_csv(DOC / f"{name}.csv", float_precision="round_trip")


def weight_checks(weights, daily):
    keys = ["bp", "offset", "entry"]
    panels = {}
    for arm in DURATIONS:
        w = weights[weights.arm == arm].set_index(keys, verify_integrity=True).sort_index()
        d = daily[daily.arm == arm].rename(columns={"date": "entry"}).set_index(keys).sort_index()
        pd.testing.assert_series_equal(w.signal, d.signal)
        np.testing.assert_array_equal(w.completed, w.groupby(level=["bp", "offset"]).cumcount())
        panels[arm] = w
    for arm, duration in DURATIONS.items():
        w = panels[arm]
        pd.testing.assert_index_equal(w.index, panels["A"].index)
        share = (
            np.zeros(len(w))
            if duration is None
            else np.ones(len(w))
            if duration == 0
            else np.clip(w.completed / duration, 0, 1).values
        )
        np.testing.assert_array_equal(w.recent_share, share)
        cols = list(e.SOLO)
        expected = panels["A"][cols].values + share[:, None] * (panels["T"][cols].values - panels["A"][cols].values)
        np.testing.assert_allclose(w[cols], expected, atol=1e-14, rtol=0)
        np.testing.assert_allclose(w[cols].sum(axis=1), 1)
        if duration:
            np.testing.assert_array_equal(w[cols].values[share == 1], panels["T"][cols].values[share == 1])


def audit():
    d = read("daily")
    o = read("orders")
    p = read("plans")
    totals = read("accounts").set_index(KEY, verify_integrity=True).sort_index()
    expected = {(i, bp, arm): horizon(i) for i in STARTS for bp in e.engine.FEES for arm in (*DURATIONS, *e.REF)}
    grouped = d.groupby(KEY)
    if grouped.size().to_dict() != expected or totals.sessions.to_dict() != expected:
        raise ValueError("Incomplete simulation coverage")
    if d.duplicated([*KEY, "date"]).any() or not (d.signal < d.date).all() or not grouped.head(1).previous.isna().all():
        raise ValueError("Invalid timeline or inherited positions")
    np.testing.assert_array_equal(grouped.prior.first(), 100000)
    np.testing.assert_allclose(grouped.nav.last(), totals.end, rtol=0, atol=1e-6)
    if not ((o.qty > 0) & (o.qty % 1 == 0)).all() or d.positions.max() > 5:
        raise ValueError("Position limits")
    if p.duplicated([*KEY, "entry", "symbol"]).any() or p.groupby([*KEY, "entry"]).size().max() > 5:
        raise ValueError("Invalid plans")
    fees = o.assign(cost=o.price * o.qty * o.bp / 10000).groupby(KEY).cost.sum()
    np.testing.assert_allclose(fees, grouped.fees.sum(), atol=1e-6, rtol=0)
    opened = o[o.reason == "OPEN"]
    np.testing.assert_array_equal(opened.groupby(KEY).size(), grouped.buys.sum())
    weight_checks(read("weights"), d)
    first = grouped.head(1)
    for arm in "BCD":

        def initial(a):
            return first[first.arm == a].set_index(["offset", "bp"])[["date", "buys", "nav", "cash", "held"]]

        pd.testing.assert_frame_equal(initial(arm), initial("A"), atol=0, rtol=0)
    return d, opened


def divergence(d, opened):
    trades = {k: set(zip(v.day, v.symbol, strict=True)) for k, v in opened.groupby(KEY)}
    records = []
    for (offset, bp), df in d.groupby(["offset", "bp"]):
        marks = df.pivot(index="date", columns="arm", values="nav")
        slots = df.pivot(index="date", columns="arm", values="held").fillna("")
        for arm in "ABCD":
            for ref in ("A", "T"):
                if arm == ref:
                    continue
                dates = set(marks.index[:40])
                a, b = ({x for x in trades[offset, bp, k] if x[0] in dates} for k in (arm, ref))
                gap = marks[arm] - marks[ref]
                n = DURATIONS[arm]
                records.append(
                    {
                        "offset": offset,
                        "bp": bp,
                        "arm": arm,
                        "ref": ref,
                        "shared": len(a & b),
                        "only_arm": len(a - b),
                        "only_ref": len(b - a),
                        "gap40": gap.iloc[39],
                        "held_diff40": slots[arm].iloc[39] != slots[ref].iloc[39],
                        "late_differences": sum(day >= marks.index[n] for day, _ in a ^ b) if n else None,
                    }
                )
    return pd.DataFrame(records)


def paired(df, dates, n):
    sub = df[(df.sessions == n) & df.offset.isin(dates)]
    if (sub.groupby("offset")[["start", "last"]].nunique() != 1).any().any():
        raise ValueError("Unpaired dates")
    tab = sub.pivot(index="offset", columns="arm", values="end")
    if tuple(tab.index) != tuple(dates) or tab.isna().any().any():
        raise ValueError("Incomplete panel")
    return tab


def eligible(all40, additional, ten, delta, risk):
    return bool(
        all40["wins"] >= 70
        and all40["median_gap"] > 0
        and additional >= 46
        and ten > 0
        and delta[0] > 0
        and risk <= 0.01
        and sum(x > 0 for x in delta) >= 2
    )


def compare(frame):
    rows = []
    criteria = []
    for bp, f in frame.groupby("bp"):
        tables = {}
        for name, offsets in CALENDARS.items():
            for n in base.SHORT:
                tab = paired(f, offsets, n)
                tables[name, n] = tab
                for arm in "ABCD":
                    for ref in ("A", "T", *e.REF):
                        if ref == arm:
                            continue
                        rows.append(
                            {
                                "bp": bp,
                                "calendar": name,
                                "sessions": n,
                                "arm": arm,
                                "ref": ref,
                                "count": len(tab),
                                "median_end": tab[arm].median(),
                                "below_start": int((tab[arm] < 100000).sum()),
                                **base.gaps(tab[arm], tab[ref]),
                            }
                        )
        long = f[f.sessions > 40].set_index(["offset", "arm"], verify_integrity=True)
        for arm in "ABCD":
            ten = (tables["all", 10][arm] - tables["all", 10]["T"]).median()
            for ref in ("T", "A"):
                if arm == ref:
                    continue
                all40 = base.gaps(tables["all", 40][arm], tables["all", 40][ref])
                new = base.gaps(tables["additional", 40][arm], tables["additional", 40][ref])
                delta = [long.loc[(i, arm), "end"] - long.loc[(i, ref), "end"] for i in LONG]
                risk = long.loc[(20, ref), "dd"] - long.loc[(20, arm), "dd"]
                criteria.append(
                    {
                        "bp": bp,
                        "arm": arm,
                        "ref": ref,
                        **all40,
                        "wins90": new["wins"],
                        "median10_vs_T": ten,
                        "gap178": delta[0],
                        "gap84": delta[1],
                        "gap78": delta[2],
                        "extra_dd178": risk,
                        "passed": eligible(all40, new["wins"], ten, delta, risk),
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(criteria)


def main():
    from scripts.research.us_e85_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, opened = audit()
    frame = base.prefixes(daily)
    pairs, decision = compare(frame)
    plot(daily, frame, DOC / "e85.png")
    for name, data in [
        ("horizons", frame),
        ("comparisons", pairs),
        ("decision", decision),
        ("divergence", divergence(daily, opened)),
    ]:
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decision.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e85.png",
        Path("scripts/research/us_e85_chart.py"),
        Path("scripts/research/us_e85_review.py"),
        Path("tests/test_us_e85_transition.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
