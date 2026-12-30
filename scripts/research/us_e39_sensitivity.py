"""Post-hoc E39 audit from frozen choices. Only the original B29 engine is required."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e19_portfolio as engine

DOC = Path("doc/backtesting/us_e39_consensus_20261226")
OUT = Path("artifacts/research/us_e39_consensus/20261226-v1")


def refused(panel, length, hits, cutoff):
    """The historical votes are fixed. Vary only the older score's ceiling today."""
    return panel.current.gt(0.5) & panel.old.le(cutoff) & panel[f"prior{length}"].ge(hits)


def frozen_veto(panel, arm):
    """Keep the original ranking when the vote is unavailable."""
    key = arm.removeprefix("common_")
    known = panel.common if arm.startswith("common_") else panel["known_" + key]
    return panel.loc[known & panel["skip_" + key]].groupby("date").symbol.agg(set).to_dict()


# Same portfolio mechanics as us_e39_replay.py (4192b8bb), without E25–38 imports.
def guide_path(initial, history, days, veto):
    pilot = engine.fork(initial)
    past = history.copy()
    guides = []
    for day, blocked in zip(days, veto, strict=True):
        names, _ = engine.ranking(day, pilot)
        allowed = [s for s in names if s not in blocked]
        guide = engine.guide_day(pilot, past, day, allowed)
        if set(guide) & blocked:
            raise ValueError("Vetoed buy")
        guides.append(guide)
    return guides


def setup(ref):
    schedule = engine.load()
    first = len(schedule) - len(ref) + 1
    days = schedule[first:]
    if not pd.to_datetime([d.signal for d in days]).equals(ref.index[:-1]) or not pd.to_datetime(
        [str(d.day) for d in days]
    ).equals(ref.index[1:]):
        raise ValueError("Calendar mismatch")
    pilot = engine.Book("pilot", engine.CFG, engine.CFG.capital, 0.0008, engine.ARGS.margin_interest_annual)
    books = {
        bp: engine.Book("account", engine.CFG, 100000, bp / 10000, engine.ARGS.margin_interest_annual)
        for bp in engine.FEES
    }
    history = []
    for d in schedule[:first]:
        guide = engine.guide_day(pilot, history, d, engine.ranking(d, pilot)[0])
        for book in books.values():
            engine.advance(book, d, guide)
    return days, pilot, history, books


def simulate(days, pilot, history, books, blocked, reference, control=None):
    veto = [blocked.get(day.signal, set()) for day in days]
    guides = guide_path(pilot, history, days, veto)
    for bp, book in books.items():
        stats, nav, _ = engine.follow(days, guides, book, bp, "audit", np.ones(len(days)), 0)
        if control:
            np.testing.assert_allclose(np.r_[book.nav, nav], reference[f"{control}_{bp}"], rtol=0, atol=1e-6)
        yield {
            "bp": bp,
            "end": stats["end"],
            "delta": stats["end"] - reference[f"B29_{bp}"].iloc[-1],
            "intraday_dd": stats["intraday_dd"],
            "buys": stats["buys"],
            "large": stats["large"],
        }


def main():
    hashes = json.loads((DOC / "manifest.json").read_bytes())["hashes"]
    for path in (DOC / "choices.csv", OUT / "equity.csv"):
        # The original Windows CSV files may be checked out with LF by Git.
        original = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        if hashlib.sha256(original).hexdigest() != hashes[path.as_posix()]:
            raise ValueError(f"Different E39 archive {path}")
    panel = pd.read_csv(DOC / "choices.csv", float_precision="round_trip")
    reference = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    state = setup(reference)
    slates = panel.groupby("date").symbol.agg(set).to_dict()
    if panel.duplicated(["date", "symbol"]).any() or any(set(d.names) != slates.get(d.signal, set()) for d in state[0]):
        raise ValueError("Different B29 slate")
    arms = {name.rsplit("_", 1)[0] for name in reference}
    for arm in sorted(arms - {"divergence", "divergence10"}):
        blocked = {} if arm == "B29" else frozen_veto(panel, arm)
        list(simulate(*state, blocked, reference, arm))
    rows = []
    for length in (5, 10):
        for fraction in (40, 60, 80):
            hits = length * fraction // 100
            for cutoff in (0.5, 0.495, 0.49, 0.475, 0.45):
                skip = refused(panel, length, hits, cutoff)
                control = None
                if fraction == 60 and cutoff == 0.5:
                    control = "divergence" if length == 5 else "divergence10"
                    pd.testing.assert_series_equal(skip, panel["skip_" + control], check_names=False)
                blocked = panel[skip].groupby("date").symbol.agg(set).to_dict()
                for result in simulate(*state, blocked, reference, control):
                    rows.append(dict(length=length, hits=hits, cutoff=cutoff, blocked=int(skip.sum()), **result))
    pd.DataFrame(rows).to_csv(DOC / "sensitivity.csv", index=False)
    print(len(arms), "paths verified at both costs.", len(rows), "sensitivity simulations.")


if __name__ == "__main__":
    main()
