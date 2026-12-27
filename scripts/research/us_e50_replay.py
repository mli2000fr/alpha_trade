"""Replay both pilots and isolate the effect of E33 on each pilot's actual proposals."""

from collections import defaultdict
from types import SimpleNamespace

import numpy as np
import pandas as pd

from backtesting.winner_pilot import order_by_risk
from backtesting.winner_pilot_book import Book, PilotSettings, sizes
from common.p4_signal_decay import evaluate
from scripts.research.us_e50_inputs import DOC, OLD, OUT, PREVIOUS, e49, grid, price_panel
from service.q051_paper import e37, virtual_p2

CFG = PilotSettings(sizing="P2-P4", mixed_protection=True)
ARMS = ("B29", "E26", "E33", "E37", "E37+E33")
FEES = (8, 18)
CAPITAL = 100000.0


def dividends(folder):
    result = defaultdict(list)
    for t in pd.read_parquet(folder / "actions.parquet").itertuples():
        day = pd.Timestamp(t.ex_date).date()
        if (
            t.ca_type not in ("cash_dividend", "special_dividend")
            or t.currency != "USD"
            or pd.isna(t.payable_date)
            or pd.Timestamp(t.payable_date).date() < day
            or pd.isna(t.amount_per_share)
            or not np.isfinite(float(t.amount_per_share))
            or t.amount_per_share <= 0
        ):
            result[day].append((t.symbol, None, None))
        else:
            result[day].append((t.symbol, float(t.amount_per_share), pd.Timestamp(t.payable_date).date()))
    return result


def load(folder=OUT, score_path=None):
    scores = pd.read_parquet(score_path or folder / "scores.parquet").sort_values(["trade_date", "rank"])
    if folder == OUT and score_path is None:
        choices = pd.read_csv(DOC / "choices.csv", parse_dates=["date"], float_precision="round_trip")
        scores = scores.merge(
            choices.rename(columns={"date": "trade_date"}), on=["trade_date", "symbol"], validate="1:1", how="left"
        )
        if scores.e33.isna().any() or (scores.e33 > scores.e26).any():
            raise ValueError("Invalid sizing")
    days = pd.DatetimeIndex([s.session_date for s in grid()])
    bars = pd.read_parquet(folder / "bars.parquet")
    prices, _ = price_panel(bars, days, sorted(set(scores.symbol) | {"SPY"}))
    div = dividends(folder)
    tapes = defaultdict(dict)
    with np.load(folder / "tape.npz", allow_pickle=False) as archive:
        for key in archive.files:
            label, symbol = key.split("_", 1)
            tapes[label][symbol] = archive[key]
    slates = dict(tuple(scores.groupby("trade_date")))
    spy = prices.cols["SPY"]
    result = []
    history = {}
    for j, i in enumerate(range(days.get_loc(pd.Timestamp(e49.START)), len(days))):
        signal, day = days[i - 1], days[i].date()
        slate = slates.get(signal, scores.iloc[:0])
        history, details = evaluate(slate, history, j, signal.date(), PREVIOUS if folder == OLD else e49.BATCH)
        t = tapes[str(day)]
        px = {s: float(a[0, 0]) for s, a in t.items()}
        px.update({s: float(prices.open[i, prices.cols[s]]) for s in slate.symbol})
        if set(slate.symbol) - set(t):
            raise ValueError(f"Missing opening {day}")
        n = len(next(iter(t.values())))
        if any(len(a) != n for a in t.values()):
            raise ValueError("Time grid")
        lookup = {r.symbol: r for r in slate.itertuples()}
        rarity = {s: float(r.rarity) for s, r in lookup.items() if pd.notna(getattr(r, "rarity", None))}
        result.append(
            SimpleNamespace(
                j=j,
                i=i,
                signal=signal,
                day=day,
                slate=slate,
                lookup=lookup,
                prices=prices,
                rarity=rarity,
                p4=details,
                spy_open=prices.open[i, spy],
                spy=prices.close[i, spy],
                inputs=(day, j, px, t, n, div[day]),
                tape=t,
            )
        )
    return result


def guide(days, rare=False, exclude=None):
    book = Book("pilot", CFG, CAPITAL, 0.0008, 0.065)
    path = []
    history = []
    for d in days:
        slate = d.slate if exclude not in d.lookup else d.slate[d.slate.symbol.ne(exclude)]
        base, _ = order_by_risk(CFG, d.prices, d.i, slate, book)
        ordered = e37.prioritize(base, d.rarity) if rare and d.rarity else base
        bought = book.settle(*d.inputs, dict.fromkeys(ordered, CFG.weight))
        history = [(i, r) for i, r in history if i >= d.j - 252]
        past = [r for _, r in history]
        plan = {}
        for s, w in bought.items():
            raw = d.prices.risk(d.i, s)
            coef = virtual_p2.coefficient(sizes(raw, past)["P1-A"], d.lookup[s].p2_score)
            plan[s] = w * (coef * d.p4[s]["p4_factor"])
            history.append((d.j, raw))
        path.append(plan)
    return path


def follow(days, targets, arm, bp):
    book = Book("account", CFG, CAPITAL, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    equity = []
    changes = 0
    for d, proposal in zip(days, targets, strict=True):
        weights = {}
        for s, w in proposal.items():
            r = d.lookup[s]
            f = r.e33 if arm in ("E33", "E37+E33") else r.e26 if arm == "E26" else 1.0
            changes += int(f < 1.0)
            weights[s] = w * book.mixed.factor * f
        book.settle(*d.inputs, weights)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        equity.append(book.nav)
    closed = [o for o in book.orders if "pnl" in o]
    for o in closed:
        o["net_return"] = o["pnl"] / (o.get("initial_qty", o["qty"]) * o["entry_price"])
    summary = {
        "arm": arm,
        "bp": bp,
        "end": book.nav,
        "ret": book.nav / CAPITAL - 1,
        "dd": book.dd,
        "fees": book.fees,
        "buys": sum(o["reason"] == "OPEN" for o in book.orders),
        "closed": len(closed),
        "wins": book.wins,
        "win_rate": book.wins / len(closed) if closed else np.nan,
        "large": sum(o["net_return"] >= 0.15 for o in closed),
        "reduced": changes,
        "held": len(book.held),
        "stops": book.stops,
    }
    return summary, equity, book.orders


def compare(days, arms, folder):
    rows, orders, proposals = [], [], []
    curves = pd.DataFrame(index=pd.DatetimeIndex([d.day for d in days], name="date"))
    guides = {rare: guide(days, rare) for rare in {a.startswith("E37") for a in arms}}
    for arm in arms:
        plan = guides[arm.startswith("E37")]
        for d, target in zip(days, plan, strict=True):
            for s, w in target.items():
                proposals.append({"arm": arm, "signal": d.signal, "entry": d.day, "symbol": s, "weight": w})
        for bp in FEES:
            summary, path, events = follow(days, plan, arm, bp)
            curves[f"{arm}_{bp}"] = path
            rows.append(summary)
            orders.extend(dict(o, arm=arm, bp=bp) for o in events)
    summary = pd.DataFrame(rows)
    if folder == OUT:
        ref = pd.read_csv(e49.DOC / "equity.csv", index_col="date", parse_dates=True)
        for bp in FEES:
            k = f"B29_{bp}"
            np.testing.assert_allclose(curves[k], ref.loc[curves.index, k], atol=1.0e-6, rtol=0)
    print(summary.to_string(index=False), flush=True)
    summary.to_csv(folder / "accounts.csv", index=False)
    curves.to_csv(folder / "equity.csv")
    pd.DataFrame(orders).to_csv(folder / "orders.csv", index=False)
    pd.DataFrame(proposals).to_csv(folder / "guides.csv", index=False)
    monthly = curves.resample("ME").last()
    (monthly / monthly.shift().fillna(CAPITAL) - 1).to_csv(folder / "monthly.csv")


def omissions(days, rare=False):
    names = sorted({s for d in days for s in d.lookup})
    rows = []
    for k, s in enumerate(names):
        base = guide(days, False, s)
        row = {"excluded": s, "B29": follow(days, base, "B29", 8)[0]["end"]}
        if rare:
            ranked = guide(days, True, s)
            for a in ARMS[1:]:
                row[a] = follow(days, ranked if a.startswith("E37") else base, a, 8)[0]["end"]
        rows.append(row)
        if k % 10 == 0:
            print("Omissions", k, len(names), flush=True)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    days = load()
    compare(days, ARMS, OUT)
    omissions(days, True).to_csv(DOC / "omissions.csv", index=False)
