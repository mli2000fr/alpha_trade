"""E40. Full B29 replays, matched winter start and randomized veto controls."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e39_sensitivity import engine, guide_path, setup
from scripts.research.us_e40_degradation import ARMS, DOC, OUT, REF, WINDOWS, freeze, seal, signals

HIGH, LOW = "2024-11-27", "2025-04-04"
ALL = ["B29", *ARMS, "day", *(f"{k}{n}" for k in ("simple", "low", "high", "common") for n in WINDOWS)]


def verify():
    seal()
    freeze(
        OUT / "replay.json",
        [
            OUT / "protocol.json",
            DOC / "choices.csv",
            *(
                Path(f"scripts/research/us_{name}.py")
                for name in ("e40_replay", "e39_sensitivity", "e19_portfolio", "e8_portfolio", "e2_capacity", "e1_b29")
            ),
        ],
    )


def masks(p, arm):
    n = 1 if arm == "day" else 20 if arm.startswith("common") else int("".join(c for c in arm if c.isdigit()))
    return p[f"loss{n}"].notna(), p[arm]


def audit_guides(days, initial, history, blocked, arm):
    pilot = engine.fork(initial)
    past = history.copy()
    guides, audit = [], []
    for day in days:
        names = engine.ranking(day, pilot)[0]
        veto = blocked.get(day.signal, set())
        if veto:
            before = engine.guide_day(engine.fork(pilot), past.copy(), day, names)
        guide = engine.guide_day(pilot, past, day, [s for s in names if s not in veto])
        if set(guide) & veto:
            raise ValueError("Vetoed buy")
        if veto:
            audit.append(
                {
                    "arm": arm,
                    "date": day.signal,
                    "entry": str(day.day),
                    "blocked": " ".join(sorted(veto)),
                    "before": " ".join(before),
                    "after": " ".join(guide),
                    "changed": set(before) != set(guide),
                }
            )
        guides.append(guide)
    return guides, audit


def winter_start(state, reference):
    days, initial, history, books = state
    pilot, past = engine.fork(initial), history.copy()
    fresh = {bp: engine.fork(b) for bp, b in books.items()}
    for d in days[: reference.index.get_loc(HIGH)]:
        guide = engine.guide_day(pilot, past, d, engine.ranking(d, pilot)[0])
        for book in fresh.values():
            engine.advance(book, d, guide)
    for bp, b in fresh.items():
        np.testing.assert_allclose(b.nav, reference.loc[HIGH, f"B29_{bp}"], atol=1e-6, rtol=0)
    return days[reference.index.get_loc(HIGH) : reference.index.get_loc(LOW)], pilot, past, fresh


def run(state, blocked, arm, ref, events):
    days, pilot, past, books = state
    guides, audit = audit_guides(days, pilot, past, blocked, arm)
    for bp, book in books.items():
        r, nav, orders = engine.follow(days, guides, book, bp, arm, np.ones(len(days)), 0)
        curve = pd.Series(np.r_[book.nav, nav], index=ref.index)
        if arm == "B29":
            np.testing.assert_allclose(curve, ref[f"B29_{bp}"], rtol=0, atol=1e-6)
        if events is not None:
            events.append(pd.DataFrame(orders).assign(arm=arm, bp=bp))
        r.update(
            stress=curve[LOW] / curve[HIGH] - 1,
            blocked=sum(len(a["blocked"].split()) for a in audit),
            direct=sum(a["changed"] for a in audit),
        )
        yield r, curve, audit


def placebo(state, p, results):
    days, pilot, history, books = state
    rows = []
    rng = np.random.default_rng(40040)
    for n, arm in zip(WINDOWS, ARMS, strict=True):
        if results.loc[(arm, 8), "end"] <= results.loc[("B29", 8), "end"]:
            continue
        known, skip = masks(p, arm)
        pools = {t: g.symbol.to_numpy() for t, g in p[known].groupby("date")}
        counts = p[skip].groupby("date").size().to_dict()
        for trial in range(99):
            veto = {t: set(rng.choice(pools[t], size=k, replace=False)) for t, k in counts.items()}
            guides = guide_path(pilot, history, days, [veto.get(d.signal, set()) for d in days])
            for bp, b in books.items():
                r, _, _ = engine.follow(days, guides, b, bp, arm, np.ones(len(days)), 0)
                rows.append([arm, trial, bp, r["end"], r["intraday_dd"], r["large"]])
        print(n, "permutations done", flush=True)
    pd.DataFrame(rows, columns=["arm", "trial", "bp", "end", "dd", "large"]).to_csv(DOC / "placebo.csv", index=False)


def main():
    verify()
    p = pd.read_csv(DOC / "choices.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(p, signals(p))
    ref = pd.read_csv(REF, index_col=0, parse_dates=True)
    state = setup(ref)
    winter = winter_start(state, ref)
    slates = p.groupby("date").symbol.agg(set).to_dict()
    if any(set(day.names) != slates.get(day.signal, set()) for day in state[0]):
        raise ValueError("Different selections")
    rows, events, direct, curves = [], [], [], {}
    for arm in ALL:
        blocked = {} if arm == "B29" else p[p[arm]].groupby("date").symbol.agg(set).to_dict()
        same = {r["bp"]: r for r, _, _ in run(winter, blocked, arm, ref.loc[HIGH:LOW], None)}
        for r, curve, audit in run(state, blocked, arm, ref, events):
            bp = r["bp"]
            r.update(same_start=same[bp]["stress"], winter_direct=same[bp]["direct"])
            rows.append(r)
            curves[f"{arm}_{bp}"] = curve
            if bp == 8:
                direct.extend(audit)
                print(arm, round(r["end"]), r["direct"], round(r["same_start"], 4), flush=True)
    results = pd.DataFrame(rows).set_index(["arm", "bp"])
    results.to_csv(DOC / "portfolios.csv")
    pd.DataFrame(direct).to_csv(DOC / "direct.csv", index=False)
    pd.DataFrame(curves).to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(events, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    placebo(state, p, results)


if __name__ == "__main__":
    main()
