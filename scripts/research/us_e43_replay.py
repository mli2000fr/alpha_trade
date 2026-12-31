"""Paired B29, E42 and E43 replays. Clone B29 at each test boundary."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e41_review import lots
from scripts.research.us_e42_replay import allocate
from scripts.research.us_e43_deux_tailles import ARMS, DOC, EARLY, FEES, OUT, e, seal

engine = e.e41.engine


def verify():
    seal()
    e.freeze(
        OUT / "allocation.json",
        [
            OUT / "protocol.json",
            DOC / "training.csv",
            DOC / "choices.csv",
            DOC / "proposals.csv",
            Path("scripts/research/us_e43_replay.py"),
        ],
    )


def windows(index):
    quarters = index[:-1].to_period("Q")
    starts = [quarters.get_loc(q).start for q in quarters.unique() if q >= EARLY.to_period("Q")]
    bounds = starts + [len(index) - 1]
    yield "early", index.searchsorted(EARLY), index.searchsorted(e.START)
    yield "main", index.searchsorted(e.START), bounds[-1]
    yield "continuous", starts[0], bounds[-1]
    yield "winter", index.get_loc(e.e41.HIGH), index.get_loc(e.e41.LOW)
    for n in (1, 2, 4):
        for i in range(len(bounds) - n):
            yield f"q{n}", bounds[i], bounds[i + n]


def snapshots(ref, days, guides, initial, starts):
    books = {bp: engine.fork(b) for bp, b in initial.items()}
    result = {}
    for i, (day, g) in enumerate(zip(days, guides, strict=True)):
        if i in starts:
            result[i] = {bp: engine.fork(b) for bp, b in books.items()}
            for bp, b in books.items():
                np.testing.assert_allclose(b.nav, ref[f"B29_{bp}"].iloc[i], atol=1e-6, rtol=0)
        for b in books.values():
            engine.advance(b, day, g)
    return result


def compare(book, base):
    winners = base.loc[base.big]
    kept = book.reindex(winners.index)
    return {
        "same": book.index.isin(base.index).sum(),
        "kept": kept.big.eq(True).sum(),
        "winner_pnl": kept.pnl.sum(),
        "winner_share": kept.pnl.sum() / winners.pnl.sum() if len(winners) else np.nan,
        "losses": -book.pnl.clip(upper=0).sum(),
        "profit": book.pnl.clip(lower=0).sum(),
    }


def replay(ref, days, guides, z, states, periods):
    weights = {a: allocate(guides, z, z[a].to_numpy()) for a in ARMS}
    first = ref.index.searchsorted(EARLY)
    if weights["B29"][first:] != guides[first:]:
        raise ValueError("Incomplete B29 allocation")
    prev = pd.read_csv(e.OUT / "equity.csv", index_col=0, parse_dates=True)
    known = pd.read_csv(e.DOC / "sensitivity.csv").query('mode=="only" and item=="0.5"').set_index("bp")
    rows, orders, paths = [], [], {}
    for kind, i, j in periods:
        mask = z.i.ge(i) & z.i.lt(j)
        for bp in FEES:
            for a in ARMS:
                row, nav, events = e.e41.account(days[i:j], weights[a][i:j], states[i][bp], bp, a)
                curve = pd.Series(np.r_[row["initial"], nav], index=ref.index[i : j + 1])
                if a == "B29":
                    np.testing.assert_allclose(curve, ref[f"B29_{bp}"].iloc[i : j + 1], atol=1e-6, rtol=0)
                if kind == "main":
                    if a == "E43":
                        np.testing.assert_allclose(
                            [row["end"], row["intraday_dd"]],
                            known.loc[bp, ["end", "dd"]].to_numpy(float),
                            atol=1e-6,
                            rtol=0,
                        )
                    else:
                        np.testing.assert_allclose(curve, prev[f"{a}_{bp}"], atol=1e-6, rtol=0)
                if kind in ("main", "continuous", "early"):
                    paths[f"{kind}_{a}_{bp}"] = curve
                    g = pd.DataFrame(events)
                    book = lots(g, pd.Series(row))
                    if a == "B29":
                        base = book
                    row.update(compare(book, base))
                    orders.append(g.assign(period=kind, bp=bp, arm=a))
                row.update(
                    period=kind,
                    start=ref.index[i].date(),
                    end_date=ref.index[j].date(),
                    sessions=j - i,
                    proposals=mask.sum(),
                    reduced=z.loc[mask, a].lt(1).sum(),
                )
                rows.append(row)
    data = pd.DataFrame(rows)
    data.to_csv(DOC / "accounts.csv", index=False)
    pd.DataFrame(paths).sort_index().to_csv(OUT / "equity.csv", index_label="date")
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    return data


def restoration(z, arm):
    diff = z[arm].ne(z.E43)
    for key in ("symbol", "quarter"):
        for name in sorted(z.loc[diff, key].unique()):
            yield key, name, z.E43.where(z[key].ne(name), z[arm])


def stress(days, guides, z, initial, summary):
    rows = []
    for arm in ["B29", "E42"]:
        effects = {bp: {} for bp in FEES}
        for key, name, values in restoration(z, arm):
            weights = allocate(guides, z, values.to_numpy())
            for bp, b in initial.items():
                r, _, _ = e.e41.account(days, weights, b, bp, "restore")
                value = r["end"]
                effect = summary.loc[("E43", bp), "end"] - value
                if key == "symbol":
                    effects[bp][name] = effect
                rows.append(
                    [arm, bp, key, name, value, effect, value - summary.loc[(arm, bp), "end"], r["intraday_dd"]]
                )
        for bp, b in initial.items():
            top = sorted(effects[bp], key=effects[bp].get, reverse=True)[:5]
            values = z.E43.where(~z.symbol.isin(top), z[arm])
            weights = allocate(guides, z, values.to_numpy())
            r, _, _ = e.e41.account(days, weights, b, bp, "restore")
            value = r["end"]
            rows.append(
                [
                    arm,
                    bp,
                    "top5",
                    " ".join(top),
                    value,
                    summary.loc[("E43", bp), "end"] - value,
                    value - summary.loc[(arm, bp), "end"],
                    r["intraday_dd"],
                ]
            )
    pd.DataFrame(rows, columns=["control", "bp", "group", "item", "end", "effect", "delta", "dd"]).to_csv(
        DOC / "restored.csv", index=False
    )


def main():
    verify()
    ref, _, state, guides, proposals = e.e41.load()
    pd.testing.assert_frame_equal(proposals, pd.read_csv(e.e41.DOC / "proposals.csv", float_precision="round_trip"))
    days = state[0]
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    periods = list(windows(ref.index))
    states = snapshots(ref, days, guides, state[3], {i for _, i, _ in periods})
    data = replay(ref, days, guides, z, states, periods)
    print(
        data.query("period in ['early','main','continuous','winter'] and bp==8")[
            ["period", "arm", "end", "ret", "intraday_dd", "reduced"]
        ]
        .round(5)
        .to_string(index=False),
        flush=True,
    )
    first = ref.index.searchsorted(e.START)
    main_z = z.loc[z.i.ge(first)].copy()
    main_z["i"] -= first
    stress(days[first:], guides[first:], main_z, states[first], data.query("period=='main'").set_index(["arm", "bp"]))


if __name__ == "__main__":
    main()
