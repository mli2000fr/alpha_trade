"""E38. Selection and separate priority simulation with the archived B29 pilot."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e37_replay import engine, priority_path, rerank, e36
from scripts.research.us_e38_transition import DOC, OUT, REF, PCT, RAW, IDS, digest, seal

SCORES = ["current", "previous", *RAW]
PERCENTILES = ["rarity", *PCT]
PRIORITIES = ["B29", *SCORES, *PERCENTILES]


def select(panel):
    if panel.duplicated(IDS).any() or not panel.date.is_monotonic_increasing:
        raise ValueError("Unordered scores")
    panel = panel.copy()
    for arm in SCORES:
        order = panel.sort_values(["date",arm,"oracle_rank","symbol"], ascending=[True,False,True,True])
        pick = order.groupby("date").cumcount().lt(10) & order[arm].gt(.5) & order.long_auc.ge(.5)
        panel["screen_"+arm] = pick.reindex(panel.index)
    if not panel.screen_current.equals(panel.selected):
        raise ValueError("B29 mismatch")
    p = panel[panel.current.gt(.5) & panel.long_auc.ge(.5)].copy()
    p["k"] = p.groupby("date").selected.transform("sum")
    for arm in [*SCORES, *PERCENTILES]:
        p["pick_"+arm] = rerank(p, p[arm]).lt(p.k)
        if not p.groupby("date")["pick_"+arm].transform("sum").equals(p.k):
            raise ValueError("Different daily count")
    if not p.pick_current.equals(p.selected):
        raise ValueError("Baseline choices")
    return p, panel[IDS+["screen_"+name for name in SCORES]]


def simulate(p, ref):
    schedule = engine.load()
    first = len(schedule)-len(ref)+1
    days = schedule[first:]
    if not pd.to_datetime([d.signal for d in days]).equals(ref.index[:-1]) or not pd.to_datetime(
            [str(d.day) for d in days]).equals(ref.index[1:]):
        raise ValueError("Execution dates")
    pilot = engine.Book("pilot", engine.CFG, engine.CFG.capital, .0008, engine.ARGS.margin_interest_annual)
    books = {bp:engine.Book("account", engine.CFG, 100000, bp/10000, engine.ARGS.margin_interest_annual)
             for bp in engine.FEES}
    history = []
    for d in schedule[:first]:
        guide = engine.guide_day(pilot, history, d, engine.ranking(d, pilot)[0])
        for book in books.values():
            engine.advance(book, d, guide)
    selected = p[p.selected].set_index("symbol")
    slates = {str(t.date()):v for t, v in selected.groupby("date")}
    rank = {key:[] for key in PRIORITIES}
    for d in days:
        z = slates.get(d.signal, selected.iloc[:0])
        if set(z.index) != set(d.names):
            raise ValueError(f"Different B29 pilot pool {d.signal}")
        rank["B29"].append({})
        for arm in PRIORITIES[1:]:
            rank[arm].append((z[arm].dropna().rank(ascending=False)-1).to_dict())
    runs, decisions, paths, receipts = [], [], {}, []
    for arm in PRIORITIES:
        guides, rows = priority_path(pilot, history, days, rank[arm], arm)
        decisions.extend(rows)
        for bp, book in books.items():
            r, nav, events = engine.follow(days, guides, book, bp, arm, np.ones(len(days)), 0)
            curve = pd.Series(np.r_[book.nav, nav], index=ref.index)
            if arm in ("B29","rarity"):
                np.testing.assert_allclose(curve, ref[f"{arm}_{bp}"], atol=1e-6, rtol=0)
            t = pd.DataFrame(events).assign(arm="account", capital=100000, bp=bp, mode="account")
            if e36.base.reconcile(t) != r["closed"]:
                raise ValueError("Unreconciled orders")
            receipts.append(t.assign(arm=arm))
            paths[f"{arm}_{bp}"] = curve
            runs.append(dict(r, changed=sum(int(row["changed"]) for row in rows),
                             stress=curve[e36.TROUGH]/curve[e36.HIGH]-1,
                             rebound=curve[e36.END]/curve[e36.TROUGH]-1))
    pd.DataFrame(runs).to_csv(DOC / "portfolios.csv", index=False)
    pd.DataFrame(decisions).to_csv(DOC / "priority.csv", index=False)
    pd.DataFrame(paths).to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(receipts).to_csv(OUT / "orders.csv", index=False)



def replay():
    seal()
    files = [OUT / "protocol.json", OUT / "scores.parquet", DOC / "checks.csv",
             Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/research/us_e19_portfolio.py")]
    spec = {p.as_posix():digest(p) for p in files}
    lock = OUT / "replay.json"
    if lock.exists() and json.loads(lock.read_bytes()) != spec:
        raise ValueError("Different E38 inputs")
    if not lock.exists():
        lock.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    panel = pd.read_parquet(OUT / "scores.parquet")
    p, screen = select(panel)
    p.to_csv(DOC / "choices.csv", index=False)
    screen.to_parquet(OUT / "screen.parquet", index=False)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    # The extra raw priority is confined to the same 40 signal sessions for every transition.
    p.loc[p.session.gt(40), SCORES] = np.nan
    simulate(p, ref)


if __name__ == "__main__":
    replay()
