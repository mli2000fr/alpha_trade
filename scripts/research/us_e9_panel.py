"""Rebuild the directional panel from local, frozen annual US bars, without an Oracle membership filter."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_features import compact_columns

ROOT = Path("artifacts/research/us_e9_hierarchy/20261223-v1")
DOC = Path("doc/backtesting/us_e9_hierarchy_20261223")
PLAN = Path("artifacts/research/us_q051_feature_groups/20261116-lot1/protocol.json")
FEATURES = compact_columns("compact_volatility")
END = pd.Timestamp("2026-10-01")


def digest(path):
    with Path(path).open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def combine(parts):
    """Keep 2015–21 from the first source, then append only the next calendar year."""
    frames = []
    for y, part in enumerate(parts, 2021):
        begin = 2015 if y == 2021 else y
        frames.append(part[part.date.dt.year.between(begin, y) & part.date.le(END)])
    result = pd.concat(frames, ignore_index=True)
    if result.duplicated(["date", "symbol"]).any():
        raise ValueError("Duplicate bar")
    return result.sort_values(["symbol", "date"]).reset_index(drop=True)


def build_chunk(number):
    benchmark = pd.read_parquet(ROOT / "benchmark.parquet")
    calendar = pd.DatetimeIndex(benchmark.date)
    bars = pd.read_parquet(ROOT / f"bars/{number}.parquet")
    breaks = load_security_discontinuities()
    panels = []
    for symbol, g in bars.groupby("symbol", observed=True):
        if len(g) < 252:
            continue
        context = breaks.get(symbol, ())
        f = directional.panels(g, benchmark, calendar, feature_mode="compact_volatility")
        if f.empty:
            continue
        labels = directional.labels(g, calendar, directional.Settings(horizon_sessions=10), context, include_net=True)
        m = f.merge(labels[["date", "available", "long", "net"]], on="date", how="left", validate="1:1")
        # A reviewed ticker reuse must not inherit the predecessor's local effects.
        m["identity"] = symbol
        for event in context:
            after = m.date.ge(event.first_successor_date)
            m.loc[after, "identity"] = symbol + "_" + str(event.first_successor_date.date())
            m = m.loc[
                ~m.date.between(
                    event.last_predecessor_date + pd.Timedelta(days=1),
                    event.first_successor_date + pd.offsets.BDay(252),
                )
            ].copy()
        panels.append(m)
    panel = pd.concat(panels, ignore_index=True)
    panel[FEATURES] = panel[FEATURES].astype(np.float32)
    path = ROOT / f"panels/{number}.parquet"
    panel.to_parquet(path, index=False)
    return {"number": number, "rows": len(panel), "symbols": panel.symbol.nunique(), "sha256": digest(path)}


def prepare():
    from modelFactory.oracle.build_labels import nyse_sessions
    from scripts.research import us_q051_feature_groups_20261116 as base

    for name in ("bars", "panels"):
        (ROOT / name).mkdir(parents=True, exist_ok=True)
    plan = json.loads(PLAN.read_bytes())
    if plan["features"]["B"] != FEATURES or len(FEATURES) != 29:
        raise ValueError("Unexpected feature set")
    checked = {str(PLAN): digest(PLAN)}

    def verify(path):
        checksum = digest(path)
        if plan["sources"][str(path)] != checksum:
            raise ValueError(f"Different B archive {path}")
        checked[str(path)] = checksum
        return path

    for path in (base.PRICES / "evidence").glob("*.json"):
        verify(path)
    bench = [Path(plan["models"][str(y)]["benchmark"]) for y in range(2022, 2027)]
    bench.append(base.FEATURE_2026 / "directional/benchmark.parquet")
    benchmark = combine([pd.read_parquet(verify(p)) for p in bench])
    sessions = nyse_sessions("2015-01-01", str(END.date()))
    if not sessions.equals(pd.DatetimeIndex(benchmark.date)):
        raise ValueError("Benchmark calendar differs")
    benchmark.to_parquet(ROOT / "benchmark.parquet", index=False)
    inputs = [t for t in plan["tasks"] if t["year"] == 2022]
    parts = []
    seen = set()
    for task in inputs:
        number = task["key"].split("-")[1]
        paths = [Path(task["source"])]
        for year in range(2022, 2027):
            newer = next(t for t in plan["tasks"] if t["key"] == f"{year}-{number}")["future"]
            if len(newer) != 1:
                raise ValueError("Changed symbol partition")
            paths.append(Path(newer[0]))
        names = None
        for p in paths:
            meta = json.loads((p.parent / "done.json").read_bytes())
            if names is not None and names != meta["symbols"]:
                raise ValueError("Partition changed across years")
            names = meta["symbols"]
        if seen.intersection(names):
            raise ValueError("Duplicated symbols")
        seen.update(names)
        bars = combine([pd.read_parquet(verify(p)) for p in paths])
        if not set(bars.symbol) <= set(names):
            raise ValueError("Unregistered symbol")
        bars = base.repair_bars(bars)
        bars.to_parquet(ROOT / f"bars/{number}.parquet", index=False)
        parts.append(number)
    if len(seen) != 1790:
        raise ValueError("Incomplete source universe")
    (ROOT / "sources.json").write_text(json.dumps(checked, indent=2))
    return parts


def main():
    parts = prepare()
    print("Source partitions:", len(parts), flush=True)
    completed = []
    with ProcessPoolExecutor(max_workers=5) as pool:
        for result in pool.map(build_chunk, parts):
            completed.append(result)
            if len(completed) % 8 == 0:
                print(len(completed), sum(r["rows"] for r in completed), flush=True)
    (ROOT / "panel.json").write_text(json.dumps(completed, indent=2))


if __name__ == "__main__":
    main()
