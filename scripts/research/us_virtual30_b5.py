"""Separate changes in the eligible slate from the pilot preview convention, off-line."""

from collections import Counter

import numpy as np
import pandas as pd

from scripts.research import us_virtual30_replay as sim
from scripts.research.us_virtual30_train import DOC, OUT


def rank_only():
    """Same enlarged slate and blended ranks as E74 without the slope adjustment."""
    cols = [
        "date",
        "symbol",
        "long_rank",
        "long_probability",
        "long_auc",
        "oracle_rank",
        "long_model_sha256",
        "fold_start",
        "win",
        "tail",
        "early",
        "ev",
    ]
    pool = pd.read_parquet(OUT / "enhanced.parquet", columns=cols)
    pool = pool[pool.long_rank.le(20) & pool.long_probability.gt(0.5) & pool.long_auc.ge(0.5)].copy()
    pool["quota"] = pool.long_rank.le(10).groupby(pool.date).transform("sum")
    ranks = pool.groupby("date")[["long_rank", "oracle_rank"]].rank()
    pool["criterion"] = ranks.sum(axis=1)
    pool = pool.sort_values(["date", "criterion", "oracle_rank", "symbol"])
    pool = pool[pool.groupby("date").cumcount() < pool.quota].copy()
    z = pool.groupby("date")[["win", "tail", "early"]].rank()
    pool["joint"] = (z.win + z["tail"] - z.early - (pool.quota + 1) / 2) * 2 / 3 / (pool.quota - 1).clip(lower=1)
    return pool


def controls(fresh=False):
    prices = sim.b.Prices({s: pd.read_parquet(OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    cal = prices.dates
    origin = cal.get_loc(pd.Timestamp("2021-01-04"))
    start = cal.get_loc(pd.Timestamp("2026-01-02")) if fresh else origin
    archive = sim.tapes(origin, True)
    div = sim.dividends()
    signals = sim.get_slates(prices)
    for row in rank_only().itertuples(index=False):
        signals[row.date]["blend"].append(row)
    variants = {
        "B29": ("base", False),
        "B29_pilote_E74": ("base", True),
        "rangs": ("blend", False),
        "rangs_pilote_E74": ("blend", True),
        "B5_pilote_B29": ("B5", False),
        "E74-B5": ("B5", True),
        "E74-C5": ("C5", True),
    }
    guides = {key: sim.Guide() for key in variants}
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in variants}
    stats = Counter()
    events = []
    nav = []
    spy = prices.close[:, prices.cols["SPY"]]
    for j, i in enumerate(range(start, len(cal))):
        day, entry = cal[i - 1], cal[i].date()
        groups = signals[day]
        assert len({len(groups[tag]) for tag, _ in variants.values()}) == 1
        names = {r.symbol for tag, _ in variants.values() for r in groups[tag]}
        held = {s for g in guides.values() for s in g.book.held}
        ctx = (day, j, entry, *sim.inspect(prices, i, names, held, stats))
        plans = {k: guides[k].plan(ctx, groups[tag], early=early) for k, (tag, early) in variants.items()}
        targets = {}
        for k, book in books.items():
            if not j:
                book.mixed.observe(book, spy[i - 1], {})
            targets[k] = {s: v * book.mixed.factor for s, v in sim.scale(plans[k]).items()}
            held.update(book.held)
        proposed = {s for t in targets.values() for s in t}
        # A counterfactual path can own NVDA on its split date. Convert open
        # lots before execution, keeping the previous day's signals untouched.
        adjusted = held.copy()
        for s in held:
            ratio = prices.split[i, prices.cols[s]]
            if ratio == 1:
                continue
            assert ratio >= 1 and ratio.is_integer(), (day, s, ratio)
            for book in [*books.values(), *(g.book for g in guides.values())]:
                if s not in book.held:
                    continue
                lot = book.held[s]
                for field in ("qty", "trimmed"):
                    if field in lot:
                        lot[field] *= int(ratio)
                for field in ("price", "stop"):
                    lot[field] /= ratio
                if book.mixed and s in book.mixed.pending:
                    book.mixed.pending[s] *= int(ratio)
            adjusted.remove(s)
            proposed.add(s)
            print("Split", entry, s, ratio)
        px, paths, n = sim.market(prices, i, proposed, adjusted, archive, stats, events)
        assert held.issubset(px)
        args = (entry, j + 1, px, paths, n, div[entry])
        for k, book in books.items():
            g = guides[k]
            wishes = plans[k]["targets"]
            if g.book.held or g.book.claims or wishes:
                filled = g.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
                g.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
                g.book.orders.clear()
            if book.held or book.claims or targets[k]:
                book.settle(*args, targets[k])
            book.mixed.observe(book, spy[i], {s: paths[s][-1, 2] for s in book.held})
        nav.append({"date": cal[i], **{k: v.nav for k, v in books.items()}})
    curves = pd.DataFrame(nav).set_index("date")
    if fresh:
        assert all(not b.held for b in books.values())
        print("Fresh start", (100 * (curves.iloc[-1] / sim.CAPITAL - 1)).round(2))
        curves.to_csv(OUT / "controle_b5_2026.csv")
        return
    ref = pd.read_csv(OUT / "principal/nav.csv", parse_dates=["date"], index_col="date")
    for key in ["E74-B5", "E74-C5", "B29"]:
        np.testing.assert_allclose(curves[key], ref["E28-B29" if key == "B29" else key], rtol=0, atol=1e-7)
    curves.to_csv(OUT / "controle_b5.csv")
    annual = curves.groupby(curves.index.year).last()
    results = annual / annual.shift().fillna(sim.CAPITAL) - 1
    print((100 * results.T).round(2).to_string())
    results.T.assign(final=annual.iloc[-1]).to_csv(DOC / "controle_b5.csv", sep=";", decimal=",", encoding="utf-8-sig")
    print(annual.iloc[-1].round(2))


def attribution():
    """Audit realized P&L by rank on the signal date, not the execution date."""
    nav = pd.read_csv(OUT / "principal/nav.csv", parse_dates=["date"], index_col="date")
    orders = pd.read_parquet(OUT / "principal/orders.parquet")
    closed = orders.dropna(subset=["pnl"]).copy()
    closed["entry"] = pd.to_datetime(closed.entry)
    closed["day"] = pd.to_datetime(closed.day)
    slate = pd.read_parquet(OUT / "slates.parquet", filters=[("signal", "==", "B5")])
    i = nav.index.get_indexer(slate.date)
    assert (i >= 0).all() and (i + 1 < len(nav)).all()
    slate["entry"] = nav.index[i + 1]
    key = ["entry", "symbol"]
    trades = closed[closed["mode"] == "E74-B5"].merge(
        slate[key + ["date", "oracle_rank", "long_rank", "long_probability"]], how="left", on=key, validate="1:1"
    )
    assert trades.long_rank.between(1, 20).all()
    trades["commun_E33"] = pd.MultiIndex.from_frame(trades[key]).isin(
        pd.MultiIndex.from_frame(closed[closed["mode"] == "E33"][key])
    )
    trades["tranche"] = np.where(trades.long_rank <= 10, "01 à 10", "11 à 20")
    trades["annee"] = trades.entry.dt.year
    trades["gagnant"] = trades.pnl > 0
    stats = trades.groupby(["annee", "tranche"]).agg(
        achats=("pnl", "size"), gagnantes=("gagnant", "sum"), net_usd=("pnl", "sum")
    )
    stats.to_csv(DOC / "rangs_b5.csv", sep=";", decimal=",", encoding="utf-8-sig")
    current = trades[trades.annee == 2026].sort_values("entry")
    assert len(current) == 158 and current.commun_E33.sum() == 43
    current[
        ["date", "entry", "day", "symbol", "long_rank", "oracle_rank", "tranche", "commun_E33", "reason", "pnl"]
    ].to_csv(DOC / "achats_b5_2026.csv", sep=";", decimal=",", encoding="utf-8-sig", index=False)
    print(stats.tail(6))
    print(current.nlargest(5, "pnl").pnl.sum(), current.pnl.sum())
    fresh = pd.read_csv(OUT / "controle_b5_2026.csv", index_col="date")
    result = pd.read_csv(DOC / "controle_b5.csv", sep=";", decimal=",", index_col=0)
    result["depart_2026"] = fresh.iloc[-1] / sim.CAPITAL - 1
    assert not result.isna().any().any()
    result.to_csv(
        DOC / "controle_b5.csv", sep=";", decimal=",", encoding="utf-8-sig", index_label="variante", float_format="%.8f"
    )


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        controls()
        controls(fresh=True)
        attribution()
