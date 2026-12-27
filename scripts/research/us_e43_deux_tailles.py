"""E43. Freeze chronological E42 signals with only the upper sizing threshold retained."""

import json
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e42_risque as e
from scripts.research.us_e42_replay import verify

DOC = Path("doc/backtesting/us_e43_deux_tailles_20261227")
OUT = Path("artifacts/research/us_e43_deux_tailles/20261227-v1")
EARLY = pd.Timestamp("2022-04-01")
ARMS = ("B29", "E42", "E43")
FEES = (8, 18)


def seal():
    verify()
    e.freeze(e.OUT / "allocation.json", [e.OUT / "replay.json", e.DOC / "proposals.csv"])
    OUT.mkdir(exist_ok=True, parents=True)
    source = e.DOC / "manifest.json"
    files = {Path(s): sha for s, sha in json.loads(source.read_bytes())["hashes"].items()}
    for f, sha in files.items():
        if e.digest(f) != sha:
            raise ValueError(f"Different E42 input {f}")
    e.freeze(
        OUT / "protocol.json", [DOC / "protocole.md", Path("scripts/research/us_e43_deux_tailles.py"), source, *files]
    )


def simplify(factors):
    if not factors.isin([0.5, 0.75, 1.0]).all():
        raise ValueError("Invalid E42 fraction")
    return factors.where(factors.eq(0.5), 1.0)


def predict(p, period):
    train, test = e.split(p, period)
    (loss, loss_test), (large, large_test) = e.fit(train, test, e.FULL)
    z = test[e.KEY].copy()
    z["quarter"] = str(period)
    z["risk"] = loss_test - 2 * large_test
    z["E42"], lo, hi = e.sizes(z.risk, loss - 2 * large)
    z["E43"] = simplify(z.E42)
    log = [str(period), len(train), train.symbol.nunique(), train.available.max(), test.date.min(), len(test), lo, hi]
    return z, log


def decisions(p):
    logs, rows = [], []
    with threadpool_limits(limits=1):
        for period in pd.period_range(EARLY, p.date.max(), freq="Q"):
            z, log = predict(p, period)
            logs.append(log)
            rows.append(z)
    x = pd.concat(rows, ignore_index=True)
    frozen = pd.read_csv(e.DOC / "choices.csv", parse_dates=["date"], float_precision="round_trip")
    check = x.loc[x.date.ge(e.START), [*e.KEY, "quarter", "risk", "E42"]].reset_index(drop=True)
    pd.testing.assert_frame_equal(check, frozen[check.columns], atol=1e-12, rtol=0)
    log = pd.DataFrame(logs, columns=["quarter", "training", "symbols", "mature", "first", "predictions", "q75", "q90"])
    return x, log


def attach(proposals, x):
    z = proposals.loc[proposals.date.ge(str(EARLY.date())), ["i", "date", "entry", "symbol", "weight"]].copy()
    x = x.copy()
    x["date"] = x.date.dt.strftime("%Y-%m-%d")
    z = z.merge(x, on=e.KEY, how="left", validate="1:1")
    if z.isna().any().any() or not z.i.is_monotonic_increasing or not z.date.lt(z.entry).all():
        raise ValueError("Missing or reordered forecasts")
    z["B29"] = 1.0
    old = pd.read_csv(e.DOC / "proposals.csv", float_precision="round_trip")
    cols = ["date", "entry", "symbol", "weight", "E42", "quarter"]
    pd.testing.assert_frame_equal(
        z.loc[z.date.ge(str(e.START.date())), cols].reset_index(drop=True), old[cols], check_exact=True
    )
    return z


def main():
    seal()
    x, log = decisions(pd.read_parquet(e.OUT / "panel.parquet"))
    z = attach(pd.read_csv(e.e41.DOC / "proposals.csv", float_precision="round_trip"), x)
    x.to_csv(DOC / "choices.csv", index=False)
    z.to_csv(DOC / "proposals.csv", index=False)
    log.to_csv(DOC / "training.csv", index=False)
    print(z.groupby([z.date.str[:4], "E42"]).size().unstack())


if __name__ == "__main__":
    main()
