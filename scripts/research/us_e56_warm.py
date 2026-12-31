"""Sensitivity to inherited pilot history, only the virtual follower resets in June."""

import numpy as np
import pandas as pd

from scripts.research.us_e56_collective import DOC, policies, prev


def main():
    m = prev.market()
    windows = prev.intervals(pd.read_csv(prev.E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    anchor, last = windows["continuous"]
    dates = m.dates[(m.dates >= anchor) & (m.dates <= last)]
    reference = pd.read_csv(DOC / "signals.csv")
    eligibility = pd.read_csv(prev.DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    output, shifted = [], []
    for arm in ("E49", "hybrid"):
        changes = {
            day: g.set_index("symbol").adjusted.to_dict()
            for day, g in eligibility[eligibility.arm == arm].groupby("trade_date")
        }
        paths = {}
        for offset in range(25 + max(prev.e53.OFFSETS)):
            block = prev.days_for(m, arm, dates[offset], last)
            paths[offset] = prev.guides(block, changes)
            if offset == 0:
                days = block
        plans, signals = policies(days, [paths[j] for j in prev.e53.OFFSETS])
        expected = reference[(reference.arm == arm) & (reference.period == "continuous")]
        new = pd.DataFrame(signals)
        assert expected.date.tolist() == list(map(str, new.date))
        np.testing.assert_allclose(new.agreement, expected.agreement, rtol=0, atol=1.0e-10, equal_nan=True)
        for d in days:
            d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
        start = dates.get_loc(windows["fresh"][0])
        span = days[start:]
        edges = np.cumsum([0] + [d.inputs[4] for d in span])
        for k in range(25):
            trial, _ = policies(days[k:], [paths[k + j] for j in prev.e53.OFFSETS])
            for mode in ("strict", "soft", "split", "broad", "rising"):
                marks, events = prev.simulate(span, trial[mode][start - k :], prev.TOTAL, 8)
                shifted.append(
                    dict(
                        arm=arm,
                        pilot_start=days[k].day,
                        mode=mode,
                        start=span[0].day,
                        last=span[-1].day,
                        buys=sum(t["reason"] == "OPEN" for t in events),
                        **prev.metrics(marks, edges, len(span)),
                    )
                )
        print(arm, days[24].day, flush=True)
        for i in range(start, len(days) - prev.HORIZON + 1):
            lengths = {"summer": prev.HORIZON}
            if i == start:
                lengths.update(fresh=len(days) - i)
            for period, n in lengths.items():
                span = days[i : i + n]
                edges = np.cumsum([0] + [d.inputs[4] for d in span])
                for mode, plan in plans.items():
                    marks, orders = prev.simulate(span, plan[i : i + n], prev.TOTAL, 8)
                    output.append(
                        dict(
                            arm=arm,
                            period=period,
                            start=span[0].day,
                            last=span[-1].day,
                            mode=mode,
                            buys=sum(t["reason"] == "OPEN" for t in orders),
                            **prev.metrics(marks, edges, n),
                        )
                    )
    pd.DataFrame(output).to_csv(DOC / "warm.csv", index=False)
    pd.DataFrame(shifted).to_csv(DOC / "pilot_starts.csv", index=False)


if __name__ == "__main__":
    main()
