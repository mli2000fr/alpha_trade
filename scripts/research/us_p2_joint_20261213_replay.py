"""Frozen P2 vs P1-A. Uses only verified local research tapes."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_t3_p1_risk_20261213 as p1
from scripts.research.us_p2_joint_20261213 import HEADS, OUT, PLAN, YEARS

st = p1.st


def load_market():
    # Windows checkout may use CRLF. Normalize only the producer's Python source.
    def digest(f):
        if Path(f).suffix == ".py":
            return hashlib.sha256(Path(f).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        return p1.digest(f)

    with patch.object(st.replay, "digest", digest):
        return st.market()


def signal_frame(m):
    scores = []
    for year in YEARS:
        path = OUT / str(year)
        info = json.loads((path / "done.json").read_text())
        assert info["sha"] == p1.digest(path / "probs.parquet")
        assert pd.Timestamp(info["calibrated_to"]) < pd.Timestamp(info["start"])
        scores.append(pd.read_parquet(path / "probs.parquet"))
    q = pd.concat(scores, ignore_index=True)
    ids = pd.read_parquet(st.replay.DATA / "close.parquet").index
    lines = [(ids[i - 1], s, i, day) for day, i, _, _, _, names, *_ in m.days for s in names]
    table = pd.DataFrame(lines, columns=["date", "symbol", "i", "day"]).merge(
        q, on=["date", "symbol"], how="left", validate="1:1"
    )
    boundary = table.date.dt.year != pd.to_datetime(table.day).dt.year
    assert len(table) == 10492 and len(q) == 10448 and boundary.sum() == 44
    assert all(table[h].isna().eq(boundary).all() for h in HEADS)
    n = table.groupby("date").symbol.transform("size")
    ranks = table.groupby("date")[list(HEADS)].rank(method="average")
    table["score"] = joint_score(ranks, n)
    assert table.score.between(-1, 1).all()
    table.to_parquet(OUT / "signals.parquet", index=False)
    return table


def joint_score(ranks, n):
    # Combine the exact half-integer ranks before normalization so ties stay ties.
    raw = ranks.win + ranks["tail"] - ranks.early - (n + 1) / 2
    return (raw * 2 / 3 / (n - 1).clip(lower=1)).fillna(0.0)


def pilot(m, signals, rerank, *, tie_seed=None):
    original = m.order
    score = signals.set_index(["i", "symbol"]).score.to_dict()

    def joint(case, i, syms, ev, ranks, held, nav):
        base = original(case, i, syms, ev, ranks, held, nav)
        if len(base) <= 1 or np.isnan(ev).all():
            return base
        q = pd.Series([score[i, s] for s in base], index=base)
        if tie_seed is not None and q.duplicated().any():
            # Sensitivity only. Vary ties in P2, keep the final T3 tie-breaker unchanged.
            order = np.random.default_rng([tie_seed, int(i)]).permutation(sorted(base))
            component = q.loc[order].rank(ascending=False, method="first").reindex(base)
        else:
            component = q.rank(ascending=False, method="average")
        rank = component + np.arange(len(base))
        return list(rank.sort_values(kind="stable").index)

    with patch.object(m, "order", joint if rerank else original):
        decisions = st.simulate(m, "T3", 100000, "pilot5")[-1]
    sel = pd.DataFrame(
        [(pd.Timestamp(m.days[j][0]), s, w) for j, d in enumerate(decisions) for s, w in d.items()],
        columns=["day", "symbol", "weight"],
    )
    if not rerank:
        meta = json.loads(p1.GUIDE.with_suffix(".json").read_text())
        assert hashlib.sha256(p1.GUIDE.read_text().encode()).hexdigest() == meta["guide_sha256_lf"]
        ref = pd.read_csv(p1.GUIDE, parse_dates=["day"], float_precision="round_trip")
        pd.testing.assert_frame_equal(sel, ref, rtol=0, atol=1.0e-14)
    assert sel.day.min().date() == m.days[0][0]
    g = p1.features(m, sel)
    g["a"] = (1 - 2 * (1 - 85 / 100) * g.pct_low20).fillna(0.75)
    g["score"] = [score[m.days[j][1], s] for j, s in zip(g.session, g.symbol, strict=True)]
    g["joint"] = (g.a * (1 + 0.2 * g.score)).clip(upper=1)
    assert g.a.between(0.7, 1).all() and g.joint.between(0.55, 1).all()
    if tie_seed is None:
        g.to_parquet(OUT / ("ranked.parquet" if rerank else "original.parquet"), index=False)
    return g


def guide(m, g, size):
    targets = [{} for _ in m.days]
    for j, s, w, f in zip(g.session, g.symbol, g.weight, g.joint if size else g.a, strict=True):
        assert s not in targets[j]
        targets[j][s] = w * f
    return targets


def run():
    assert json.loads((OUT / "plan.json").read_text()) == PLAN
    m = load_market()
    signals = signal_frame(m)
    groups = [pilot(m, signals, b) for b in (False, True)]
    old = pd.read_csv(p1.OUT / "supplement/results.csv").query("rule=='low20_85'").set_index(["initial", "fee_bp"])
    index = {d: j for j, (d, *_) in enumerate(m.days)}
    result = []
    annual = []
    for rule in PLAN["rules"]:
        g = groups[int(rule in ("rank", "both"))]
        targets = guide(m, g, rule in ("size", "both"))
        folder = OUT / rule
        folder.mkdir(exist_ok=True)
        for bp in PLAN["fees_bp"]:
            for k in PLAN["capitals"]:
                with patch.object(st, "FEE", bp / 10000):
                    v, tr, bu, curve, daily, _ = st.simulate(m, "T3", k, "mirror5", targets)
                assert len(bu) + v["misses"] == len(g) and daily.held.max() <= 5 and bu.quantity.mod(1).eq(0).all()
                if rule == "baseline":
                    for c in ("final", "dd_pct", "win_pct", "exposure_pct", "n", "stops"):
                        assert abs(old.loc[(k, bp), c] - v[c]) < 1e-6, (k, bp, c, old.loc[(k, bp), c], v[c])
                tr["age"] = tr.exit_date.dt.date.map(index) - tr.entry_date.dt.date.map(index)
                tr["early"] = tr.age.lt(2)
                tr["net_pct"] = tr.pnl / tr.entry_price / tr.quantity * 100
                tr["tail"] = tr.net_pct.gt(20)
                assert tr.loc[tr.early, "exit_reason"].ne("HORIZON_OPEN").all()
                v.update(
                    rule=rule,
                    fee_bp=bp,
                    early=int(tr.early.sum()),
                    early_pct=tr.early.mean() * 100,
                    big=int(tr["tail"].sum()),
                    big_pnl=tr.loc[tr["tail"], "pnl"].sum(),
                    early_pnl=tr.loc[tr.early, "pnl"].sum(),
                    winners=int(tr.pnl.gt(0).sum()),
                    mean_gain=tr.loc[tr.pnl.gt(0), "pnl"].mean(),
                    mean_loss=tr.loc[tr.pnl.lt(0), "pnl"].mean(),
                    **p1.stress.audit(m, bu, tr, daily, curve, k),
                )
                assert abs(v["observed"] - v["dd_pct"]) < 1e-7
                result.append(v)
                if k == 4000 and bp == 8:
                    for name, df in [("trades", tr), ("daily", daily), ("buys", bu), ("curve", curve)]:
                        df.to_parquet(folder / (name + ".parquet"), index=False)
                    start = k
                    for y, f in curve.groupby(curve.timestamp.dt.year):
                        end = f.equity.iloc[-1]
                        annual.append(
                            {
                                "year": y,
                                "rule": rule,
                                "initial": start,
                                "final": end,
                                "return_pct": 100 * (end / start - 1),
                                "dd_pct": 100 * (f.equity / np.maximum(start, f.equity.cummax()) - 1).min(),
                            }
                        )
                        start = end
                    print(
                        rule, round(v["return_pct"], 2), round(v["dd_pct"], 2), v["n"], v["early"], v["big"], flush=True
                    )
            pd.DataFrame(result).to_csv(OUT / "results.csv", index=False)
    assert len(result) == 40
    pd.DataFrame(annual).to_csv(OUT / "annual.csv", index=False)
    print("Verified 10 paired references, 40 replays", flush=True)


if __name__ == "__main__":
    run()
