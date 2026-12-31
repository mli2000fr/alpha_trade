"""E30. Offline, close-time switch between B29 and frozen E26 sizing."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e27_robustesse as base
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e7_report import bootstrap

DOC = Path("doc/backtesting/us_e30_trajectoires_20261226")
ROOT = base.prior.OUT.parents[1]
OUT = ROOT / "us_e30_trajectoires/20261226-v1"
MARKET = ROOT / "us_e12_regimes/20261223-v1/features.csv"
EARLY = ROOT / "us_e16_collectif/20261223-v1/features.csv"
SCORES = base.h.OUT / "candidates.parquet"
ETF = ROOT / "us_sector_residual_reversion/20261019-v1/etf-bars.parquet"
PILOT = base.prior.OUT / "pilot.parquet"
EQUITY = base.prior.OUT / "equity.csv"
VOTES = ["trend", "calm", "breadth", "performance", "decline", "sectors"]
ARMS = ["B29", "E26", "E30", "simple", "no_sector", "opposite", "snapshot"]
CAPITALS = (4000, 100000)


def verify():
    sources = {
        MARKET.parent / "protocol.json": [ETF, base.SPY],
        DOC.parent / "us_e12_regimes_20261223/manifest.json": [MARKET],
        DOC.parent / "us_e16_collectif_20261223/manifest.json": [EARLY],
        base.h.DOC / "manifest.json": [SCORES],
        base.prior.DOC / "manifest.json": [PILOT, EQUITY, base.prior.OUT / "scores.parquet"],
    }
    inputs = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources]
    for manifest, files in sources.items():
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        for p in files:
            if digest(p) != expected[p]:
                raise ValueError(f"Archive modifiée {p}")
            inputs.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Protocole E30 modifié")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def vote(series):
    frame = pd.concat(series, axis=1)
    return frame.gt(0).sum(axis=1).gt(frame.shape[1] / 2).astype(float).where(frame.notna().all(axis=1))


def trajectories(spy, etf, rising, net, score):
    """Positive margins count towards using E26. Incomplete families abstain."""
    daily = spy.pct_change(fill_method=None)
    margins = {
        "trend": {n: spy / spy.rolling(n).mean() - 1 for n in (5, 20, 60, 200)},
        "calm": {n: 0.20 - daily.rolling(n).std() * np.sqrt(252) for n in (5, 10, 20)},
        "breadth": {n: 0.5 - rising.rolling(n).mean() for n in (5, 10, 20)},
        "performance": {n: -net.rolling(n, min_periods=int(np.ceil(n * 0.8))).mean() for n in (3, 5, 10, 20)},
        "decline": {n: score.shift(n) - score for n in (3, 5, 10)},
    }

    def sector_margin(n):
        change = etf.pct_change(n, fill_method=None)
        lag = change.lt(spy.pct_change(n, fill_method=None), axis=0).mean(axis=1)
        good = etf.rolling(n + 1).count().eq(n + 1).all(axis=1)
        return (lag - 0.5).where(good)

    margins["sectors"] = {n: sector_margin(n) for n in (5, 20, 60)}
    v = pd.DataFrame({name: vote(list(items.values())) for name, items in margins.items()})
    v["points"] = v[VOTES].sum(axis=1)
    v["E30"] = v.points.ge(4)
    v["no_sector"] = v[VOTES[:-1]].sum(axis=1).ge(4)
    v["opposite"] = ~v.E30
    v["simple"] = margins["trend"][200].ge(0) & margins["calm"][20].gt(0)
    snap = [daily, 0.20 / np.sqrt(252) - daily.abs(), 0.5 - rising, -net, score.shift() - score, sector_margin(1)]
    v["snapshot"] = pd.concat(snap, axis=1).gt(0).sum(axis=1).ge(4)
    for name, items in margins.items():
        for n, value in items.items():
            v[f"{name}_{n}"] = value
    return v


def inputs():
    x = pd.read_parquet(base.SPY).set_index("date", verify_integrity=True).sort_index()
    spy = x.adj_close.fillna(x.close).where(x.is_filled.eq(0)).loc["2020":]
    raw = pd.read_parquet(ETF)
    etf = raw[raw.is_filled.eq(0)].pivot(index="date", columns="symbol", values="close").reindex(spy.index)
    market = pd.read_csv(MARKET, index_col="date", parse_dates=True, usecols=["date", "rising"])
    early = pd.read_csv(EARLY, index_col="date", parse_dates=True, usecols=["date", "net1"])
    if not (spy > 0).all() or etf.shape[1] != 11 or not market.index.equals(early.index):
        raise ValueError("Couverture marché")
    if not spy.loc[market.index[0]:market.index[-1]].index.equals(market.index):
        raise ValueError("Calendrier incomplet")
    candidates = pd.read_parquet(SCORES, columns=["date", "symbol", "selected", "long_probability"])
    selected = candidates[candidates.selected]
    if selected.duplicated(["date", "symbol"]).any() or not selected.long_probability.between(0, 1).all():
        raise ValueError("Scores LONG")
    mean = selected.groupby("date").long_probability.mean().reindex(spy.index)
    daily = trajectories(spy, etf, market.rising.reindex(spy.index), early.net1.reindex(spy.index), mean)
    pool = pd.read_parquet(PILOT)
    ranks = pd.read_parquet(base.prior.OUT / "scores.parquet", columns=["date", "symbol", "matched_rank"])
    pool = pool.merge(ranks, on=["date", "symbol"], how="left", validate="1:1")
    np.testing.assert_array_equal(base.sizes(pool.matched_rank, *base.CENTRE), pool.matched)
    assert pool.reference.eq(1).all() and pool.ready.equals(pool.matched_rank.notna())
    return daily.loc["2022-01-03":"2026-09-30"], pool, selected


def prepare(daily, pool, selected):
    schedule = base.load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    dates = pd.DatetimeIndex([str(d.day) for d in schedule])
    ref = pd.read_csv(EQUITY, index_col=0, parse_dates=[0])
    signals = pd.DatetimeIndex([d.signal for d in days])
    if not dates.equals(ref.index) or not dates[first-1:-1].equals(signals) or not signals.equals(daily.index):
        raise ValueError("Calendrier du pilote")
    assert signals.take(pool.j).equals(pd.DatetimeIndex(pool.date))
    slates = selected.groupby("date").symbol.agg(set).to_dict()
    books = {(c, bp): base.Book("account", base.CFG, c, bp / 10000, base.ARGS.margin_interest_annual)
             for c in CAPITALS for bp in base.FEES}
    pilot = base.Book("pilot", base.CFG, base.CFG.capital, 0.0008, base.ARGS.margin_interest_annual)
    history = []
    original = base.plan(pool, pool.reference, len(days))
    for j, d in enumerate(schedule):
        guide = base.guide_day(pilot, history, d, base.ranking(d, pilot)[0])
        if j < first:
            for (c, bp), book in books.items():
                base.advance(book, d, guide)
                if c == 4000:
                    assert abs(book.nav - ref[f"reference_{bp}"].iloc[j]) < 1e-6
        else:
            assert list(guide.items()) == list(original[j-first].items())
            assert set(d.names) == slates.get(pd.Timestamp(d.signal), set())
    return books, days, ref.iloc[first:]


def factors(pool, gate):
    return np.where(gate, pool.matched, 1.0)


def placebos(pool, gate):
    idx = np.flatnonzero(pool.matched.to_numpy() < 1)
    for shift in range(1, len(idx)):
        mask = np.zeros(len(pool), dtype=bool)
        mask[idx] = np.roll(gate[idx], shift)
        yield shift, factors(pool, mask)

def replay():
    verify()
    daily, pool, selected = inputs()
    books, days, ref = prepare(daily, pool, selected)
    daily.to_csv(DOC / "signals.csv", index_label="date")
    print("verified", len(days), len(pool), flush=True)
    gates = {arm: pool.date.map(daily[arm]).to_numpy() for arm in ARMS[2:]}
    masks = {"B29": pool.reference, "E26": pool.matched, **{a: factors(pool, g) for a, g in gates.items()}}
    pool[["date", "symbol", "weight", "matched_rank"]].assign(**masks).to_csv(DOC / "decisions.csv", index=False)
    rows, paths, events = [], {}, []
    for arm, coefficients in masks.items():
        guides = base.plan(pool, coefficients, len(days))
        for (c, bp), book in books.items():
            row, nav, orders = base.follow(days, guides, book, bp, arm, np.ones(len(days)), 0)
            for k in ("shift", "guides_scaled", "buys_scaled"):
                del row[k]
            if c == 4000 and arm in ("B29", "E26"):
                key = "reference" if arm == "B29" else "matched"
                np.testing.assert_allclose(nav, ref[f"{key}_{bp}"], atol=1e-6, rtol=0)
            receipts = pd.DataFrame(orders).assign(mode="account", arm=arm, bp=bp, capital=c)
            assert base.reconcile(receipts) == row["closed"]
            events.append(receipts)
            rows.append(dict(row, capital=c, reduced=int(np.sum(coefficients < 1))))
            paths[f"{arm}_{c}_{bp}"] = np.r_[book.nav, nav]
        print(arm, [round(x["end"], 2) for x in rows[-4:]], flush=True)
    pd.concat(events, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    pd.DataFrame(rows).to_csv(DOC / "portfolios.csv", index=False)
    nav = pd.DataFrame(paths, index=daily.index[:1].append(ref.index))
    nav.to_csv(OUT / "equity.csv", index_label="date")
    ret = nav.pct_change(fill_method=None).iloc[1:]
    diff = pd.DataFrame({f"{a}_{bp}": 10000 * (ret[f"E30_100000_{bp}"] - ret[f"{a}_100000_{bp}"])
                         for bp in base.FEES for a in ("B29", "E26")})
    pd.concat([bootstrap(diff, b) for b in (10, 20, 40)]).to_csv(DOC / "bootstrap.csv", index=False)
    controls = []
    for shift, f in placebos(pool, gates["E30"]):
        guides = base.plan(pool, f, len(days))
        for bp in base.FEES:
            r, _, _ = base.follow(days, guides, books[100000, bp], bp, "shift", np.ones(len(days)), shift)
            controls.append(r)
        if shift % 25 == 0:
            print("shift", shift, flush=True)
    pd.DataFrame(controls).to_csv(OUT / "controls.csv", index=False)


if __name__ == "__main__":
    replay()
