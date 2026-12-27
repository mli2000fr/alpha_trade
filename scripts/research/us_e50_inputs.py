"""E50/E51: read-only US data snapshots and PIT decisions. No execution or publications."""

import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import bindparam, text

from backtesting.winner_data import daily_bars
from backtesting.winner_pilot_data import Prices
from common.market_calendar import get_market_calendar
from scripts.research import us_e49_replay as e49

OUT = Path("artifacts/research/us_e50_combinaison/20261227-v1")
OLD = Path("artifacts/research/us_e51_modeles/20261227-v1")
DOC = Path("doc/backtesting/us_e50_combinaison_20261227")
REPORT = Path("doc/backtesting/us_e51_modeles_20261227")
PREVIOUS = "model-factory-20261213163023-2320eb"
KEY = ["date", "symbol"]


def grid():
    cal = get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    return [s for s in cal.sessions(e49.START - timedelta(days=180), e49.END) if s.is_open]


def price_panel(bars, dates, names):
    daily = {
        k: bars.pivot(index="date", columns="symbol", values=k).astype(float).reindex(index=dates, columns=names)
        for k in ("open", "low", "high", "close")
    }
    return Prices(daily), daily["high"].values


def snapshot(conn, folder, ranked, scores):
    from backtesting.winner_campaign_replay import SqlIntradaySource
    from backtesting.winner_pilot_sql import daily_tape

    sessions = grid()
    dates = pd.DatetimeIndex([s.session_date for s in sessions])
    start = dates.get_loc(pd.Timestamp(e49.START))
    if not dates[start - 1 : -1].equals(pd.DatetimeIndex(sorted(ranked.date.unique()))):
        raise ValueError("Missing signal session")
    symbols = sorted(set(scores.symbol) | {"SPY"})
    names = sorted(set(ranked.loc[ranked.oracle_rank.le(179), "symbol"]) | set(symbols))
    bars = daily_bars(conn, names, dates[0].date(), e49.END)
    bars.to_parquet(folder / "bars.parquet", index=False)
    prices, high = price_panel(bars, dates, symbols)
    actions = pd.read_sql(
        text(
            "SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency FROM corporate_actions_events WHERE symbol IN :ss AND ex_date BETWEEN :a AND :b"
        ).bindparams(bindparam("ss", expanding=True)),
        conn,
        params={"ss": symbols, "a": e49.START, "b": e49.END},
    )
    actions.to_parquet(folder / "actions.parquet", index=False)
    source = SqlIntradaySource(conn, discard_unqualified=True, allow_daily_fallback=True)
    tape = {}
    audit = []
    for i, session in enumerate(sessions[start:], start):
        # Include every possible held name through exit at the eleventh open.
        possible = set(scores.loc[scores.trade_date.between(dates[i - 11], dates[i - 1]), "symbol"])
        required = sorted(s for s in possible if np.isfinite(prices.open[i, prices.cols[s]]))
        if not required:
            continue
        rows = daily_tape(source, prices, high, session, i, required, repair_replay=True)
        for s, row in rows.items():
            stamp = str(session.session_date)
            tape[stamp + "_" + s] = row[1]
            audit.append((stamp, s, row.method))
    np.savez_compressed(folder / "tape.npz", **tape)
    pd.DataFrame(audit, columns=["entry", "symbol", "method"]).to_csv(folder / "quality.csv", index=False)
    print("Snapshot", folder, len(bars), len(tape), flush=True)


def e50():
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.train import digest

    src = e49.OUT / "replay"
    hashes = json.loads((e49.DOC / "manifest.json").read_bytes())["sha256"]
    for name in ("per-symbol-ranking.csv", "pilot-decisions.csv"):
        if digest(src / name) != hashes[(src / name).as_posix()]:
            raise ValueError(name)
    x = pd.read_csv(
        src / "per-symbol-ranking.csv", parse_dates=["date"], float_precision="round_trip", low_memory=False
    )
    p = pd.read_csv(src / "pilot-decisions.csv", parse_dates=["trade_date", "entry_date"], float_precision="round_trip")
    selected = x.loc[x.selected, KEY].sort_values(KEY).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        selected, p.rename(columns={"trade_date": "date"})[KEY].sort_values(KEY).reset_index(drop=True)
    )
    x.to_parquet(OUT / "ranks.parquet", index=False)
    p.to_parquet(OUT / "scores.parquet", index=False)
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    with engine.connect() as conn:
        conn.exec_driver_sql("START TRANSACTION READ ONLY")
        snapshot(conn, OUT, x, p)
    engine.dispose()


def choices():
    from types import SimpleNamespace

    from service.q051_paper import e28_scores, e33, e37

    ranked = pd.read_parquet(OUT / "ranks.parquet")
    bars = pd.read_parquet(OUT / "bars.parquet")
    dates = pd.DatetimeIndex([s.session_date for s in grid()])
    prices, _ = price_panel(bars, dates, sorted(bars.symbol.unique()))
    paths = {
        (s, h): g.set_index("date").long_probability for (s, h), g in ranked.groupby(["symbol", "long_model_sha256"])
    }
    rows = []
    for k, (stamp, g) in enumerate(ranked.groupby("date", sort=True)):
        day = stamp.date()
        i = dates.get_loc(stamp) + 1
        view = SimpleNamespace(
            dates=dates[i - 61 : i],
            cols=prices.cols,
            **{f: getattr(prices, f)[i - 61 : i] for f in ("open", "close", "split")},
        )
        names = sorted(g.loc[g.oracle_rank.le(179) & g.long_probability.notna(), "symbol"])
        recent = bars[bars.date.isin(view.dates)]
        f = e28_scores.evaluate(day, names, view, recent)
        slate = g[g.selected]
        caps = e33.evaluate(day, slate.symbol.tolist(), view, recent, f)
        for r in slate.itertuples():
            s = r.symbol
            # E49 saved scores include every scored symbol, even outside the Oracle pool.
            prior = paths[s, r.long_model_sha256]
            history = prior.reindex(dates[(dates.year == stamp.year) & (dates <= stamp)][-127:])
            if history.iloc[-1] != r.long_probability:
                raise ValueError("Score LONG")
            a = caps[s]
            if any(z.get("filed", "") >= str(day) for z in (a, f[s])):
                raise ValueError("Future filing")
            rows.append(
                {
                    "date": stamp,
                    "symbol": s,
                    "e26": f[s]["factor"],
                    "e33": a["factor"],
                    "reason26": f[s]["reason"],
                    "reason33": a["reason"],
                    "filed": a.get("filed") or f[s].get("filed"),
                    "sec_sha256": a.get("sha256") or f[s].get("sha256"),
                    "rarity": e37.percentile(history),
                    "prior": history.iloc[:-1].count(),
                    "pool": len(names),
                }
            )
        if k % 10 == 0:
            print("E50", k, day, len(rows), flush=True)
    pd.DataFrame(rows).to_csv(DOC / "choices.csv", index=False)


if __name__ == "__main__":
    if "--choices" not in sys.argv:
        e50()
    choices()
