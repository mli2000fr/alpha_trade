"""E20. Prior 60-session leaders, 15-session correction and 2/5-session recovery."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e19_rotation as prev
from scripts.research.us_e19_rotation import E9, KEY, audit, data, digest, relative

DOC = Path("doc/backtesting/us_e20_rebond_20261223")
OUT = data.RESEARCH / "us_e20_rebond/20261223-v1"
ARMS = ("reference", "former", "dip", "bounce", "price", "strict", "e20")
SEED = 20261223


def seal():
    prev.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("candidates.parquet", "equity.csv", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E19 archive {name}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e20_portfolio.py"),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        audit.PANEL,
        E9 / "panel.json",
        data.SPLITS,
        E9 / "benchmark.parquet",
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E20 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def observe(r, vol, spy, i, j):
    """Read only t-79 through t, i.e. 80 single-session returns from t-80."""
    if i.min() < 79 or j.min() < 0:
        raise ValueError("Incomplete calendar")
    rows = i[:, None] - np.arange(79, -1, -1)
    excess = r.to_numpy()[rows, j[:, None]]
    logret = excess + np.log(spy).diff().to_numpy()[rows]
    volume = vol.to_numpy(dtype=float)[rows[:, 60:75], j[:, None]]
    logvol = np.log(np.where(volume > 0, volume, np.nan))
    first = logret[:, 60:70]
    last = logret[:, 70:75]
    fields = {
        "history_ok": np.isfinite(logret).all(axis=1) & np.isfinite(logvol).all(axis=1),
        "past60": excess[:, :60].sum(axis=1),
        "dip15": logret[:, 60:75].sum(axis=1),
        "vs15": excess[:, 60:75].sum(axis=1),
        "braking": last.mean(axis=1) - first.mean(axis=1),
        "volatility_change": last.std(axis=1) - first.std(axis=1),
        "volume_change": logvol[:, 10:].std(axis=1) - logvol[:, :10].std(axis=1),
    }
    for h in (2, 5):
        fields[f"gain{h}"] = logret[:, -h:].sum(axis=1)
        fields[f"vs{h}"] = excess[:, -h:].sum(axis=1)
    return pd.DataFrame(fields)


def evaluate(v):
    v = v.copy()
    g = v.groupby("date")
    n = g.past60.transform("count")
    enough = n.ge(0.9 * g.symbol.transform("size"))
    rank = g.past60.rank(ascending=False, method="average")
    v["valid"] = enough & v.history_ok
    v["leader"] = v.valid & rank.le(n // 4) & v.past60.gt(0)
    v["setup"] = v.leader & v.dip15.le(np.log(0.95)) & v.vs15.lt(0)
    v["slower"] = v.braking.gt(0)
    v["stable"] = v.volatility_change.le(0) & v.volume_change.le(0)
    rising2 = v.gain2.gt(0) & v.vs2.gt(0)
    rising5 = v.gain5.gt(0) & v.vs5.gt(0)
    active = v.setup & (rising2 | rising5)
    confirmed = active & rising2 & rising5
    falling = v.setup & v.gain2.lt(0) & v.gain5.lt(0)
    v["stage"] = np.select(
        [~v.valid, confirmed, active, falling, v.setup],
        ["unknown", "confirmed", "early", "falling", "mixed"],
        default="outside",
    )
    v["complete"] = confirmed & v.slower & v.stable
    v["former"] = 3 * v.group.eq("faded")
    v["dip"] = 3 * v.setup
    v["bounce"] = 3 * active
    v["price"] = active * (2 + v.slower.astype(int) + confirmed.astype(int))
    v["strict"] = 5 * v.complete
    v["e20"] = v.price + (active & v.stable).astype(int)
    v.loc[~v.valid, list(ARMS[1:])] = np.nan
    return v


def calculate():
    seal()
    panel = pd.read_parquet(
        prev.OUT / "candidates.parquet", columns=[*KEY, "group", "selected", "oracle_rank", "long_probability", "rel5"]
    )
    dates = pd.DatetimeIndex(panel.date.unique())
    benchmark = pd.read_parquet(E9 / "benchmark.parquet").set_index("date").loc["2021" : dates[-1]]
    spy = benchmark.close.where(benchmark.is_filled.eq(0))
    if not spy.loc["2022":].index.equals(dates) or spy.isna().any():
        raise ValueError("Calendar")
    splits = (
        pd.read_csv(data.SPLITS, parse_dates=["event_ex_date"])
        .rename(columns={"event_ex_date": "date"})
        .drop_duplicates(KEY)
        .set_index(KEY)
        .split_ratio
    )

    parts = []
    for file in sorted((E9 / "bars").glob("*.parquet")):
        bars = pd.read_parquet(file, filters=[("date", ">=", spy.index[0]), ("date", "<=", dates[-1])])
        v = panel[panel.symbol.isin(bars.symbol.unique())].reset_index(drop=True)
        if v.empty:
            continue
        r = relative(bars, spy, splits)
        vol = bars.pivot(index="date", columns="symbol", values="volume").reindex_like(r)
        fields = observe(r, vol, spy, spy.index.get_indexer(v.date), r.columns.get_indexer(v.symbol))
        np.testing.assert_allclose(fields.vs5, v.rel5, atol=1e-12, rtol=0)
        parts.append(v.join(fields))
    frame = evaluate(pd.concat(parts).sort_values(["date", "oracle_rank"]).reset_index(drop=True))
    if not frame[KEY].equals(panel[KEY]):
        raise ValueError("Invalid Oracle alignment")
    frame.to_parquet(OUT / "candidates.parquet", index=False)
    selected = frame[frame.selected]
    print(
        len(frame),
        "Oracle",
        len(selected),
        "LONG",
        int(selected.setup.sum()),
        "corrections",
        int(selected.e20.gt(0).sum()),
        "bonuses",
        flush=True,
    )
    return selected
