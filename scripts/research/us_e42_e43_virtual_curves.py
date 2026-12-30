"""Build the common historical comparison and the initial mature training set for E42/E43."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e43_replay as prior
from scripts.research.us_e42_risque import DOC as RESEARCH
from scripts.research.us_e42_risque import FULL, KEY, OUT, START, digest, e41

DOC = Path("doc/backtesting/us_e42_e43_virtuel_20261227")
TRAIN = Path("service/q051_paper/models/e42/history.csv.gz")


def main():
    prior.verify()
    source = OUT / "panel.parquet"
    if digest(source) != json.loads((RESEARCH / "manifest.json").read_bytes())["hashes"][source.as_posix()]:
        raise ValueError("Different training set")
    p = pd.read_parquet(source, columns=[*KEY, "available", "net", "large", *FULL])
    train = p.loc[p.net.notna() & p.available.notna()]
    if (
        not train.date.lt(train.available).all()
        or train.duplicated(KEY).any()
        or not train.large.eq(train.net.ge(0.15)).all()
    ):
        raise ValueError("Invalid training set")
    TRAIN.parent.mkdir(parents=True, exist_ok=True)
    raw = train.to_csv(index=False, lineterminator="\n").encode()
    TRAIN.write_bytes(gzip.compress(raw, mtime=0))
    print("history", len(train), train.available.max(), hashlib.sha256(raw).hexdigest(), flush=True)
    engine = e41.engine
    old = pd.read_csv(DOC.parent / "us_e28_virtuel_20261226/backtest.csv", index_col=0, parse_dates=True)
    ref = pd.read_csv(prior.OUT / "equity.csv", index_col=0, parse_dates=True).loc[START:]
    z = pd.read_csv(prior.DOC / "proposals.csv", float_precision="round_trip")
    z = z[z.date.ge(str(START.date()))].copy()
    schedule = engine.load()
    cut = len(schedule) - len(ref) + 1
    if not old.index.equals(pd.to_datetime([str(day.day) for day in schedule])) or not old.index[cut - 1 :].equals(
        ref.index
    ):
        raise ValueError("Calendar mismatch")
    initial = engine.Book("pilot", engine.CFG, engine.CFG.capital, 0.0008, engine.ARGS.margin_interest_annual)
    books = [engine.Book("account", engine.CFG, c, 0.0008, engine.ARGS.margin_interest_annual) for c in (4000, 100000)]
    history = []
    guides = []
    warm = []
    for i, day in enumerate(schedule):
        guide = engine.guide_day(initial, history, day, engine.ranking(day, initial)[0])
        if i < cut:
            for book in books:
                engine.advance(book, day, guide)
            warm.append(books[0].nav)
        else:
            guides.append(guide)
    z["i"] = ref.index.get_indexer(pd.to_datetime(z.date))
    if (z.i < 0).any() or prior.allocate(guides, z, z.B29.to_numpy()) != guides:
        raise ValueError("Different pilot")
    result = pd.DataFrame(index=old.index)
    for arm in prior.ARMS:
        weights = prior.allocate(guides, z, z[arm].to_numpy())
        for book in books:
            _, nav, _ = e41.account(schedule[cut:], weights, book, 8, arm)
            if book is books[0]:
                if arm == "B29":
                    np.testing.assert_allclose(np.r_[warm, nav], old.reference_8, rtol=0, atol=1e-6)
                else:
                    result[arm] = np.r_[warm, nav]
            else:
                np.testing.assert_allclose(np.r_[book.nav, nav], ref[f"main_{arm}_8"], rtol=0, atol=1e-6)
    DOC.mkdir(parents=True, exist_ok=True)
    raw = result.to_csv(lineterminator="\n").encode()
    (DOC / "backtest.csv").write_bytes(raw)
    print(result.tail(1), hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
