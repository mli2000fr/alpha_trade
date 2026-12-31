"""E102. Reconstruct the identity behind a single remaining proposal, before observing returns."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e101_review as base
from scripts.research.us_e101_review import DAY, KEY, PILOTS, e, old, prior
from scripts.research.us_e101_review import DOC as SOURCE

DOC = Path("doc/backtesting/us_e102_derniere_voix_20261230")
ID = DAY + ["symbol"]


def classify(history):
    if len(history) != 4 or len(history[-1]) != 1:
        raise ValueError("Four sessions and one current voter required")
    a, b, c, d = history
    who = next(iter(d))
    path = "-".join(str(len(v)) for v in history)
    role = "same" if who in c else "return" if who in a | b else "first"
    if len(c) >= 2:
        state = "drop_same" if role == "same" else "drop_switch"
    elif path == "0-0-0-1":
        state = "new"
    elif path == "1-1-1-1":
        state = "steady"
    elif c:
        state = "repeat"
    else:
        state = "revived"
    return {
        "path": path,
        "state": state,
        "pilot": who,
        "role": role,
        "before": len(c),
        "unchanged": a == b == c == d,
        "continuous": who in a & b & c,
        **{f"pilots{k}": " ".join(sorted(v)) for k, v in enumerate(reversed(history))},
    }


def reconstruct(calendar, snapshots):
    by_day = defaultdict(lambda: defaultdict(set))
    idx = DAY + ["pilot"]
    expected = calendar[DAY].merge(pd.DataFrame({"pilot": PILOTS}), how="cross")
    pd.testing.assert_index_equal(
        expected.set_index(idx, verify_integrity=True).sort_index().index,
        snapshots.set_index(idx, verify_integrity=True).sort_index().index,
    )
    for row in snapshots.itertuples():
        for symbol in row.proposed.split():
            by_day[row.offset, row.entry][symbol].add(row.pilot)
    rows = []
    for offset, block in calendar.groupby("offset"):
        last = None
        days = []
        for j, row in enumerate(block.itertuples()):
            if row.completed != j or row.signal >= row.entry or (j and row.signal != last):
                raise ValueError("Gap in signal history")
            last = row.entry
            days.append(by_day[offset, row.entry])
            if j < 3:
                continue
            for symbol, voters in sorted(days[-1].items()):
                if len(voters) == 1:
                    history = [d.get(symbol, set()) for d in days[-4:]]
                    rows.append(
                        {
                            "offset": offset,
                            "signal": row.signal,
                            "entry": row.entry,
                            "symbol": symbol,
                            "completed": j,
                            "widening": row.widening,
                            **classify(history),
                        }
                    )
    return pd.DataFrame(rows)


def verify(x, calendar):
    votes = prior.read("votes", prior.VOTES).merge(
        calendar[DAY + ["completed"]], on=DAY, how="left", validate="many_to_one"
    )
    singles = votes[(votes.votes == 1) & (votes.completed >= 3)]
    pd.testing.assert_index_equal(
        x.set_index(ID, verify_integrity=True).sort_index().index,
        singles.set_index(ID, verify_integrity=True).sort_index().index,
    )
    lookup = {
        (r.offset, r.completed, r.symbol): " ".join(sorted(p for p in PILOTS if getattr(r, p) > 0))
        for r in votes.itertuples()
    }
    for k in range(4):
        check = [lookup.get((r.offset, r.completed - k, r.symbol), "") for r in x.itertuples()]
        np.testing.assert_array_equal(x[f"pilots{k}"], check)
    z = prior.read("events", SOURCE).query("now==1 and completed>=3")
    drops = x[x.before > 1].merge(
        z[ID + ["state", "before", "new", "voters"]], on=ID, validate="one_to_one", suffixes=("", "_ref")
    )
    if (
        len(drops) != len(z)
        or len(drops) != sum(x.before > 1)
        or not drops.pilot.eq(drops.voters).all()
        or not drops.before.eq(drops.before_ref).all()
        or not drops.new.eq(drops.role.ne("same")).all()
    ):
        raise ValueError("Mismatch with E101 withdrawals")
    return x.merge(z[ID + ["state"]].rename(columns={"state": "reason"}), on=ID, how="left", validate="one_to_one")


def prepare():
    calendar = prior.read("signals").query("bp==8")
    snap = pd.read_csv(SOURCE / "snapshots.csv", keep_default_na=False)
    x = verify(reconstruct(calendar, snap), calendar)
    requests = prior.read("requests").query("bp==8 and votes==1 and completed>=3")
    x = x.merge(requests[ID + ["rank", "v3", "v2", "v1", "v0"]], on=ID, how="left", validate="one_to_one")
    selected = x[x["rank"].notna()]
    expected = selected[["v3", "v2", "v1", "v0"]].astype(int).astype(str).agg("-".join, axis=1)
    if len(selected) != len(requests) or not selected.path.eq(expected).all():
        raise ValueError("E100 path mismatch")
    return x.drop(columns=["v3", "v2", "v1", "v0"])


def main():
    manifests = [SOURCE / "manifest.json", prior.DOC / "manifest.json"]
    for manifest in manifests:
        for p, v in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(p)) != v:
                raise ValueError(p)
    x = prepare()
    x.to_csv(DOC / "signals.csv", index=False)
    print("Verified", len(x), flush=True)
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
        marks = base.mark(m.prices, x)
    previous = prior.read("prices", SOURCE)
    shared = previous.merge(marks[KEY], on=KEY, validate="one_to_one")
    compare = marks.merge(shared[KEY], on=KEY, validate="one_to_one")
    pd.testing.assert_frame_equal(
        compare.set_index(KEY).sort_index(), shared.set_index(KEY).sort_index(), rtol=0, atol=1e-14
    )
    marks.to_csv(DOC / "prices.csv", index=False)
    buys = (
        prior.read("orders")
        .query("bp==8 and arm=='A' and reason=='OPEN'")
        .drop(columns="entry")
        .rename(columns={"day": "entry"})
    )
    keys = ["offset", *KEY]
    fills = x.merge(buys[keys + ["qty", "price"]], on=keys, validate="one_to_one")
    if fills["rank"].isna().any():
        raise ValueError("Purchase without a request")
    fills.to_csv(DOC / "fills.csv", index=False)
    files = [
        *manifests,
        DOC / "protocole.md",
        DOC / "signals.csv",
        DOC / "prices.csv",
        DOC / "fills.csv",
        Path("scripts/research/us_e102_panel.py"),
        Path("scripts/research/us_e101_review.py"),
    ]
    report = {
        "single": len(x),
        "shared_prices": len(shared),
        "fills": len(fills),
        "sha256": {p.as_posix(): e.digest(p) for p in files},
    }
    (DOC / "panel.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Shared prices", len(shared))


if __name__ == "__main__":
    main()
