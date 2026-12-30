"""E15 reliability sizing on the unmodified B29 pilot, with matched purchase diagnostics."""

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
from scripts.research.us_e13_portfolio import scale_guides
from scripts.research.us_e15_fiabilite import ARMS, DOC, KEY, OUT, TARGETS, calculate
from scripts.research.us_e15_fiabilite import prev as e14


def schedules(trades):
    f = trades.e15.to_numpy()
    yield "reference", np.ones(len(f)), 0
    for arm in ARMS:
        yield arm, trades[arm].to_numpy(), 0
    yield "uniform", np.full(len(f), f.mean()), 0
    for offset in np.random.default_rng(SEED).choice(np.arange(1, len(f)), size=100, replace=False):
        yield f"shift{offset}", np.roll(f, offset), int(offset)


def diagnostics(scores, orders, dates, index):
    orders = orders[(orders.arm == "reference") & (orders.bp == 8)]
    buys = orders.loc[orders.reason == "OPEN", ["day", "symbol", "price", "qty"]].rename(columns={"day": "entry"})
    closed = orders.loc[orders.pnl.notna(), ["entry", "symbol", "pnl"]]
    buys = buys.merge(closed, on=["entry", "symbol"], how="left", validate="1:1")
    buys["realized"] = buys.pnl / (buys.price * buys.qty)
    buys["date"] = pd.to_datetime(buys.entry).map(dates.to_series().shift(1))
    buys = buys.merge(scores, on=KEY, how="left", validate="1:1")
    if buys.valid.isna().any():
        raise ValueError("Unmatched entry")
    buys.to_csv(OUT / "buys.csv", index=False)
    metrics, risks = [], []
    for scope, frame in [("picks", scores), ("buys", buys)]:
        for period, idx in [
            *periods(index),
            *((s, index[index.strftime("%Y-%m") == s]) for s in ("2024-11", "2024-12")),
        ]:
            all_rows = frame[frame.date.isin(idx)]
            v = all_rows[all_rows.valid & all_rows.net.notna()]
            for arm in [*ARMS, "b29"]:
                for t in ["win"] if arm == "b29" else TARGETS:
                    y = v[t]
                    pred = v[f"{arm}_{t}"]
                    metrics.append(
                        {
                            "scope": scope,
                            "period": period,
                            "arm": arm,
                            "target": t,
                            "total": len(all_rows),
                            "valid": int(all_rows.valid.sum()),
                            "n": len(v),
                            "actual": y.mean(),
                            "forecast": pred.mean(),
                            "mse": ((pred - y) ** 2).mean(),
                            "auc": roc_auc_score(y, pred) if t != "net" and y.nunique() == 2 else np.nan,
                        }
                    )
                if arm == "b29":
                    continue
                for alert in (True, False):
                    z = v[v[arm].lt(1) == alert]
                    actual = all_rows[all_rows[arm].lt(1) == alert]
                    realized = actual["realized"].dropna() if scope == "buys" else pd.Series(dtype=float)
                    risks.append(
                        {
                            "scope": scope,
                            "period": period,
                            "arm": arm,
                            "alert": alert,
                            "rows": len(actual),
                            "measured": len(z),
                            **z[TARGETS].mean().to_dict(),
                            "closed": len(realized),
                            "realized": realized.mean(),
                            "winners": int(realized.gt(0).sum()),
                            "big": int(realized.ge(0.15).sum()),
                        }
                    )
    pd.DataFrame(metrics).to_csv(DOC / "metrics.csv", index=False)
    pd.DataFrame(risks).to_csv(DOC / "risk.csv", index=False)
    q = buys[buys.valid & buys.net.notna()]
    diff = pd.DataFrame({arm: (q[arm + "_win"] - q.win) ** 2 - (q.e15_win - q.win) ** 2 for arm in ["b29", "e14"]})
    paired = diff.groupby(q.date).mean().reindex(index)
    tests = pd.concat([bootstrap(paired, n) for n in (10, 20, 40)])
    tests.to_csv(DOC / "predictive_bootstrap.csv", index=False)
    return bool(tests.loc[tests.block.eq(20), "passed"].all())


def replay(test, scores):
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
    prev = pd.read_csv(e14.OUT / "equity.csv", index_col="date", parse_dates=["date"])
    if not prev.index.equals(dates):
        raise ValueError("Changed E14 calendar")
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
    trades = pd.DataFrame(
        [
            (pd.Timestamp(day.signal), s, pd.Timestamp(day.day), float(w))
            for day, g in zip(days[first:], guides[first:], strict=True)
            for s, w in g.items()
        ],
        columns=["date", "symbol", "entry", "weight"],
    )
    trades = trades.merge(scores, on=KEY, how="left", validate="1:1", sort=False, indicator=True)
    if not trades._merge.eq("both").all() or trades[ARMS].isna().any().any():
        raise ValueError("Missing pilot scores")
    trades.to_parquet(OUT / "pilot.parquet", index=False)
    for i, (arm, factors, offset) in enumerate(schedules(trades)):
        adjusted, changed = scale_guides(guides[first:], factors)
        reduced = set(zip(trades.entry[factors < 1].dt.strftime("%Y-%m-%d"), trades.symbol[factors < 1], strict=True))
        for bp in FEES:
            initial, curve = warm[bp]
            row, nav, orders = follow(days[first:], adjusted, initial, bp, arm, np.ones(len(test)), offset)
            row["guides_scaled"] = changed
            row["buys_scaled"] = sum(o["reason"] == "OPEN" and (o["day"], o["symbol"]) in reduced for o in orders)
            rows.append(row)
            if not offset:
                ledgers[f"{arm}_{bp}"] = np.r_[curve, nav]
                receipts.extend({"arm": arm, "bp": bp, **o} for o in orders)
            if arm == "e14":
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
    diff = pd.DataFrame({str(bp): ret[f"e15_{bp}"] - ret[f"reference_{bp}"] for bp in FEES})
    tests = pd.concat([bootstrap(diff, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "bootstrap.csv", index=False)
    precise = diagnostics(scores, pd.DataFrame(receipts), dates, test.index)
    passed = precise and bool(tests.loc[tests.block.eq(20), "passed"].all())
    controls = []
    for bp in FEES:
        p = result[result.bp.eq(bp)].set_index("arm")
        r = p.loc["e15"]
        shifts = p[p["shift"].gt(0)]
        better = int(shifts.ret.ge(r.ret).sum())
        passed = passed and bool(
            r.ret > p.loc[["reference", "uniform", "e14"], "ret"].max()
            and r.intraday_dd >= p.loc["reference", "intraday_dd"]
            and better < 5
        )
        controls.append(
            {
                "bp": bp,
                "median_ret": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_e15": better,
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
    print(result.head(16).round(5).to_string(index=False))


if __name__ == "__main__":
    scores = calculate()
    sessions = pd.read_csv(e14.old.previous.OUT / "daily.csv", index_col="date", parse_dates=["date"]).loc["2022":]
    replay(sessions, scores)
