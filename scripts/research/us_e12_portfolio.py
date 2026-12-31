"""Evaluate E12 with the E11 archived portfolio protocol and matched risk controls."""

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
from scripts.research.us_e12_regimes import DOC, MODELS, OUT, calculate, previous


def regimes(features):
    level = features.above20
    group = pd.DataFrame(index=features.index)
    group["breadth"] = np.select([level < 0.40, level > 0.60], ["low", "high"], default="middle")
    group["breadth"] += np.where(features.above20_d10 > 0, "_up", "_down")
    group["breadth"] = group.breadth.where(level.notna() & features.above20_d10.notna())
    for col in ["corr20", "vol20", "dispersion", "top10", "top10_d10", "rotation"]:
        v = features[col]
        bins = pd.Series(index=v.index, dtype="object")
        for year in v.index.year.unique():
            past = v[v.index.year < year].dropna()
            if len(past) < 100:
                continue
            lo, hi = past.quantile([1 / 3, 2 / 3])
            ix = (v.index.year == year) & v.notna()
            bins.loc[ix] = np.select([v[ix] <= lo, v[ix] > hi], ["low", "high"], default="middle")
        group[col] = bins
    return group.loc["2022":]


def describe(test, features):
    groups = regimes(features)
    groups.to_csv(OUT / "regimes.csv", index_label="date")
    rows = []
    for label, idx in periods(test.index):
        v = test.loc[idx]
        for col in groups:
            for name, g in v.groupby(groups.loc[idx, col]):
                q = g.dropna(subset=["basket"])
                rows.append(
                    {
                        "period": label,
                        "indicator": col,
                        "state": name,
                        "days": len(g),
                        "measured": len(q),
                        "picks": q.k.sum(),
                        "win": q.wins.sum() / q.k.sum() if len(q) else np.nan,
                        "net": q.basket.mean(),
                        "edge": q.vs_oracle.mean(),
                        "spread": g.spread.mean(),
                        "event_rate": g.event.mean(),
                        "inversion_rate": g.inverted.mean(),
                    }
                )
    pd.DataFrame(rows).to_csv(DOC / "regimes.csv", index=False)


def diagnostics(daily, features):
    test = daily.loc["2022":]
    describe(test, features)
    events = []
    for arm in ["e10", "e11", *MODELS]:
        table = episodes(daily.assign(alert=daily[arm].lt(1)))
        if arm == "e10":
            pd.testing.assert_frame_equal(
                table, pd.read_csv(previous.PREV_DOC / "episodes.csv", parse_dates=["start", "end", "first"])
            )
        events.append(table.assign(arm=arm))
    pd.concat(events).to_csv(DOC / "episodes.csv", index=False)
    rows = []
    for label, idx in periods(test.index):
        v = test.loc[idx]
        for arm in ["base_event", "base_inverted", "e10", "e11", *MODELS]:
            outcome = "inverted" if arm in ("base_inverted", "inversion") else "event"
            y = v[outcome].dropna()
            row = {
                "period": label,
                "arm": arm,
                "target": outcome,
                "days": len(v),
                "targets": len(y),
                "prevalence": y.mean(),
            }
            if arm not in ("e10", "e11"):
                p = v.loc[y.index, arm if arm.startswith("base") else "p_" + arm]
                row.update(brier=((y - p) ** 2).mean(), auc=roc_auc_score(y, p) if y.nunique() == 2 else np.nan)
            if not arm.startswith("base"):
                a, b = v[v[arm] < 1], v[v[arm] == 1]
                row.update(
                    alerts=len(a),
                    factor=v[arm].mean(),
                    measured=a.basket.count(),
                    profitable=int(a.basket.gt(0).sum()),
                    risk_alert=a[outcome].mean(),
                    risk_normal=b[outcome].mean(),
                    net_alert=a.basket.mean(),
                    net_normal=b.basket.mean(),
                    edge_alert=a.vs_oracle.mean(),
                    edge_normal=b.vs_oracle.mean(),
                    inversion_alert=a.inverted.mean(),
                    inversion_normal=b.inverted.mean(),
                )
            rows.append(row)
    summary = pd.DataFrame(rows)
    summary.to_csv(DOC / "monitor.csv", index=False)
    scores = summary[summary.period == "all"].set_index("arm")
    print(scores.round(5).to_string(), flush=True)
    improvement = (test.event - test.base_event) ** 2 - (test.event - test.p_e12) ** 2
    checks = pd.concat([bootstrap(improvement.to_frame("e12"), n) for n in (10, 20, 40)])
    checks.to_csv(DOC / "predictive_bootstrap.csv", index=False)
    r = scores.loc["e12"]
    return bool(
        r.brier < scores.loc["levels", "brier"]
        and r.risk_alert > r.risk_normal
        and checks.loc[checks.block == 20, "passed"].all()
    )


def schedules(test):
    f = test.e12.to_numpy()
    yield "reference", np.ones(len(f)), 0
    for arm in ["e10", "e11", *MODELS]:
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
    prev = pd.read_csv(previous.OUT / "equity.csv", index_col="date", parse_dates=["date"])
    if not prev.index.equals(dates):
        raise ValueError("Changed E11 dates")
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
            if arm in ("e10", "e11"):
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
    diff = pd.DataFrame({str(bp): ret[f"e12_{bp}"] - ret[f"reference_{bp}"] for bp in FEES})
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    passed = passed and bool(tests.loc[tests.block.eq(20), "passed"].all())
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["e12"]
        shifts = p[p["shift"].gt(0)]
        better = int(shifts.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > p.loc[["reference", "uniform", "e10", "e11"], "ret"].max()
            and r.intraday_dd >= p.loc["reference", "intraday_dd"]
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "median_ret": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_e12": better,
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
    print(result.head(18).round(5).to_string(index=False))


if __name__ == "__main__":
    daily, features = calculate()
    replay(daily.loc["2022":], diagnostics(daily, features))
