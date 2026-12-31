"""Separate changes in requested size from executed quantities and realized gains."""

import numpy as np
import pandas as pd

from scripts.research.us_e91_replay import ARMS, DAY

LOT = DAY + ["symbol"]
PAIRS = ("BA", "CA", "DA", "CB", "DB", "DC", "UA", "NA")


def events(requests, orders):
    opens = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    qty = opens.pivot(index=LOT, columns="arm", values="qty").add_prefix("qty_")
    pnl = orders[orders.pnl.notna()].pivot(index=LOT, columns="arm", values="pnl").add_prefix("pnl_")
    x = requests.merge(qty, on=LOT, how="left", validate="one_to_one").merge(
        pnl, on=LOT, how="left", validate="one_to_one"
    )
    x = x[x.eligible & (x.normal > x.A + 1e-12)].copy()
    keep = LOT + ["signal", "rank", "completed", "ease", "confirm", "earlier", "recent", "recent2"]
    records = []
    for arm, ref in PAIRS:
        subset = x[(x[arm] - x[ref]).abs() > 1e-12]
        row = subset[keep].copy()
        row["arm"] = arm
        row["ref"] = ref
        for col in ("qty", "pnl"):
            row[col] = subset[col + "_" + arm]
            row[col + "_ref"] = subset[col + "_" + ref]
        row["request_change"] = subset[arm] - subset[ref]
        row["shares"] = row.qty.fillna(0) - row.qty_ref.fillna(0)
        row["matched"] = row.qty.notna() & row.qty_ref.notna()
        row["gap"] = row.pnl - row.pnl_ref
        records.append(row)
    return pd.concat(records, ignore_index=True)


def activity(events):
    rows = []
    for bp in sorted(events.bp.unique()):
        for a, b in PAIRS:
            pair = events[(events.bp == bp) & (events.arm == a) & (events.ref == b)]
            for period, g in [("178", pair[pair.offset == 20]), ("rolling40", pair[pair.completed < 40])]:
                changed = g[g.shares != 0]
                rows.append(
                    {
                        "bp": bp,
                        "arm": a,
                        "ref": b,
                        "period": period,
                        "requests": len(g),
                        "executed": int((g.qty.notna() | g.qty_ref.notna()).sum()),
                        "changes": len(changed),
                        "dates": changed.entry.nunique(),
                        "launches": changed.offset.nunique(),
                        "more": int((changed.shares > 0).sum()),
                        "fewer": int((changed.shares < 0).sum()),
                        "unmatched": int((~changed.matched).sum()),
                    }
                )
    return pd.DataFrame(rows)


def contributions(events):
    records = []
    for (bp, a, b), g in events[events.offset == 20].groupby(["bp", "arm", "ref"]):
        changed = g[(g.shares != 0) & g.matched]
        paired = changed.dropna(subset=["gap"])
        # Both paired lots exit by the observation cutoff. Other changes remain in the full replay.
        records.append(
            {
                "bp": bp,
                "arm": a,
                "ref": b,
                "closed": len(paired),
                "open": len(changed) - len(paired),
                "positive": paired.gap.clip(lower=0).sum(),
                "negative": paired.gap.clip(upper=0).sum(),
                "net": paired.gap.sum(),
                "unmatched": int(((g.shares != 0) & ~g.matched).sum()),
            }
        )
    return pd.DataFrame(records)


def paired(frame):
    rows = []
    for (bp, n), g in frame[frame.arm.isin(ARMS)].groupby(["bp", "sessions"]):
        end = g.pivot(index="offset", columns="arm", values="end")
        dd = g.pivot(index="offset", columns="arm", values="dd")
        if end.isna().any().any() or dd.isna().any().any():
            raise ValueError("Incomplete pairing")
        for a, b in PAIRS:
            gap = end[a] - end[b]
            changed = gap[gap != 0]
            rows.append(
                {
                    "bp": bp,
                    "sessions": n,
                    "arm": a,
                    "ref": b,
                    "wins": int((gap > 0).sum()),
                    "ties": int((gap == 0).sum()),
                    "losses": int((gap < 0).sum()),
                    "median": gap.median(),
                    "mean": gap.mean(),
                    "median_changed": changed.median() if len(changed) else np.nan,
                    "mean_changed": changed.mean() if len(changed) else np.nan,
                    "less_dd": int((dd[a] > dd[b]).sum()),
                    "worse_dd": int((dd[a] < dd[b]).sum()),
                    "median_dd_gain": (dd[a] - dd[b]).median(),
                }
            )
    return pd.DataFrame(rows)
