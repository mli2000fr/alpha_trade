"""Evaluate four-state alerts and replay E18 with the archived pilot and independent accounts."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e1_inputs import OUT as E1
from scripts.research.us_e2_capacity import Book, advance, guide_day, load
from scripts.research.us_e7_report import SEED, bootstrap
from scripts.research.us_e8_portfolio import follow
from scripts.research.us_e10_portfolio import episodes
from scripts.research.us_e17_propagation import OUT as E17
from scripts.research.us_e18_etats import ARMS, DOC, OUT, calculate


def timing(daily):
    rows = []
    for arm in ARMS:
        table = episodes(daily.assign(alert=daily[arm].lt(1) & (daily.index.year >= 2022)))
        table.insert(0, "arm", arm)
        rows.append(table)
    results = pd.concat(rows, ignore_index=True)
    results["penalty"] = results.delay.fillna(results.length)
    results.to_csv(DOC / "episodes.csv", index=False)
    stats = (
        results[~results.censored]
        .groupby("arm")
        .agg(
            episodes=("length", "size"),
            detected=("delay", "count"),
            delay=("penalty", "mean"),
            already=("already_active", "sum"),
        )
    )
    stats.to_csv(DOC / "timing.csv")
    controls = stats.loc[["e16"]]
    return bool(
        stats.at["e18", "detected"] >= controls.detected.max() and stats.at["e18", "delay"] <= controls.delay.min()
    )


def gaps(f):
    reduced = f.lt(1)
    return reduced.shift(fill_value=False) & ~reduced & reduced.shift(-1, fill_value=False)


def diagnostics(test):
    rows = []
    for arm in ARMS:
        f = test[arm]
        if f.isna().any():
            raise ValueError(f"Missing sizes {arm}")
        active = f.lt(1)
        lengths = active.groupby(active.ne(active.shift()).cumsum()).sum()
        runs = lengths[lengths.gt(0)]
        a = test[active]
        rows.append(
            {
                "arm": arm,
                "days": len(test),
                "alerts": int(active.sum()),
                "factor": f.mean(),
                "changes": int(f.ne(f.shift(fill_value=1.0)).sum()),
                "runs": len(runs),
                "median_duration": runs.median(),
                "max_duration": runs.max(),
                "single_gaps": int(gaps(f).sum()),
                "measured": a.basket.count(),
                "winners": int(a.basket.gt(0).sum()),
                "net_alert": a.basket.mean(),
                "net_normal": test.basket[~active].mean(),
                "loss_given_alert": a.loss.mean(),
                "loss_no_alert": test.loss[~active].mean(),
            }
        )
    pd.DataFrame(rows).to_csv(DOC / "monitor.csv", index=False)
    return bool(gaps(test.e18).sum() < gaps(test.instant).sum())


def schedules(test):
    f = test.e18.to_numpy()
    yield "reference", np.ones(len(f)), 0
    for arm in ARMS:
        yield arm, test[arm].to_numpy(), 0
    yield "uniform", np.full(len(f), f.mean()), 0
    for offset in np.random.default_rng(SEED).choice(np.arange(1, len(f)), size=100, replace=False):
        yield f"shift{offset}", np.roll(f, offset), int(offset)


def replay(test, passed):
    days = load()
    first = len(days) - len(test)
    dates = pd.DatetimeIndex([str(d.day) for d in days])
    if not test.index.equals(pd.to_datetime([d.signal for d in days[first:]])) or not dates[first - 1 : -1].equals(
        test.index
    ):
        raise ValueError("Invalid signal to execution mapping")
    ref = pd.read_csv(E1 / "equity.csv", index_col="date", parse_dates=["date"])
    if not ref.index.equals(dates):
        raise ValueError("Changed E1 dates")
    prev = pd.read_csv(E17 / "equity.csv", index_col="date", parse_dates=["date"])
    if not prev.index.equals(dates):
        raise ValueError("Changed E17 dates")
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    guides, history = [], []
    for d in days:
        names, _ = ranking(d, pilot)
        guides.append(guide_day(pilot, history, d, names))
    warm, ledgers, rows, receipts = {}, {}, [], []
    for bp in FEES:
        book = Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual)
        curve = []
        for d, guide in zip(days[:first], guides[:first], strict=True):
            advance(book, d, guide)
            curve.append(book.nav)
        warm[bp] = book, curve
    for i, (arm, factors, offset) in enumerate(schedules(test)):
        for bp in FEES:
            initial, curve = warm[bp]
            row, nav, orders = follow(days[first:], guides[first:], initial, bp, arm, factors, offset)
            rows.append(row)
            if not offset:
                ledgers[f"{arm}_{bp}"] = np.r_[curve, nav]
                receipts.extend({"arm": arm, "bp": bp, **o} for o in orders)
            if arm in ("e16", "h3", "e17"):
                np.testing.assert_allclose(ledgers[f"{arm}_{bp}"], prev[f"{arm}_{bp}"], atol=1e-6, rtol=0)
            if arm == "reference":
                np.testing.assert_allclose(ledgers[f"{arm}_{bp}"], ref[f"reference_4000_{bp}"], atol=1e-6, rtol=0)
        if i % 25 == 3:
            print(len(rows), "paths", flush=True)
    equity = pd.DataFrame(ledgers, index=dates)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "portfolios.csv", index=False)
    ret = equity.pct_change().iloc[first:]
    for period in ["Q", "Y"]:
        ((1 + ret).groupby(ret.index.to_period(period)).prod() - 1).to_csv(
            DOC / f"returns_{period}.csv", index_label="period"
        )
    diff = pd.DataFrame(
        {
            f"{base}_{bp}": ret[f"e18_{bp}"] - ret[f"{base}_{bp}"]
            for bp in FEES
            for base in ("reference", "e16", "instant")
        }
    )
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    passed = passed and bool(tests.loc[tests.block.eq(20), "passed"].all())
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["e18"]
        shifts = p[p["shift"].gt(0)]
        better = int(shifts.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > p.loc[["reference", "uniform", "e16", "h3", "e17", "instant"], "ret"].max()
            and r.intraday_dd >= p.loc[["reference", "e16"], "intraday_dd"].max()
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "median_ret": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_e18": better,
                "at_least_both": int((shifts.ret.ge(r.ret) & shifts.intraday_dd.ge(r.intraday_dd)).sum()),
            }
        )
    pd.DataFrame(controls).to_csv(DOC / "shifts.csv", index=False)

    summary = {
        "approved": bool(passed),
        "paths": len(result),
        "first": str(ret.index.min().date()),
        "last": str(ret.index.max().date()),
        "hashes": {
            p.as_posix(): digest(p) for p in [*DOC.glob("*.csv"), DOC / "protocole.md", *OUT.glob("*")] if p.is_file()
        },
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(result.head(22).round(5).to_string(index=False))


if __name__ == "__main__":
    daily = calculate()
    test = daily.loc["2022":]
    faster = timing(daily)
    smoother = diagnostics(test)
    replay(test, faster and smoother)
