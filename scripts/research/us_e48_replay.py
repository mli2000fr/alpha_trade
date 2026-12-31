"""Rebuild the pilot before opening decisions on the archived, priced LONG slates."""

from copy import copy

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from scripts.research import us_e47_replay as previous
from scripts.research.us_e44_regime import factor
from scripts.research.us_e48_identite import CHANGE, DOC, PAIR

ARMS = ["B29", "E42", "E43", "E44", "switch", "E47", "blanket"]
engine = previous.e.e41.engine


def filtered(day, mode):
    if mode == "original" or not set(PAIR).intersection(day.names):
        return day
    wrong = "AGNT" if pd.Timestamp(day.signal) < CHANGE else "EXPI"
    if mode == "deduplicate":
        blocked = {wrong} if set(PAIR).issubset(day.names) else set()
    elif mode == "dated":
        blocked = {wrong}
    elif mode == "exclude":
        blocked = set(PAIR)
    else:
        raise ValueError(mode)
    if not blocked.intersection(day.names):
        return day
    d = copy(day)
    d.names = [s for s in day.names if s not in blocked]
    d.rank = dict(zip(d.names, rankdata([-d.joint[s] for s in d.names]), strict=True))
    d.ev = {s: d.ev[s] for s in d.names}
    return d


def rebuild(days, pilot, past, mode):
    fresh = engine.fork(pilot)
    history = past.copy()
    guides = []
    for day in days:
        d = filtered(day, mode)
        ordered, _ = engine.ranking(d, fresh)
        g = engine.guide_day(fresh, history, d, ordered)
        if not set(g) <= set(d.names):
            raise ValueError("Unexpected replacement")
        guides.append(g)
    return guides


def sizes(days, guides):
    x = pd.DataFrame(
        [[i, d.signal, s, w] for i, (d, g) in enumerate(zip(days, guides, strict=True)) for s, w in g.items()],
        columns=["i", "date", "symbol", "weight"],
    )
    base = DOC.parent / "us_e43_deux_tailles_20261227"
    choices = pd.read_csv(base / "choices.csv", usecols=["date", "symbol", "E42", "E43"])
    reg = pd.read_csv(previous.DOC / "signals.csv", usecols=["date", "state", "recent3", "E47"]).rename(
        columns={"E47": "restore"}
    )
    x = x.merge(choices, on=["date", "symbol"], how="left", validate="1:1").merge(
        reg, on="date", how="left", validate="m:1"
    )
    if x.isna().any().any():
        raise ValueError("Unpriced replacement")
    x["B29"] = 1.0
    x["E44"] = factor(x, x.state)
    x["switch"] = factor(x, x.state.clip(upper=1))
    x["blanket"] = x.E44.where(~(x.state.eq(2) & x.recent3.lt(0)), x.E43)
    x["E47"] = x.E44 + x.restore * (x.E43 - x.E44)
    return x


def main():
    e = previous.e
    ref = pd.read_csv(e.e41.e40.REF, index_col=0, parse_dates=True)
    days, pilot, past, initial = e.e41.setup(ref)
    first = ref.index.searchsorted(e.START)
    original = rebuild(days, pilot, past, "original")
    books = previous.prior.snapshots(ref, days, original, initial, {first})[first]
    compare = pd.read_csv(previous.DOC / "accounts.csv").query('period=="main"').set_index(["bp", "arm"])
    nav = pd.read_csv(previous.OUT / "equity.csv", index_col=0, parse_dates=True)
    e_days = days
    days = days[first:]
    rows = []
    slates = []
    for mode in ("original", "deduplicate", "dated", "exclude"):
        full = original if mode == "original" else rebuild(e_days, pilot, past, mode)
        if full[:first] != original[:first]:
            raise ValueError("Different entry state")
        guides = full[first:]
        z = sizes(days, guides)
        slates.append(z.assign(mode=mode))
        for arm in ARMS:
            weights = previous.prior.allocate(guides, z, z[arm].to_numpy())
            for bp, book in books.items():
                row, path, events = e.e41.account(days, weights, book, bp, arm)
                if mode == "original":
                    np.testing.assert_allclose(row["end"], compare.at[(bp, arm), "end"], atol=1e-6, rtol=0)
                    np.testing.assert_allclose(
                        path, nav.loc[ref.index[first + 1 :], f"main_{arm}_{bp}"], atol=1e-6, rtol=0
                    )
                changes = sum(g != old for g, old in zip(guides, original[first:], strict=True))
                rows.append(
                    dict(
                        row,
                        mode=mode,
                        changed_dates=changes,
                        proposals=len(z),
                        alias_buys=sum(o["symbol"] in PAIR and o["reason"] == "OPEN" for o in events),
                    )
                )
    pd.concat(slates).to_csv(DOC / "pilot.csv", index=False)
    results = pd.DataFrame(rows)
    results.to_csv(DOC / "accounts.csv", index=False)
    print(results.pivot(index=["mode", "bp"], columns="arm", values="end").round(2).to_string())


if __name__ == "__main__":
    main()
