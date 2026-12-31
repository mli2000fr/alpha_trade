"""Paired accounts with and without a recovery signal, on frozen pilot decisions."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e44_replay import prior
from scripts.research.us_e45_rebond import ARMS, BASE, DOC, OUT, e, old, seal


def verify():
    seal()
    e.freeze(
        OUT / "allocation.json",
        [OUT / "protocol.json", DOC / "signals.csv", DOC / "proposals.csv", Path("scripts/research/us_e45_replay.py")],
    )


def windows(index):
    yield from prior.windows(index)
    high, low = index.get_loc(e.e41.HIGH), index.get_loc(e.e41.LOW)
    yield "rebound20", low, low + 20
    yield "rebound60", low, low + 60
    yield "cycle", high, low + 60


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
                    if a in BASE and period in ("main", "early", "continuous", "winter"):
                        np.testing.assert_allclose(curve, prev.loc[curve.index, name], atol=1e-6, rtol=0)
                    paths[name] = curve
                    g = pd.DataFrame(events)
                    book = prior.lots(g, pd.Series(row))
                    if not book.index.isin(allowed).all():
                        raise ValueError("Unexpected purchase")
                    if a == "B29":
                        base = book
                    row.update(prior.compare(book, base))
                    if a in ("E44", "E45"):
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


def permute(d, rng):
    signals = d.E45.copy()
    candidate = d[d.eligible]
    for labels in candidate.groupby([candidate.index.year, "state"]).groups.values():
        signals.loc[labels] = rng.permutation(signals.loc[labels].to_numpy())
    return signals


def variants(z, d):
    for symbol in sorted(z.loc[z.E45.gt(z.E44), "symbol"].unique()):
        yield "omit", symbol, z.E45.where(z.symbol.ne(symbol), z.E44)
    rng = np.random.default_rng(45045)
    for k in range(99):
        mask = permute(d, rng).reindex(z.date).to_numpy()
        yield "random", str(k), z.E44.where(~mask, z.E43)


def controls(days, guides, z, books, d):
    rows = []
    for mode, name, fractions in variants(z, d):
        weights = prior.allocate(guides, z, fractions.to_numpy())
        for bp, b in books.items():
            r, _, _ = e.e41.account(days, weights, b, bp, mode)
            rows.append([mode, name, bp, fractions.ne(z.E44).sum(), r["end"], r["intraday_dd"], r["exposure"]])
    pd.DataFrame(rows, columns=["mode", "item", "bp", "changed", "end", "dd", "exposure"]).to_csv(
        DOC / "controls.csv", index=False
    )


def main():
    verify()
    ref, _, state, guides, proposals = e.e41.load()
    pd.testing.assert_frame_equal(proposals, pd.read_csv(e.e41.DOC / "proposals.csv", float_precision="round_trip"))
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    orig = pd.read_csv(old.DOC / "proposals.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(z[orig.columns], orig, check_exact=True)
    periods = list(windows(ref.index))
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
    d = pd.read_csv(DOC / "signals.csv", index_col="date", parse_dates=True).loc[e.START :]
    if not d.index.equals(ref.index[first:-1]):
        raise ValueError("Different signal dates")
    controls(state[0][first:], guides[first:], z, states[first], d)


if __name__ == "__main__":
    main()
