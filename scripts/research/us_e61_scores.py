"""Rebuild P2 for each eligible slate. Preserve all candidates for P4 history."""

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e61_inputs import DOC, KEY, OUT, ROOT, base, src
from scripts.research.us_e61_selection import ARMS


def valid(prices, day, s):
    i = prices.dates.get_loc(day) + 1
    v = prices.ret[i - 60 : i, prices.cols[s]]
    return len(v) == 60 and np.isfinite(v).all() and np.max(np.abs(v)) <= 0.45


def check(s):
    reference = pd.read_parquet(src.OUT / "E49.parquet")
    reference = reference[reference.trade_date.le(s.trade_date.max())].set_index(KEY).sort_index()
    changes = pd.read_csv(base.DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    changes = changes[changes.arm.eq("E49")].set_index(KEY)
    reference.loc[changes.index, "p2_score"] = changes.adjusted
    actual = s.set_index(KEY).sort_index()
    pd.testing.assert_index_equal(reference.index, actual.index)
    for k in ("ev", "rank", "p2_score", "long_probability"):
        np.testing.assert_allclose(reference[k], actual[k], rtol=0, atol=1e-10)


def score():
    data = pd.read_csv(DOC / "selections.csv", parse_dates=["trade_date"], float_precision="round_trip")
    f = pd.read_parquet(OUT / "features.parquet")
    bars = pd.read_parquet(OUT / "bars.parquet")
    dates = pd.DatetimeIndex([s.session_date for s in src.grid()])
    prices, _ = src.price_panel(bars, dates, sorted(bars.symbol.unique()))
    f = f.merge(data[KEY].drop_duplicates(), on=KEY, validate="1:1")
    f["allowed"] = [valid(prices, t.trade_date, t.symbol) for t in f.itertuples()]
    parts = []
    for arm in ARMS:
        slate = data[data.arm.eq(arm)][KEY + ["new"]]
        x = slate.merge(f, on=KEY, validate="1:1")
        if len(x) != len(slate):
            raise ValueError("Missing EV scores")
        x = x.sort_values(["trade_date", "ev", "oracle_rank", "symbol"], ascending=[True, False, True, True])
        x["rank"] = x.groupby("trade_date").cumcount() + 1
        allowed = x[x.allowed]
        scores = src.prior.p2_predictions.score(ROOT, allowed)
        keep = [
            *KEY,
            "new",
            "allowed",
            "rank",
            "long_probability",
            "oracle_rank",
            "fold_start",
            "long_model_sha256",
            "ev",
        ]
        s = x[keep].merge(scores[KEY + ["p2_score", "p2_sha256"]], how="left", on=KEY, validate="1:1")
        if not s.p2_score.notna().equals(s.allowed):
            raise ValueError("P2 mismatch")
        if arm == "A":
            check(s)
        s.to_parquet(OUT / f"{arm}.parquet", index=False)
        parts.append(s.assign(arm=arm))
        print(arm, len(s), len(allowed), flush=True)
    pd.concat(parts).to_csv(DOC / "scores.csv", index=False)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        score()
