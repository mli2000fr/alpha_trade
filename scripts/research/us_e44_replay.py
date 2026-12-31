"""Replay each account independently on frozen B29 guides and paired starts."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e44_regime import ARMS, DOC, EARLY, OUT, e, factor, prior, seal


def verify():
    seal()
    e.freeze(
        OUT / "allocation.json",
        [OUT / "protocol.json", DOC / "regimes.csv", DOC / "proposals.csv", Path("scripts/research/us_e44_replay.py")],
    )


def simulate(ref, days, guides, z, states, periods):
    weights = {a: prior.allocate(guides, z, z[a].to_numpy()) for a in ARMS}
    first = ref.index.searchsorted(EARLY)
    if weights["B29"][first:] != guides[first:]:
        raise ValueError("Missing pilot guide")
    archived = pd.read_csv(prior.OUT / "equity.csv", index_col=0, parse_dates=True)
    records, orders, paths = [], [], {}
    for period, i, j in periods:
        subset = z.loc[z.i.ge(i) & z.i.lt(j)]
        for bp in prior.FEES:
            for a in ARMS:
                row, nav, events = e.e41.account(days[i:j], weights[a][i:j], states[i][bp], bp, a)
                curve = pd.Series(np.r_[row["initial"], nav], index=ref.index[i : j + 1])
                if a == "B29":
                    np.testing.assert_allclose(curve, ref[f"B29_{bp}"].iloc[i : j + 1], atol=1e-6, rtol=0)
                if period in ("early", "main", "continuous", "winter"):
                    name = f"{period}_{a}_{bp}"
                    if a in prior.ARMS and period != "winter":
                        np.testing.assert_allclose(curve, archived.loc[curve.index, name], atol=1e-6, rtol=0)
                    paths[name] = curve
                    g = pd.DataFrame(events)
                    book = prior.lots(g, pd.Series(row))
                    if not book.index.isin(pd.MultiIndex.from_frame(subset[["entry", "symbol"]])).all():
                        raise ValueError("Purchase outside pilot")
                    if a == "B29":
                        base = book
                    row.update(prior.compare(book, base))
                    orders.append(g.assign(period=period, bp=bp, arm=a))
                row.update(
                    period=period,
                    start=ref.index[i].date(),
                    end_date=ref.index[j].date(),
                    sessions=j - i,
                    proposals=len(subset),
                    reduced=subset[a].lt(1).sum(),
                )
                records.append(row)
    data = pd.DataFrame(records)
    idx = ["period", "start", "arm", "bp"]
    prev = pd.read_csv(prior.DOC / "accounts.csv", parse_dates=["start"])
    data["start"] = pd.to_datetime(data.start)
    cols = ["initial", "end", "ret", "intraday_dd", "buys", "large", "fees", "exposure"]
    pd.testing.assert_frame_equal(
        data[data.arm.isin(prior.ARMS)].set_index(idx)[cols].sort_index(),
        prev.set_index(idx)[cols].sort_index(),
        rtol=0,
        atol=1e-6,
    )
    data.to_csv(DOC / "accounts.csv", index=False)
    pd.DataFrame(paths).sort_index().to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    return data


def roll_states(calendar, z, offset):
    if offset <= 0 or offset >= len(calendar):
        raise ValueError("Nonzero shift required")
    if not calendar.index.take(z.i).equals(pd.Index(z.date)):
        raise ValueError("Mismatched calendar")
    return np.roll(calendar.to_numpy(), offset)[z.i.to_numpy()]


def placebos(days, guides, z, books, calendar):
    rng = np.random.default_rng(44044)
    rows = []
    for offset in rng.choice(np.arange(1, len(days)), size=99, replace=False):
        states = roll_states(calendar, z, offset)
        weights = prior.allocate(guides, z, factor(z, states))
        for bp, b in books.items():
            r, _, _ = e.e41.account(days, weights, b, bp, "shift")
            rows.append([offset, bp, r["end"], r["intraday_dd"], r["exposure"], r["large"], (states == 2).sum()])
    pd.DataFrame(rows, columns=["offset", "bp", "end", "dd", "exposure", "large", "severe"]).to_csv(
        DOC / "shifts.csv", index=False
    )


def main():
    verify()
    ref, _, state, guides, proposals = e.e41.load()
    pd.testing.assert_frame_equal(proposals, pd.read_csv(e.e41.DOC / "proposals.csv", float_precision="round_trip"))
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    orig = pd.read_csv(prior.DOC / "proposals.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(z[orig.columns], orig, check_exact=True)
    periods = list(prior.windows(ref.index))
    states = prior.snapshots(ref, state[0], guides, state[3], {i for _, i, _ in periods})
    data = simulate(ref, state[0], guides, z, states, periods)
    print(
        data.query("period=='main' and bp==8")[["arm", "end", "intraday_dd", "winner_share", "reduced"]]
        .round(5)
        .to_string(index=False),
        flush=True,
    )
    first = ref.index.searchsorted(e.START)
    z = z[z.i.ge(first)].copy()
    z["i"] -= first
    cal = pd.read_csv(DOC / "regimes.csv", index_col="date").state.loc["2023-01-01":]
    if cal.index.tolist() != [d.signal for d in state[0][first:]]:
        raise ValueError("Wrong rotation calendar")
    placebos(state[0][first:], guides[first:], z, states[first], cal)


if __name__ == "__main__":
    main()
