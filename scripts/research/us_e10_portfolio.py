"""Replay the E10 monitor with E8's unmodified portfolio and delayed decisions."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e2_capacity import Book, advance, guide_day, load
from scripts.research.us_e7_report import SEED, bootstrap, periods
from scripts.research.us_e8_portfolio import follow
from scripts.research.us_e10_suivi import DOC, E1, OUT, calculate


def episodes(daily):
    """Retrospective reference only. Right-censor the last unavailable campaigns."""
    m = daily[["basket", "vs_oracle"]].rolling(20, min_periods=12).mean()
    weak = m.basket.lt(0) & m.vs_oracle.lt(0)
    weak = weak.loc["2022" : daily.basket.last_valid_index()]
    runs = weak.ne(weak.shift()).cumsum()
    rows = []
    for _, run in weak[weak].groupby(runs):
        if len(run) < 5:
            continue
        start, end = run.index[0], run.index[-1]
        alert = daily.loc[run.index, "alert"]
        pos = np.flatnonzero(alert)
        i = daily.index.get_loc(start)
        rows.append(
            {
                "start": start,
                "end": end,
                "length": len(run),
                "alert_days": int(alert.sum()),
                "first": run.index[pos[0]] if len(pos) else pd.NaT,
                "delay": int(pos[0]) if len(pos) else np.nan,
                "already_active": bool(alert.iloc[0] and i and daily.alert.iloc[i - 1]),
                "censored": start == weak.index[0] or end == weak.index[-1],
            }
        )
    return pd.DataFrame(rows)


def diagnostics(test):
    rows = []
    for label, idx in periods(test.index):
        v = test.loc[idx]
        a = v[v.alert & v.basket.notna()]
        b = v[~v.alert & v.basket.notna()]
        loss = -a.basket.clip(upper=0) * (1 - a.factor)
        gain = a.basket.clip(lower=0) * (1 - a.factor)
        rows.append(
            {
                "period": label,
                "days": len(v),
                "ready": int(v.ready.sum()),
                "alerts": int(v.alert.sum()),
                "legacy_alerts": int(v.legacy.lt(1).sum()),
                "legacy_disagreement": int(v.legacy.lt(1).ne(v.alert).sum()),
                "measured": len(a),
                "false": int(a.basket.gt(0).sum()),
                "return_alert": a.basket.mean(),
                "return_normal": b.basket.mean(),
                "vs_oracle_alert": a.vs_oracle.mean(),
                "vs_oracle_normal": b.vs_oracle.mean(),
                "vs_prior_alert": a.vs_prior.mean(),
                "vs_prior_normal": b.vs_prior.mean(),
                "early_alert": a.early.mean(),
                "early_normal": b.early.mean(),
                "spread_alert": a.spread.mean(),
                "spread_normal": b.spread.mean(),
                "stability_alert": a.stability.mean(),
                "stability_normal": b.stability.mean(),
                "loss_saved": loss.mean(),
                "gain_lost": gain.mean(),
                "balance": (loss - gain).mean(),
                "big_alert": int(a.big.sum()),
                "big_total": int(v.big.sum()),
                "picks_alert": int(a.k.sum()),
                "factor": v.factor.mean(),
            }
        )
    return pd.DataFrame(rows)


def schedules(test):
    f = test.factor.to_numpy()
    yield "reference", np.ones(len(f)), 0
    yield "adaptive", f, 0
    yield "uniform", np.full(len(f), f.mean()), 0
    yield "legacy", test.legacy.to_numpy(), 0
    for offset in np.random.default_rng(SEED).choice(np.arange(1, len(f)), size=100, replace=False):
        yield f"shift{offset}", np.roll(f, offset), int(offset)


def replay(test):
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
    diff = pd.DataFrame({str(bp): ret[f"adaptive_{bp}"] - ret[f"reference_{bp}"] for bp in FEES})
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    passed = bool(tests.loc[tests.block.eq(20), "passed"].all())
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["adaptive"]
        shifts = p[p["shift"].gt(0)]
        better = int(shifts.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > max(p.loc["reference", "ret"], p.loc["uniform", "ret"])
            and r.intraday_dd >= p.loc["reference", "intraday_dd"]
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "median_ret": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_adaptive": better,
                "at_least_both": int((shifts.ret.ge(r.ret) & shifts.intraday_dd.ge(r.intraday_dd)).sum()),
            }
        )
    pd.DataFrame(controls).to_csv(DOC / "shifts.csv", index=False)
    summary = {
        "approved": passed,
        "paths": len(result),
        "first": str(ret.index.min().date()),
        "last": str(ret.index.max().date()),
        "hashes": {
            str(p): digest(p) for p in [*DOC.glob("*.csv"), DOC / "protocole.md", *OUT.glob("*")] if p.is_file()
        },
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(result.head(8).to_string(index=False))


if __name__ == "__main__":
    test = calculate()
    episodes(pd.read_csv(OUT / "daily.csv", index_col="date", parse_dates=["date"])).to_csv(
        DOC / "episodes.csv", index=False
    )
    diagnostics(test).to_csv(DOC / "monitor.csv", index=False)
    replay(test)
