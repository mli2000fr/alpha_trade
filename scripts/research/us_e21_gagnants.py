"""E21. Pooled, annually frozen probabilities of a realised gain, a touch and a stop."""

import json
from datetime import UTC, datetime
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e14_formes as hist
from scripts.research import us_e20_rebond as prev
from scripts.research.us_e20_rebond import KEY, audit, data, digest

DOC = Path("doc/backtesting/us_e21_gagnants_20261223")
OUT = data.RESEARCH / "us_e21_gagnants/20261223-v1"
ARMS = ("reference", "today", "held15", "hit15", "ladder", "safe", "e21")
LEVELS = (5, 10, 15, 25)
TARGETS = [f"{label}{n}" for label in ("gain", "touch") for n in LEVELS] + ["stop"]
FEATURES = {"now": hist.MODELS["today"], "path": hist.MODELS["e14"]}
FEE = 0.0008


def seal():
    prev.seal()
    hist.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    for source, names in (
        (hist, ["candidates.parquet", "protocol.json"]),
        (prev, ["protocol.json", "equity.csv", "orders.csv"]),
    ):
        prior = json.loads((source.DOC / "manifest.json").read_bytes())["hashes"]
        for name in names:
            path = source.OUT / name
            if digest(path) != prior[path.as_posix()]:
                raise ValueError(f"Different archive {path}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e21_portfolio.py"),
        DOC / "protocole.md",
        hist.DOC / "manifest.json",
        prev.DOC / "manifest.json",
        *[data.DATA / f"{name}.parquet" for name in ("open", "low", "high")],
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E21 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump(
                {"utc": datetime.now(UTC).isoformat(), "hashes": hashes, "lightgbm": lgb.__version__}, handle, indent=2
            )


def outcomes(op, lo, hi):
    """Ten trading sessions plus the open at expiry. No intraday ordering inferred."""
    if op.shape != (len(lo), 11) or lo.shape != hi.shape or lo.shape[1] != 10:
        raise ValueError("Horizon")
    if not (
        np.isfinite(op).all()
        and np.isfinite(lo + hi).all()
        and (op > 0).all()
        and (lo > 0).all()
        and (lo <= op[:, :10]).all()
        and (hi >= op[:, :10]).all()
    ):
        raise ValueError("Invalid price")
    entry = op[:, 0]
    stop = 0.95 * entry
    hit = lo <= stop[:, None]
    sold = hit.any(axis=1)
    first = np.where(sold, hit.argmax(axis=1), 10)
    exit_price = np.where(sold, np.minimum(op[np.arange(len(op)), first], stop), op[:, -1])
    before = np.arange(10) < first[:, None]
    # The open is observed even if a stop and the day's high compete on this bar.
    last_open = op[np.arange(len(op)), first]
    conservative = np.maximum(np.where(before, hi, 0).max(axis=1), last_open)
    maybe = (np.arange(10) == first[:, None]) & (op[:, :10] > stop[:, None])
    best = np.maximum(conservative, np.where(maybe, hi, 0).max(axis=1))

    def net(price):
        return price / entry * (1 - FEE) / (1 + FEE) - 1

    y = {"net": net(exit_price), "stop": sold, "stop3": first < 3}
    for key, price in (("gain", exit_price), ("touch", conservative), ("upper", best)):
        for n in LEVELS:
            y[f"{key}{n}"] = net(price) >= n / 100
    return pd.DataFrame(y, dtype=float)


def inputs():
    v = pd.read_parquet(hist.OUT / "candidates.parquet").reset_index(drop=True)
    op, lo, hi = [pd.read_parquet(data.DATA / f"{name}.parquet") for name in ("open", "low", "high")]
    for frame in (lo, hi):
        if not op.index.equals(frame.index) or not op.columns.equals(frame.columns):
            raise ValueError("Price alignment")
    q = v[v.net.notna()]
    i, j = op.index.get_indexer(q.date), op.columns.get_indexer(q.symbol)
    if i.min() < 0 or j.min() < 0 or not np.array_equal(op.index[i + 11], q.available):
        raise ValueError("Maturity or symbol")
    days = i[:, None] + np.arange(1, 12)
    y = outcomes(
        op.to_numpy()[days, j[:, None]],
        lo.to_numpy()[days[:, :10], j[:, None]],
        hi.to_numpy()[days[:, :10], j[:, None]],
    )
    y.index = q.index
    np.testing.assert_allclose(q.net, y.net, rtol=0, atol=1e-10)
    np.testing.assert_array_equal(q.stop3, y.stop3)
    np.testing.assert_array_equal(q.large, y.gain15)
    return v.join(y.drop(columns=["net", "stop3"]))


def coherent(p):
    z = p.copy()
    for prefix in ("gain", "touch"):
        cols = [prefix + str(k) for k in LEVELS]
        z[cols] = np.minimum.accumulate(z[cols].to_numpy(), axis=1)
    for n in LEVELS:
        z[f"touch{n}"] = np.maximum(z[f"touch{n}"], z[f"gain{n}"])
    return z


def ladder(p):
    return sum(increment * p[f"gain{n}"] for increment, n in zip([5, 5, 5, 10], LEVELS, strict=True))


def strategies(p):
    bonus = ladder(p)
    return pd.DataFrame(
        {"held15": p.gain15, "hit15": p.touch15, "ladder": bonus, "safe": -p.stop, "e21": bonus - 5 * p.stop}
    )


def calculate():
    seal()
    v = inputs()
    records = []
    outputs = []
    for year in range(2022, 2027):
        train, test = hist.split(v, year)
        if train[TARGETS].isna().any().any():
            raise ValueError("Missing training outcomes")
        result = test[
            [*KEY, "valid", "available", "net", "long_probability", *TARGETS, *[f"upper{n}" for n in LEVELS]]
        ].copy()
        baseline = train[train.selected][TARGETS].mean()
        for target in TARGETS:
            result["base_" + target] = baseline[target]
        for label, cols in FEATURES.items():
            x = train[cols].to_numpy(dtype=np.float32)
            z = test[cols].to_numpy(dtype=np.float32)
            raw = pd.DataFrame(index=test.index)
            for target in TARGETS:
                model = lgb.LGBMClassifier(**hist.OPTIONS).fit(x, train[target])
                booster = model.booster_
                booster.save_model(str(OUT / f"{year}_{label}_{target}.txt"))
                raw[target] = booster.predict(z, num_threads=6)
            pred = coherent(raw).where(test.valid, axis=0)
            for target in TARGETS:
                records.append(
                    {
                        "year": year,
                        "model": label,
                        "target": target,
                        "features": len(cols),
                        "train": len(train),
                        "known": train.available.max(),
                        "symbols": train.symbol.nunique(),
                        "positive": int(train[target].sum()),
                        "prior": baseline[target],
                        "predicted": int(test.valid.sum()),
                        "adjusted": int((pred[target].ne(raw[target]) & test.valid).sum()),
                    }
                )
            result = result.join(pred.add_prefix(label + "_"))
            if label == "now":
                result["today"] = strategies(pred).e21
            else:
                result = result.join(strategies(pred))
        outputs.append(result)
        print(year, len(train), len(test), flush=True)
    scores = pd.concat(outputs, ignore_index=True)
    pd.DataFrame(records).to_csv(DOC / "fits.csv", index=False)
    scores.to_parquet(OUT / "scores.parquet", index=False)
    return scores
