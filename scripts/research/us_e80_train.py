"""Train two fixed pooled models and compare their out-of-time rankings."""

import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e61_inputs as src
from scripts.research import us_e78_panel as labels
from scripts.research import us_e79_selection as prior
from scripts.research import us_e80_panel as p

DOC, OUT = p.DOC, p.OUT
KEY = ["trade_date", "symbol"]
ARMS = tuple("ABCDXYZF")


def checked(base, path):
    hashes = json.loads((base / "manifest.json").read_bytes())["sha256"]
    if p.digest(path) != hashes[path.as_posix()]:
        raise ValueError(path)
    return path


def inputs():
    files = [
        checked(src.DOC, src.OUT / "features.parquet"),
        checked(labels.DOC, labels.OUT / "E49.parquet"),
        checked(prior.DOC, prior.DOC / "estimates.csv"),
        checked(prior.DOC, prior.DOC / "selections.csv"),
        OUT / "panel.json",
        DOC / "protocole.md",
        Path("scripts/research/us_e80_train.py"),
    ]
    return {f.as_posix(): p.digest(f) for f in files}


def auc(frame, col):
    good = frame[frame.y.notna()]
    n = good.groupby("t").y.agg(["sum", "count"])
    ranks = good.groupby("t")[col].rank()
    r = ranks[good.y.eq(1)].groupby(good.t).sum()
    return (r - n["sum"] * (n["sum"] + 1) / 2) / (n["sum"] * (n["count"] - n["sum"]))


def combine(x):
    metrics = pd.DataFrame({k: auc(x, k) for k in "ABC"}).reindex(range(int(x.t.max()) + 1))
    mature = (metrics.C - metrics.A).shift(11)
    for n in (20, 60):
        metrics[f"advantage{n}"] = mature.rolling(n, min_periods=10).mean()
    metrics["weight_C"] = (0.5 + 3 * (metrics.advantage20 + metrics.advantage60).fillna(0) / 2).clip(0.2, 0.8)
    w = x.t.map(metrics.weight_C)
    ranks = x.groupby("t")[["A", "C"]].rank(pct=True)
    x["D"] = ranks.A * (1 - w) + ranks.C * w
    metrics["D"] = auc(x, "D")
    metrics["signal"] = x.groupby("t").trade_date.first()
    metrics["last_possible"] = metrics.signal.shift(11)
    return metrics


def select(x, ref):
    selected = []
    for stamp, g in x.groupby("trade_date"):
        r = ref[ref.trade_date == stamp].sort_values("priority")
        a = r[r.arm == "A"].symbol.tolist()
        restricted = g[g.restricted]
        if len(restricted) < len(a) or not set(a) <= set(restricted.symbol):
            raise ValueError(stamp)
        for arm in ARMS:
            if arm in "AF":
                names = r[r.arm == arm].symbol.tolist()
            else:
                col = {"X": "B", "Y": "C", "Z": "D"}.get(arm, arm)
                data = restricted if arm in "XYZ" else g
                names = (
                    data.sort_values([col, "oracle_rank", "symbol"], ascending=[False, True, True])
                    .head(len(a))
                    .symbol.tolist()
                )
            for i, s in enumerate(names, 1):
                selected.append((stamp, s, arm, i, s not in a))
    return pd.DataFrame(selected, columns=[*KEY, "arm", "priority", "new"])


def fit(train, x, cols, arm):
    model = lgb.LGBMClassifier(
        n_estimators=100,
        learning_rate=0.05,
        num_leaves=15,
        min_child_samples=500,
        reg_lambda=10,
        deterministic=True,
        force_col_wise=True,
        random_state=80,
        n_jobs=5,
        verbosity=-1,
    )
    model.fit(train[cols], train.long)
    model.booster_.save_model(str(OUT / f"{arm}.txt"))
    x[arm] = model.predict_proba(x[cols])[:, 1]
    np.testing.assert_array_equal(
        x[arm], lgb.Booster(model_file=str(OUT / f"{arm}.txt")).predict(x[cols], num_threads=4)
    )
    print(arm, "trained", flush=True)


def main():
    hashes = inputs()
    for path, sha in json.loads((OUT / "panel.json").read_bytes()).items():
        if p.digest(Path(path)) != sha:
            raise ValueError(path)
    parts = sorted((OUT / "panel").glob("*.parquet"))
    if {f.as_posix() for f in parts} != {k for k in json.loads((OUT / "panel.json").read_bytes()) if "/panel/" in k}:
        raise ValueError("Panel shards")
    train = pd.read_parquet(OUT / "panel", filters=[("date", "<", p.CUT)])
    if (
        not train.available.lt(p.CUT).all()
        or not (train.date < train.available).all()
        or not train.long.isin([0, 1]).all()
        or train.duplicated(["date", "symbol"]).any()
    ):
        raise ValueError("Training cutoff")
    train.groupby("symbol").agg(
        rows=("long", "size"),
        first=("date", "min"),
        last=("date", "max"),
        available=("available", "max"),
        hit=("long", "mean"),
    ).to_csv(DOC / "training.csv")
    f = pd.read_parquet(src.OUT / "features.parquet")
    panel = (
        pd.read_parquet(OUT / "panel", filters=[("date", ">=", p.CUT)])
        .rename(columns={"date": "trade_date"})
        .set_index(KEY)
    )
    if panel.long.notna().any():
        raise ValueError("Unexpected test labels")
    expected = panel.loc[pd.MultiIndex.from_frame(f[KEY])]
    np.testing.assert_allclose(f[p.BASE], expected[p.BASE], rtol=1e-5, atol=1e-7, equal_nan=True)
    x = f[[*KEY, "oracle_rank", "long_probability", *p.BASE]].rename(columns={"long_probability": "A"})
    x[p.LOCAL] = expected[p.LOCAL].to_numpy()
    print("Train / test", len(train), len(x), flush=True)
    fit(train, x, p.BASE, "B")
    fit(train, x, p.BASE + p.LOCAL, "C")
    del train
    results = pd.read_parquet(labels.OUT / "E49.parquet").rename(columns={"date": "trade_date"})
    x = x.merge(results[[*KEY, "t", "available", "y", "net", "raw", "cal_end"]], on=KEY, how="left", validate="1:1")
    np.testing.assert_allclose(x.A, x.raw, atol=1e-12, rtol=0)
    dates = x.groupby("t").trade_date.first()
    valid = x.y.notna()
    if len(x) != 31079 or len(dates) != 198 or not (x.cal_end < x.trade_date).all() or not x.t.notna().all():
        raise ValueError("Population")
    calendar = results.groupby("t").trade_date.first()
    if not x.loc[valid, "available"].eq((x.loc[valid, "t"] + 11).map(calendar)).all():
        raise ValueError("Maturity")
    metrics = combine(x)
    metrics.to_csv(DOC / "reliability.csv", index_label="t")
    narrow = pd.read_csv(prior.DOC / "estimates.csv", parse_dates=["trade_date"])
    x["restricted"] = pd.MultiIndex.from_frame(x[KEY]).isin(pd.MultiIndex.from_frame(narrow[KEY]))
    if x.restricted.sum() != len(narrow):
        raise ValueError("Narrow pool")
    x[[*KEY, "oracle_rank", "t", "available", "y", "net", "restricted", *list("ABCD"), *p.LOCAL]].to_csv(
        DOC / "predictions.csv", index=False
    )
    ref = pd.read_csv(prior.DOC / "selections.csv", parse_dates=["trade_date"])
    selection = select(x, ref)
    selection.to_csv(DOC / "selections.csv", index=False)
    for f in (
        OUT / "B.txt",
        OUT / "C.txt",
        DOC / "predictions.csv",
        DOC / "selections.csv",
        DOC / "reliability.csv",
        DOC / "training.csv",
    ):
        hashes[f.as_posix()] = p.digest(f)
    (OUT / "train.json").write_text(json.dumps(hashes, indent=2))
    print(selection.groupby("arm").new.agg(["sum", "size"]))


if __name__ == "__main__":
    main()
