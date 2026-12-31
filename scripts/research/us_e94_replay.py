"""E94. Paired three-block price comparisons on the frozen E92 slates."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e92_replay as prior

DOC = Path("doc/backtesting/us_e94_persistance_20261229")
ARMS = tuple("ABCDPQS")
KEY = prior.KEY
e = prior.e
old = prior.old
engine = prior.previous
DAY = engine.DAY


def read(name, folder=DOC):
    return prior.read(name, folder)


def history(p, i, symbol):
    """Three non-overlapping two-session returns, ending the day before opening i."""
    if i < 7 or symbol not in p.cols:
        return np.full(3, np.nan)
    j = p.cols[symbol]
    closes = p.close[i - 7 : i, j]
    splits = p.split[i - 6 : i, j]
    if not np.isfinite(closes).all() or not np.isfinite(splits).all() or min(closes) <= 0 or min(splits) <= 0:
        return np.full(3, np.nan)
    return closes[2::2] / closes[:-2:2] * splits.reshape(3, 2).prod(axis=1) - 1


def rates(spreads):
    x = np.asarray(spreads, dtype=float)
    if x.ndim != 2 or x.shape[1] != 3:
        raise ValueError("Expected three chronological blocks")
    first, middle, last = x.T
    ahead = np.isfinite(x).all(axis=1) & (last > 0)
    persistent = ahead & (middle > 0)
    improving = ahead & (middle > first) & (last > middle)
    return np.column_stack((persistent, improving, 0.5 * ahead + 0.5 * persistent))


def proposals(p, signals, frozen):
    panel = signals[DAY].copy()
    nav = signals.groupby(["offset", "bp"]).prior
    for k in range(3):
        lag = 4 - 2 * k
        panel[f"pilot{k}"] = nav.shift(lag) / nav.shift(lag + 2) - 1
    rows = []
    for row in frozen[["entry", "signal", "symbol"]].drop_duplicates().itertuples():
        i = p.dates.get_loc(pd.Timestamp(row.entry))
        if i < 7 or str(p.dates[i - 1].date()) != row.signal:
            raise ValueError("Invalid signal calendar")
        record = {"entry": row.entry, "signal": row.signal, "symbol": row.symbol, "begin": str(p.dates[i - 7].date())}
        for prefix, symbol in [("stock", row.symbol), ("spy", "SPY")]:
            for k, val in enumerate(history(p, i, symbol)):
                record[f"{prefix}{k}"] = val
        rows.append(record)
    features = pd.DataFrame(rows)
    r = (
        frozen.drop(columns=list(prior.ARMS))
        .merge(panel, on=DAY, validate="many_to_one")
        .merge(features, on=["entry", "signal", "symbol"], validate="many_to_one")
    )
    r["A"] = frozen.D
    for ref, arms in [("spy", "BCD"), ("pilot", "PQS")]:
        spreads = np.column_stack([r[f"stock{k}"] - r[f"{ref}{k}"] for k in range(3)])
        for a, fraction in zip(arms, rates(spreads).T, strict=True):
            r[a] = r.base + (r.normal - r.base) * 0.25 * fraction * r.ease
    return features, r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm == "D"].assign(arm="A")
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm == "A"]), index(expected), rtol=0, atol=1e-6)
    return len(expected)


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e94_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    frozen = read("requests", prior.DOC)
    with threadpool_limits(limits=1), patch.object(engine, "ARMS", ARMS):
        m, raw = old.r.inputs()
        features, req = proposals(m.prices, signals, frozen)
        data = engine.replay(m, raw, signals, req)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "requests": req, "features": features}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
