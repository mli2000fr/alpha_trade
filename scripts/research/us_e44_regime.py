"""Close-time E44 market states and previously frozen E42/E43 proposals."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e43_replay as prior
from scripts.research.us_e43_deux_tailles import EARLY, e

DOC = Path("doc/backtesting/us_e44_regime_20261227")
ROOT = Path("artifacts/research")
OUT = ROOT / "us_e44_regime/20261227-v1"
MARKET = ROOT / "us_e12_regimes/20261223-v1/features.csv"
SPY = ROOT / "us_e9_hierarchy/20261223-v1/benchmark.parquet"
VOTES = ["trend", "volatility", "participation", "long"]
NAMES = ["favorable", "degrade", "tres_degrade"]
CONTROLS = ["switch", "stress_only", "snapshot"]
ARMS = [*prior.ARMS, "E44", *CONTROLS]


def seal():
    prior.verify()
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = [DOC / "protocole.md", Path("scripts/research/us_e44_regime.py")]
    for manifest, files in [
        (
            prior.DOC / "manifest.json",
            [
                prior.DOC / "proposals.csv",
                prior.DOC / "accounts.csv",
                prior.OUT / "equity.csv",
                prior.OUT / "allocation.json",
            ],
        ),
        (DOC.parent / "us_e12_regimes_20261223/manifest.json", [MARKET]),
        (MARKET.parent / "protocol.json", [SPY]),
    ]:
        expected = json.loads(manifest.read_bytes())["hashes"]
        for f in files:
            if e.digest(f) != expected[f.as_posix()]:
                raise ValueError(f"Different source {f}")
        inputs.extend([manifest, *files])
    e.freeze(OUT / "protocol.json", inputs)


def classify(data):
    x = data.copy()
    groups = {
        "trend": ["gap5", "gap20", "gap60"],
        "volatility": ["vol5", "vol10", "vol20"],
        "participation": ["above20", "above50", "rising5"],
        "long": ["net_5", "net_20", "net_60"],
    }
    for name, cols in groups.items():
        block = x[cols]
        if name != "long" and not np.isfinite(block.to_numpy()).all():
            raise ValueError(f"Incomplete {name}")
        flags = block.gt(0.20) if name == "volatility" else block.lt(0.5 if name == "participation" else 0.0)
        x[name] = flags.sum(axis=1).ge(2)
    x["alerts"] = x[VOTES].sum(axis=1)
    x["state"] = np.select([x.alerts.ge(3), x.alerts.eq(2)], [2, 1], default=0)
    x["regime"] = np.take(NAMES, x.state)
    short = pd.concat(
        [x.daily.lt(0), x.daily.abs().gt(0.2 / np.sqrt(252)), x.rising.lt(0.5), x.last_net.lt(0)], axis=1
    ).sum(axis=1)
    x["instant"] = np.select([short.ge(3), short.eq(2)], [2, 1], default=0)
    return x


def indicators(spy, market, selections):
    if not spy.index.is_unique or not spy.index.is_monotonic_increasing or not spy.gt(0).all():
        raise ValueError("Invalid benchmark")
    if not market.index.equals(spy.loc[market.index[0] : market.index[-1]].index):
        raise ValueError("Inconsistent market dates")
    x = pd.DataFrame({"spy": spy, "daily": spy.pct_change(fill_method=None)})
    for n in (5, 20, 60):
        x[f"gap{n}"] = spy / spy.rolling(n).mean() - 1
    for n in (5, 10, 20):
        x[f"vol{n}"] = x.daily.rolling(n).std() * np.sqrt(252)
    x = x.join(market[["above20", "above50", "rising"]])
    x["rising5"] = x.rising.rolling(5).mean()
    matured = e.matured(selections, spy.index)
    x = x.join(matured[["net_5", "net_20", "net_60"]])
    x["last_net"] = selections.groupby("available").net.mean().reindex(spy.index).shift()
    return x


def daily():
    b = pd.read_parquet(SPY).set_index("date", verify_integrity=True).sort_index().loc["2020":]
    spy = b.close.where(b.is_filled.eq(0))
    market = pd.read_csv(
        MARKET, index_col="date", parse_dates=True, usecols=["date", "above20", "above50", "rising", "vol20", "spy20"]
    )
    p = pd.read_parquet(e.LABELS, columns=["date", "available", "net", "large"], filters=[("selected", "==", True)])
    x = indicators(spy, market, p)
    dates = pd.DatetimeIndex(pd.read_csv(e.REF, usecols=["date"], parse_dates=["date"]).date)
    if not x.loc[EARLY:].index.equals(dates[dates >= EARLY]):
        raise ValueError("Different execution calendar")
    x = x.loc[EARLY:].iloc[:-1]
    np.testing.assert_allclose(x.vol20, market.loc[x.index, "vol20"] * np.sqrt(252), atol=1e-12)
    np.testing.assert_allclose(
        spy.pct_change(20, fill_method=None).loc[x.index], market.loc[x.index, "spy20"], atol=1e-12
    )
    known = pd.read_parquet(e.OUT / "panel.parquet", columns=["date", "net_5", "net_20", "net_60"])
    known = known[known.date.ge(EARLY)].groupby("date").first()
    np.testing.assert_allclose(x.loc[known.index, known.columns], known, atol=1e-12, equal_nan=True)
    return classify(x)


def factor(z, state):
    if len(z) != len(state) or not np.isin(state, [0, 1, 2]).all():
        raise ValueError("Invalid states")
    return np.where(state == 0, z.E43, np.where(state == 1, z.E42, 0.75 * z.E42))


def attach(z, x):
    z = z.join(x[["regime", "state", "instant", "alerts"]], on="date", validate="m:1")
    z["E44"] = factor(z, z.state)
    z["switch"] = factor(z, z.state.clip(upper=1))
    z["stress_only"] = factor(z, z.state.clip(lower=1))
    z["snapshot"] = factor(z, z.instant)
    if not z[ARMS].isin([0.375, 0.5, 0.5625, 0.75, 1.0]).all().all():
        raise ValueError("Unexpected sizes")
    return z


def main():
    seal()
    x = daily()
    z = attach(pd.read_csv(prior.DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip"), x)
    x.to_csv(DOC / "regimes.csv", index_label="date")
    z.to_csv(DOC / "proposals.csv", index=False)
    print(x.groupby(x.index.year).regime.value_counts().unstack())
    print(pd.crosstab(z.loc[z.date.ge(e.START), "regime"], z.E44))


if __name__ == "__main__":
    main()
