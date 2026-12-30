"""E91. Confirm pilot stabilization on each symbol before increasing the requested size."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e90_replay as prior

DOC = Path("doc/backtesting/us_e91_confirmation_20261229")
ARMS = prior.ARMS
e = prior.e
old = prior.old
KEY = prior.KEY
DAY = ["offset", "bp", "entry"]


def read(name, folder=DOC):
    return pd.read_csv(folder / f"{name}.csv", float_precision="round_trip")


def trailing(p, i, symbol):
    """The opening at index i and every later price are inaccessible to this feature."""
    if i < 5 or symbol not in p.cols:
        return np.nan, np.nan
    col = p.cols[symbol]
    closes = p.close[i - 5 : i, col]
    factors = p.split[i - 4 : i, col]
    if not np.isfinite(closes).all() or not np.isfinite(factors).all() or min(closes) <= 0 or min(factors) <= 0:
        return np.nan, np.nan
    return (closes[2] / closes[0] * factors[:2].prod() - 1, closes[4] / closes[2] * factors[2:].prod() - 1)


def allocate(r):
    active = r.weak & (r.ret1 < 0)
    ease = active & (r.previous < r.ret1)
    confirm = (r.recent > r.earlier) & (r.recent > r.recent2)
    r["eligible"] = active
    r["ease"] = ease
    r["confirm"] = confirm
    raised = r.A + (r.normal - r.A) * 0.25
    for a, mask in {
        "B": ease,
        "C": ease & confirm,
        "D": active & confirm,
        "U": ease & ~confirm,
        "N": active & ~ease & confirm,
    }.items():
        r[a] = r.A.where(~mask, raised)
    return r


def proposals(p):
    signals = read("signals", prior.DOC)[DAY + ["signal", "completed", "prior", "weak", "ret1", "recent2"]]
    signals["previous"] = signals.groupby(["offset", "bp"]).ret1.shift(fill_value=0)
    req = read("requests", prior.DOC)[DAY + ["rank", "symbol", "A", "N"]].rename(columns={"N": "normal"})
    panel = req.merge(signals, on=DAY, validate="many_to_one")
    history = []
    for row in panel[["entry", "symbol", "signal"]].drop_duplicates().itertuples():
        i = p.dates.get_loc(pd.Timestamp(row.entry))
        if i < 5 or str(p.dates[i - 1].date()) != row.signal:
            raise ValueError("Invalid signal date")
        earlier, recent = trailing(p, i, row.symbol)
        history.append(
            {
                "entry": row.entry,
                "symbol": row.symbol,
                "signal": row.signal,
                "first_close": str(p.dates[i - 5].date()),
                "middle_close": str(p.dates[i - 3].date()),
                "earlier": earlier,
                "recent": recent,
            }
        )
    features = pd.DataFrame(history)
    return signals, features, allocate(panel.merge(features, on=["entry", "symbol", "signal"], validate="many_to_one"))


def replay(m, raw, signals, req):
    data = {name: [] for name in e.engine.FILES}
    slates = {key: list(group.itertuples(index=False)) for key, group in req.sort_values("rank").groupby(DAY)}
    clock = dict(tuple(signals.groupby(["offset", "bp"])))
    crossings = set()
    with e.e62.audit_settlement(m, crossings):
        for start in old.STARTS:
            n = old.horizon(start)
            paths = [e.e62.replay.reset(raw[a][start : start + n]) for a in e.SOLO]
            days = [e.merged(x) for x in zip(*paths, strict=True)]
            for bp in e.engine.FEES:
                group = clock[start, bp]
                if list(group.entry) != [str(d.day) for d in days] or list(group.signal) != [
                    str(d.signal.date()) for d in days
                ]:
                    raise ValueError("Displaced signals")
                rows = [slates.get((start, bp, d), []) for d in group.entry]
                for a in ARMS:
                    targets = [{r.symbol: getattr(r, a) for r in group} for group in rows]
                    e.engine.simulate(days, targets, a, bp, "launch", start, data)
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return data


def verify(data):
    daily = pd.DataFrame(data["daily"])
    actual = daily[daily.arm == "A"].reset_index(drop=True)
    prev = read("daily", prior.DOC)
    expected = prev[prev.arm == "A"].reset_index(drop=True)

    def clean(df):
        return df.fillna({"previous": "", "held": ""}).set_index(KEY + ["date"], verify_integrity=True).sort_index()

    pd.testing.assert_frame_equal(clean(actual), clean(expected), atol=1e-6, rtol=0)
    return len(actual)


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e91_replay.py"),
        e.e82.OUT / "bars.parquet",
        e.e82.OUT / "actions.parquet",
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        signals, features, requests = proposals(m.prices)
        data = replay(m, raw, signals, requests)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "features": features, "requests": requests}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched, "Features", len(features))


if __name__ == "__main__":
    main()
