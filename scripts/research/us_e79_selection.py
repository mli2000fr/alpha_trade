"""E79. Estimate mature peer results before selecting the E49 list for the pilot."""

import json
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e61_scores as scores
from scripts.research import us_e62_replay as e62
from scripts.research import us_e78_panel as panel

DOC = Path("doc/backtesting/us_e79_esperance_20261229")
OUT = Path("artifacts/research/us_e79_esperance/20261229-v1")
ARMS = tuple("ABCDEF")
STARTS = tuple(range(60, 159, 7))
KEY = ["trade_date", "symbol"]
HORIZONS = (5, 10, 20, 60)


def inputs():
    files = [
        DOC / "protocole.md",
        Path(__file__).resolve().relative_to(Path.cwd()),
        Path("scripts/research/us_e78_panel.py"),
    ]
    for parent, archives in [
        (panel.DOC, [panel.OUT / "E49.parquet", panel.DOC / "best_ten.csv", files[-1]]),
        (
            e62.DOC,
            [
                e62.DOC / "selections.csv",
                e62.DOC / "accounts.csv",
                e62.DOC / "equity.csv",
                e62.SIP,
                *(
                    e62.OUT / k
                    for k in (
                        "bars.parquet",
                        "features.parquet",
                        "quality.csv",
                        "tape.npz",
                        "actions.parquet",
                        "A.parquet",
                        "F.parquet",
                    )
                ),
            ],
        ),
    ]:
        manifest = parent / "manifest.json"
        hashes = json.loads(manifest.read_bytes())["sha256"]
        for p in archives:
            if panel.old.digest(p) != hashes[p.as_posix()]:
                raise ValueError(f"Different upstream file: {p}")
        files.extend([manifest, *archives])
    return {f.as_posix(): panel.old.digest(f) for f in files}


def peers(x, keys, horizon):
    n, r = panel.history(x, keys, horizon)
    own, s = panel.history(x, [*keys, "symbol"], horizon)
    if (n < own).any():
        raise ValueError("Invalid peer count")
    return n - own, r - s


def amounts(x, value, default):
    z = x.assign(raw=0.0, y=value, market=1)
    n, r = peers(z, ["market"], 60)
    baseline = np.divide(r, n, out=np.full(len(x), float(default)), where=n > 0)
    count, total = peers(z, ["bin", "tier"], 60)
    missing = x.tier.lt(0)
    if missing.any():
        bn, br = peers(z, ["bin"], 60)
        count = np.where(missing, bn, count)
        total = np.where(missing, br, total)
    return (total + 20 * baseline) / (count + 20), count


def forecasts(x):
    if not np.array_equal(x.y.notna(), x.net.notna()):
        raise ValueError("Unknown gain")
    a = x[["date", "symbol", "raw", "tier", "t"]].copy()
    for n in HORIZONS:
        size, residual = peers(x, ["bin"], n)
        a[f"p{n}"] = (x.raw + residual / (size + 20)).clip(0, 1)
        a[f"n{n}"] = size
    np.testing.assert_allclose(a.p60, x.band, atol=1e-10, rtol=0)
    a["p_multi"] = a[[f"p{n}" for n in HORIZONS]].mean(axis=1)
    a["win"], a["n_win"] = amounts(x, x.net.where(x.y.eq(1)), 0.05)
    a["loss"], a["n_loss"] = amounts(x, x.net.where(x.y.eq(0)), -0.05)
    a["tail"], a["n_tail"] = amounts(x, x.net.ge(0.2).astype(float).where(x.y.notna()), 0.0)
    if not (a.n_win + a.n_loss == a.n_tail).all():
        raise ValueError("Inconsistent payoff counts")
    a["expected"] = a.p_multi * a.win + (1 - a.p_multi) * a.loss
    a["latest_possible"] = (x.t - 11).map(x.groupby("t").date.first())
    return a.rename(columns={"date": "trade_date"})


def select(g):
    rank = ["long_rank", "oracle_rank", "symbol"]
    a = g[g.long_rank.le(10)].sort_values(rank)
    k = len(a)
    if not k or g.symbol.duplicated().any() or k > 10:
        raise ValueError("Invalid shortlist")

    def ordered(frame, col):
        return frame.sort_values([col, *rank], ascending=[False, True, True, True])

    d = ordered(g, "expected")
    protected = ordered(a, "tail").head(2)
    e = pd.concat([protected, d[~d.symbol.isin(protected.symbol)]])
    f = g.assign(blend=g.oracle_rank.rank() + g.long_rank.rank()).sort_values(["blend", "oracle_rank", "symbol"])
    return {
        arm: frame.symbol.tolist()[:k]
        for arm, frame in zip(ARMS, (a, ordered(g, "p60"), ordered(g, "p_multi"), d, e, f), strict=True)
    }


def verify_scores(actual, arm="A"):
    def ordered(x):
        return x.astype({"p2_sha256": "string"}).set_index(KEY).sort_index()

    expected = pd.read_parquet(e62.OUT / f"{arm}.parquet")
    pd.testing.assert_frame_equal(ordered(actual), ordered(expected), rtol=0, atol=1e-10)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    panel_data = pd.read_parquet(panel.OUT / "E49.parquet")
    original = pd.read_csv(e62.DOC / "selections.csv", parse_dates=["trade_date"], float_precision="round_trip")
    group = original[original.arm == "C"].drop(columns=["arm", "priority", "new"])
    data = group.merge(forecasts(panel_data), on=KEY, how="left", validate="1:1")
    if (
        len(data) != 3560
        or not data.long_auc.ge(0.5).all()
        or not data.raw.gt(0.5).all()
        or not data.long_rank.le(20).all()
    ):
        raise ValueError("Unexpected E62 pool")
    np.testing.assert_allclose(data.raw, data.long_probability, atol=1e-12, rtol=0)
    rows = []
    for stamp, g in data.groupby("trade_date"):
        plans = select(g)
        for arm, names in plans.items():
            for i, s in enumerate(names, 1):
                rows.append([stamp, s, arm, i, s not in plans["A"], arm == "E" and i <= 2])
    selected = pd.DataFrame(rows, columns=[*KEY, "arm", "priority", "new", "protected"])
    counts = selected.groupby(["trade_date", "arm"]).size().unstack()
    if counts.shape != (198, 6) or not counts.eq(counts.A, axis=0).all().all():
        raise ValueError("Changed quotas")
    data.to_csv(DOC / "estimates.csv", index=False)
    selected.to_csv(DOC / "selections.csv", index=False)
    for name in ("features.parquet", "bars.parquet"):
        copyfile(e62.OUT / name, OUT / name)
    with threadpool_limits(limits=1), patch.multiple(scores, DOC=DOC, OUT=OUT, ARMS=ARMS, check=verify_scores):
        scores.score()
    verify_scores(pd.read_parquet(OUT / "F.parquet"), "F")


if __name__ == "__main__":
    main()
