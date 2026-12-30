"""E81. Frozen behavioural clusters, same-size shuffled control and pooled ranks."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from scripts.research import us_e80_train as base

DOC = Path("doc/backtesting/us_e81_familles_20261229")
OUT = Path("artifacts/research/us_e81_familles/20261229-v1")
ARMS = tuple("ABCDEF")
KEY = base.KEY
digest = base.p.digest


def profiles(train):
    if train.empty or not train.available.lt(base.p.CUT).all() or not (train.date < train.available).all():
        raise ValueError("Invalid training cutoff")
    code = train.symbol
    r = train.return_5d.astype(float)
    spy = train.benchmark_return_5.astype(float)

    def mean(z):
        return z.groupby(code).mean()

    hit = mean(train.long)

    def success(mask):
        z = train.long.where(mask).groupby(code)
        return (z.sum() + 20 * hit) / (z.count() + 20)

    v = mean(spy * spy) - mean(spy) ** 2
    table = pd.DataFrame(
        {
            "vol20": train.rolling_volatility_20.groupby(code).median(),
            "dispersion60": train.momentum_60.groupby(code).std(),
            "beta5": (mean(r * spy) - mean(r) * mean(spy)) / v.where(v > 0),
            "defence": mean((r - spy).where(spy <= -0.02)),
            "jumps": mean(r >= 0.1),
            "upper": r.groupby(code).quantile(0.95),
            "after_drop": success(r <= -0.05),
            "after_rise": success(r >= 0.05),
        }
    )
    if not np.isfinite(table.values).all():
        raise ValueError("Incomplete profile")
    return table.sort_index()


def families(profiles):
    z = profiles.clip(profiles.quantile(0.01), profiles.quantile(0.99), axis=1)
    z = StandardScaler().fit_transform(z)
    codes = KMeans(n_clusters=6, n_init=30, random_state=81).fit_predict(z)
    # Give the groups stable identifiers ordered by median volatility.
    order = profiles.vol20.groupby(codes).median().sort_values().index
    group = pd.Series(order.get_indexer(codes) + 1, index=profiles.index)
    return profiles.assign(family=group, shuffled=np.random.default_rng(81).permutation(group))


def predict_groups(train, x, profile, field, arm):
    labels = train.symbol.map(profile[field])
    membership = x.symbol.map(profile[field])
    if labels.isna().any() or membership.isna().any():
        raise ValueError("Unknown group")
    x[arm] = np.nan
    with patch.object(base, "OUT", OUT):
        for j in range(1, 7):
            test = x.loc[membership.eq(j)].copy()
            key = arm + str(j)
            base.fit(train.loc[labels.eq(j)], test, base.p.BASE, key)
            x.loc[test.index, arm] = test[key]
    if not x[arm].between(0, 1).all():
        raise ValueError("Unscored rows")


def choose(x, ref):
    selected = []
    for stamp, g in x.groupby("trade_date"):
        r = ref[ref.trade_date == stamp].sort_values("priority")
        a = r[r.arm == "A"].symbol.tolist()
        if not a or g.symbol.duplicated().any():
            raise ValueError("Invalid pool")
        for arm in ARMS:
            if arm in "ABF":
                names = r[r.arm == arm].symbol.tolist()
            else:
                names = (
                    g.sort_values([arm, "oracle_rank", "symbol"], ascending=[False, True, True])
                    .head(len(a))
                    .symbol.tolist()
                )
            if len(names) != len(a) or not set(names) <= set(g.symbol):
                raise ValueError("Quota")
            for i, s in enumerate(names, 1):
                selected.append((stamp, s, arm, i, s not in a))
    return pd.DataFrame(selected, columns=[*KEY, "arm", "priority", "new"])


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    files = [DOC / "protocole.md", Path("scripts/research/us_e81_train.py")]
    parts = sorted((base.OUT / "panel").glob("*.parquet"))
    inputs = [
        *parts,
        base.DOC / "predictions.csv",
        base.DOC / "selections.csv",
        base.DOC / "daily.csv",
        base.DOC / "accounts.csv",
        base.src.OUT / "features.parquet",
        Path("scripts/research/us_e80_train.py"),
    ]
    files.extend(base.checked(base.DOC, f) for f in inputs)
    train = pd.read_parquet(parts, filters=[("date", "<", base.p.CUT)])
    if len(train) != 2198962 or train.symbol.nunique() != 1788:
        raise ValueError("Training sample")
    with threadpool_limits(limits=1):
        profile = families(profiles(train))
    profile["rows"] = train.groupby("symbol").size()
    profile.to_csv(DOC / "families.csv")
    print(profile.groupby("family").rows.agg(["size", "sum"]), flush=True)
    f = pd.read_parquet(base.src.OUT / "features.parquet")
    ref = pd.read_csv(base.DOC / "predictions.csv", parse_dates=["trade_date"], float_precision="round_trip")
    fields = [*KEY, "t", "oracle_rank", "A", "B", "y", "net", "available"]
    x = ref[fields].merge(f[[*KEY, *base.p.BASE]], on=KEY, validate="1:1")
    if len(x) != len(ref) or not x.trade_date.ge(base.p.CUT).all():
        raise ValueError("Testing sample")
    for field, arm in [("family", "C"), ("shuffled", "E")]:
        x[field] = x.symbol.map(profile[field])
        predict_groups(train, x, profile, field, arm)
    x["D"] = x.groupby("t")[["B", "C"]].rank(pct=True).mean(axis=1)
    x[[*fields, "family", "shuffled", "C", "D", "E"]].to_csv(DOC / "predictions.csv", index=False)
    reference = pd.read_csv(base.DOC / "selections.csv", parse_dates=["trade_date"])
    selected = choose(x, reference)
    selected.to_csv(DOC / "selections.csv", index=False)
    files.extend(OUT / f"{arm}{i}.txt" for arm in ("C", "E") for i in range(1, 7))
    files.extend(DOC / f"{name}.csv" for name in ("families", "predictions", "selections"))
    (OUT / "train.json").write_text(json.dumps({f.as_posix(): digest(f) for f in files}, indent=2))


if __name__ == "__main__":
    main()
