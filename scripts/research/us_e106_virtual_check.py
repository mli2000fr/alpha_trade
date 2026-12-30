"""Read-only comparison of virtual decisions with archived E98 votes and E105 reviews."""

from types import SimpleNamespace

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e98_replay import DOC, source
from scripts.research.us_e106_replay import old, read
from service.q051_paper import e83, e98


def main():
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
    p = m.prices
    votes = read("votes", DOC)
    names = e83.NAMES
    plans = {}
    for t in votes.itertuples():
        g = plans.setdefault((t.offset, t.entry), {n: {"proposals": []} for n in names})
        for n in names:
            if getattr(t, n) > 0:
                g[n]["proposals"].append({"symbol": t.symbol, "weight": getattr(t, n)})
    weights = read("weights", source.prev.DOC).query("arm=='A'")
    voices = {(t.offset, t.bp, t.entry): [getattr(t, n) for n in names] for t in weights.itertuples()}
    ref = read("requests")
    expect = {}
    for t in ref.sort_values("rank").itertuples():
        expect.setdefault((t.offset, t.bp, t.entry), []).append((t.symbol, t.votes, t.A))
    checked = 0
    for (offset, bp), df in read("pilots", source.DOC).groupby(["offset", "bp"]):
        marks = [[20000.0] * 5]
        for t in df.itertuples():
            k = offset, bp, t.entry
            guides = plans.get((offset, t.entry), {n: {"proposals": []} for n in names})
            cold = {"guides": guides, "levels": [getattr(t, "penalty_" + n) * 4 for n in names], "marks": marks}
            i = p.dates.get_loc(pd.Timestamp(t.entry))
            prices = SimpleNamespace(cols=p.cols, close=p.close[:i], split=p.split[:i])
            actual, _ = e98.proposals(cold, voices[k], prices)
            desired = expect.pop(k, [])
            for a, (s, v, w) in zip(actual, desired, strict=True):
                assert a["symbol"] == s and a["votes"] == v and abs(a["weight"] - w) < 1e-12, (k, a, (s, v, w))
                checked += 1
            marks.append([getattr(t, n) for n in names])
    assert not expect
    print("proposals", checked)
    reviews = read("reviews").query('arm=="B"')
    for r in reviews.itertuples():
        book = SimpleNamespace(held={r.symbol: {"entry": r.entry, "index": 1, "price": r.buy, "stop": r.previous}})
        log = []
        e98.protect(book, 5, p.dates.get_loc(pd.Timestamp(r.decision)), p, log)
        assert len(log) == 1 and log[0]["level"] == r.level
    print("reviews", len(reviews))


if __name__ == "__main__":
    main()
