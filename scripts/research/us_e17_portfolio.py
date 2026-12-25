"""Evaluate lead times and replay E17 with the archived pilot and independent accounts."""

import json

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e1_inputs import OUT as E1
from scripts.research.us_e2_capacity import Book, advance, guide_day, load
from scripts.research.us_e7_report import SEED, bootstrap, periods
from scripts.research.us_e8_portfolio import follow
from scripts.research.us_e10_portfolio import episodes
from scripts.research.us_e16_collectif import OUT as E16
from scripts.research.us_e17_propagation import ARMS, DOC, OUT, calculate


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
        stats.at["e17", "detected"] >= controls.detected.max() and stats.at["e17", "delay"] <= controls.delay.min()
    )


def diagnostics(test):
    rows = []
    for label, idx in [*periods(test.index), ("2024-12", test.loc["2024-12"].index)]:
        v = test.loc[idx]
        y = v.loss.dropna()
        for arm in ["base", *ARMS]:
            p = v.loc[y.index, "base" if arm == "base" else "p_" + arm]
            row = {"period": label, "arm": arm, "days": len(idx), "targets": len(y), "prevalence": y.mean()}
            if p is not None:
                row.update(brier=((p - y) ** 2).mean(), auc=roc_auc_score(y, p) if y.nunique() == 2 else np.nan)
            if arm != "base":
                f = v[arm]
                a = v[f < 1]
                b = a.basket.dropna()
                saved = -b.clip(upper=0) * (1 - f.loc[b.index])
                lost = b.clip(lower=0) * (1 - f.loc[b.index])
                row.update(
                    alerts=len(a),
                    factor=f.mean(),
                    measured=len(b),
                    profitable=int((b > 0).sum()),
                    loss_given_alert=a.loss.mean(),
                    loss_no_alert=v.loss[f == 1].mean(),
                    net_alert=b.mean(),
                    net_normal=v.basket[f == 1].mean(),
                    saved=saved.mean(),
                    lost=lost.mean(),
                    balance=(saved - lost).mean(),
                    large_alert=a.big.sum(),
                    large_total=v.big.sum(),
                )
            rows.append(row)
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "monitor.csv", index=False)
    scores = result[result.period == "all"].set_index("arm")
    print(scores.round(5).to_string(), flush=True)
    diff = pd.DataFrame(
        {arm: (test["p_" + arm] - test.loss) ** 2 - (test.p_e17 - test.loss) ** 2 for arm in ("e16", "h3")}
    )
    tests = pd.concat([bootstrap(diff, n) for n in (10, 20, 40)])
    tests.to_csv(DOC / "predictive_bootstrap.csv", index=False)
    return bool(
        tests.loc[tests.block.eq(20), "passed"].all()
        and scores.loc["e17", "brier"] < scores.loc[["h3", "base", "e16"], "brier"].min()
    )


def schedules(test):
    f = test.e17.to_numpy()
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
    prev = pd.read_csv(E16 / "equity.csv", index_col="date", parse_dates=["date"])
    if not prev.index.equals(dates):
        raise ValueError("Changed E16 dates")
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
            if arm in ("e16", "h3", "e11"):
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
        {f"{base}_{bp}": ret[f"e17_{bp}"] - ret[f"{base}_{bp}"] for bp in FEES for base in ("reference", "e16")}
    )
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    passed = passed and bool(tests.loc[tests.block.eq(20), "passed"].all())
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["e17"]
        shifts = p[p["shift"].gt(0)]
        better = int(shifts.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > p.loc[["reference", "uniform", "e16", "h3"], "ret"].max()
            and r.intraday_dd >= p.loc[["reference", "e16"], "intraday_dd"].max()
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "median_ret": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_e17": better,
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
            p.as_posix(): digest(p)
            for p in [*DOC.glob("*.csv"), DOC / "protocole.md", DOC / "fits.json", *OUT.glob("*")]
            if p.is_file()
        },
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(result.head(22).round(5).to_string(index=False))


if __name__ == "__main__":
    daily = calculate()
    test = daily.loc["2022":]
    faster = timing(daily)
    accurate = diagnostics(test)
    replay(test, faster and accurate)
