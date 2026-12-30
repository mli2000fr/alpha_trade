"""Reprice E49 slates with both generations, independently of PAPER accounts."""

import json
from datetime import timedelta

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import bindparam, text
from threadpoolctl import threadpool_limits

from backtesting.winner_campaign_replay import SqlIntradaySource
from backtesting.winner_data import daily_bars
from backtesting.winner_pilot_sql import daily_tape
from common.market_calendar import get_market_calendar
from modelFactory.data_loader import load_benchmark_bars
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_metrics import predict
from modelFactory.oracle_path.labels import load_bars
from scripts.research import us_e51_inputs as prior
from scripts.research.us_e50_inputs import KEY, OLD, price_panel
from scripts.research.us_e52_oracle import BASE, DATES, LAST, OUT, e49

ARMS = {"E49": "new", "hybrid": "oracle", "old_p2": "ev", "old_ev": "p2"}
TRADE = ["trade_date", "symbol"]


def grid():
    cal = get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    return [s for s in cal.sessions(e49.START - timedelta(days=180), pd.Timestamp(LAST).date()) if s.is_open]


def direction(engine, scores):
    root = e49.ROOT
    manifest, _ = directional.load_manifest(root)
    selector = directional.ModelSelector(manifest)
    cfg = json.loads((root / "protocol.json").read_bytes())["training_config"]["data"]
    start = cfg["training_start_date"]
    cal = nyse_sessions(start, LAST)
    spy = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date=start, end_date=LAST)
    ranked = scores.sort_values(["date", "proba_extreme", "symbol"], ascending=[True, False, True])
    symbols = sorted(ranked.groupby("date").head(179).symbol.unique())
    rows = []
    for i in range(0, len(symbols), 25):
        bars = load_bars(engine, symbols[i : i + 25], start, LAST)
        for s, b in bars.groupby("symbol"):
            m = selector.select(s, "long", DATES[0])
            if not m:
                continue
            if selector.select(s, "long", DATES[-1]) != m or pd.Timestamp(m["available"]) >= DATES[0]:
                raise ValueError("Invalid as-of selection")
            x = directional.panels(b, spy, cal, feature_mode="compact_volatility")
            x = x[x.date.isin(DATES)]
            if x.empty:
                continue
            w = joblib.load(root / m["file"])
            if w["features"] != manifest["features"]:
                raise ValueError("Features changed")
            rows.append(x[KEY].assign(long_probability=predict(w, x), long_model_sha256=m["sha256"]))
        if i % 100 == 0:
            print("LONG", i, len(symbols), flush=True)
    return prior.select(scores, pd.concat(rows, ignore_index=True), root)


def check(f, reference):
    old = reference.set_index(TRADE).sort_index()
    new = f[f.trade_date <= pd.Timestamp(e49.LAST)].set_index(TRADE).sort_index()
    pd.testing.assert_index_equal(old.index, new.index)
    for k in ("ev", "rank", "p2_score", "long_probability", "oracle_rank"):
        np.testing.assert_allclose(new[k], old[k], atol=1.0e-10, rtol=0)
    for k in ("p2_sha256", "long_model_sha256", "fold_start"):
        if not new[k].eq(old[k]).all():
            raise ValueError(k)


def combine(a, b):
    # EV determines the tie-breaking order. P2 was scored on the same full slate.
    left = a.set_index(TRADE).sort_index()
    right = b.set_index(TRADE).sort_index()
    pd.testing.assert_index_equal(left.index, right.index)
    for col in ("oracle_rank", "long_model_sha256", "long_probability", "fold_start"):
        if not left[col].eq(right[col]).all():
            raise ValueError("Incompatible slate")
    left[["p2_score", "p2_sha256"]] = right[["p2_score", "p2_sha256"]]
    return left.reset_index()


def slates(engine):
    scores = pd.read_parquet(OUT / "oracle.parquet")
    ranks = OUT / "ranks.parquet"
    if not ranks.exists():
        r = direction(engine, scores)
        r.to_parquet(ranks, index=False)
    ranked = pd.read_parquet(ranks)
    print("Candidats", ranked.selected.sum(), flush=True)
    active = prior.reprice(engine, ranked, e49.ROOT, e49.ROOT)
    hybrid = prior.reprice(engine, ranked, prior.ROOT, prior.ROOT)
    frames = {"E49": active, "hybrid": hybrid, "old_p2": combine(active, hybrid), "old_ev": combine(hybrid, active)}
    for arm, x in frames.items():
        ref = BASE / "scores.parquet" if arm == "E49" else OLD / (ARMS[arm] + ".parquet")
        check(x, pd.read_parquet(ref))
        x.to_parquet(OUT / (arm + ".parquet"), index=False)
    print("4 variantes, scores E51 confirmés", flush=True)
    return active


def prices(conn, scores):
    sessions = grid()
    dates = pd.DatetimeIndex([s.session_date for s in sessions])
    if not dates[dates >= DATES[0]].equals(DATES):
        raise ValueError("Calendar mismatch")
    symbols = sorted(set(scores.symbol) | {"SPY"})
    bars = daily_bars(conn, symbols, dates[0].date(), LAST)
    bars.to_parquet(OUT / "bars.parquet", index=False)
    p, high = price_panel(bars, dates, symbols)
    actions = pd.read_sql(
        text(
            "SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency FROM corporate_actions_events WHERE symbol IN :ss AND ex_date BETWEEN :a AND :b"
        ).bindparams(bindparam("ss", expanding=True)),
        conn,
        params={"ss": symbols, "a": e49.START, "b": LAST},
    )
    actions.to_parquet(OUT / "actions.parquet", index=False)
    source = SqlIntradaySource(conn, discard_unqualified=True, allow_daily_fallback=True)
    tape = {}
    audit = []
    for i, session in enumerate(sessions):
        if session.session_date < e49.START:
            continue
        possible = set(scores.loc[scores.trade_date.between(dates[i - 11], dates[i - 1]), "symbol"])
        required = sorted(s for s in possible if np.isfinite(p.open[i, p.cols[s]]))
        stamp = str(session.session_date)
        for s in sorted(possible - set(required)):
            audit.append((stamp, s, "MISSING"))
        if not required:
            continue
        rows = daily_tape(source, p, high, session, i, required, repair_replay=True)
        for s, row in rows.items():
            tape[stamp + "_" + s] = row[1]
            audit.append((stamp, s, row.method))
        if i % 30 == 0:
            print("Cours", stamp, flush=True)
    np.savez_compressed(OUT / "tape.npz", **tape)
    pd.DataFrame(audit, columns=["entry", "symbol", "method"]).to_csv(OUT / "quality.csv", index=False)
    print("Cours", len(bars), len(tape), flush=True)


def run():
    from database.connection import get_sqlalchemy_engine

    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        scores = slates(engine)
        with engine.connect() as conn:
            conn.exec_driver_sql("START TRANSACTION READ ONLY")
            prices(conn, scores)
    finally:
        engine.dispose()


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        run()
