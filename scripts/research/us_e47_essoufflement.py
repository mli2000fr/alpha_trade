"""E47. Does easing SPY selling pressure justify increasing B29 entry budgets?"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e46_replay as old
from scripts.research.us_e46_replay import e
from scripts.research.us_e46_resistance import archive, matches

DOC = Path("doc/backtesting/us_e47_essoufflement_20261227")
OUT = Path("artifacts/research/us_e47_essoufflement/20261227-v1")
BASE = [*old.BASE, "E46", "blanket"]
RULES = ["E47", "half_all", "half_slow", "full_slow", "stable_only", "last_day", "speed2", "speed5"]
ARMS = BASE + RULES


def freeze(path, files):
    if path.exists():
        hashes = json.loads(path.read_bytes())["hashes"]
        if set(hashes) != {f.as_posix() for f in files} or not all(matches(Path(k), v) for k, v in hashes.items()):
            raise ValueError(f"Different E47 inputs for {path}")
    else:
        e.freeze(path, files)


def seal():
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = [DOC / "protocole.md", Path("scripts/research/us_e47_essoufflement.py")]
    for spec in (old.DOC / "manifest.json", old.OUT / "allocation.json", old.OUT / "protocol.json"):
        inputs.append(spec)
        for key, digest in json.loads(spec.read_bytes())["hashes"].items():
            file = Path(key)
            if not matches(file, digest):
                raise ValueError(f"Different E46 source {file}")
            inputs.append(file)
    freeze(OUT / "protocol.json", list(dict.fromkeys(inputs)))


def signals(spy, state):
    if (
        not spy.index.is_monotonic_increasing
        or not spy.index.is_unique
        or not spy.gt(0).all()
        or not np.isfinite(spy).all()
    ):
        raise ValueError("Invalid benchmark")
    if not state.index.equals(spy.loc[state.index[0] : state.index[-1]].index) or not state.isin([0, 1, 2]).all():
        raise ValueError("Invalid regime calendar")
    x = pd.DataFrame({"state": state})
    x["last_return"] = spy.pct_change(fill_method=None)
    for n in (2, 3, 5):
        recent = spy.pct_change(n, fill_method=None)
        x[f"recent{n}"] = recent
        x[f"prior{n}"] = recent.shift(n)
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError("Missing SPY history")
    eligible = x.state.eq(2) & x.recent3.lt(0)
    up = x.last_return.ge(0)
    for n, name in [(2, "speed2"), (3, "E47"), (5, "speed5")]:
        slowing = eligible & x[f"recent{n}"].lt(0) & x[f"recent{n}"].gt(x[f"prior{n}"])
        x[name] = np.where(slowing, np.where(up, 1.0, 0.5), 0.0)
    x["phase"] = np.select(
        [~eligible, x.E47.eq(1), x.E47.eq(0.5)], ["outside", "stable", "slower"], default="no_slowdown"
    )
    x["half_all"] = 0.5 * eligible
    x["half_slow"] = 0.5 * x.E47.gt(0)
    x["full_slow"] = x.E47.gt(0).astype(float)
    x["stable_only"] = x.E47.eq(1).astype(float)
    x["last_day"] = (eligible & up).astype(float)
    return x


def attach(z, d):
    s = d.reindex(z.date).reset_index(drop=True)
    if not s.index.equals(z.index) or not s.state.eq(z.state).all() or not s.phase.ne("outside").eq(z.eligible46).all():
        raise ValueError("Different eligibility")
    np.testing.assert_allclose(s.recent3, z.ret3, atol=1e-12, rtol=0)
    x = z.join(s[["last_return", "prior3", "phase"]])
    x["fraction47"] = s.E47
    for arm in RULES:
        x[arm] = z.E44 + s[arm] * (z.E43 - z.E44)
        if not (x[arm].between(z.E44, z.E43) & x[arm].le(z.blanket)).all():
            raise ValueError(f"Invalid allocation {arm}")
    return x


def main():
    seal()
    z = pd.read_csv(old.DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip")
    d = pd.read_csv(old.old.DOC / "signals.csv", index_col="date", parse_dates=True, float_precision="round_trip")
    b = pd.read_parquet(archive.base.SPY).set_index("date", verify_integrity=True).loc["2021" : d.index[-1]]
    spy = b.close.where(b.is_filled.eq(0))
    np.testing.assert_allclose(spy.loc[d.index], d.spy, rtol=0, atol=1e-12)
    levels = signals(spy, d.state)
    x = attach(z, levels)
    levels.to_csv(DOC / "signals.csv", index_label="date")
    x.to_csv(DOC / "proposals.csv", index=False)
    print(
        x[x.eligible46].groupby([x.date.dt.year, "phase"]).agg(dates=("date", "nunique"), proposals=("symbol", "size"))
    )


if __name__ == "__main__":
    main()
