"""Reproduce E81 permutations and rank five forecasts per candidate, before observing trades."""

import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from scripts.research import us_e81_train as old
from scripts.research.us_e81_shuffle import evaluate

DOC = Path("doc/backtesting/us_e82_consensus_20261229")
OUT = Path("artifacts/research/us_e82_consensus/20261229-v1")
KEY = old.KEY
SOLO = tuple(f"R{i}" for i in range(81, 86))
ARMS = (*"ABCDEF", *SOLO)
HORIZONS = (5, 10, 20)
digest = old.digest


def model(seed, j):
    return old.OUT / f"E{j}.txt" if seed == 81 else old.OUT / "diagnostics" / f"seed{seed}_{j}.txt"


def inputs():
    files = [
        old.DOC / name
        for name in (
            "families.csv",
            "predictions.csv",
            "permutations.csv",
            "selections.csv",
            "daily.csv",
            "accounts.csv",
        )
    ]
    files.extend([old.base.src.OUT / "features.parquet", Path("scripts/research/us_e81_shuffle.py")])
    files.extend(model(seed, j) for seed in range(81, 86) for j in range(1, 7))
    verified = [old.base.checked(old.DOC, f) for f in files]
    return verified + [DOC / "protocole.md", Path("scripts/research/us_e82_selection.py"), old.DOC / "manifest.json"]


def infer():
    profile = pd.read_csv(old.DOC / "families.csv", index_col="symbol")
    f = pd.read_parquet(old.base.src.OUT / "features.parquet")
    ref = pd.read_csv(old.DOC / "predictions.csv", parse_dates=["trade_date"], float_precision="round_trip")
    x = ref.merge(f[[*KEY, *old.base.p.BASE]], on=KEY, validate="1:1")
    if len(x) != 31079 or x.t.nunique() != 198:
        raise ValueError("Missing Oracle candidates")
    fields = [*KEY, "t", "oracle_rank", "y", "net", "available", "A", "B"]
    scores = x[fields].rename(columns={"A": "F", "B": "A"}).copy()
    counts = pd.read_csv(old.DOC / "selections.csv").query("arm=='A'").groupby("trade_date").size()
    counts.index = range(len(counts))
    stats = pd.read_csv(old.DOC / "permutations.csv").set_index("seed")
    for seed, col in enumerate(SOLO, 81):
        assignment = profile.assign(group=np.random.default_rng(seed).permutation(profile.family)).group
        if seed == 81 and not assignment.equals(profile.shuffled):
            raise ValueError("Changed assignment")
        groups = x.symbol.map(assignment)
        scores[col] = np.nan
        for j, g in x.groupby(groups):
            booster = lgb.Booster(model_file=str(model(seed, j)))
            if booster.feature_name() != old.base.p.BASE:
                raise ValueError("Feature mismatch")
            scores.loc[g.index, col] = booster.predict(g[old.base.p.BASE], num_threads=2)
        if seed == 81:
            np.testing.assert_allclose(scores.R81, x.E, atol=1e-12, rtol=0)
        actual = evaluate(x.assign(E=scores[col]), counts, seed)
        for k in stats.columns:
            np.testing.assert_allclose(actual[k], stats.loc[seed, k], atol=1e-12, rtol=0)
    return scores


def consensus(x):
    x = x.copy()
    cols = list(SOLO)
    if (
        x.duplicated(["t", "symbol"]).any()
        or not np.isfinite(x[cols]).all().all()
        or not x[cols].ge(0).all().all()
        or not x[cols].le(1).all().all()
    ):
        raise ValueError("Invalid forecasts")
    x["B"] = x[cols].mean(axis=1)
    x["C"] = x[cols].median(axis=1)
    quota = np.ceil(x.groupby("t").symbol.transform("size") / 5).astype(int)
    x["votes"] = 0
    for col in cols:
        order = x.sort_values(["t", col, "oracle_rank", "symbol"], ascending=[True, False, True, True])
        pos = (order.groupby("t").cumcount() + 1).reindex(x.index)
        x["votes"] += pos.le(quota).astype(int)
    x["agreement"] = x.votes / 5
    x["D"] = (x.agreement + x.groupby("t").B.rank(pct=True)) / 2
    table = x.pivot(index="t", columns="symbol", values="agreement").reindex(range(int(x.t.max()) + 1)).shift()
    key = pd.MultiIndex.from_frame(x[["t", "symbol"]])
    delta = []
    for n in HORIZONS:
        hist = table.rolling(n, min_periods=(n + 1) // 2).mean()
        hist.iloc[:n] = np.nan
        x[f"past{n}"] = hist.stack(future_stack=True).reindex(key).to_numpy()
        delta.append((x.agreement - x[f"past{n}"]).fillna(0))
    x["trend"] = sum(delta) / len(delta)
    x["E"] = x.D + x.trend / 4
    return x


def choose(x, ref):
    rows = []
    for day, g in x.groupby("trade_date"):
        r = ref[ref.trade_date == day].sort_values("priority")
        reference = r[r.arm == "B"].symbol.tolist()
        k = len(reference)
        if not 1 <= k <= 10:
            raise ValueError("Invalid budget")
        for arm in ARMS:
            names = g.sort_values([arm, "oracle_rank", "symbol"], ascending=[False, True, True]).head(k).symbol.tolist()
            if arm == "F":
                names = r[r.arm == "A"].symbol.tolist()
            if arm in ("A", "R81") and names != r[r.arm == ("B" if arm == "A" else "E")].symbol.tolist():
                raise ValueError("Different control")
            if len(names) != k or not set(names) <= set(g.symbol):
                raise ValueError("Invalid selection")
            rows.extend((day, s, arm, i, s not in reference) for i, s in enumerate(names, 1))
    return pd.DataFrame(rows, columns=[*KEY, "arm", "priority", "new"])


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    files = inputs()
    x = consensus(infer())
    slate = choose(x, pd.read_csv(old.DOC / "selections.csv", parse_dates=["trade_date"]))
    x.to_csv(DOC / "predictions.csv", index=False)
    slate.to_csv(DOC / "selections.csv", index=False)
    print(slate.groupby("arm").new.agg(["sum", "size"]))
    files.extend([DOC / "predictions.csv", DOC / "selections.csv"])
    (OUT / "train.json").write_text(json.dumps({f.as_posix(): digest(f) for f in files}, indent=2))


if __name__ == "__main__":
    main()
