"""Event counts, forward diagnostics and leave-one-episode-out portfolio replays."""

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e90_replay import e, old


def episode_table(panel):
    """Select the first active day per contiguous weak spell, then avoid repeated forward returns."""
    s = panel.reset_index(drop=True).copy()
    s["episode"] = (s.weak & ~s.weak.shift(fill_value=False)).cumsum().where(s.weak, 0)
    rows = []
    for arm in "ABCDU":
        next_allowed = 0
        for num, g in s[s.weak].groupby("episode"):
            active = g if arm == "A" else g[g[arm] > 0]
            idx = None if active.empty else active.index[0]
            keep = idx is not None and idx >= next_allowed and pd.notna(s.forward5.at[idx])
            if keep:
                next_allowed = idx + 5
            rows.append(
                {
                    "episode": num,
                    "arm": arm,
                    "start": g.entry.iloc[0],
                    "last": g.entry.iloc[-1],
                    "days": len(g),
                    "active": len(active),
                    "first": None if idx is None else s.entry.at[idx],
                    "kept": keep,
                    "forward5": s.forward5.at[idx] if keep else np.nan,
                }
            )
    return pd.DataFrame(rows)


def episodes(signals, pilots, events):
    rows = []
    for bp in e.engine.FEES:
        s = signals[(signals.offset == 20) & (signals.bp == bp)].reset_index(drop=True).copy()
        p = pilots[(pilots.offset == 20) & (pilots.bp == bp)].reset_index(drop=True)
        np.testing.assert_array_equal(s.entry, p.entry)
        s["forward5"] = p[list(e.SOLO)].sum(axis=1).shift(-4) / s.prior - 1
        table = episode_table(s)
        table["bp"] = bp
        for row in table.itertuples():
            x = events[(events.bp == bp) & (events.arm == row.arm) & events.entry.between(row.start, row.last)]
            table.loc[row.Index, "requests"] = len(x)
            table.loc[row.Index, "extra"] = int((x.qty_new > x.qty_base).sum())
        rows.append(table)
    return pd.concat(rows, ignore_index=True)


def repeats(signals, orders, requests):
    """Count directly enlarged entries on the 40-day prefix of each replay."""
    key = ["offset", "bp", "entry", "symbol"]
    opens = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    qty = opens.pivot(index=key, columns="arm", values="qty").add_prefix("qty_")
    panel = requests.merge(signals[signals.completed < 40][key[:3]], on=key[:3], validate="many_to_one")
    panel = panel.merge(qty, on=key, validate="one_to_one")
    rows = []
    for a in "BCDU":
        selected = panel[(panel[a] > panel.A + 1e-12) & (panel["qty_" + a] > panel.qty_A)]
        rows.append(selected[key].assign(arm=a))
    return pd.concat(rows, ignore_index=True)


def sensitivity(episodes, requests, daily):
    """Restore A's entire slate for just one spell, keeping the other signals unchanged."""
    rows = []
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        paths = [e.e62.replay.reset(raw[a][20:]) for a in e.SOLO]
        days = [e.merged(x) for x in zip(*paths, strict=True)]
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for bp in e.engine.FEES:
                r = requests[(requests.offset == 20) & (requests.bp == bp)]
                by_day = dict(tuple(r.sort_values("rank").groupby("entry")))
                original = daily[(daily.offset == 20) & (daily.bp == bp)].groupby("arm").nav.last()
                for arm in "BCDU":
                    group = episodes[(episodes.bp == bp) & (episodes.arm == arm) & (episodes.requests > 0)]
                    for omit in [None, *group.itertuples()]:
                        plans = []
                        for day in days:
                            stamp = str(day.day)
                            slate = by_day.get(stamp)
                            policy = "A" if omit and omit.start <= stamp <= omit.last else arm
                            plans.append({} if slate is None else dict(zip(slate.symbol, slate[policy], strict=True)))
                        data = {name: [] for name in e.engine.FILES}
                        e.engine.simulate(days, plans, arm, bp, "launch", 20, data)
                        end = data["accounts"][0]["end"]
                        if omit is None:
                            if abs(end - original[arm]) > 1e-6:
                                raise ValueError("Original account mismatch")
                        else:
                            rows.append(
                                {
                                    "bp": bp,
                                    "arm": arm,
                                    "episode": omit.episode,
                                    "start": omit.start,
                                    "last": omit.last,
                                    "extra": omit.extra,
                                    "original": original[arm],
                                    "reference": original["A"],
                                    "without": end,
                                    "gap": end - original["A"],
                                    "effect": original[arm] - end,
                                }
                            )
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
    return pd.DataFrame(rows)
