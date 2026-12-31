"""Attribute the change from E53 historical fills to E54 frozen proposals."""

import numpy as np
import pandas as pd

from scripts.research.us_e50_replay import guide
from scripts.research.us_e53_replay import DOC as OLD
from scripts.research.us_e54_consensus import DOC, E52, TOTAL, days_for, e53, intervals, market, simulate


def main():
    m = market()
    windows = intervals(pd.read_csv(E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    changes = pd.read_csv(DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    output = []
    for arm in ("E49", "hybrid"):
        patches = {
            day: g.set_index("symbol").adjusted.to_dict()
            for day, g in changes[changes.arm == arm].groupby("trade_date")
        }
        for period in ("continuous", "reference", "fresh"):
            start, end = windows[period]
            for offset in e53.OFFSETS:
                days = days_for(m, arm, m.dates[m.dates.get_loc(start) + offset], end)
                for variant in ["original", "guard", "seed"]:
                    if variant == "guard":
                        for d in days:
                            if d.signal in patches:
                                slate = d.slate.copy()
                                slate["p2_score"] = slate.symbol.map(patches[d.signal])
                                d.slate = slate.dropna(subset=["p2_score"])
                                d.lookup = {r.symbol: r for r in d.slate.itertuples()}
                    if variant == "seed":
                        d = days[0]
                        d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
                    if variant != "seed":
                        proposals = guide(days)
                    for mode in ("four", "single") if offset == 0 else ("four",):
                        bars, _ = simulate(days, proposals, TOTAL if mode == "single" else TOTAL / 4, 8)
                        output.append((arm, period, mode, variant, bars[-1, 0]))
    keys = ["arm", "period", "mode"]
    bridge = pd.DataFrame(output, columns=[*keys, "variant", "end"]).pivot_table(
        index=keys, columns="variant", values="end", aggfunc="sum"
    )

    def results(folder, col):
        df = pd.read_csv(folder / "runs.csv").rename(columns={col: "scenario"})
        long_runs = df[(df.bp == 8) & df.scenario.isin(["reference", "continuous", "fresh"])]
        return long_runs.rename(columns={"scenario": "period"}).set_index(keys).end.reindex(bridge.index)

    np.testing.assert_allclose(bridge.original, results(OLD, "window"), rtol=0, atol=1.0e-6)
    bridge["frozen"] = results(DOC, "period")
    bridge.to_csv(DOC / "bridge.csv")
    print(bridge.round(0).to_string())


if __name__ == "__main__":
    main()
