"""Run E79's isolated five-slot simulations with the expanded E80 market."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e61_scores as scores
from scripts.research import us_e79_replay as engine
from scripts.research.us_e80_train import ARMS, DOC, OUT, p, prior, src


def provenance():
    data = json.loads((OUT / "train.json").read_bytes())
    for name, value in data.items():
        if p.digest(Path(name)) != value:
            raise ValueError(name)
    files = [
        Path("scripts/research") / ("us_" + s + ".py")
        for s in (
            "e80_prices",
            "e80_replay",
            "e79_replay",
            "e61_inputs",
            "e61_scores",
            "e61_replay",
            "e62_replay",
            "e52_inputs",
            "e52_replay",
        )
    ]
    files += [
        OUT / name
        for name in ("bars.parquet", "tape.npz", "quality.csv", "actions.parquet", "features.parquet", "train.json")
    ]
    files += [OUT / f"{a}.parquet" for a in ARMS] + [DOC / "scores.csv", prior.e62.SIP]
    return {f.as_posix(): p.digest(f) for f in files}


def score():
    copyfile(src.OUT / "features.parquet", OUT / "features.parquet")
    with threadpool_limits(limits=1), patch.multiple(scores, DOC=DOC, OUT=OUT, ARMS=ARMS, check=prior.verify_scores):
        scores.score()
    prior.verify_scores(pd.read_parquet(OUT / "F.parquet"), "F")


def with_missing_opens(build, market, arm, first, last):
    """Keep the original evening slate. An unavailable open cannot fill an order."""
    missing = []
    try:
        for (day, symbol), method in market.quality.items():
            if method != "MISSING" or not str(first.date()) < day <= str(last.date()):
                continue
            i = market.dates.get_loc(pd.Timestamp(day))
            tape = market.t[day]
            if symbol in tape or np.isfinite(market.prices.open[i, market.prices.cols[symbol]]):
                raise ValueError("Inconsistent missing open")
            # E52 requires a key during assembly. Remove it before any settlement.
            tape[symbol] = np.full_like(next(iter(tape.values())), np.nan, dtype=float)
            missing.append((tape, symbol))
        days = build(market, arm, first, last)
    finally:
        for tape, symbol in missing:
            del tape[symbol]
    for day in days:
        for symbol in set(day.slate.symbol) - day.tape.keys():
            if np.isfinite(day.inputs[2][symbol]):
                raise ValueError("Missing quote marked executable")
    return days


def run(arm, omit):
    from functools import partial

    replay = engine.e62.replay.e52
    with (
        patch.object(engine, "OUT", OUT),
        patch.object(engine.e62, "OUT", OUT),
        patch.object(replay, "days_for", partial(with_missing_opens, replay.days_for)),
    ):
        return engine.job(arm, omit)


def main():
    score()
    hashes = provenance()
    omit = run("A", {})
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(run, ARMS[1:], [omit] * (len(ARMS) - 1)))
    (OUT / "replay.json").write_text(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    main()
