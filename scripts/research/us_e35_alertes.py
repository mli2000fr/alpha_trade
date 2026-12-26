"""E35. Fixed close-time risk votes and offline portfolio replays."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e34_validation as old
from scripts.research.us_e1_inputs import digest

base, prev = old.base, old.prev
DOC = Path("doc/backtesting/us_e35_alertes_20261226")
OUT = prev.ROOT / "us_e35_alertes/20261226-v1"
MARKET = prev.MARKET
FAST = prev.ROOT / "us_e11_early/20261223-v1/features.csv"
OUTCOMES = MARKET.with_name("daily.csv")
POOL = old.DOC / "decisions.csv"
FIELDS = ["vol20", "above20", "dispersion", "win2"]
ARMS = ["E35", "snapshot", "slow", "mature", "market", "two", "four", "delay", *FIELDS]
PEAK, LOW = "2024-11-26", "2025-04-08"


def seal():
    sources = {
        old.DOC / "manifest.json": [POOL, old.OUT / "protocol.json"],
        old.OUT / "protocol.json": [old.REF, old.SIGNALS],
        DOC.parent / "us_e12_regimes_20261223/manifest.json": [MARKET, OUTCOMES],
        DOC.parent / "us_e11_early_20261223/manifest.json": [FAST],
    }
    inputs = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources]
    for manifest, files in sources.items():
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        for p in files:
            if digest(p) != expected[p]:
                raise ValueError(f"Changed archive {p}")
            inputs.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E35 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def votes(x, fast=5, slow=20):
    def avg(a, n):
        return a.rolling(n, min_periods=int(np.ceil(.8*n))).mean()
    recent, prior = avg(x, fast), avg(x.shift(fast), slow)
    delta = recent - prior
    for name in ("vol20", "dispersion"):
        delta[name] = recent[name] / prior[name].where(prior[name] > 0) - 1
    adverse = delta.mul(pd.Series(dict(zip(FIELDS, [1, -1, 1, -1], strict=True))))
    return delta, adverse.ge(.10 - 1e-12)


def persist(condition):
    return condition.rolling(3).sum().ge(2)


def alerts(x, outcomes):
    if not x.index.equals(outcomes.index) or not x.index.is_unique or not x.index.is_monotonic_increasing:
        raise ValueError("Session alignment")
    delta, v = votes(x)
    a = pd.DataFrame(index=x.index)
    count = v.sum(axis=1)
    a["E35"] = persist(count.ge(3))
    a["snapshot"] = persist(votes(x, 1, 20)[1].sum(axis=1).ge(3))
    a["slow"] = persist(votes(x, 10, 40)[1].sum(axis=1).ge(3))
    matured = (outcomes.wins / outcomes.k.where(outcomes.k > 0)).shift(11)
    a["mature"] = persist(votes(x.assign(win2=matured))[1].sum(axis=1).ge(3))
    a["market"] = persist(v[FIELDS[:3]].sum(axis=1).ge(2))
    a["two"] = persist(count.ge(2))
    a["four"] = persist(count.ge(4))
    a["delay"] = a.E35.shift(1, fill_value=False)
    for col in FIELDS:
        a[col] = persist(v[col])
    return pd.concat([x.add_prefix("level_"), delta.add_prefix("change_"), v.add_prefix("vote_"),
                      count.rename("votes"), a], axis=1)


def labels(basket, equity):
    # Used only in evaluation. The final cohort at t+9 matures at the open of t+20.
    if not basket.index.equals(equity.index[:-1]):
        raise ValueError("Mismatched valuation calendar")
    available = equity.index.to_series().shift(-20).reindex(basket.index)
    future = basket.rolling(10, min_periods=8).mean().shift(-9).where(available.notna())
    return pd.DataFrame({"known": available, "net10": future,
                         "account20": (equity.shift(-20)/equity - 1).reindex(basket.index)})


def read(path, cols):
    return pd.read_csv(path, usecols=["date", *cols], index_col="date", parse_dates=True)


def inputs():
    ref = pd.read_csv(old.REF, index_col="date", parse_dates=True)
    market = read(MARKET, FIELDS[:3])
    fast = read(FAST, ["win2"])
    daily = read(OUTCOMES, ["k", "wins", "basket"])
    if not market.index.equals(fast.index) or not market.loc["2022":].index.equals(ref.index[:-1]):
        raise ValueError("Incomplete market history")
    a = alerts(market.join(fast), daily[["k", "wins"]]).loc["2022":]
    p = pd.read_csv(POOL, parse_dates=["date"], float_precision="round_trip",
                    usecols=["date", "symbol", "weight", "j", "reference", "E26", "B29", "trajectory"])
    a["proposals"] = p.groupby("date").size().reindex(a.index, fill_value=0)
    return ref, a, p, daily.loc["2022":]


def replay():
    seal()
    ref, a, p, daily = inputs()
    books, days, _ = prev.prepare(a, p, pd.read_parquet(old.SIGNALS))
    a.to_csv(DOC / "signals.csv", index_label="date")
    decisions = p.join(a.E35, on="date", validate="m:1")
    decisions["factor"] = decisions.E26 * np.where(decisions.E35, .5, 1.)
    decisions.to_csv(DOC / "decisions.csv", index=False)
    print("verified", len(days), len(p), flush=True)
    paths, rows, rotations = {}, [], []
    shifts = np.random.default_rng(35035).choice(np.arange(1, len(a)), 199, replace=False)
    for parent in ("E26", "B29", "trajectory"):
        guides = base.plan(p, p[parent], len(days))
        for bp in base.FEES:
            book = books[100000, bp]

            def run(arm, gate, offset=0):
                r, nav, events = base.follow(days, guides, book, bp, arm, np.where(gate, .5, 1.), offset)
                curve = pd.Series(np.r_[book.nav, nav], index=ref.index)
                r.update(parent=parent, stress=curve[LOW]/curve[PEAK]-1,
                         proposals=int(a.proposals.to_numpy()[gate].sum()))
                if offset:
                    rotations.append(r)
                    return
                if arm == "reference":
                    np.testing.assert_allclose(curve, ref[f"{parent}_100000_{bp}"], atol=1e-6, rtol=0)
                table = pd.DataFrame(events).assign(arm="account", capital=100000, bp=bp, mode="account")
                if base.reconcile(table) != r["closed"]:
                    raise ValueError("Unreconciled trades")
                paths[f"{parent}_{arm}_{bp}"] = curve
                rows.append(r)

            run("reference", np.zeros(len(a), dtype=bool))
            for name in ARMS if parent == "E26" else ["E35"]:
                run(name, a[name].to_numpy())
            print(parent, bp, flush=True)
            if parent == "E26":
                for shift in shifts:
                    run("rotation", np.roll(a.E35.to_numpy(), shift), int(shift))

    pd.DataFrame(rows).to_csv(DOC / "portfolios.csv", index=False)
    pd.DataFrame(rotations).to_csv(DOC / "rotations.csv", index=False)
    pd.DataFrame(paths).to_csv(OUT / "equity.csv", index_label="date")
    daily.join(labels(daily.basket, ref.E26_100000_8)).to_csv(DOC / "outcomes.csv", index_label="date")


if __name__ == "__main__":
    replay()
