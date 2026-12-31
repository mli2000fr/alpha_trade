"""Paired accounts for decelerating declines, on frozen pilot decisions."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e44_replay import prior
from scripts.research.us_e47_essoufflement import ARMS, BASE, DOC, OUT, e, freeze, old, seal


def verify():
    seal()
    freeze(
        OUT / "allocation.json",
        [OUT / "protocol.json", DOC / "proposals.csv", DOC / "signals.csv", Path("scripts/research/us_e47_replay.py")],
    )


def simulate(ref, days, guides, z, states, periods):
    weights = {a: prior.allocate(guides, z, z[a].to_numpy()) for a in ARMS}
    first = ref.index.searchsorted(prior.EARLY)
    if weights["B29"][first:] != guides[first:]:
        raise ValueError("Incomplete allocations")
    prev = pd.read_csv(old.OUT / "equity.csv", index_col=0, parse_dates=True)
    records, orders, paths = [], [], {}
    for period, i, j in periods:
        subset = z.loc[z.i.ge(i) & z.i.lt(j)]
        allowed = pd.MultiIndex.from_frame(subset[["entry", "symbol"]])
        for bp in prior.FEES:
            for a in ARMS:
                row, nav, events = e.e41.account(days[i:j], weights[a][i:j], states[i][bp], bp, a)
                curve = pd.Series(np.r_[row["initial"], nav], index=ref.index[i : j + 1])
                if a == "B29":
                    np.testing.assert_allclose(curve, ref[f"B29_{bp}"].iloc[i : j + 1], atol=1e-6, rtol=0)
                if not period.startswith("q"):
                    name = f"{period}_{a}_{bp}"
                    if a in BASE:
                        np.testing.assert_allclose(curve, prev.loc[curve.index, name], atol=1e-6, rtol=0)
                    paths[name] = curve
                    g = pd.DataFrame(events)
                    book = prior.lots(g, pd.Series(row))
                    if not book.index.isin(allowed).all():
                        raise ValueError("Unexpected purchase")
                    if a == "B29":
                        base = book
                    row.update(prior.compare(book, base))
                    if a in ("E44", "E47"):
                        orders.append(g.assign(period=period, bp=bp, arm=a))
                row.update(
                    period=period,
                    start=ref.index[i].date(),
                    end_date=ref.index[j].date(),
                    sessions=j - i,
                    proposals=len(subset),
                    changed=subset[a].ne(subset.E44).sum(),
                )
                records.append(row)
    data = pd.DataFrame(records)
    idx = ["period", "start", "arm", "bp"]
    original = pd.read_csv(old.DOC / "accounts.csv", parse_dates=["start"])
    data["start"] = pd.to_datetime(data.start)
    cols = ["initial", "end", "ret", "intraday_dd", "buys", "large", "fees", "exposure"]
    pd.testing.assert_frame_equal(
        data[data.arm.isin(BASE) & data.period.isin(original.period)].set_index(idx)[cols].sort_index(),
        original[original.arm.isin(BASE)].set_index(idx)[cols].sort_index(),
        rtol=0,
        atol=1e-6,
    )
    data.to_csv(DOC / "accounts.csv", index=False)
    pd.DataFrame(paths).sort_index().to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    return data


def permute(z, rng):
    """Shuffle whole decisions within each year, never split a group of daily buys."""
    days = z.loc[z.eligible46, ["date", "fraction47"]].drop_duplicates().set_index("date", verify_integrity=True)
    shuffled = days.fraction47.copy()
    for labels in days.groupby(days.index.year).groups.values():
        shuffled.loc[labels] = rng.permutation(shuffled.loc[labels].to_numpy())
    return z.date.map(shuffled).fillna(0.0)


def variants(z):
    for date in sorted(z.loc[z.E47.gt(z.E44), "date"].unique()):
        yield "omit", str(pd.Timestamp(date).date()), z.E47.where(z.date.ne(date), z.E44)
    rng = np.random.default_rng(47047)
    for k in range(99):
        f = permute(z, rng)
        yield "random", str(k), z.E44 + f * (z.E43 - z.E44)


def controls(days, guides, z, books):
    rows = []
    for mode, name, fractions in variants(z):
        weights = prior.allocate(guides, z, fractions.to_numpy())
        for bp, b in books.items():
            r, _, _ = e.e41.account(days, weights, b, bp, mode)
            rows.append([mode, name, bp, fractions.ne(z.E44).sum(), r["end"], r["intraday_dd"], r["exposure"]])
    pd.DataFrame(rows, columns=["mode", "item", "bp", "changed", "end", "dd", "exposure"]).to_csv(
        DOC / "controls.csv", index=False
    )


def main():
    verify()
    # Inputs verified above, with LF/CRLF equivalence for archived Python and Markdown.
    ref = pd.read_csv(e.e41.e40.REF, index_col=0, parse_dates=True)
    state = e.e41.setup(ref)
    days, pilot, past, _ = state
    guides = e.e41.guide_path(pilot, past, days, [set() for _ in days])
    proposals = e.e41.proposals(days, guides, e.e41.panel())
    pd.testing.assert_frame_equal(proposals, pd.read_csv(e.e41.DOC / "proposals.csv", float_precision="round_trip"))
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    orig = pd.read_csv(old.DOC / "proposals.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(z[orig.columns], orig, check_exact=True)
    periods = list(old.old.windows(ref.index))
    states = prior.snapshots(ref, state[0], guides, state[3], {i for _, i, _ in periods})
    data = simulate(ref, state[0], guides, z, states, periods)
    print(
        data.query("period=='main' and bp==8")[["arm", "end", "intraday_dd", "winner_share", "changed"]]
        .round(5)
        .to_string(index=False),
        flush=True,
    )
    first = ref.index.searchsorted(e.START)
    z = z[z.i.ge(first)].copy()
    z["i"] -= first
    z["date"] = pd.to_datetime(z.date)
    controls(state[0][first:], guides[first:], z, states[first])


if __name__ == "__main__":
    main()
