"""E49. Replay the new B29 slate, with separate mixed accounts at identical fees."""

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_mixed import MixedProtection
from backtesting.winner_pilot import simulate
from backtesting.winner_pilot_book import Book, PilotSettings
from backtesting.winner_pilot_sql import simulate_batch
from modelFactory.oracle_path.train import atomic_json, digest
from service.q051_paper import e42

BATCH = "model-factory-20261227104347-f84316"
ROOT = Path("artifacts/models") / BATCH / "oracle_path"
OUT = Path("artifacts/research/us_e49_univers/20261227-v1")
DOC = Path("doc/backtesting/us_e49_univers_20261227")
START, END = date(2026, 1, 5), date(2026, 6, 17)
SIGNAL, LAST = "2026-01-02", "2026-06-16"
REMOVED = {"EXPI", "SATS"}
ARMS = ("B29", "E42", "E43")


def risk_factors(engine, ranked):
    """Reuse the virtual rules. Training contains only settled baskets before each quarter."""
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle_path.directional import ModelSelector, load_manifest
    from modelFactory.oracle_path.labels import load_bars
    from scripts.research.us_e42_risque import FULL, matured
    from service.q051_paper import e28_scores

    cfg = json.loads((ROOT / "protocol.json").read_bytes())["training_config"]["data"]
    start = cfg["training_start_date"]
    calendar = nyse_sessions(start, LAST)
    manifest, _ = load_manifest(ROOT)
    selector = ModelSelector(manifest)
    index = e28_scores.sec_index()
    spy = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date=start, end_date=LAST)
    initial = e42.initial()
    initial = initial[initial.available.lt(SIGNAL) & ~initial.symbol.isin(REMOVED)].copy()
    records, factors, history, results = {}, {}, [], []
    for day, frame in ranked.groupby("date", sort=True):
        dates = calendar[calendar <= day]
        slate = frame[frame.selected]
        names = sorted(slate.symbol)
        if set(names) & REMOVED or dates[-1] != day:
            raise ValueError(f"Sélection incompatible le {day}")
        x = {}
        if names:
            bars = load_bars(engine, names, start, str(day.date()))
            benchmark = spy[spy.date <= day]
            prices = e42.market(bars, slate, dates, benchmark)
            collective = matured(pd.DataFrame(history), dates).iloc[-1].to_dict() if history else {}
            for row in slate.itertuples():
                s = row.symbol
                v = {
                    **prices[s],
                    **collective,
                    "current": row.long_probability,
                    "long_auc": row.long_auc,
                    "oracle_rank": row.oracle_rank,
                }
                for n in (5, 20):
                    old = records.get(dates[-1 - n], {}).get("ranks", {}).get(s)
                    if old is not None:
                        v[f"shift{n}"] = row.oracle_rank - old
                v.update(e42.paths(row, selector, ROOT, manifest, bars[bars.symbol.eq(s)], benchmark, dates))
                filing = e28_scores.filing(s, day.date(), index, include_path=True)
                if filing["reason"] == "SCORED":
                    for k in ("growth", "op_change"):
                        a, b, c = filing[k]
                        v.update({k: c, k + "_step": c - b, k + "_prev": b - a})
                x[s] = {k: float(v[k]) for k in FULL if k in v and np.isfinite(v[k])}
        train = pd.concat([initial, pd.DataFrame(history)], ignore_index=True) if history else initial
        choices, meta = e42.score(train, x, day)
        factors[day] = choices
        for s, choice in choices.items():
            results.append(dict(date=day, symbol=s, **choice, train_last=meta["last"], training=meta["training"]))
        settled = e42.resolve(engine, records, dates)
        for label, info in settled.items():
            d = pd.Timestamp(label)
            if pd.Timestamp(info["available"]) != day or calendar.get_loc(day) - calendar.get_loc(d) != 11:
                raise ValueError("Échéance incorrecte")
            for s, net in info["net"].items():
                history.append(
                    dict(records[d]["features"][s], date=d, symbol=s, available=day, net=net, large=float(net >= 0.15))
                )
        records[day] = {
            "features": x,
            "settled": settled,
            "ranks": dict(zip(frame.symbol, frame.oracle_rank, strict=True)),
        }
        if len(records) % 10 == 0:
            print("E42/E43", day.date(), len(records), flush=True)
    pd.DataFrame(results).to_csv(OUT / "risk.csv", index=False)
    return factors


def compare(args, output, config, prices, scores, sessions):
    from database.connection import get_sqlalchemy_engine

    # Capture the pilot proposals of the actual Winner implementation. Its
    # followers never affect the pilot. Each account owns its mixed protection.
    native = simulate(args, output, config, prices, scores, sessions)
    ranked = pd.read_csv(output / "per-symbol-ranking.csv", parse_dates=["date"], float_precision="round_trip")
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        with threadpool_limits(limits=1):
            factors = risk_factors(engine, ranked)
    finally:
        engine.dispose()
    details = pd.read_csv(output / "pilot-decisions.csv", parse_dates=["trade_date"], float_precision="round_trip")
    proposals = details.dropna(subset=["target"]).sort_values(["trade_date", "priority"])
    books = {
        (arm, bp): Book("account", config, args.initial_equity, bp / 10000, args.margin_interest_annual)
        for arm in ARMS
        for bp in (8, 18)
    }
    spy = prices.cols["SPY"]
    for book in books.values():
        book.mixed.observe(book, prices.open[sessions[0][1], spy], {})
    paths = []
    for j, (day, i, _stamp, n, data, div) in enumerate(sessions):
        signal = prices.dates[i - 1]
        guide = {
            r.symbol: r.target * r.coefficient / MixedProtection(active=r.mixed_active).factor
            for r in proposals[proposals.trade_date.eq(signal)].itertuples()
        }
        required = set(guide).union(*(set(b.held) for b in books.values()))
        feed = data(sorted(required)) if required else {}
        tape = {s: feed[s][1] for s in required}
        px = {s: float(x[0, 0]) for s, x in tape.items()}
        px.update({s: float(prices.open[i, prices.cols[s]]) for s in guide})
        path = {"date": day}
        for (arm, bp), book in books.items():
            targets = {
                s: w * book.mixed.factor * (1.0 if arm == "B29" else factors[signal][s][arm]) for s, w in guide.items()
            }
            book.settle(day, j, px, tape, n, div, targets)
            book.mixed.observe(book, prices.close[i, spy], {s: tape[s][-1, 2] for s in book.held})
            path[f"{arm}_{bp}"] = book.nav
        paths.append(path)
    equity = pd.DataFrame(paths)
    np.testing.assert_allclose(equity.B29_8, native.equity_curve.values, atol=1e-6, rtol=0)
    equity.to_csv(DOC / "equity.csv", index=False)
    rows = []
    for (arm, bp), b in books.items():
        rows.append(
            {
                "arm": arm,
                "bp": bp,
                "initial": b.initial,
                "end": b.nav,
                "ret": b.nav / b.initial - 1,
                "intraday_dd": b.dd,
                "buys": sum(a["reason"] == "OPEN" for a in b.orders),
                "fees": b.fees,
            }
        )
        pd.DataFrame(b.orders).to_csv(output / f"{arm}-{bp}.csv", index=False)
    summary = pd.DataFrame(rows)
    summary.to_csv(DOC / "accounts.csv", index=False)
    print(summary.to_string(index=False), flush=True)
    return native


def run():
    from modelFactory.oracle_path.predict import prediction_coverage_ratio

    DOC.mkdir(parents=True, exist_ok=True)
    output = OUT / "replay"
    output.mkdir(parents=True, exist_ok=True)
    args = SimpleNamespace(
        oracle_batch_id=BATCH,
        artifacts_dir="artifacts/models",
        start_date=START,
        end_date=END,
        initial_equity=100000.0,
        cost_per_leg_bps=8.0,
        margin_interest_annual=0.065,
        min_oracle_coverage=prediction_coverage_ratio(),
    )
    cfg = PilotSettings(sizing="P2-P4", mixed_protection=True)
    protocol = {"batch": BATCH, "start": str(START), "end": str(END), "protocol_sha256": digest(ROOT / "protocol.json")}
    result = simulate_batch(args, output, cfg, protocol, compare)
    protocol.update(
        sessions=len(result.equity_curve), fallbacks=len(result.tracker_snapshot["winner_replay"]["coverage_gaps"])
    )
    atomic_json(DOC / "replay.json", protocol)


if __name__ == "__main__":
    run()
