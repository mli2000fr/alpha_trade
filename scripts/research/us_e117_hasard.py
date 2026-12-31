"""E117. Replay matched placebo schedules against the frozen E116-C calendar."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e116_b5 as study
from scripts.research.us_e116_b5 import CONTROL, ref, sim, stats

OUT = sim.OUT / "e117"
SRC = study.CACHE / "principal"
DOC = Path("doc/backtesting/us_e117_hasard_20261231")
C = "E116-C"
GROUPS = ("toutes", "mesurables", "rotation")
N = 999
SEED = 117


def decisions():
    d = pd.read_parquet(SRC / "decisions.parquet")
    d = d.loc[d["mode"].eq(C) & d.propositions.gt(0)].copy()
    d.entry = pd.to_datetime(d.entry)
    d = d.set_index("entry").sort_index()
    assert d.index.is_unique and (d.date < d.index).all()
    assert np.array_equal(d.factor, np.where(d.delta.le(0), 0.5, 1.0))
    return d


def schedules(d, n=N, seed=SEED):
    rng = np.random.default_rng(seed)
    cut = d.factor.eq(0.5)
    masks = {CONTROL: np.zeros(len(d), bool), C: cut}
    for year in d.index.year.unique():
        masks[f"neutralise_{year}"] = cut & (d.index.year != year)
    frames = [pd.DataFrame(masks, index=d.index)]
    for group in GROUPS:
        matrix = np.zeros((len(d), n), bool)
        eligible = d if group == "toutes" else d.loc[d.delta.notna()]
        for _, block in eligible.groupby([eligible.index.year, "propositions"]):
            loc = d.index.get_indexer(block.index)
            original = cut.iloc[loc].to_numpy()
            size = len(loc)
            if group == "rotation":
                shifts = rng.integers(size, size=n)
                values = original[(np.arange(size)[:, None] - shifts) % size]
            else:
                values = original[rng.random((size, n)).argsort(axis=0)]
            assert (values.sum(axis=0) == original.sum()).all()
            matrix[loc, :] = values
        assert (matrix.sum(axis=0) == cut.sum()).all()
        assert (d.propositions.to_numpy() @ matrix == d.propositions[cut].sum()).all()
        frames.append(pd.DataFrame(matrix, index=d.index, columns=[f"{group}_{k:03d}" for k in range(n)]))
    return pd.concat(frames, axis=1)


def replay(masks):
    with sim.profile_scope("q051_b_witness_v1"):
        p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
        return run(masks, p, sim.get_slates(p), sim.dividends(), sim.tapes(p.dates.get_loc(ref.START), True))


def run(masks, p, slates, div, archive):
    start, fee = ref.CASES["principal"]
    first = p.dates.get_loc(start)
    dates = p.dates[first:]
    d = decisions()
    assert d.index.equals(masks.index) and masks.index.isin(dates).all()
    expected = d.achats.reindex(dates, fill_value="").tolist()
    factors = np.where(masks.reindex(dates, fill_value=False), 0.5, 1.0).tolist()
    guide = sim.Guide()
    spy = p.close[:, p.cols["SPY"]]
    books = [sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for _ in masks]
    for b in books:
        b.fee = fee
        b.mixed.observe(b, spy[first - 1], {})
    counts, events = Counter(), []
    nav = np.empty((len(dates), len(books)))
    expo = np.zeros(len(books))
    for j, i in enumerate(range(first, len(p.dates))):
        day, entry = p.dates[i - 1], p.dates[i].date()
        slate = slates[day]["B5"]
        held = set(guide.book.held)
        ctx = (day, j, entry, *sim.inspect(p, i, {r.symbol for r in slate}, held, counts))
        plan = guide.plan(ctx, slate, early=True)
        budget = sim.scale(plan)
        assert ",".join(sorted(budget)) == expected[j]
        for b in books:
            held.update(b.held)
        proposed = set(budget)
        unchanged = ref.convert(p, i, [*books, guide.book], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, counts, events)
        args = (entry, j + 1, px, paths, n, div[entry])
        wishes = plan["targets"]
        if wishes or guide.book.held or guide.book.claims:
            filled = guide.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
            guide.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
            guide.book.orders.clear()
        for k, b in enumerate(books):
            if budget or b.held or b.claims:
                targets = {s: q * factors[j][k] * b.mixed.factor for s, q in budget.items()}
                b.settle(*args, targets)
            marks = {s: paths[s][-1, 2] for s in b.held}
            b.mixed.observe(b, spy[i], marks)
            assert len(b.held) <= 5
            expo[k] += sum(lot["qty"] * marks[s] for s, lot in b.held.items()) / b.nav
            nav[j, k] = b.nav
        if j in (499, 999, 1499):
            print(masks.columns[0], j + 1, flush=True)
    for b in books:
        assert not b.held and abs(sim.CAPITAL + sum(t.get("pnl", 0) for t in b.orders) - b.interest - b.nav) < 1e-5
        assert all(t["qty"] > 0 and t["qty"] % 1 == 0 for t in b.orders)
        assert abs(b.fees - sum(t["price"] * t["qty"] * fee for t in b.orders)) < 1e-5
    curves = pd.DataFrame(nav, index=dates, columns=masks.columns)
    metrics = stats(curves)
    metrics["exposition"] = expo / len(dates)
    metrics["achats"] = [b.closed for b in books]
    metrics["frais"] = [b.fees for b in books]
    return curves, metrics


def main():
    masks = schedules(decisions())
    workers = 6
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(
            pool.map(replay, [masks.iloc[:, idx] for idx in np.array_split(np.arange(len(masks.columns)), workers)])
        )
    curves = pd.concat([p[0] for p in parts], axis=1)
    metrics = pd.concat([p[1] for p in parts])
    old = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    assert curves.index.equals(old.index) and curves.columns.equals(masks.columns)
    np.testing.assert_allclose(curves[[CONTROL, C]], old[[CONTROL, C]], atol=1e-7, rtol=0)
    OUT.mkdir(exist_ok=True, parents=True)
    curves.to_parquet(OUT / "courbes.parquet")
    masks.to_parquet(OUT / "reductions.parquet")
    metrics.to_csv(OUT / "bilan.csv", index_label="compte")
    print(metrics.groupby(metrics.index.str.split("_").str[0])[["final", "repli_max", "exposition"]].median())


if __name__ == "__main__":
    main()
