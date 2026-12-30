"""Replay the frozen E42 decisions and E41 fixed sizes over identical dates."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e42_risque import ARMS, DOC, KEY, OUT, START, e41, freeze, seal

FIXED = [*e41.ARMS, "low10_50"]
ALL = ["B29", *ARMS, *FIXED]


def verify():
    seal()
    freeze(
        OUT / "replay.json",
        [
            OUT / "protocol.json",
            DOC / "training.csv",
            DOC / "choices.csv",
            OUT / "panel.parquet",
            Path("scripts/research/us_e42_replay.py"),
            Path("scripts/research/us_e41_review.py"),
        ],
    )


def allocate(guides, z, factors):
    if len(z) != len(factors) or not np.isfinite(factors).all() or np.min(factors) < 0 or np.max(factors) > 1:
        raise ValueError("Invalid sizing")
    result = [{} for _ in guides]
    for i, s, f in zip(z.i, z.symbol, factors, strict=True):
        if f > 0:
            result[i][s] = guides[i][s] * f
    return result


def permute(z, rng):
    factors = z.E42.to_numpy().copy()
    for positions in z.groupby("quarter").indices.values():
        factors[positions] = rng.permutation(factors[positions])
    return factors


def comparison_start(ref, state, guides):
    """Advance B29 to the first evaluated decision close, without resetting its holdings."""
    days, _, _, initial = state
    cut = ref.index.searchsorted(START)
    books = {bp: e41.engine.fork(b) for bp, b in initial.items()}
    for d, g in zip(days[:cut], guides[:cut], strict=True):
        for b in books.values():
            e41.engine.advance(b, d, g)
    for bp, b in books.items():
        np.testing.assert_allclose(b.nav, ref[f"B29_{bp}"].iloc[cut], atol=1e-6, rtol=0)
    return cut, books


def attach(proposals, choices, cut):
    z = proposals[proposals.i.ge(cut)].copy()
    z["i"] -= cut
    z = z.merge(choices, on=KEY, how="left", validate="1:1", sort=False)
    if z[ARMS + ["quarter"]].isna().any().any() or not z.i.is_monotonic_increasing:
        raise ValueError("Missing or reordered proposals")
    z["B29"] = 1.0
    for arm in FIXED:
        rule, size = arm.rsplit("_", 1)
        z[arm] = np.where(z[rule], int(size) / 100, 1.0)
    return z


def main():
    verify()
    ref, _, state, guides, proposals = e41.load()
    pd.testing.assert_frame_equal(proposals, pd.read_csv(e41.DOC / "proposals.csv", float_precision="round_trip"))
    cut, books = comparison_start(ref, state, guides)
    winter, _, _, fresh = e41.winter_start(state, ref)
    ref = ref.iloc[cut:]
    days, guides = state[0][cut:], guides[cut:]
    interval = slice(ref.index.get_loc(e41.HIGH), ref.index.get_loc(e41.LOW))
    choices = pd.read_csv(DOC / "choices.csv", float_precision="round_trip")
    z = attach(proposals, choices, cut)
    z.to_csv(DOC / "proposals.csv", index=False)
    freeze(OUT / "allocation.json", [OUT / "replay.json", DOC / "proposals.csv"])
    runs, paths, orders = [], {}, []
    for arm in ALL:
        weights = allocate(guides, z, z[arm].to_numpy())
        allowed = {(str(d.day), s) for d, g in zip(days, weights, strict=True) for s in g}
        for bp, b in books.items():
            r, nav, events = e41.account(days, weights, b, bp, arm)
            w, series, _ = e41.account(winter, weights[interval], fresh[bp], bp, arm)
            curve = pd.Series(np.r_[b.nav, nav], index=ref.index)
            if arm == "B29":
                np.testing.assert_allclose(curve, ref[f"B29_{bp}"], atol=1e-6, rtol=0)
                np.testing.assert_allclose(
                    np.r_[fresh[bp].nav, series], curve.loc[e41.HIGH : e41.LOW], atol=1e-6, rtol=0
                )
            if any((o["day"], o["symbol"]) not in allowed for o in events if o["reason"] == "OPEN"):
                raise ValueError("Unplanned replacement")
            r.update(
                stress=curve[e41.LOW] / curve[e41.HIGH] - 1,
                same_start=w["ret"],
                average_size=z[arm].mean(),
                adjusted=int(z[arm].lt(1).sum()),
            )
            runs.append(r)
            orders.append(pd.DataFrame(events).assign(arm=arm, bp=bp))
            paths[f"{arm}_{bp}"] = curve
    pd.DataFrame(paths).to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    runs = pd.DataFrame(runs)
    runs.to_csv(DOC / "accounts.csv", index=False)
    print(
        runs.query("bp==8")
        .iloc[:11][["arm", "end", "intraday_dd", "same_start", "large", "adjusted"]]
        .round(5)
        .to_string(index=False),
        flush=True,
    )
    rows = []
    rng = np.random.default_rng(42042)
    for trial in range(99):
        weights = allocate(guides, z, permute(z, rng))
        for bp, b in books.items():
            r, _, _ = e41.account(days, weights, b, bp, "random")
            rows.append([trial, bp, r["end"], r["intraday_dd"], r["large"], r["exposure"]])
    pd.DataFrame(rows, columns=["trial", "bp", "end", "dd", "large", "exposure"]).to_csv(
        DOC / "random.csv", index=False
    )


if __name__ == "__main__":
    main()
