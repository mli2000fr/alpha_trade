"""E66: old B29 proposals with the E59 exclusions, separate from E49."""

import numpy as np
import pandas as pd

from scripts.research import us_e41_tailles as e41
from scripts.research import us_e60_regimes as old
from scripts.research import us_e66_allocation as sizing
from scripts.research.us_e66_allocation import ARMS, DOC, OUT

E59 = old.prev.DOC
HIGH, MID, LOW = "2024-11-27", "2025-02-28", "2025-04-08"


def inputs():
    sizing.verified(E59, [E59 / "equity.csv", E59 / "proposals.csv"])
    sizing.verified(old.DOC, [old.DOC / "daily.csv", old.PANEL])
    ref = pd.read_csv(E59 / "equity.csv", index_col="date", parse_dates=True)
    schedule = e41.engine.load()
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    spy = pd.Series([d.spy for d in schedule], index=dates)
    days = schedule[1 - len(ref) :]
    if not pd.to_datetime([d.signal for d in days]).equals(ref.index[:-1]) or not dates[-len(ref) :].equals(ref.index):
        raise ValueError("Invalid B29 session pairing")
    for d in days:
        d.inputs = (d.day, d.j, d.px, d.tape, d.n, d.div)
    states = pd.read_csv(old.DOC / "daily.csv", usecols=["date", "regime"], index_col=0, parse_dates=True)
    pool = pd.read_parquet(old.PANEL, columns=["date", "symbol", "oracle_rank"])
    sizing.prepare(days, pool, states, spy)
    z = pd.read_csv(E59 / "proposals.csv", float_precision="round_trip")
    if not z.keep.equals(~z.symbol.isin(["EXPI", "SATS"])) or z.duplicated(["i", "symbol"]).any():
        raise ValueError("Invalid B29 proposals")
    guides = [{} for _ in days]
    for t in z[z.keep].itertuples():
        d = days[t.i]
        if d.signal != t.date or str(d.day) != t.entry or t.symbol not in d.names:
            raise ValueError("B29 signal mismatch")
        guides[t.i][t.symbol] = t.weight
    return ref, days, guides


def main():
    ref, days, guides = inputs()
    rows, curves, proposals, orders = [], [], [], []
    for period, start, last in (
        ("continuous", 0, len(days)),
        ("winter", ref.index.get_loc(HIGH), ref.index.get_loc(LOW)),
    ):
        for arm in ARMS:
            for bp in (8, 18):
                row, daily, decisions, events = sizing.comparison(
                    days[start:last], guides[start:last], arm, bp, historical=True, trace=True
                )
                curve = pd.Series([100000] + [d["nav"] for d in daily], index=ref.index[start : last + 1])
                if period == "continuous" and arm in ("A", "B"):
                    name = {"A": "B29", "B": "fixed75"}[arm]
                    np.testing.assert_allclose(curve, ref[f"{name}_{bp}"], atol=1e-6, rtol=0)
                row["stress"] = curve[LOW] / curve[HIGH] - 1
                row["early"] = curve[MID] / curve[HIGH] - 1
                rows.append({"period": period, **row})
                for dest, part in ((curves, daily), (proposals, decisions), (orders, events)):
                    dest.extend({**t, "period": period, "arm": arm, "bp": bp} for t in part)
                if bp == 8:
                    print(period, arm, round(row["end"]), round(100 * row["stress"], 2), flush=True)
    OUT.mkdir(exist_ok=True, parents=True)
    for name, data in (
        ("historical", rows),
        ("historical_equity", curves),
        ("historical_decisions", proposals),
        ("historical_orders", orders),
    ):
        pd.DataFrame(data).to_csv(DOC / (name + ".csv"), index=False)


if __name__ == "__main__":
    main()
