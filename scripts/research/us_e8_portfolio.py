"""E8 risk overlay on frozen B29 pilot guides. No broker or scheduler imports."""

import json

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book
from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e2_capacity import advance, fork, guide_day, load
from scripts.research.us_e8_collectif import DOC, E1, OUT, SEED, bootstrap, seal


def schedules(alerts):
    factor = np.where(alerts, 0.5, 1.0)
    yield "reference", np.ones(len(factor)), 0
    yield "risk", factor, 0
    yield "uniform", np.full(len(factor), factor.mean()), 0
    shifts = np.random.default_rng(SEED).choice(np.arange(1, len(factor)), size=100, replace=False)
    for offset in shifts:
        yield f"shift{offset}", np.roll(factor, offset), int(offset)


def follow(days, guides, initial, bp, arm, factors, offset):
    b = fork(initial)
    b.dd, b.peak, b.exposure, b.bars = 0.0, b.nav, 0.0, 0
    start = b.nav
    start_fees = b.fees
    nav = [start]
    changed = alerts_bought = mixed = fallback = observations = 0
    for d, guide, f in zip(days, guides, factors, strict=True):
        mixed += int(b.mixed.active)
        changed += int(bool(guide) and f < 1)
        prior = set(b.held)
        bought = advance(b, d, {s: w * f for s, w in guide.items()})
        used = prior | set(bought)
        observations += len(used)
        fallback += sum(d.method[s].startswith("DAILY") for s in used)
        alerts_bought += len(bought) if f < 1 else 0
        nav.append(b.nav)
    nav = np.asarray(nav)
    returns = nav[1:] / nav[:-1] - 1
    closed = [o for o in b.orders if "pnl" in o and o["entry"] >= str(days[0].day)]
    buys = [o for o in b.orders if o["reason"] == "OPEN"]
    row = {
        "arm": arm,
        "bp": bp,
        "shift": offset,
        "initial": start,
        "end": b.nav,
        "ret": b.nav / start - 1,
        "mean_bp": returns.mean() * 10000,
        "intraday_dd": b.dd,
        "close_dd": (nav / np.maximum.accumulate(nav) - 1).min(),
        "exposure": b.exposure / b.bars,
        "buys": len(buys),
        "closed": len(closed),
        "stops": sum(o["reason"].startswith("STOP") for o in closed),
        "large": sum(o["pnl"] >= 0.15 * o.get("initial_qty", o["qty"]) * o["entry_price"] for o in closed),
        "fees": b.fees - start_fees,
        "mixed_days": mixed,
        "guides_scaled": changed,
        "buys_scaled": alerts_bought,
        "fallback": fallback,
        "observations": observations,
        "open": len(b.held),
    }
    return row, nav[1:], b.orders


def run():
    seal()
    daily = pd.read_csv(OUT / "daily.csv", index_col="date")
    days = load()
    first = next(i for i, d in enumerate(days) if d.signal >= "2022-01-01")
    test = days[first:]
    if daily.index.tolist() != [d.signal for d in test]:
        raise ValueError("Mismatch between decisions and executions")
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    guides, history = [], []
    for d in days:
        names, _ = ranking(d, pilot)
        guides.append(guide_day(pilot, history, d, names))
    dates = pd.DatetimeIndex([str(d.day) for d in days])
    ref = pd.read_csv(E1 / "equity.csv", index_col="date", parse_dates=["date"])
    if not ref.index.equals(dates):
        raise ValueError("Reference dates changed")
    ledgers, receipts, results, warm = {}, [], [], {}
    for bp in FEES:
        b = Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual)
        curve = []
        for d, guide in zip(days[:first], guides[:first], strict=True):
            advance(b, d, guide)
            curve.append(b.nav)
        warm[bp] = b, curve
    for arm, factors, offset in schedules(daily.alert.to_numpy()):
        for bp in FEES:
            b, curve = warm[bp]
            row, nav, orders = follow(test, guides[first:], b, bp, arm, factors, offset)
            results.append(row)
            if not offset:
                ledgers[f"{arm}_{bp}"] = np.r_[curve, nav]
                receipts.extend({"arm": arm, "bp": bp, **o} for o in orders)
            if arm == "reference":
                np.testing.assert_allclose(ledgers[f"{arm}_{bp}"], ref[f"reference_4000_{bp}"], atol=1e-6, rtol=0)
    equity = pd.DataFrame(ledgers, index=dates)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    portfolios = pd.DataFrame(results)
    portfolios.to_csv(DOC / "portfolios.csv", index=False)
    returns = equity.pct_change().iloc[first:]
    quarterly = (1 + returns).groupby(returns.index.to_period("Q")).prod() - 1
    quarterly.to_csv(DOC / "quarters.csv", index_label="quarter")
    delta = pd.DataFrame({str(bp): returns[f"risk_{bp}"] - returns[f"reference_{bp}"] for bp in FEES})
    tests = pd.concat([bootstrap(delta, b) for b in [10, 20, 40]])
    tests.to_csv(DOC / "portfolio_tests.csv", index=False)
    risk = pd.read_csv(DOC / "risk.csv").iloc[0]
    passed = bool(
        (risk.mse < risk.base_mse)
        and (risk.win_alert < risk.win_normal)
        and tests.loc[tests.block.eq(20), "passed"].all()
    )
    controls = []
    for bp in FEES:
        p = portfolios[portfolios.bp.eq(bp)].set_index("arm")
        r = p.loc["risk"]
        shifts = p[p["shift"].gt(0)]
        passed = passed and bool(
            r.ret > max(p.loc["reference", "ret"], p.loc["uniform", "ret"])
            and r.intraday_dd >= p.loc["reference", "intraday_dd"]
        )
        controls.append(
            {
                "bp": bp,
                "shifts": len(shifts),
                "median": shifts.ret.median(),
                "median_exposure": shifts.exposure.median(),
                "at_least_risk": int(shifts.ret.ge(r.ret).sum()),
                "at_least_both": int((shifts.ret.ge(r.ret) & shifts.intraday_dd.ge(r.intraday_dd)).sum()),
            }
        )
    pd.DataFrame(controls).to_csv(DOC / "shifts.csv", index=False)
    tests_rank = pd.read_csv(DOC / "ranking_tests.csv")
    files = [*DOC.glob("*.csv"), *OUT.glob("*"), DOC / "protocole.md"]
    summary = {
        "approved_risk": passed,
        "approved_rank": tests_rank.loc[tests_rank.admit, "arm"].tolist(),
        "start": str(test[0].day),
        "end": str(test[-1].day),
        "days": len(test),
        "hashes": {str(p): digest(p) for p in files if p.is_file()},
    }
    (DOC / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(portfolios.head(6).to_string(index=False))


if __name__ == "__main__":
    run()
