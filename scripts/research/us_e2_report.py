"""Independent ledger checks and paired inference for the E2 capacity study."""
from collections import Counter, defaultdict
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research.us_e2_capacity import OUT, DOC, E1, FEES, H, CAPITALS, seal, data, digest


def export(frame, name):
    frame.to_csv(DOC/f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.8f")


def bootstrap(values, block, draws=5000):
    """Stationary blocks of consecutive sessions, paired across fees, gaps kept as missing."""
    n = len(values)
    rng = np.random.default_rng(20261222)
    ok = np.isfinite(values)
    v = np.where(ok, values, 0.)
    total = np.zeros((draws, 2))
    denom = np.zeros_like(total)
    idx = rng.integers(n, size=draws)
    for i in range(n):
        if i:
            idx = np.where(rng.random(draws) < 1 / block, rng.integers(n, size=draws), (idx+1) % n)
        total += v[idx]
        denom += ok[idx]
    assert (denom > 0).all()
    sample = total/denom
    mean = np.nanmean(values, axis=0)
    se = sample.std(axis=0, ddof=1)
    assert (se > 0).all()
    stat = mean/se
    null = (sample-mean)/se
    center = np.where(stat < -np.sqrt(2*np.log(np.log(n))), stat, 0)
    maximum = np.maximum(0., (null+center).max(axis=1))
    spa = (1+(maximum >= max(0., stat.max())).sum())/(1+draws)
    p = (1+(null >= stat).sum(axis=0))/(1+draws)
    order = np.argsort(p)
    holm = np.zeros_like(p)
    holm[order] = np.minimum(1, np.maximum.accumulate(p[order]*[2, 1]))
    low, high = np.quantile(sample, [.025, .975], axis=0)
    return pd.DataFrame(dict(bp=FEES, block=block, mean_bp=mean, low=low, high=high,
                             p_one_sided=p, p_holm=holm, spa_global=spa))


def holdings_before(calendar, bp):
    ledger = pd.read_csv(E1/f"reference_{bp}_orders.csv")
    orders = defaultdict(list)
    for o in ledger.itertuples():
        orders[o.day].append(o)
    positions = Counter()
    for day in calendar:
        yield positions.copy()
        for o in orders[day]:
            positions[o.symbol] += o.qty if o.side == "buy" else -o.qty
            if not positions[o.symbol]:
                del positions[o.symbol]


def reconcile(events, calendar, paths):
    """Rebuild the four principal sets of ending wealth from quantities and opening marks."""
    tape = np.load(E1/"tapes.npy", allow_pickle=False, mmap_mode="r")
    index = pd.read_parquet(E1/"index.parquet")
    marks = dict(zip(zip(index.idx, index.symbol), tape[index["size"].cumsum()-index["size"], 0]))
    dividends = defaultdict(list)
    for r in pd.read_parquet(data.DATA/"actions.parquet").itertuples():
        dividends[str(pd.Timestamp(r.ex_date).date())].append((r.symbol, r.amount_per_share))
    receipts = defaultdict(list)
    for o in pd.read_csv(OUT/"orders.csv").itertuples():
        receipts[o.bp, o.origin, o.case, o.day].append(o)
    summary = []
    for bp in FEES:
        positions = list(holdings_before(calendar, bp))
        for case in ["keep", "switch"]:
            errors = []
            for row in events.loc[events.bp.eq(bp)].itertuples():
                q = positions[row.j].copy()
                assert len(q) == 5 and row.old in q and row.new not in q
                cash = row.initial-sum(marks[row.j, s]*qty for s, qty in q.items())
                fees = 0.
                for j in range(row.j, row.j+H+1):
                    day = calendar[j]
                    if j != row.j:
                        cash += sum(v*q[s] for s, v in dividends[day] if s in q)
                    orders = receipts[bp, row.date, case, day]
                    # The next observation precedes discretionary orders but includes compulsory exits.
                    boundary = cash + sum(marks[j, s]*qty for s, qty in q.items())
                    for o in orders:
                        if o.minute == 0 and o.reason in ("HORIZON_OPEN", "STOP_GAP") and o.entry != day:
                            boundary -= o.price*o.qty*bp/10000
                        amount = o.price*o.qty
                        fee = amount*bp/10000
                        fees += fee
                        cash += (amount if o.side == "sell" else -amount)-fee
                        q[o.symbol] += o.qty if o.side == "buy" else -o.qty
                        assert q[o.symbol] >= 0 and float(q[o.symbol]).is_integer()
                        if not q[o.symbol]:
                            del q[o.symbol]
                        assert len(q) <= 5
                    errors.append(abs(boundary-paths[bp, row.date, j-row.j][case]))
                assert abs(fees-getattr(row, case+"_fees")) < 1e-6
                assert abs(cash+sum(marks[j,s]*qty for s,qty in q.items())-getattr(row, case)) < 1e-6
            assert max(errors) < 1e-6, max(errors)
            summary.append(dict(bp=bp, case=case, observations=len(errors), max_error_usd=max(errors)))
    export(pd.DataFrame(summary), "rapprochement")


def summarize(g):
    return dict(n=len(g), positive=(g.delta_bp>0).sum(), win_pct=100*(g.delta_bp>0).mean(),
                mean_bp=g.delta_bp.mean(), median_bp=g.delta_bp.median(), p05=g.delta_bp.quantile(.05),
                p95=g.delta_bp.quantile(.95), daily_bp=g.day_bp.mean(), close_bp=g.close_bp.mean(),
                direct_bp=g.direct_bp.mean(), other_bp=g.other_bp.mean(), extra_fees_bp=g.incremental_fees_bp.mean(),
                variable_bp=g.variable_bp.mean())


def nonoverlap(g):
    indices, eligible = [], 0
    for row in g.sort_values("j").itertuples():
        if row.j >= eligible:
            indices.append(row.Index)
            eligible = row.j + H
    return g.loc[indices]


def analyze():
    seal()
    DOC.mkdir(parents=True, exist_ok=True)
    records = pd.read_csv(OUT/"decisions.csv")
    assert len(records) == 1443*len(CAPITALS)*len(FEES)
    assert not records.duplicated(["capital", "bp", "j"]).any()
    assert records.delta_bp.notna().eq(records.status.eq("EXECUTED")).all()
    calendar = records.drop_duplicates("j").sort_values("j").date.tolist()
    all_events = records[records.status.eq("EXECUTED")]
    assert (all_events.end > all_events.date).all() and (all_events.signal < all_events.date).all()
    assert all_events.remaining.between(1, 9).all() and all_events.old.ne(all_events.new).all()
    assert np.allclose(all_events.delta_bp, all_events.direct_bp + all_events.other_bp)
    events = all_events.loc[all_events.capital.eq(4000)]
    paths = pd.read_csv(OUT/"paths.csv")
    assert len(paths) == len(all_events)*(H+1)
    paths = paths[paths.capital.eq(4000)].copy()
    reconcile(events, calendar, paths.set_index(["bp","date","step"])[["keep","switch"]].to_dict("index"))
    export(records.groupby(["capital","bp","status"]).size().reset_index(name="n"), "selection")
    export(records[records.capital.eq(4000) & records.old.notna()], "decisions")
    export(pd.DataFrame([dict(capital=k, bp=bp, **summarize(g))
                         for (k,bp),g in all_events.groupby(["capital","bp"])]), "capitaux")
    for col, name in [(events.date.str[:4], "annees"), (events.remaining, "duree")]:
        export(pd.DataFrame([dict(group=level,bp=bp,**summarize(g))
                             for (level,bp),g in events.groupby([col,"bp"])]), name)
    export(paths.groupby(["bp","step"]).delta_bp.agg(["size","mean","median"]).reset_index(), "trajectoire")
    common = events.groupby("j").size()
    samples, risks, annual_days = [], [], []
    for bp, g in events.groupby("bp"):
        for label, part in [("common",g[g.j.isin(common[common==2].index)]), ("nonoverlap", nonoverlap(g)),
                            ("first_per_lot",g.sort_values("j").drop_duplicates(["old","entry"])),
                            ("unique_oldest",g[g.tied_oldest.eq(1)]),
                            ("no_daily_fallback",g[(g.keep_fallback+g.switch_fallback).eq(0)])]:
            samples.append(dict(bp=bp, sample=label, **summarize(part)))
        for case in ["keep","switch"]:
            risks.append(dict(bp=bp, case=case, mean_dd=g[case+"_dd"].mean(), worst_dd=g[case+"_dd"].min(),
                              mean_intra=g[case+"_intra"].mean(), worst_intra=g[case+"_intra"].min(),
                              exposure=g[case+"_exposure"].mean(), turnover=g[case+"_turnover"].mean(),
                              fees=g[case+"_fees"].mean(), observations=g[case+"_observations"].sum(),
                              partial=g[case+"_partial"].sum(), fallback=g[case+"_fallback"].sum()))
        annual_days.append(dict(bp=bp, winners_kept=(g.keep_pct>=15).sum(), winners_sold=(g.sold_pct>=15).sum(),
                                lost=((g.keep_pct>=15)&(g.sold_pct<15)).sum(),
                                locked=((g.keep_pct<15)&(g.sold_pct>=15)).sum(), added=(g.added_pct>=15).sum(),
                                stopped=g.added_exit.str.startswith("STOP").sum(),
                                mixed_changes=(g.mixed_changes>0).sum(), future_changes=(g.future_changes>0).sum()))
    export(pd.DataFrame(samples), "sensibilite")
    export(pd.DataFrame(risks), "risque")
    export(pd.DataFrame(annual_days), "campagnes")
    panel = events.pivot(index="j", columns="bp", values="delta_bp").reindex(range(len(calendar)-H))
    inference = pd.concat([bootstrap(panel.to_numpy(), b) for b in (10,20,40)])
    export(inference, "incertitude")
    main = inference[inference.block.eq(20)]
    passed = (events.groupby("bp").size().min() >= 50 and main.mean_bp.gt(0).all()
              and main.p_holm.le(.05).all() and main.spa_global.le(.05).all())
    spec = json.loads((OUT/"protocol.json").read_bytes())
    spec["training_gate"] = bool(passed)
    files = [Path("scripts/research/us_e2_report.py"), *OUT.glob("*.csv"), *DOC.glob("*.csv")]
    spec["results_sha256"] = {p.as_posix():digest(p) for p in sorted(files)}
    (DOC/"manifest.json").write_text(json.dumps(spec, indent=2))
    print("Training gate", passed)


if __name__ == "__main__":
    analyze()
