"""E80. Reconstruct the E49 daily features with symbol histories known at the close."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_pilot_data import SPLITS
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_features import compact_columns

DOC = Path("doc/backtesting/us_e80_mutualisation_20261229")
OUT = Path("artifacts/research/us_e80_mutualisation/20261229-v1")
ROOT = Path("artifacts/models/model-factory-20261227104347-f84316/oracle_path")
BENCH = ROOT / "directional/benchmark.parquet"
BASE = compact_columns("compact_volatility")
LOCAL = ["hit60", "hit252", "net60", "net252", "vol252", "strength252"]
CUT = pd.Timestamp("2026-01-01")
END = pd.Timestamp("2026-10-15")


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def personal(x):
    """One row per session, including missing dates. Never reveal a stop early."""
    for n in (60, 252):
        past = x.net.shift(11).rolling(n, min_periods=30)
        x[f"net{n}"] = past.mean()
        x[f"hit{n}"] = x.long.shift(11).rolling(n, min_periods=30).mean()
    x["vol252"] = x.rolling_volatility_20.rolling(252, min_periods=60).mean()
    x["strength252"] = x.relative_strength_20.rolling(252, min_periods=60).mean()
    return x


def chunk(path):
    benchmark = pd.read_parquet(BENCH)
    benchmark = benchmark[benchmark.date <= END]
    cal = pd.DatetimeIndex(benchmark.date)
    cfg = directional.Settings(horizon_sessions=10)
    breaks = load_security_discontinuities()
    splits = pd.read_csv(SPLITS, parse_dates=["event_ex_date"])
    splits = splits.groupby("symbol").event_ex_date.unique().to_dict()
    with threadpool_limits(limits=1):
        bars = pd.read_parquet(path, filters=[("date", "<=", END)])
        parts = []
        for symbol, g in bars.groupby("symbol", observed=True):
            if len(g) < 252:
                continue
            f = directional.panels(g, benchmark, cal, feature_mode="compact_volatility")
            if f.empty:
                continue
            events = breaks.get(symbol, ())
            y = directional.labels(g, cal, cfg, events, include_net=True)
            for ex in splits.get(symbol, ()):
                y.loc[(y.date < ex) & (y.available >= ex), ["long", "net"]] = np.nan
            x = f.set_index("date").reindex(cal).join(y.set_index("date")[["available", "long", "net"]])
            for ev in events:
                x.loc[(cal > ev.last_predecessor_date) & (cal < ev.first_successor_date + pd.offsets.BDay(252)), :] = (
                    np.nan
                )
            x = personal(x).dropna(subset=["symbol"]).rename_axis("date").reset_index()
            x = x[x.date.ge(CUT) | (x.available.lt(CUT) & x.long.notna())].copy()
            x.loc[x.date.ge(CUT), ["long", "net", "available"]] = [np.nan, np.nan, pd.NaT]
            parts.append(x)
        panel = pd.concat(parts, ignore_index=True)
        panel[BASE + LOCAL] = panel[BASE + LOCAL].astype(np.float32)
        dest = OUT / "panel" / (path.parent.name + ".parquet")
        panel.to_parquet(dest, index=False)
        return dest.as_posix(), digest(dest), len(panel)


def main():
    (OUT / "panel").mkdir(parents=True, exist_ok=True)
    inputs = {
        p.as_posix(): digest(p)
        for p in (
            BENCH,
            SPLITS,
            ROOT / "protocol.json",
            Path("scripts/research/us_e80_panel.py"),
            Path("modelFactory/oracle_path/directional.py"),
            Path("modelFactory/oracle_path/directional_features.py"),
        )
    }
    files = sorted(ROOT.glob("chunks/*/bars.parquet"))
    universe = []
    for p in files:
        meta = json.loads(p.with_name("done.json").read_bytes())
        universe.extend(meta["symbols"])
        inputs[p.as_posix()] = digest(p)
        if inputs[p.as_posix()] != meta["files"][p.name]:
            raise ValueError(p)
    if len(set(universe)) != 1788 or sorted(universe) != sorted(
        json.loads((ROOT / "protocol.json").read_bytes())["universe"]
    ):
        raise ValueError("Universe")
    total = 0
    with ProcessPoolExecutor(max_workers=5) as pool:
        for i, (name, sha, n) in enumerate(pool.map(chunk, files), 1):
            inputs[name] = sha
            total += n
            if i % 10 == 0:
                print(i, total, flush=True)
    (OUT / "panel.json").write_text(json.dumps(inputs, indent=2))
    print("Panel", total, flush=True)


if __name__ == "__main__":
    main()
