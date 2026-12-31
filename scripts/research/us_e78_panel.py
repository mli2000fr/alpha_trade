"""E78. Sealed B29 and E49 cohorts, with as-of peer estimates."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import SPLITS
from scripts.research import us_e59_confiance as old
from scripts.research import us_e77_skill as skill

DOC = Path("doc/backtesting/us_e78_fiabilite_20261229")
OUT = Path("artifacts/research/us_e78_fiabilite/20261229-v1")
PARENT = DOC.parent / "us_e77_retournements_20261229"
KEY = ["date", "symbol"]
MODELS = ("raw", "self", "band", "peers", "combined")


def inputs():
    old.verify()
    archive = PARENT / "manifest.json"
    hashes = json.loads(archive.read_bytes())["sha256"]
    sources = [*skill.FILES, PARENT / "labels.csv"]
    for p in sources:
        if old.digest(p) != hashes[p.as_posix()]:
            raise ValueError(f"Different E77 source {p}")
    files = [
        *sources,
        archive,
        SPLITS,
        old.CANDIDATES,
        old.COHORTS,
        old.PROPOSALS,
        DOC / "protocole.md",
        Path(__file__).resolve().relative_to(Path.cwd()),
    ]
    return {f.as_posix(): old.digest(f) for f in files}


def legacy():
    x = pd.read_parquet(
        old.CANDIDATES,
        columns=[
            *KEY,
            "version",
            "long_probability",
            "selected",
            "net",
            "available",
            "oracle_rank",
            "std_day_20",
            "cal_end",
        ],
    )
    end = pd.read_csv(old.PROPOSALS, parse_dates=["entry"]).entry.max()
    cal = pd.DatetimeIndex(sorted(x.date.unique())).append(pd.DatetimeIndex([end]))
    x["slates"] = False
    return x.rename(columns={"std_day_20": "vol"}), cal


def modern():
    ranks = skill.source.ranks()
    cal = pd.DatetimeIndex(sorted(ranks.date.unique()))
    fields = [*KEY, "oracle_rank", "long_probability", "long_model_sha256", "long_auc_available_date", "selected"]
    x = ranks.loc[ranks.long_probability.notna(), fields].rename(
        columns={"long_model_sha256": "version", "long_auc_available_date": "cal_end"}
    )
    x["cal_end"] = pd.to_datetime(x.cal_end)
    bars = pd.read_parquet(skill.BARS)
    breaks = skill.load_security_discontinuities()
    contract = skill.directional.Settings(horizon_sessions=10)
    frames = []
    for symbol, b in bars[bars.symbol.isin(x.symbol)].groupby("symbol"):
        labels = skill.directional.labels(b, cal, contract, breaks.get(symbol, ()), include_net=True)
        b = b.set_index("date").reindex(cal)
        v = (
            (b.close / b.open - 1)
            .where(b.open.gt(0) & b.close.gt(0) & b.volume.gt(0) & b.is_filled.eq(0))
            .clip(-0.3, 0.3)
        )
        f = pd.DataFrame({"date": cal, "vol": v.rolling(20).std(ddof=0).values})
        frames.append(
            f.merge(labels[["date", "available", "net"]], on="date", how="left", validate="1:1").assign(symbol=symbol)
        )
    x = x.merge(pd.concat(frames, ignore_index=True), on=KEY, how="left", validate="1:1")
    ref = pd.read_csv(PARENT / "labels.csv", parse_dates=["date"]).drop_duplicates(KEY)
    joint = ref.merge(x, on=KEY, how="left", validate="1:1", suffixes=("_ref", ""))
    np.testing.assert_allclose(joint.long_probability, joint.long_probability_ref, rtol=0, atol=1e-12)
    np.testing.assert_allclose(joint.long, joint.net.gt(0).astype(float).where(joint.net.notna()))
    x["slates"] = pd.MultiIndex.from_frame(x[KEY]).isin(pd.MultiIndex.from_frame(ref[KEY]))
    return x, cal


def screen(x, calendar, splits):
    if (
        not calendar.is_unique
        or not calendar.is_monotonic_increasing
        or x.duplicated(KEY).any()
        or x.version.isna().any()
        or not x.cal_end.lt(x.date).all()
        or not x.long_probability.between(0, 1).all()
        or not x.oracle_rank.between(1, 179).all()
    ):
        raise ValueError("Invalid as-of population")
    x = x.sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    ).reset_index(drop=True)
    x["t"] = calendar.get_indexer(x.date)
    ok = x.net.notna()
    if x.t.min() < 0 or not np.array_equal(calendar.get_indexer(x.available[ok]), x.t[ok] + 11):
        raise ValueError("Maturity")
    x["raw_net"] = x.net
    test = x.loc[ok, ["symbol", "date", "available"]].reset_index().merge(splits, on="symbol")
    bad = test[(test.date < test.event_ex_date) & (test.event_ex_date <= test.available)]
    x["excluded"] = x.index.isin(bad["index"])
    x.loc[x.excluded, "net"] = np.nan
    x["y"] = x.net.gt(0).astype(float).where(x.net.notna())
    x["raw"] = x.long_probability
    x["bin"] = np.minimum(9, np.floor(10 * x.raw)).astype(int)
    pct = x.groupby("date").vol.rank(pct=True)
    x["tier"] = (np.ceil(3 * pct) - 1).fillna(-1).astype(int)
    return x


def history(x, keys, horizon=60):
    """Prefix sums keyed by signal day. Last included signal is t-11."""
    stride = int(x.t.max()) + 100 + horizon
    index = x.groupby(keys, sort=False).ngroup().to_numpy(np.int64) * stride + x.t.to_numpy(np.int64) + horizon + 11
    valid = x.y.notna().to_numpy()
    source = index[valid]
    order = np.argsort(source)
    source = source[order]
    residual = (x.y - x.raw).to_numpy()[valid][order]
    prefix = np.r_[0.0, np.cumsum(residual)]
    end = np.searchsorted(source, index - 11, side="right")
    start = np.searchsorted(source, index - 11 - horizon, side="right")
    return end - start, prefix[end] - prefix[start]


def external(x, keys):
    n, r = history(x, keys)
    own, s = history(x, [*keys, "symbol"])
    if (n < own).any():
        raise ValueError("Invalid leave-one-symbol-out counts")
    return n - own, (r - s) / (n - own + 20)


def estimate(x):
    n, r = history(x, ["symbol", "version"])
    counts, band = external(x, ["bin"])
    other, peer = external(x, ["bin", "tier"])
    missing = x.tier.lt(0)
    peer = np.where(missing, band, peer)
    x["self_n"] = n
    x["peer_n"] = np.where(missing, counts, other)
    x["band_n"] = counts
    for name, value in (
        ("self", r / (n + 20)),
        ("band", band),
        ("peers", peer),
        ("combined", (r + 20 * peer) / (n + 20)),
    ):
        x[name] = (x.raw + value).clip(0, 1)
    return x


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    splits = pd.read_csv(SPLITS, parse_dates=["event_ex_date"])[["symbol", "event_ex_date"]].drop_duplicates()
    for name, loader in (("B29", legacy), ("E49", modern)):
        x, calendar = loader()
        panel = estimate(screen(x, calendar, splits))
        panel.to_parquet(OUT / f"{name}.parquet", index=False)
        print(name, len(panel), panel.net.count(), panel.excluded.sum(), flush=True)


if __name__ == "__main__":
    main()
