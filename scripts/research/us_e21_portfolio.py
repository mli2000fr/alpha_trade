"""E21. Recompute the pilot and both independent accounts after reordering LONG choices."""

import json
from copy import deepcopy

import numpy as np
import pandas as pd

from scripts.research.us_e1_b29 import FEES, opening_preview, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e2_capacity import Book, advance, eligible, fork, guide_day, load
from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e8_portfolio import follow
from scripts.research.us_e19_portfolio import order, permutations
from scripts.research.us_e20_rebond import SEED
from scripts.research.us_e21_gagnants import ARMS, DOC, OUT, calculate, prev


def scores(v, days):
    g = {str(t.date()): rows.set_index("symbol", verify_integrity=True) for t, rows in v.groupby("date")}
    result = {arm: [] for arm in ARMS[1:]}
    for d in days:
        valid = g[d.signal] if d.signal in g else v.iloc[:0].set_index("symbol")
        if set(valid.index) != set(d.names):
            raise ValueError(f"Different B29 slate {d.signal}")
        for arm in result:
            result[arm].append((valid[arm].dropna().rank(ascending=False, method="average") - 1).to_dict())
    return result


def pilot_path(initial, history, days, ranks, arm):
    pilot = fork(initial)
    history = deepcopy(history)
    guides, records = [], []
    for d, values in zip(days, ranks, strict=True):
        names, total = ranking(d, pilot)
        updated = order(names, values) if total and values else names
        audit = arm in ARMS and updated != names
        if audit:
            before = opening_preview(pilot, d, [s for s in names if eligible(pilot, d, s)])
        guide = guide_day(pilot, history, d, updated)
        if arm in ARMS:
            records.append(
                {
                    "date": d.signal,
                    "execution": str(d.day),
                    "arm": arm,
                    "reordered": audit,
                    "changed": audit and set(before) != set(guide),
                    "base_rank": " ".join(names),
                    "rank": " ".join(updated),
                    "before": " ".join(before if audit else guide),
                    "after": " ".join(guide),
                }
            )
        guides.append(guide)
    return guides, records


def direct_checks(days, initial, history, books, ranks):
    """Fork only on the same morning, returning to the B29 path after each comparison."""
    pilot = fork(initial)
    accounts = {bp: fork(book) for bp, book in books.items()}
    history = deepcopy(history)
    rows = []
    for i, d in enumerate(days):
        names, total = ranking(d, pilot)
        variants = {}
        if total:
            for arm in ARMS[1:]:
                ordered = order(names, ranks[arm][i])
                if ordered != names:
                    variants[arm] = guide_day(fork(pilot), history.copy(), d, ordered)
        base = guide_day(pilot, history, d, names)
        for bp, b in accounts.items():
            alternatives = {arm: set(advance(fork(b), d, guide)) for arm, guide in variants.items()}
            bought = set(advance(b, d, base))
            for arm, other in alternatives.items():
                if bought != other:
                    rows.append(
                        {
                            "date": d.signal,
                            "entry": str(d.day),
                            "arm": arm,
                            "bp": bp,
                            "added": " ".join(sorted(other - bought)),
                            "removed": " ".join(sorted(bought - other)),
                        }
                    )
    direct = pd.DataFrame(rows, columns=["date", "entry", "arm", "bp", "added", "removed"])
    direct.to_csv(OUT / "direct.csv", index=False)
    return {bp: int(((direct.arm == "e21") & (direct.bp == bp)).sum()) for bp in FEES}


def predictive(selected, orders, index, dates):
    buys = orders[(orders.reason == "OPEN") & (orders.arm == "reference") & (orders.bp == 8)][["day", "symbol"]].copy()
    buys["date"] = pd.to_datetime(buys.day).map(dates.to_series().shift(1))
    v = buys.merge(selected, on=["date", "symbol"], how="left", validate="1:1")
    if v.valid.isna().any():
        raise ValueError("Missing signal")
    q = v[v.valid & v.gain15.notna()]
    diff = pd.DataFrame(
        {arm: (q[arm + "_gain15"] - q.gain15) ** 2 - (q.path_gain15 - q.gain15) ** 2 for arm in ("now", "base")}
    )
    paired = diff.groupby(q.date).mean().reindex(index)
    tests = pd.concat([bootstrap(paired, n) for n in (10, 20, 40)])
    tests.to_csv(DOC / "predictive_bootstrap.csv", index=False)
    return bool(tests.loc[tests.block.eq(20), "passed"].all())


def replay(selected):
    schedule = load()
    index = pd.read_csv(prev.prev.prev.OUT / "daily.csv", index_col=0, parse_dates=[0]).loc["2022":].index
    first = len(schedule) - len(index)
    days = schedule[first:]
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    if not dates[first - 1 : -1].equals(index) or not index.equals(pd.to_datetime([d.signal for d in days])):
        raise ValueError("Invalid signal/entry pairing")
    ref = pd.read_csv(prev.OUT / "equity.csv", index_col=0, parse_dates=[0])
    if not ref.index.equals(dates):
        raise ValueError("Different execution calendar")
    initial = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    warm = {bp: [] for bp in FEES}
    history = []
    for d in schedule[:first]:
        names, _ = ranking(d, initial)
        guide = guide_day(initial, history, d, names)
        for bp, b in books.items():
            advance(b, d, guide)
            warm[bp].append(b.nav)
    ranks = scores(selected, days)
    ranks["reference"] = [{}] * len(days)
    changed = direct_checks(days, initial, history, books, ranks)
    rows, details, receipts, paths = [], [], [], {}
    rng = np.random.default_rng(SEED)
    for k, arm in enumerate([*ARMS, *[f"random{i:03}" for i in range(100)]]):
        current = ranks[arm] if arm in ARMS else permutations(ranks["e21"], rng)
        guides, decisions = pilot_path(initial, history, days, current, arm)
        details.extend(decisions)
        for bp in FEES:
            row, nav, orders = follow(days, guides, books[bp], bp, arm, np.ones(len(days)), 0)
            for name in ("shift", "guides_scaled", "buys_scaled"):
                row.pop(name)
            rows.append(row)
            if arm in ARMS:
                col = f"{arm}_{bp}"
                paths[col] = np.r_[warm[bp], nav]
                receipts.extend({"arm": arm, "bp": bp, **o} for o in orders)
                if arm == "reference":
                    np.testing.assert_allclose(paths[col], ref[col], rtol=0, atol=1e-6)
        if k % 10 == 3:
            print(len(rows), "paths", flush=True)
    equity = pd.DataFrame(paths, index=dates)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    pd.DataFrame(details).to_csv(OUT / "decisions.csv", index=False)
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "portfolios.csv", index=False)
    ret = equity.pct_change().iloc[first:]
    for period in ("Q", "Y"):
        ((1 + ret).groupby(ret.index.to_period(period)).prod() - 1).to_csv(
            DOC / f"returns_{period}.csv", index_label="period"
        )
    diff = pd.DataFrame(
        {f"{base}_{bp}": ret[f"e21_{bp}"] - ret[f"{base}_{bp}"] for bp in FEES for base in ("reference", "today")}
    )
    tests = pd.concat([bootstrap(diff, b) for b in (10, 20, 40)])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    passed = predictive(selected, pd.DataFrame(receipts), index, dates) and bool(
        tests.loc[tests.block.eq(20), "passed"].all()
    )
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["e21"]
        variants = p[p.index.str.startswith("random")]
        better = int(variants.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > p.loc[["reference", "today", "held15"], "ret"].max()
            and r.intraday_dd >= p.at["reference", "intraday_dd"]
            and abs(r.exposure - p.at["reference", "exposure"]) < 0.02
            and r.large >= p.at["reference", "large"]
            and changed[bp] >= 50
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "direct_days": changed[bp],
                "median_balance": variants.end.median(),
                "at_least_e21": better,
                "at_least_b29": int(variants.ret.ge(p.at["reference", "ret"]).sum()),
            }
        )
    pd.DataFrame(controls).to_csv(DOC / "permutations.csv", index=False)
    summary = {
        "approved": passed,
        "paths": len(result),
        "first": str(ret.index.min().date()),
        "last": str(ret.index.max().date()),
        "hashes": {
            p.as_posix(): digest(p)
            for p in [*DOC.glob("*.csv"), DOC / "fits.csv", DOC / "protocole.md", *OUT.glob("*")]
            if p.is_file()
        },
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(result.head(14).round(5).to_string(index=False))


if __name__ == "__main__":
    replay(calculate())
