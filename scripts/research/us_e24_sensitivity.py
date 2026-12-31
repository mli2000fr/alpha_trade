"""Descriptive stress tests after E24. No alternative parameter chosen."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e24_horizons import DOC, OUT, digest, prev, seal
from scripts.research.us_e24_portfolio import (
    ARGS,
    CFG,
    FEES,
    Book,
    advance,
    follow,
    fork,
    guide_day,
    load,
    pilot_path,
    ranking,
    scores,
)

DEST = DOC / "diagnostic" / "sensitivity"


def varying_weight(book, history, days, values, weight):
    pilot = fork(book)
    history = history.copy()
    guides = []
    for d, rank in zip(days, values, strict=True):
        names, total = ranking(d, pilot)
        names = list(names)
        if total and rank:
            slots = [j for j, s in enumerate(names) if s in rank]
            chosen = [names[j] for j in slots]
            priority = sorted(range(len(chosen)), key=lambda i: (100 - weight) * i + weight * rank[chosen[i]])
            for j, k in zip(slots, priority, strict=True):
                names[j] = chosen[k]
        guides.append(guide_day(pilot, history, d, names))
    return guides


def replay():
    seal()
    for path, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != value:
            raise ValueError(path)
    DEST.mkdir(parents=True, exist_ok=True)
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    idx = equity.index[first:]
    assert list(idx.strftime("%Y-%m-%d")) == [str(d.day) for d in days]
    ranks = scores(pd.read_parquet(OUT / "scores.parquet"), days)["e24"]
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    windows = []
    for freq in ("Y", "Q"):
        periods = idx.to_period(freq)
        for period in periods.unique():
            t = idx[periods == period]
            if freq == "Q" and len(t) < 10:
                continue
            windows.append((str(period), t))
    for label, start, end in (("decline", "2024-11-27", "2025-04-08"), ("rebound", "2025-04-08", "2025-06-30")):
        windows.append((label, idx[(idx > start) & (idx <= end)]))
    rows = []
    stress = []
    for i, d in enumerate(schedule):
        if i == first:
            for w in (35, 40, 45):
                guides = varying_weight(pilot, history, days, ranks, w)
                for bp in FEES:
                    row, nav, _ = follow(days, guides, books[bp], bp, "e24", np.ones(len(days)), 0)
                    if w == 40:
                        np.testing.assert_allclose(nav, equity.loc[idx, f"e24_{bp}"], atol=1e-6, rtol=0)
                    stress.append(
                        {"weight": w, "bp": bp, "end": row["end"], "dd": row["intraday_dd"], "large": row["large"]}
                    )
        for label, t in windows:
            if i - first != idx.get_loc(t[0]):
                continue
            k = i - first
            group = days[k : k + len(t)]
            for arm in ("reference", "e24"):
                values = [{}] * len(t) if arm == "reference" else ranks[k : k + len(t)]
                guides, _ = pilot_path(pilot, history, group, values, arm)
                for bp in FEES:
                    row, nav, _ = follow(group, guides, books[bp], bp, arm, np.ones(len(t)), 0)
                    if arm == "reference":
                        np.testing.assert_allclose(nav, equity.loc[t, f"reference_{bp}"], atol=1e-6, rtol=0)
                    rows.append(
                        {
                            "period": label,
                            "arm": arm,
                            "bp": bp,
                            "start": t[0],
                            "last": t[-1],
                            "initial": row["initial"],
                            "end": row["end"],
                            "ret": row["ret"],
                        }
                    )
        guide = guide_day(pilot, history, d, ranking(d, pilot)[0])
        for book in books.values():
            advance(book, d, guide)
    results = pd.DataFrame(rows)
    pd.DataFrame(stress).to_csv(DEST / "weights.csv", index=False)
    results.to_csv(DEST / "common_starts.csv", index=False)
    paths = [Path(__file__), DOC / "manifest.json", *DEST.glob("*.csv")]
    (DEST / "checks.json").write_text(
        json.dumps({f.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(f) for f in paths}, indent=2)
    )
    print(pd.DataFrame(stress).round(5).to_string(index=False))
    ret = results.pivot(index="period", columns=["bp", "arm"], values="ret")
    print(ret[~ret.index.str.contains("Q")].round(5))
    for bp in FEES:
        q = ret.loc[ret.index.str.contains("Q"), bp]
        print(bp, len(q), q.e24.gt(q.reference).sum())


if __name__ == "__main__":
    replay()
