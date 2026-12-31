"""Audit E86 and separate forecast diagnostics from investable outcomes."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e85_review as prior
from scripts.research.us_e86_replay import DOC, e, old

KEY = prior.KEY
NAMES = list(e.SOLO)
LEVELS = ["penalty_" + s for s in NAMES]


def read(name, folder=DOC):
    return pd.read_csv(folder / f"{name}.csv", float_precision="round_trip")


def independent(nav):
    # Independent reconstruction by comparing each return to the third sorted value.
    positions = np.vstack([np.full(5, e.CAPITAL), nav])
    signs = {}
    for n in (5, 10, 20, 60):
        x = positions[n:-1] / positions[: -n - 1] - 1
        z = np.zeros_like(nav)
        z[n:] = np.sign(x - np.sort(x, axis=1)[:, 2:3])
        signs[n] = z
    pair = signs[5] + signs[10]
    b = pair == -2
    both = b & (signs[20] == -1)
    c = both & ((np.arange(len(nav))[:, None] < 60) | (signs[60] == -1))
    state = np.zeros(5)
    d = []
    for row in pair:
        state = np.where(row == -2, np.minimum(1, state + 0.25), np.where(row == 2, np.maximum(0, state - 0.25), state))
        d.append(state)
    return {"A": np.zeros_like(nav), "B": b, "C": c, "D": np.array(d), "C20": both}


def audit_weights(w, pilots, daily):
    by_key = dict(tuple(w.groupby(KEY)))
    for (i, bp), panel in pilots.groupby(["offset", "bp"]):
        levels = independent(panel[NAMES].values)
        np.testing.assert_array_equal(panel.relative, np.arange(-20, old.horizon(i)))
        dates = panel.date.to_numpy()
        base = by_key[i, bp, "A"][NAMES].values
        for arm, values in levels.items():
            if arm == "C20" and i not in old.LONG:
                continue
            g = by_key[i, bp, arm]
            np.testing.assert_array_equal(g.signal, dates[19:-1])
            np.testing.assert_array_equal(g.entry, dates[20:])
            np.testing.assert_array_equal(g[LEVELS], values[20:])
            v = g[NAMES].values
            np.testing.assert_allclose(v.sum(axis=1), 1)
            if np.min(v) < 0.1 - 1e-12 or np.max(v) > 0.3 + 1e-12 or np.any((v > base + 1e-12) & (values[20:] > 0)):
                raise ValueError("Invalid voice")
    if len(w) != len(daily) or w.duplicated([*KEY, "entry"]).any():
        raise ValueError("Weight coverage")


def audit():
    d = read("daily")
    o = read("orders")
    p = read("plans")
    w = read("weights")
    pilots = read("pilots")
    totals = read("accounts").set_index(KEY, verify_integrity=True).sort_index()
    expected = {
        (i, bp, a): old.horizon(i)
        for i in old.STARTS
        for bp in e.engine.FEES
        for a in ("A", "B", "C", "D", "C20")
        if a != "C20" or i in old.LONG
    }
    groups = d.groupby(KEY)
    if groups.size().to_dict() != expected or totals.sessions.to_dict() != expected:
        raise ValueError("Account coverage")
    if d.duplicated([*KEY, "date"]).any() or not (d.signal < d.date).all() or not groups.head(1).previous.isna().all():
        raise ValueError("Portfolio clock")
    np.testing.assert_array_equal(groups.prior.first(), 100000)
    np.testing.assert_allclose(groups.nav.last(), totals.end, rtol=0, atol=1e-6)
    if not ((o.qty > 0) & (o.qty % 1 == 0)).all() or d.positions.max() > 5:
        raise ValueError("Position limits")
    if p.duplicated([*KEY, "entry", "symbol"]).any() or p.groupby([*KEY, "entry"]).size().max() > 5:
        raise ValueError("Invalid plans")
    fees = o.assign(cost=o.price * o.qty * o.bp / 10000).groupby(KEY).cost.sum()
    np.testing.assert_allclose(fees, groups.fees.sum(), atol=1e-6, rtol=0)
    np.testing.assert_array_equal(o[o.reason == "OPEN"].groupby(KEY).size(), groups.buys.sum())
    audit_weights(w, pilots, d)
    same = d[d.offset.isin(old.LONG) & d.arm.isin(["C", "C20"])].groupby(KEY).head(40)
    track = same.pivot(index=["offset", "bp", "date"], columns="arm", values="nav")
    np.testing.assert_array_equal(track.C, track.C20)
    return d, o, w, pilots


def future(w, pilots):
    # Descriptive only: a relative alert may precede either recovery or further losses.
    rows = []
    for bp in e.engine.FEES:
        path = pilots[(pilots.offset == 20) & (pilots.bp == bp)]
        marks = path.set_index("date")[NAMES]
        ahead = marks.shift(-5) / marks - 1
        for a in ("B", "C", "D", "C20"):
            sub = w[(w.offset == 20) & (w.bp == bp) & (w.arm == a)]
            for row in sub.itertuples():
                ret = ahead.loc[row.signal].values
                mask = np.array([getattr(row, c) > 0 for c in LEVELS])
                if np.isfinite(ret).all() and mask.any() and not mask.all():
                    rows.append(
                        {
                            "bp": bp,
                            "arm": a,
                            "signal": row.signal,
                            "flagged": int(mask.sum()),
                            "penalized": ret[mask].mean(),
                            "other": ret[~mask].mean(),
                            "gap": ret[mask].mean() - ret[~mask].mean(),
                        }
                    )
    return pd.DataFrame(rows)


def transfer(w):
    """Post-hoc control: same flags, forward returns on the proposal group."""
    from threadpoolctl import threadpool_limits

    from scripts.research.us_e86_replay import group

    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            paths, _, panels = group(raw, 20, 198)
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
    original = read("weights", old.DOC)
    rows = []
    for bp, (base, nav, _) in panels.items():
        target = original[(original.offset == 20) & (original.arm == "T") & (original.bp == bp)]
        np.testing.assert_array_equal(base, target[NAMES].values)
        dates = [str(paths[0][0].signal.date()), *(str(d.day) for d in paths[0])]
        table = pd.DataFrame(np.vstack([np.full(5, e.CAPITAL), nav]), columns=NAMES)
        rows.append(table.assign(date=dates, offset=20, bp=bp))
    return future(w, pd.concat(rows, ignore_index=True))


def contributions(orders):
    records = []
    for (i, bp), group in orders[orders.offset.isin(old.LONG)].groupby(["offset", "bp"]):
        closed = group[group.pnl.notna()]
        best = closed[(closed.arm == "A") & (closed.pnl > 0)].nlargest(10, "pnl")
        top = set(zip(best.entry, best.symbol, strict=True))
        if len(top) != 10:
            raise ValueError("Insufficient reference winners")
        for a, g in group.groupby("arm"):
            opens = g[g.reason == "OPEN"]
            retained = top.intersection(zip(opens.day, opens.symbol, strict=True))
            pnl = g.pnl.dropna()
            records.append(
                {
                    "offset": i,
                    "bp": bp,
                    "arm": a,
                    "retained": len(retained),
                    "missed": " ".join(f"{d}/{s}" for d, s in sorted(top - retained)),
                    "winners": int((pnl > 0).sum()),
                    "gains": pnl[pnl > 0].sum(),
                    "losses": pnl[pnl < 0].sum(),
                }
            )
    return pd.DataFrame(records)


def gate(wins, median, dd_median, endgap, risk, better, kept):
    return bool(wins >= 70 and median > 0 and dd_median >= 0 and endgap >= 0 and risk > 0 and better >= 2 and kept >= 8)


def compare(frame, retention):
    pairs = []
    decisions = []
    for bp, f in frame.groupby("bp"):
        panel = f[f.arm != "C20"]
        for calendar, dates in prior.CALENDARS.items():
            for n in prior.base.SHORT:
                tab = prior.paired(panel, dates, n)
                draw = panel[(panel.sessions == n) & panel.offset.isin(dates)].pivot(
                    index="offset", columns="arm", values="dd"
                )
                for arm in "ABCD":
                    for ref in ("A", "T", *e.REF):
                        if ref == arm:
                            continue
                        delta = draw[arm] - draw[ref]
                        pairs.append(
                            {
                                "bp": bp,
                                "arm": arm,
                                "ref": ref,
                                "calendar": calendar,
                                "sessions": n,
                                "count": len(tab),
                                "less_dd": int((delta > 0).sum()),
                                "median_dd_gain": delta.median(),
                                "below_start": int((tab[arm] < 100000).sum()),
                                **prior.base.gaps(tab[arm], tab[ref]),
                            }
                        )
        long = f[f.sessions > 40].set_index(["offset", "arm"], verify_integrity=True)
        for arm in "BCD":
            base = next(
                x
                for x in pairs
                if x["bp"] == bp
                and x["arm"] == arm
                and x["ref"] == "A"
                and x["calendar"] == "all"
                and x["sessions"] == 40
            )
            endgap = long.loc[(20, arm), "end"] - long.loc[(20, "A"), "end"]
            risk = [long.loc[(i, arm), "dd"] - long.loc[(i, "A"), "dd"] for i in old.LONG]
            better = sum(x > 0 for x in risk)
            kept = retention[(retention.bp == bp) & (retention.arm == arm) & (retention.offset == 20)].retained.item()
            decisions.append(
                {
                    **base,
                    "gap178": endgap,
                    "dd_gain178": risk[0],
                    "less_dd_long": better,
                    "kept": kept,
                    "passed": gate(
                        base["wins"], base["median_gap"], base["median_dd_gain"], endgap, risk[0], better, kept
                    ),
                }
            )
    return pd.DataFrame(pairs), pd.DataFrame(decisions)


def main():
    from scripts.research.us_e86_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders, w, nav = audit()
    refs = read("horizons", old.DOC)
    frame = pd.concat([prior.base.prefixes(daily), refs[refs.arm.isin(["T", *e.REF])]], ignore_index=True)
    retention = contributions(orders)
    pairs, decision = compare(frame, retention)
    plot(daily, frame, DOC / "e86.png")
    for name, data in [
        ("horizons", frame),
        ("comparisons", pairs),
        ("decision", decision),
        ("contributions", retention),
        ("forward", future(w, nav)),
        ("transfer", transfer(w)),
    ]:
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decision.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e86.png",
        Path("scripts/research/us_e86_chart.py"),
        Path("scripts/research/us_e86_review.py"),
        Path("tests/test_us_e86_fiabilite.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
