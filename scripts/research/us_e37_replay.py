"""E37. Freeze choices before accessing future returns and replay the P2/P4 priority variant."""
from copy import deepcopy
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research import us_e19_portfolio as engine
from scripts.research.us_e37_scores import ARMS, DOC, OUT, IDS, candidates, digest, e36, seal

EXTRA = ["blend63", "blend252", "sparse"]
RULES = ["B29", *ARMS, *EXTRA]
PRIORITIES = ["B29", "raw", *ARMS]


def rerank(p, score):
    # A missing score freezes its own slot. Equal scores retain the input B29 order.
    old = p.groupby("date").cumcount()
    known = score.notna()
    ordered = p[known].assign(value=score[known], original=old[known]).sort_values(
        ["date", "value", "original"], ascending=[True, False, True])
    new = old.copy()
    new.loc[ordered.index] = old[known].to_numpy()
    return new


def blend(raw, pct, dates):
    known = raw.notna() & pct.notna()
    a = raw.where(known).groupby(dates).rank(pct=True)
    b = pct.where(known).groupby(dates).rank(pct=True)
    return (a+b)/2


def select(panel):
    if not panel.index.is_unique or not panel.date.is_monotonic_increasing:
        raise ValueError("Unordered observations")
    valid = panel.long_probability.gt(.5) & panel.long_auc.ge(.5)
    if not ((panel.groupby("date").cumcount() < 10) & valid).equals(panel.selected):
        raise ValueError("Cannot reproduce B29 screen")
    p = panel[valid].copy()
    p["k"] = p.groupby("date").selected.transform("sum")
    p["ready"] = p.pct126.notna() & p.trend.notna() & p.accel.notna()
    p["raw"] = p.long_probability.where(p.ready)
    p["rarity"] = p.pct126.where(p.ready)
    p[["trend", "accel"]] = p[["trend", "accel"]].where(p.ready, axis=0)
    p["blend"] = blend(p.raw, p.rarity, p.date)
    for arm, field in zip(EXTRA, ["pct63", "pct252", "pctoracle"], strict=True):
        p[arm] = blend(p.long_probability.where(p.A.notna() & p.B.notna() & p.C.notna()), p[field], p.date)
    for arm in RULES:
        rank = p.groupby("date").cumcount() if arm == "B29" else rerank(p, p[arm])
        p["pick_"+arm] = rank.lt(p.k)
        if not p.groupby("date")["pick_"+arm].transform("sum").equals(p.k):
            raise ValueError("Changed K")
    if not p.pick_B29.equals(p.selected):
        raise ValueError("Changed B29 membership")
    return p


def priority_path(initial, history, days, ranks, arm):
    pilot = engine.fork(initial)
    past = deepcopy(history)
    guides, records = [], []
    for d, scores in zip(days, ranks, strict=True):
        names, total = engine.ranking(d, pilot)
        updated = engine.order(names, scores) if total and scores else names
        before = None
        if updated != names:
            before = engine.opening_preview(pilot, d, [s for s in names if engine.eligible(pilot, d, s)])
        guide = engine.guide_day(pilot, past, d, updated)
        records.append(dict(date=d.signal, arm=arm, reordered=updated != names,
                            changed=before is not None and set(before) != set(guide),
                            before=" ".join(before if before is not None else guide), after=" ".join(guide)))
        guides.append(guide)
    return guides, records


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
            if arm == "B29":
                np.testing.assert_allclose(curve, ref[f"B29_reference_{bp}"], atol=1e-6, rtol=0)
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
    files = [OUT / "protocol.json", OUT / "features.parquet", DOC / "reconstruction.csv",
             Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/research/us_e19_portfolio.py")]
    spec = {p.as_posix():digest(p) for p in files}
    lock = OUT / "replay.json"
    if lock.exists() and json.loads(lock.read_bytes()) != spec:
        raise ValueError("Different replay inputs")
    if not lock.exists():
        lock.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    panel = pd.read_parquet(OUT / "features.parquet")
    pd.testing.assert_frame_equal(panel[candidates().columns], candidates())
    p = select(panel)
    p.to_csv(DOC / "choices.csv", index=False)
    print("verified", len(panel), len(p), int(p.selected.sum()), flush=True)
    ref = pd.read_csv(e36.OUT / "equity.csv", index_col=0, parse_dates=True)
    simulate(p, ref)


if __name__ == "__main__":
    replay()
