"""E41. Fixed P2/P4 proposals, independent accounts and no replacement of alerted buys."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e40_degradation as e40
from scripts.research.us_e39_sensitivity import engine, guide_path, setup
from scripts.research.us_e40_replay import HIGH, LOW, winter_start

DOC = Path("doc/backtesting/us_e41_tailles_20261227")
OUT = Path("artifacts/research/us_e41_tailles/20261227-v1")
MAIN = ["divergence", *e40.ARMS]
RULES = [*MAIN, "low10"]
SIZES = (75, 50, 0)
ARMS = [f"{rule}_{size}" for rule in MAIN for size in SIZES]
IDS = ["date", "symbol"]


def seal():
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = [DOC / "protocole.md", Path("scripts/research/us_e41_tailles.py")]
    for folder, files in [
        (e40.D39, [e40.D39 / "choices.csv", e40.D39 / "guides.csv", e40.REF]),
        (e40.DOC, [e40.DOC / "choices.csv", e40.OUT / "equity.csv"]),
    ]:
        manifest = json.loads((folder / "manifest.json").read_bytes())["hashes"]
        for path in files:
            if e40.digest(path) != manifest[path.as_posix()]:
                raise ValueError(f"Different E41 input {path}")
            inputs.append(path)
    inputs.extend(
        Path("scripts/research") / f"us_{name}.py"
        for name in (
            "e39_sensitivity",
            "e40_degradation",
            "e40_replay",
            "e19_portfolio",
            "e8_portfolio",
            "e7_report",
            "e2_capacity",
            "e1_b29",
        )
    )
    inputs.append(Path("backtesting/winner_pilot_book.py"))
    e40.freeze(OUT / "protocol.json", inputs)


def panel():
    a, b = (pd.read_csv(doc / "choices.csv", float_precision="round_trip") for doc in (e40.D39, e40.DOC))
    cols = [*IDS, "version", "identity", "cal_end", "current"]
    a = a.set_index(IDS, verify_integrity=True).sort_index().reset_index()
    b = b.set_index(IDS, verify_integrity=True).sort_index().reset_index()
    pd.testing.assert_frame_equal(a[cols], b[cols], check_exact=True)
    pd.testing.assert_frame_equal(b, e40.signals(b))
    ok = a.current.notna() & a.old.notna() & a.prior5.notna()
    alert = ok & a.current.gt(0.5) & a.old.le(0.5) & a.prior5.ge(3)
    if not ok.equals(a.known_divergence) or not alert.equals(a.skip_divergence):
        raise ValueError("Divergence mismatch")
    p = b[IDS].copy()
    p["divergence"] = alert
    p["known_divergence"] = ok
    for rule in RULES[1:]:
        p[rule] = b[rule]
        p["known_" + rule] = b["loss" + ("10" if rule == "low10" else rule[1:])].notna()
    return p


def proposals(days, guides, p):
    expected = pd.read_csv(e40.D39 / "guides.csv", keep_default_na=False).query("arm=='B29'")
    if expected.date.tolist() != [d.signal for d in days] or expected.guide.tolist() != [" ".join(g) for g in guides]:
        raise ValueError("Different pilot proposals")
    slates = p.groupby("date").symbol.agg(set).to_dict()
    if any(set(day.names) != slates.get(day.signal, set()) for day in days):
        raise ValueError("Different B29 selection")
    z = pd.DataFrame(
        [
            [i, d.signal, str(d.day), s, w]
            for i, (d, g) in enumerate(zip(days, guides, strict=True))
            for s, w in g.items()
        ],
        columns=["i", "date", "entry", "symbol", "weight"],
    )
    z = z.merge(p, on=IDS, how="left", validate="1:1")
    if z.isna().any().any() or not z.weight.between(0, 0.2000000001, inclusive="right").all():
        raise ValueError("Invalid proposal")
    return z


def scale(guides, alerts, size):
    """Keep ordered non-alerted weights. Never rerank or recycle the freed allocation."""
    if size not in SIZES:
        raise ValueError("Invalid size")
    result = []
    for g, flagged in zip(guides, alerts, strict=True):
        if not flagged <= g.keys():
            raise ValueError("Outside guide")
        result.append({s: (w * (size / 100) if s in flagged else w) for s, w in g.items() if size or s not in flagged})
    return result


def flags(z, mask, n):
    blocked = z.loc[mask].groupby("i").symbol.agg(set).to_dict()
    return [blocked.get(i, set()) for i in range(n)]


def load():
    seal()
    p = panel()
    ref = pd.read_csv(e40.REF, index_col=0, parse_dates=True)
    other = pd.read_csv(e40.OUT / "equity.csv", index_col=0, parse_dates=True)
    pd.testing.assert_frame_equal(ref[["B29_8", "B29_18"]], other[["B29_8", "B29_18"]], atol=1e-6, rtol=0)
    state = setup(ref)
    days, pilot, past, books = state
    guides = guide_path(pilot, past, days, [set() for _ in days])
    z = proposals(days, guides, p)
    return ref, other, state, guides, z


def account(days, weights, book, bp, arm):
    return engine.follow(days, weights, book, bp, arm, np.ones(len(days)), 0)


def replay():
    ref, other, state, guides, z = load()
    z.to_csv(DOC / "proposals.csv", index=False)
    e40.freeze(OUT / "decisions.json", [OUT / "protocol.json", DOC / "proposals.csv"])
    days, _, _, books = state
    sub, initial, past, fresh = winter_start(state, ref)
    window = slice(ref.index.get_loc(HIGH), ref.index.get_loc(LOW))
    if guide_path(initial, past, sub, [set() for _ in sub]) != guides[window]:
        raise ValueError("Different winter proposals")
    summaries, receipts, paths = [], [], {}
    for rule, size in [("B29", 100), *((k, s) for k in RULES for s in SIZES)]:
        arm = "B29" if rule == "B29" else f"{rule}_{size}"
        weights = guides if rule == "B29" else scale(guides, flags(z, z[rule], len(days)), size)
        for bp, book in books.items():
            r, nav, events = account(days, weights, book, bp, arm)
            w, series, _ = account(sub, weights[window], fresh[bp], bp, arm)
            curve = pd.Series(np.r_[book.nav, nav], index=ref.index)
            if arm == "B29":
                np.testing.assert_allclose(curve, ref[f"B29_{bp}"], rtol=0, atol=1e-6)
                np.testing.assert_allclose(np.r_[fresh[bp].nav, series], curve.loc[HIGH:LOW], rtol=0, atol=1e-6)
                previous = r["end"]
            else:
                parent = ref if rule == "divergence" else other
                previous = parent[f"{rule}_{bp}"].iloc[-1]
            frame = pd.DataFrame(events)
            allowed = {(str(d.day), s) for d, g in zip(days, weights, strict=True) for s in g}
            if any((o.day, o.symbol) not in allowed for o in frame[frame.reason.eq("OPEN")].itertuples()):
                raise ValueError("Unexpected purchase")
            receipts.append(frame.assign(arm=arm, bp=bp))
            paths[f"{arm}_{bp}"] = curve
            r.update(
                rule=rule,
                size=size,
                proposals=int(z[rule].sum()) if rule != "B29" else 0,
                stress=curve[LOW] / curve[HIGH] - 1,
                same_start=w["ret"],
                replacement=previous,
            )
            summaries.append(r)
    pd.DataFrame(paths).to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(receipts, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    runs = pd.DataFrame(summaries)
    runs.to_csv(DOC / "accounts.csv", index=False)
    print(
        runs.query("bp==8")[["arm", "proposals", "end", "large", "intraday_dd", "same_start"]]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    replay()
