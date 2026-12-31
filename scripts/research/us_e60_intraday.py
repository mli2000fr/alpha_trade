"""Restricted control. Keep the archived LONG candidates and all P2/P4 mechanics."""

import json

import numpy as np
import pandas as pd

from scripts.research import us_e41_tailles as e41
from scripts.research.us_e60_regimes import DOC, FEE, MODES, OUT, PANEL, prev


def reorder(names, values, regime, arm):
    if regime == "normal" or arm == "usual" or (arm == "reverse" and regime != "inverted"):
        return names
    oracle = sorted(names, key=lambda s: values[s][0])
    if arm == "oracle":
        return oracle
    if arm == "reverse":
        return sorted(names, key=lambda s: (values[s][1], values[s][0]))
    alpha = 0.5 if regime == "degraded" else 0.75
    return sorted(names, key=lambda s: ((1 - alpha) * names.index(s) + alpha * oracle.index(s), values[s][0]))


def replay():
    raw = json.loads((OUT / "plans.json").read_bytes())
    ref = pd.read_csv(e41.e40.REF, index_col=0, parse_dates=True)
    days, pilot, past, _ = e41.setup(ref)
    if [d.signal for d in days] != raw["dates"]:
        raise ValueError("Dates")
    p = pd.read_parquet(PANEL, columns=["date", "symbol", "selected", "oracle_rank", "long_probability"])
    scores = {
        str(t.date()): {r.symbol: (r.oracle_rank, r.long_probability) for r in g.itertuples()}
        for t, g in p[p.selected].groupby("date")
    }
    base = pd.read_csv(prev.DOC / "equity.csv", index_col="date", parse_dates=True)
    results, curves = [], {}
    for arm in MODES:
        book = e41.engine.fork(pilot)
        history = past.copy()
        plans = []
        changed = 0
        for d, r in zip(days, raw["regimes"], strict=True):
            names, _ = e41.engine.ranking(d, book)
            values = scores.get(d.signal, {})
            if set(names) != set(values):
                raise ValueError("Different LONG selection")
            new = reorder(names, values, r, arm)
            changed += int(new != names)
            guide = e41.engine.guide_day(book, history, d, new)
            plans.append({s: w for s, w in guide.items() if s not in ("SATS", "EXPI")})
        for bp in FEE:
            b = e41.engine.Book("account", e41.engine.CFG, 100000, bp / 10000, e41.engine.ARGS.margin_interest_annual)
            row, nav, _ = e41.account(days, plans, b, bp, arm)
            series = pd.Series(np.r_[b.nav, nav], index=ref.index)
            if arm == "usual":
                np.testing.assert_allclose(series, base[f"B29_{bp}"], rtol=0, atol=1e-6)
            curves[f"{arm}_{bp}"] = series
            row.update(changed=changed, stress=series["2025-04-08"] / series["2024-11-27"] - 1)
            results.append(row)
    pd.DataFrame(results).to_csv(DOC / "restricted.csv", index=False)
    pd.DataFrame(curves).to_csv(DOC / "restricted_equity.csv", index_label="date")


if __name__ == "__main__":
    replay()
