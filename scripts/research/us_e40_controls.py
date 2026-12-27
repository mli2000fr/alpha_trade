"""Additional E40 diagnostics after the primary replay."""

import numpy as np
import pandas as pd

from scripts.research.us_e39_sensitivity import engine, guide_path, setup
from scripts.research.us_e40_degradation import DOC, REF
from scripts.research.us_e40_replay import LOW, audit_guides, masks, verify, winter_start


def trials(p, arm, state, winter=False):
    days, pilot, history, books = state
    known, skipped = masks(p, arm)
    blocked = p[skipped].groupby("date").symbol.agg(set).to_dict()
    _, audit = audit_guides(days, pilot, history, blocked, arm)
    for row in audit:
        if row["changed"]:
            yield "remove", row["date"], row["blocked"], {t: v for t, v in blocked.items() if t != row["date"]}
    if not winter:
        pools = {t: g.symbol.to_numpy() for t, g in p[known].groupby("date")}
        rng = np.random.default_rng(40040)
        for i in range(99):
            yield (
                "random",
                str(i),
                "",
                {t: set(rng.choice(pools[t], size=len(v), replace=False)) for t, v in blocked.items()},
            )


def main():
    verify()
    ref = pd.read_csv(REF, index_col=0, parse_dates=True)
    state = setup(ref)
    winter = winter_start(state, ref)
    p = pd.read_csv(DOC / "choices.csv")
    records, dates = [], []
    for name in ("d3", "d5", "d10", "d20", "low10", "common3"):
        blocked = p[p[name]].groupby("date").symbol.agg(set).to_dict()
        _, audit = audit_guides(*winter[:3], blocked, name)
        dates.extend(audit)
    pd.DataFrame(dates).to_csv(DOC / "winter.csv", index=False)
    for arm, is_winter in (("d10", True), ("common3", True), ("low10", False)):
        scope = winter if is_winter else state
        days, pilot, past, books = scope
        for kind, idx, removed, blocked in trials(p, arm, scope, is_winter):
            veto = [blocked.get(day.signal, set()) for day in days]
            guides = guide_path(pilot, past, days, veto)
            for bp, b in books.items():
                r, _, _ = engine.follow(days, guides, b, bp, arm, np.ones(len(days)), 0)
                base = ref.loc[LOW if is_winter else ref.index[-1], f"B29_{bp}"]
                records.append([arm, kind, idx, removed, bp, r["end"], r["end"] - base, r["ret"], r["intraday_dd"]])
    pd.DataFrame(records, columns=["arm", "kind", "id", "removed", "bp", "end", "delta", "ret", "dd"]).to_csv(
        DOC / "controls.csv", index=False
    )


if __name__ == "__main__":
    main()
