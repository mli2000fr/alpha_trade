"""E101. Track the identity of each disappearing vote before attaching subsequent returns."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e101_snapshots import DAY, DOC, PILOTS, e, old, prior

HORIZONS = (1, 5, 10)
KEY = ["entry", "symbol"]
CASES = ["held", "removed"]
STATES = ["held", "removed", "filtered", "other", "mixed"]


def classify(short, eligible, held):
    if not short:
        return "removed"
    if not eligible:
        return "filtered"
    return "held" if held else "other"


def transitions(before, current, short, eligible, held):
    rows = []
    for symbol, previous in sorted(before.items()):
        now = current.get(symbol, set())
        if len(previous) <= len(now):
            continue
        lost = previous - now
        kinds = {p: classify(symbol in short[p], symbol in eligible[p], symbol in held[p]) for p in sorted(lost)}
        categories = set(kinds.values())
        state = next(iter(categories)) if len(categories) == 1 else "mixed"
        row = {
            "symbol": symbol,
            "before": len(previous),
            "now": len(now),
            "lost": len(lost),
            "new": len(now - previous),
            "voters": " ".join(sorted(now)),
            "new_pilots": " ".join(sorted(now - previous)),
            "state": state,
            "still_owned": sum(symbol in held[p] for p in lost),
            "owners": " ".join(sorted(p for p in lost if symbol in held[p])),
        }
        for key in STATES[:-1]:
            names = [p for p, v in kinds.items() if v == key]
            row[key] = len(names)
            row[key + "_pilots"] = " ".join(names)
        row["removed_owned"] = sum(v == "removed" and symbol in held[p] for p, v in kinds.items())
        rows.append(row)
    return rows


def events():
    snap = pd.read_csv(DOC / "snapshots.csv", keep_default_na=False)
    selections = prior.read("selections", prior.SHORT)
    scores = prior.read("scores", prior.SHORT)
    keys = ["trade_date", "arm", "symbol"]
    pd.testing.assert_index_equal(
        selections.set_index(keys, verify_integrity=True).sort_index().index,
        scores.set_index(keys, verify_integrity=True).sort_index().index,
    )
    short = selections.groupby(keys[:2]).symbol.agg(set).to_dict()
    allowed = scores[scores.allowed].groupby(keys[:2]).symbol.agg(set).to_dict()
    records = []
    for offset, block in snap.groupby("offset"):
        previous = {}
        last = None
        for (entry, signal), group in block.groupby(["entry", "signal"]):
            if (last and signal != last) or signal >= entry or sorted(group.pilot) != list(PILOTS):
                raise ValueError("Missing pilot or session")
            eligible, held, slates = {}, {}, {}
            current = defaultdict(set)
            for x in group.itertuples():
                p = x.pilot
                slates[p] = short.get((signal, p), set())
                eligible[p] = set(x.eligible.split())
                held[p] = set(x.held.split())
                if eligible[p] != allowed.get((signal, p), set()) or (not last and held[p]):
                    raise ValueError("Inconsistent eligibility or launch")
                for symbol in x.proposed.split():
                    if symbol in held[p] or symbol not in eligible[p]:
                        raise ValueError("Invalid proposal")
                    current[symbol].add(p)
            for item in transitions(previous, current, slates, eligible, held):
                records.append({"offset": offset, "entry": entry, "signal": signal, **item})
            previous = current
            last = entry
    r = pd.DataFrame(records)
    calendar = prior.read("signals").query("bp==8")
    r = r.merge(calendar[DAY + ["completed", "widening"]], on=DAY, how="left", validate="many_to_one")
    requests = prior.read("requests").query("bp==8")
    cols = DAY + ["symbol"]
    r = r.merge(requests[cols + ["v1", "v0", "rank"]], on=cols, how="left", validate="one_to_one")
    r["requested"] = r["rank"].notna()
    selected = r[r.requested]
    if (
        len(selected) != sum(requests.v1 > requests.v0)
        or not selected.v0.eq(selected.now).all()
        or not selected.v1.eq(selected.before).all()
    ):
        raise ValueError("Mismatch with E100 requests")
    # Independent calendar shift also checks complete disappearances and titles outside the top five.
    votes = prior.read("votes", prior.VOTES)
    lag = votes[["offset", "entry", "symbol", "votes"]].rename(columns={"entry": "signal", "votes": "before"})
    shifted = (
        calendar[DAY]
        .merge(lag, on=["offset", "signal"])
        .merge(votes[cols + ["votes"]], on=cols, how="left", validate="one_to_one")
    )
    shifted["now"] = shifted.votes.fillna(0).astype(int)

    def indexed(x):
        return x.set_index(cols, verify_integrity=True)[["before", "now"]].sort_index()

    pd.testing.assert_frame_equal(indexed(r), indexed(shifted[shifted.before > shifted.now]))
    if r.completed.isna().any() or (r.completed < 1).any() or not r.lost.eq(r.before - r.now + r.new).all():
        raise ValueError("Broken transitions")
    return r.drop(columns=["v1", "v0"])


def forward(prices, i, symbol, h):
    j = prices.cols[symbol]
    opening, closing = prices.open[i : i + h, j], prices.close[i : i + h, j]
    splits = prices.split[i + 1 : i + h, j]
    if len(opening) != h or not np.isfinite([opening, closing]).all() or min(opening.min(), closing.min()) <= 0:
        return np.nan, "missing"
    if not np.isfinite(splits).all() or (splits <= 0).any():
        raise ValueError("Invalid corporate action")
    if (np.abs(opening[1:] * splits / closing[:-1] - 1) > 0.45).any():
        return np.nan, "gap"
    return closing[-1] * splits.prod() / opening[0] - 1, "ok"


def mark(prices, series):
    records = []
    for entry, symbol in series[KEY].drop_duplicates().itertuples(index=False, name=None):
        i = prices.dates.get_loc(pd.Timestamp(entry))
        row = {"entry": entry, "symbol": symbol}
        for h in HORIZONS:
            if i + h > len(prices.dates) or prices.dates[i + h - 1] > pd.Timestamp("2026-10-16"):
                continue
            ret, status = forward(prices, i, symbol, h)
            spy, flag = forward(prices, i, "SPY", h)
            if flag != "ok":
                raise ValueError("Missing benchmark")
            row[f"r{h}"], row[f"flag{h}"], row[f"excess{h}"] = ret, status, ret - spy
        records.append(row)
    return pd.DataFrame(records)


def scopes(r):
    main = r.offset.eq(20)
    rolling = r.completed.lt(40)
    alerts = r.requested & r.widening
    groups = {
        "main": main,
        "main_alert": main & alerts,
        "rolling": rolling,
        "rolling_alert": rolling & alerts,
        "rolling_zero": rolling & r.now.eq(0),
        "rolling_live": rolling & r.now.gt(0),
        "disjoint": rolling & r.offset.isin(old.STARTS[::40]),
    }
    return pd.concat(
        [
            r.loc[mask].assign(scope=name, length=178 if name.startswith("main") else 40)
            for name, mask in groups.items()
        ],
        ignore_index=True,
    )


def observations(panel, h, by_transition=False):
    key = ["scope", *KEY]
    if by_transition:
        key += ["before", "now"]
    x = panel.loc[panel.completed + h <= panel.length].copy()
    if x[f"flag{h}"].isna().any():
        raise ValueError("Incomplete price audit")
    x["ambiguous"] = x.groupby(key).state.transform("nunique").gt(1)
    x = x.drop_duplicates(key + ["state"])
    return x.assign(horizon=h, ret=x[f"r{h}"], excess=x[f"excess{h}"], quality=x[f"flag{h}"])


def summarize(rows, keys):
    valid = rows[rows.ret.notna()].copy()
    valid["win"] = valid.ret > 0
    return (
        valid.groupby(keys)
        .agg(
            n=("symbol", "size"),
            days=("entry", "nunique"),
            positive=("win", "sum"),
            win_rate=("win", "mean"),
            mean=("ret", "mean"),
            median=("ret", "median"),
            excess=("excess", "mean"),
            median_excess=("excess", "median"),
            ambiguous=("ambiguous", "sum"),
        )
        .reset_index()
    )


def paired(panel):
    x = panel[panel.state.isin(CASES) & panel.ret.notna() & ~panel.ambiguous]
    tables = []
    for mode, keys in [("date", ["entry"]), ("transition", ["before", "now"]), ("both", ["entry", "before", "now"])]:
        group = ["scope", "horizon", *keys]
        z = x.groupby(group + ["state"]).ret.agg(["size", "mean"]).unstack().dropna()
        z.columns = [f"{stat}_{state}" for stat, state in z.columns]
        z["gap"] = z.mean_held - z.mean_removed
        tables.append(z.reset_index().assign(comparison=mode))
    return pd.concat(tables, ignore_index=True)


def main():
    report = json.loads((DOC / "snapshots.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    r = events()
    print("Net declines", len(r), flush=True)
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
        marks = mark(m.prices, r)
    panel = scopes(r).merge(marks, on=KEY, how="left", validate="many_to_one")
    counts = (
        panel.groupby(["scope", "state"])
        .agg(
            rows=("symbol", "size"),
            lost=("lost", "sum"),
            held=("held", "sum"),
            filtered=("filtered", "sum"),
            other=("other", "sum"),
            removed=("removed", "sum"),
            removed_owned=("removed_owned", "sum"),
            to_zero=("now", lambda g: g.eq(0).sum()),
            requested=("requested", "sum"),
        )
        .reset_index()
    )
    obs = pd.concat([observations(panel, h) for h in HORIZONS], ignore_index=True)
    keys = ["scope", "horizon", "state"]
    summary = summarize(obs, keys)
    stable = summarize(obs[~obs.ambiguous], keys)
    exact = pd.concat([observations(panel, h, True) for h in HORIZONS], ignore_index=True)
    breakdown = summarize(exact, keys + ["before", "now"])
    matched = paired(exact)
    daily = paired(obs)
    matches = pd.concat([daily[daily.comparison == "date"], matched[matched.comparison != "date"]], ignore_index=True)
    outputs = {
        "events": r,
        "counts": counts,
        "prices": marks,
        "summary": summary,
        "unambiguous": stable,
        "transitions": breakdown,
        "matched": matches,
        "observations": obs[["scope", *KEY, "state", "ambiguous", "horizon", "quality", "ret", "excess"]],
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in [DOC / "snapshots.json", Path("scripts/research/us_e101_review.py"), prior.SHORT / "scores.csv"]:
        report["sha256"][path.as_posix()] = e.digest(path)
    report["declines"] = len(r)
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(summary.query('scope=="rolling" and horizon==5').to_string(index=False))


if __name__ == "__main__":
    main()
