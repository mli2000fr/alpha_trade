"""E84. Warm up the E83 pilots without seeding the investor's account."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from functools import partial
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e83_replay as e
from scripts.research.us_e83_diagnostic import reconstruct

DOC = Path("doc/backtesting/us_e84_preparation_20261229")
WARM = {"A": 0, "B": 20, "C": 60, "D": 120}
COMMON = tuple(range(120, 159))
EARLY = e.engine.STARTS
LAUNCHES = sorted(set(COMMON) | set(EARLY) | {114})
FILES = (*e.engine.FILES, "weights", "sleeves")


def horizon(start):
    if start not in LAUNCHES:
        raise ValueError("Invalid launch")
    return 198 - start if start in (114, 120) else 40


def reset_pilots(raw, start, warm):
    if warm not in WARM.values() or warm > start:
        raise ValueError("Insufficient pilot history")
    paths = []
    guides = []
    for arm in e.SOLO:
        path = e.e62.replay.reset(raw[arm][start - warm : start + horizon(start)])
        paths.append(path)
        with e.e82.documented_move() if arm == "R85" else nullcontext():
            guides.append(e.engine.proposals(path))
    return paths, guides


def continue_cuk(market, raw):
    """OCC 58919. Preserve the lot key for pre-conversion CUK holdings only."""
    p = market.prices
    src, dst = p.cols["CCL"], p.cols["CUK"]
    first = p.dates.get_loc(pd.Timestamp("2026-05-07"))
    last = p.dates.get_loc(pd.Timestamp("2026-05-19"))
    if any("CUK" in day.lookup for path in raw.values() for day in path if day.i >= first):
        raise ValueError("New CUK candidate after conversion")
    for i in range(first, last + 1):
        date = str(p.dates[i].date())
        if (
            market.quality[date, "CCL"] != "FULL"
            or p.split[i, src] != 1
            or any(s in ("CCL", "CUK") for s, *_ in market.div[p.dates[i].date()])
        ):
            raise ValueError("Unqualified CCL continuation")
        for field in (p.open, p.low, p.close, p.split):
            field[i, dst] = field[i, src]
        p.ret[i, dst] = p.close[i, dst] / p.close[i - 1, dst] - 1
        market.t[date]["CUK"] = market.t[date]["CCL"]


def inputs():
    replay = e.e62.replay
    with (
        patch.multiple(e.e62, OUT=e.e82.OUT, DOC=e.e82.OUT),
        patch.object(replay, "OUT", e.e82.OUT),
        patch.object(replay.e52, "days_for", partial(e.e82.runner.with_missing_opens, replay.e52.days_for)),
    ):
        market, dates, cut = e.e62.market()
        if cut != 114 or len(dates) != 199:
            raise ValueError("Calendar changed")
        e.e82.verified_zd(market.prices)
        raw = {a: replay.prepare(market, a, dates)[0] for a in (*e.SOLO, *e.REF.values())}
        continue_cuk(market, raw)
        return market, raw


def prepare(paths, guides, start, arm, bp, storage):
    temp = {k: [] for k in (*e.engine.FILES, "voices", "sleeves")}
    warm = WARM[arm]
    _, pool = e.split(paths, guides, bp, "pilot", start, temp)
    nav = pd.DataFrame(temp["sleeves"])[list(e.SOLO)]
    actual = [row for row in temp["voices"] if row["arm"] == "D"]
    weights = pd.DataFrame(actual)[list(e.SOLO)].values
    np.testing.assert_allclose(weights, reconstruct(nav)["D"], atol=1e-12, rtol=0)
    for i, (row, sleeve) in enumerate(zip(actual, temp["sleeves"], strict=True)):
        if row["observations"] != i or row["signal"] >= row["entry"] or (i and row["signal"] != actual[i - 1]["entry"]):
            raise ValueError("Pilot timeline")
        storage["sleeves"].append(dict(sleeve, arm=arm, warm=warm, relative=i - warm))
        if i >= warm:
            storage["weights"].append(dict(row, arm=arm, warm=warm))
    return pool["D"][warm:], weights[warm:]


def simulate(start, raw):
    storage = {f: [] for f in FILES}
    stop = start + horizon(start)
    period = "launch"
    for ref, arm in e.REF.items():
        path = e.e62.replay.reset(raw[arm][start:stop])
        plan = e.engine.proposals(path)
        for bp in e.engine.FEES:
            e.engine.simulate(path, plan, ref, bp, period, start, storage)
    # The execution clock and SPY reference always start at the actual launch.
    cold, guides = reset_pilots(raw, start, 0)
    joined = [e.merged(group) for group in zip(*cold, strict=True)]
    proposals = list(zip(*guides, strict=True))
    for arm, warm in WARM.items():
        if warm > start:
            continue
        paths, plans = reset_pilots(raw, start, warm) if warm else (cold, guides)
        if [d.day for d in paths[0][warm:]] != [d.day for d in joined]:
            raise ValueError("Unpaired launches")
        for bp in e.engine.FEES:
            targets, weights = prepare(paths, plans, start, arm, bp, storage)
            e.engine.simulate(joined, targets, arm, bp, period, start, storage)
            if warm:
                hybrid = [e.combine(p, v) for p, v in zip(proposals, weights, strict=True)]
                e.engine.simulate(joined, hybrid, "votes_" + arm, bp, period, start, storage)
    return storage


def batch(starts):
    with threadpool_limits(limits=1):
        m, raw = inputs()
        data = {f: [] for f in FILES}
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for start in starts:
                part = simulate(start, raw)
                for k, rows in part.items():
                    data[k].extend(rows)
                print("Launch", start, flush=True)
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
        return data


def verify(daily):
    archive = pd.read_csv(e.DOC / "daily.csv")
    mask = archive.period.isin(["window", "fresh"]) & archive.arm.isin(["D", *e.REF])
    expected = archive[mask].replace({"arm": {"D": "A"}})
    index = ["offset", "bp", "arm", "date"]
    cols = ["prior", "nav", "high", "low", "cash", "buys", "fees", "held", "intraday", "exposed"]

    def ordered(df):
        return df.fillna({"held": ""}).set_index(index, verify_integrity=True).sort_index()[cols]

    actual = daily[daily.offset.isin([114, *EARLY]) & daily.arm.isin(["A", *e.REF])]
    pd.testing.assert_frame_equal(ordered(actual), ordered(expected), atol=1e-6, rtol=0)
    return len(expected)


def main():
    sources = [
        e.DOC / "manifest.json",
        e.e82.DOC / "manifest.json",
        Path("scripts/research/us_e84_replay.py"),
        DOC / "protocole.md",
    ]
    for manifest in sources[:2]:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    data = {f: [] for f in FILES}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for batch_data in pool.map(batch, [LAUNCHES[i::4][::-1] for i in range(4)]):
            for k, rows in batch_data.items():
                data[k].extend(rows)
    matched = verify(pd.DataFrame(data["daily"]))
    for key, rows in data.items():
        path = DOC / f"{key}.csv"
        pd.DataFrame(rows).sort_values(["offset", "bp", "arm"], kind="stable").to_csv(path, index=False)
        sources.append(path)
    meta = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in sources}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
