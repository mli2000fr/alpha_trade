"""Additional descriptive replays after reviewing E42, excluded from its decision."""

import pandas as pd

from scripts.research.us_e42_replay import allocate, attach, comparison_start, verify
from scripts.research.us_e42_risque import DOC, OUT, e41, freeze


def variants(z):
    for size in (0.50, 0.75):
        yield "only", str(size), z.E42.where(z.E42.eq(size), 1.0)
    for symbol in sorted(z.loc[z.E42.lt(1), "symbol"].unique()):
        yield "restore", symbol, z.E42.where(z.symbol.ne(symbol), 1.0)


def main():
    verify()
    freeze(OUT / "allocation.json", [OUT / "replay.json", DOC / "proposals.csv"])
    ref, _, state, guides, proposals = e41.load()
    cut, books = comparison_start(ref, state, guides)
    z = attach(proposals, pd.read_csv(DOC / "choices.csv", float_precision="round_trip"), cut)
    pd.testing.assert_frame_equal(z, pd.read_csv(DOC / "proposals.csv", float_precision="round_trip"))
    rows = []
    for mode, name, factors in variants(z):
        weights = allocate(guides[cut:], z, factors.to_numpy())
        for bp, b in books.items():
            r, _, _ = e41.account(state[0][cut:], weights, b, bp, mode)
            rows.append(
                [mode, name, bp, factors.lt(1).sum(), r["end"], r["end"] - ref[f"B29_{bp}"].iloc[-1], r["intraday_dd"]]
            )
    df = pd.DataFrame(rows, columns=["mode", "item", "bp", "adjusted", "end", "delta", "dd"])
    df.to_csv(DOC / "sensitivity.csv", index=False)
    print(df.groupby(["mode", "bp"]).delta.agg(["min", "max", "count"]))


if __name__ == "__main__":
    main()
