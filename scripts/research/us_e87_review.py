"""Audit allocation isolation, risk, and capture of the reference's best entries."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e86_review as check
from scripts.research.us_e87_replay import ARMS, DOC, e, old, prev

KEY = check.KEY


def read(name):
    return check.read(name, DOC)


def check_requests(p):
    rank_key = ["offset", "bp", "entry", "rank"]
    if p.duplicated([*KEY, "entry", "symbol"]).any() or not p["rank"].between(1, 5).all():
        raise ValueError("Invalid slate")
    names = p.pivot(index=rank_key, columns="arm", values="symbol")
    if names.isna().any().any() or not names.A.equals(names.B) or not names.A.equals(names.U):
        raise ValueError("Size-only ranking changed")
    by_rank = p.pivot(index=rank_key, columns="arm", values="size")
    if (by_rank.B < 0.75 * by_rank.A - 1e-12).any() or (by_rank.B > by_rank.A + 1e-12).any():
        raise ValueError("Sizing bounds")
    sums = by_rank.groupby(level=[0, 1, 2]).sum()
    np.testing.assert_allclose(sums.B, sums.U, rtol=0, atol=1e-12)
    by_symbol = p.pivot(index=["offset", "bp", "entry", "symbol"], columns="arm", values="size")
    common = by_symbol.dropna(subset=["A", "C"])
    np.testing.assert_array_equal(common.A, common.C)
    both = by_symbol.dropna(subset=["A", "D"])
    if (both.D < 0.875 * both.A - 1e-12).any() or (both.D > both.A + 1e-12).any():
        raise ValueError("Mixed sizing bounds")
    return pd.DataFrame({a: (names[a] != names.A).groupby(level=[0, 1, 2]).any() for a in ARMS}).reset_index()


def audit():
    d = read("daily")
    o = read("orders")
    pilots = read("pilots")
    totals = read("accounts").set_index(KEY, verify_integrity=True).sort_index()
    expected = {(i, bp, a): old.horizon(i) for i in old.STARTS for bp in e.engine.FEES for a in ARMS}
    groups = d.groupby(KEY)
    if groups.size().to_dict() != expected or totals.sessions.to_dict() != expected:
        raise ValueError("Account coverage")
    if d.duplicated([*KEY, "date"]).any() or not (d.signal < d.date).all() or not groups.head(1).previous.isna().all():
        raise ValueError("Portfolio clock")
    np.testing.assert_array_equal(groups.prior.first(), 100000)
    np.testing.assert_allclose(groups.nav.last(), totals.end, rtol=0, atol=1e-6)
    if not ((o.qty > 0) & (o.qty % 1 == 0)).all() or d.positions.max() > 5:
        raise ValueError("Position limits")
    fees = o.assign(cost=o.price * o.qty * o.bp / 10000).groupby(KEY).cost.sum()
    np.testing.assert_allclose(fees, groups.fees.sum(), atol=1e-6, rtol=0)
    np.testing.assert_array_equal(o[o.reason == "OPEN"].groupby(KEY).size(), groups.buys.sum())
    first = groups.head(10).pivot(index=["offset", "bp", "date"], columns="arm", values="nav")
    for a in ARMS:
        np.testing.assert_array_equal(first.A, first[a])
    if len(pilots) != len(d[d.arm == "A"]):
        raise ValueError("Pilot coverage")
    for _, g in pilots.groupby(["offset", "bp"]):
        np.testing.assert_array_equal(check.independent(g[check.NAMES].values)["D"], g[check.LEVELS])
    changes = check_requests(read("requests"))
    return d, o, changes


def capture(orders):
    records = []
    for (offset, bp), df in orders[orders.offset.isin(old.LONG)].groupby(["offset", "bp"]):
        closed = df[df.pnl.notna()]
        top = closed[(closed.arm == "A") & (closed.pnl > 0)].nlargest(10, "pnl")
        pnl = closed.set_index(["arm", "entry", "symbol"], verify_integrity=True).pnl.to_dict()
        opened = df[df.reason == "OPEN"].set_index(["arm", "day", "symbol"], verify_integrity=True).qty.to_dict()
        for row in top.itertuples():
            for a in ARMS:
                key = (a, row.entry, row.symbol)
                if key in opened and key not in pnl:
                    raise ValueError("Matched reference entry still open")
                records.append(
                    {
                        "offset": offset,
                        "bp": bp,
                        "arm": a,
                        "entry": row.entry,
                        "symbol": row.symbol,
                        "retained": key in opened,
                        "shares": opened.get(key, 0),
                        "pnl": pnl.get(key, 0.0),
                        "reference": row.pnl,
                    }
                )
    return pd.DataFrame(records)


def extra(frame):
    rows = []
    for bp, f in frame.groupby("bp"):
        for calendar, dates in check.prior.CALENDARS.items():
            for n in check.prior.base.SHORT:
                tab = check.prior.paired(f, dates, n)
                dd = f[(f.sessions == n) & f.offset.isin(dates)].pivot(index="offset", columns="arm", values="dd")
                for a, ref in [("B", "U"), ("U", "A"), *((k, "E86-D") for k in "ABCD")]:
                    rows.append(
                        {
                            "bp": bp,
                            "arm": a,
                            "ref": ref,
                            "calendar": calendar,
                            "sessions": n,
                            "count": len(tab),
                            "less_dd": int((dd[a] > dd[ref]).sum()),
                            "median_dd_gain": (dd[a] - dd[ref]).median(),
                            **check.prior.base.gaps(tab[a], tab[ref]),
                        }
                    )
    return pd.DataFrame(rows)


def main():
    from scripts.research.us_e87_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders, changes = audit()
    refs = check.read("horizons", prev.DOC)
    external = refs[refs.arm.isin(["T", "D", *e.REF])].replace({"arm": {"D": "E86-D"}})
    frame = pd.concat([check.prior.base.prefixes(daily), external], ignore_index=True)
    winners = capture(orders)
    summary = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = check.contributions(orders).merge(summary, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    retention["share"] = retention.captured / retention.top
    pairs, decision = check.compare(frame, retention)
    plot(frame, DOC / "e87.png")
    for name, data in [
        ("horizons", frame),
        ("comparisons", pairs),
        ("decision", decision),
        ("contributions", retention),
        ("winners", winners),
        ("changes", changes),
        ("controls", extra(frame)),
    ]:
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decision.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e87.png",
        Path("scripts/research/us_e87_chart.py"),
        Path("scripts/research/us_e87_review.py"),
        Path("tests/test_us_e87_priorite.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
