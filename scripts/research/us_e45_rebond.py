"""E45. Close-time recovery votes with fixed E44 regimes and E43 sizing."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e44_replay as old
from scripts.research.us_e44_regime import MARKET, SPY, classify, indicators
from scripts.research.us_e44_replay import e

DOC = Path("doc/backtesting/us_e45_rebond_20261227")
OUT = Path("artifacts/research/us_e45_rebond/20261227-v1")
BASE = ["B29", "E42", "E43", "E44", "switch"]
RULES = ["E45", "price_only", "strict", "no_score", "day"]
ARMS = BASE + RULES
VOTES = ["price", "breadth", "calmer", "long_up"]


def seal():
    old.verify()
    OUT.mkdir(exist_ok=True, parents=True)
    spec = old.DOC / "manifest.json"
    hashes = json.loads(spec.read_bytes())["hashes"]
    inputs = [
        old.OUT / "allocation.json",
        old.DOC / "regimes.csv",
        old.DOC / "proposals.csv",
        old.DOC / "accounts.csv",
        old.OUT / "equity.csv",
    ]
    for path in inputs:
        if e.digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"Different E44 source {path}")
    e.freeze(
        OUT / "protocol.json",
        [DOC / "protocole.md", Path("scripts/research/us_e45_rebond.py"), spec, *inputs, SPY, MARKET, e.LABELS],
    )


def scores(c):
    ok = c[c.long_probability.notna() & c.long_auc.ge(0.5)]
    if (
        ok.duplicated(["date", "symbol"]).any()
        or not ok.cal_end.lt(ok.date).all()
        or not ok.long_probability.between(0, 1).all()
    ):
        raise ValueError("Invalid candidate")
    top = ok.sort_values(["date", "long_probability", "symbol"], ascending=[True, False, True]).groupby("date").head(10)
    if not top.groupby("date").size().eq(10).all():
        raise ValueError("Incomplete top ten")
    return top.groupby("date").long_probability.mean()


def signals(x):
    z = x.copy()
    if not z.index.is_unique or not z.index.is_monotonic_increasing or not z.state.isin([0, 1, 2]).all():
        raise ValueError("Invalid calendar or regime")
    z["recent_severe"] = z.state.eq(2).rolling(10).max().eq(1)
    z["eligible"] = z.state.gt(0) & z.recent_severe
    z["ret3"] = z.spy.pct_change(3, fill_method=None)
    z["rising3"] = z.rising.rolling(3).mean()
    z["advance3"] = z.above20.diff(3)
    z["change_vol"] = z.vol5.diff(3)
    z["score3"] = z.score.rolling(3).mean()
    z["score10"] = z.score.rolling(10).mean()
    z["price"] = z.ret3.gt(0)
    z["breadth"] = z.rising3.gt(0.5) & z.advance3.gt(0)
    z["calmer"] = z.change_vol.lt(0) | z.vol5.lt(z.vol20)
    z["long_up"] = z.score3.gt(z.score10)
    z["confirmations"] = z[VOTES[1:]].sum(axis=1)
    z["price_only"] = z.eligible & z.price
    z["E45"] = z.price_only & z.confirmations.ge(2)
    z["strict"] = z.price_only & z.confirmations.eq(3)
    z["no_score"] = z.price_only & z.breadth & z.calmer
    confirm = pd.concat([z.rising.gt(0.5), z.daily.abs().diff().lt(0), z.score.diff().gt(0)], axis=1).sum(axis=1)
    z["day"] = z.eligible & z.daily.gt(0) & confirm.ge(2)
    return z


def daily():
    # Warm up on the E44 source series before the first simulated proposal.
    prev = pd.read_csv(old.DOC / "regimes.csv", index_col="date", parse_dates=True, float_precision="round_trip")
    bars = pd.read_parquet(SPY).set_index("date").sort_index().loc["2020":]
    spy = bars.close.where(bars.is_filled.eq(0))
    market = pd.read_csv(MARKET, index_col="date", parse_dates=True)
    c = pd.read_parquet(e.LABELS, columns=["date", "symbol", "cal_end", "long_probability", "long_auc"])
    score = scores(c)
    if not score.index.equals(market.index):
        raise ValueError("Calendar mismatch")
    picks = pd.read_parquet(e.LABELS, columns=["date", "net", "available", "large"], filters=[("selected", "==", True)])
    x = classify(indicators(spy, market, picks).loc["2022" : prev.index[-1]])
    x["score"] = score
    z = signals(x).loc[prev.index[0] :]
    pd.testing.assert_series_equal(z.state, prev.state)
    cols = [
        "state",
        "spy",
        "daily",
        "above20",
        "rising",
        "vol5",
        "vol20",
        "score",
        "score3",
        "score10",
        "advance3",
        "ret3",
        "rising3",
        "change_vol",
    ]
    if not np.isfinite(z[cols].to_numpy()).all():
        raise ValueError("Incomplete indicators")
    return z[cols + ["eligible", "recent_severe", *VOTES, "confirmations", *RULES]]


def attach(z, d):
    x = z.join(d[["eligible", *RULES]], on="date", validate="m:1")
    if x.isna().any().any() or (x.E44 > x.E43).any():
        raise ValueError("Invalid recovery proposal")
    for arm in RULES:
        x["restore_" + arm] = x[arm]
        x[arm] = x.E44.where(~x[arm], x.E43)
    return x


def main():
    seal()
    d = daily()
    z = attach(pd.read_csv(old.DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip"), d)
    d.to_csv(DOC / "signals.csv", index_label="date")
    z.to_csv(DOC / "proposals.csv", index=False)
    print(d.groupby(d.index.year)[["eligible", *RULES]].sum())
    print(z[z.E45.gt(z.E44)].groupby([z.date.dt.year, "state"]).size())


if __name__ == "__main__":
    main()
