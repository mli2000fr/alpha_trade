"""Analysis after the E1 replay. No selections or parameter tuning here."""
from collections import Counter, defaultdict
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research.us_e1_b29 import FEES, MAIN, OUT, PLACEBOS, SEED, digest, protocol
from scripts.research.us_e1_inputs import data

DOC = Path("doc/backtesting/us_e1_b29_20261222")


def export(df, name):
    df.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.8f")


def bootstrap(x, block, draws=5000):
    """Stationary bootstrap, identical random dates across the two cost hypotheses."""
    n = len(x)
    rng = np.random.default_rng(SEED)
    sample = np.zeros((draws, x.shape[1]))
    idx = rng.integers(n, size=draws)
    for i in range(n):
        if i:
            idx = np.where(rng.random(draws) < 1 / block, rng.integers(n, size=draws), (idx+1) % n)
        sample += x[idx]
    sample /= n
    mu = x.mean(axis=0)
    se = sample.std(axis=0, ddof=1)
    if not (se > 0).all():
        raise ValueError("Écarts constants")
    t = mu / se
    null = (sample - mu) / se
    # Consistent SPA recentering retains the mean for clearly inferior alternatives.
    center = np.where(t < -np.sqrt(2*np.log(np.log(n))), t, 0)
    maxima = np.maximum(0., (null + center).max(axis=1))
    spa = (1 + (maxima >= max(0., t.max())).sum()) / (1 + draws)
    p = (1 + (null >= t).sum(axis=0)) / (1 + draws)
    order = np.argsort(p)
    holm = np.zeros_like(p)
    holm[order] = np.minimum(1, np.maximum.accumulate(p[order]*np.arange(len(p), 0, -1)))
    low, high = np.quantile(sample, [.025, .975], axis=0)
    return pd.DataFrame(dict(bp=FEES, block=block, mean_bp=mu, low=low, high=high,
                             p_one_sided=p, p_holm=holm, spa_global=spa))


def orders(rule, bp):
    return pd.read_csv(OUT / f"{rule}_{bp}_orders.csv")


def reconcile(nav, records):
    """Rebuild the four main closing NAVs from fills, ex-date receivables and marks."""
    dividends = defaultdict(list)
    for row in pd.read_parquet(data.DATA / "actions.parquet").itertuples():
        dividends[pd.Timestamp(row.ex_date).date()].append((row.symbol, row.amount_per_share))
    tape = np.load(OUT / "tapes.npy", mmap_mode="r", allow_pickle=False)
    index = pd.read_parquet(OUT / "index.parquet")
    marks = dict(zip(zip(index.idx, index.symbol), tape[index["size"].cumsum()-1, 2]))
    summary = []
    for rule in MAIN:
        for bp in FEES:
            row = records.query("capital==4000 and bp==@bp and rule==@rule").iloc[0]
            assert row.interest == 0
            fills = dict(tuple(orders(rule, bp).groupby("day")))
            cash, fees, positions, delta = 4000., 0., Counter(), []
            for i, (stamp, equity) in enumerate(nav[f"{rule}_4000_{bp}"].items()):
                for s, amount in dividends[stamp.date()]:
                    if positions[s]:
                        cash += positions[s]*amount
                day = str(stamp.date())
                if day in fills:
                    for o in fills[day].itertuples():
                        qty = o.qty if o.side == "buy" else -o.qty
                        fee = abs(qty)*o.price*bp/10000
                        cash -= qty*o.price + fee
                        fees += fee
                        positions[o.symbol] += qty
                        assert positions[o.symbol] >= 0
                        if not positions[o.symbol]:
                            del positions[o.symbol]
                        assert len(positions) <= 5
                delta.append(abs(cash + sum(q*marks[i, s] for s, q in positions.items()) - equity))
            assert max(delta) < 1e-7 and abs(row.fees-fees) < 1e-7 and len(positions) == row.open
            summary.append(dict(rule=rule, bp=bp, days=len(delta), max_error_usd=max(delta), fees=fees))
    export(pd.DataFrame(summary), "rapprochement")


def campaigns(rule, bp):
    x = orders(rule, bp)
    entered = x.loc[x.reason.eq("OPEN"), ["day", "symbol"]].rename(columns={"day": "entry"})
    closed = x.loc[x.pnl.notna()].copy()
    closed["net_pct"] = 100*closed.pnl / (closed.initial_qty.fillna(closed.qty)*closed.entry_price)
    return entered.merge(closed[["entry", "symbol", "pnl", "net_pct", "reason"]],
                         on=["entry", "symbol"], how="left", validate="1:1")


def costs(nav):
    """Conditional execution cost stress. Hold orders fixed, charge additional costs once."""
    from scripts.research.us_p5_execution_costs_20261214 import factors, Cost
    cases = {rule: orders(rule, 8) for rule in MAIN}
    symbols = sorted(set.union(*(set(x.symbol) for x in cases.values())))
    args = [pd.read_parquet(data.DATA / f"{k}.parquet", columns=symbols) for k in ("open", "close", "volume")]
    half, impact = factors(*args)
    summary = []
    for rule, x in cases.items():
        increments = []
        for o in x.itertuples():
            day = pd.Timestamp(o.day)
            cost = Cost(half.at[day, o.symbol], impact.at[day, o.symbol])
            value = o.price*o.qty
            increments.append((cost.estimate(value)-8)*value/10000)
        extra = pd.Series(increments, index=pd.to_datetime(x.day)).groupby(level=0).sum()
        series = nav[f"{rule}_4000_8"] - extra.reindex(nav.index, fill_value=0.).cumsum()
        summary.append(dict(rule=rule, extra_usd=sum(increments), ret=100*(series.iloc[-1]/4000-1),
                            mean_bp=10000*(series / series.shift(fill_value=4000) - 1).mean()))
    export(pd.DataFrame(summary), "couts_variables")


def analyze():
    protocol()
    DOC.mkdir(parents=True, exist_ok=True)
    records = pd.read_csv(OUT / "results.csv")
    assert len(records) == 220 and not records.duplicated(["rule", "bp", "capital"]).any()
    nav = pd.read_csv(OUT / "equity.csv", index_col="date", parse_dates=True)
    assert nav.shape == (1443, 220) and (nav > 0).all().all() and nav.index.is_monotonic_increasing
    prior = pd.read_csv("doc/audit/us_pipeline_recherche_20261222/protection.csv", sep=";", decimal=",")
    for row in prior.itertuples():
        r = records.query("rule=='reference' and capital==@row.capital and bp==@row.frais_pb").iloc[0]
        np.testing.assert_allclose([r.ret, r.dd_close, r.dd_intra],
                                   [row.rendement, row.dd, row.intraday], rtol=0, atol=1e-6)
    for r in records.itertuples():
        v = nav[f"{r.rule}_{r.capital}_{r.bp}"]
        np.testing.assert_allclose([v.iloc[-1], 10000*(v/v.shift(fill_value=r.capital)-1).mean()],
                                   [r.final, r.mean_bp], rtol=0, atol=1e-8)
    reconcile(nav, records)
    export(records[records.rule.isin(MAIN)], "portefeuilles")
    export(records[records.rule.isin(PLACEBOS)], "permutations")
    ties = pd.read_csv(OUT / "ties.csv", keep_default_na=False)
    export(ties[ties.rule.isin(MAIN)], "egalites")
    direct = ties[ties.rule.eq("E1") & ties.changed].copy()
    export(direct, "changements")
    daily = {r: pd.read_csv(OUT / f"{r}_daily.csv", keep_default_na=False) for r in MAIN}
    differences, annual, retention, permutation = [], [], [], []
    for bp in FEES:
        assert direct[f"direct_{bp}"].astype(str).eq("True").all()
        df = nav[[f"{r}_4000_{bp}" for r in MAIN]].copy()
        df.columns = list(MAIN)
        ret = df/df.shift(fill_value=4000)-1
        differences.append((ret.E1-ret.reference).to_numpy()*10000)
        z = records.query("capital==4000 and bp==@bp").set_index("rule")
        simulations = z.loc[list(PLACEBOS)]
        permutation.append(dict(bp=bp, minimum=simulations.ret.min(), median=simulations.ret.median(),
                                maximum=simulations.ret.max(), above_E1=(simulations.ret>z.at["E1","ret"]).sum(),
                                above_ref=(simulations.ret>z.at["reference","ret"]).sum(),
                                below_dd30=(simulations.dd_intra < -30).sum()))
        f = f"buys_{bp}"
        diff = daily["reference"][f].str.split().apply(set) != daily["E1"][f].str.split().apply(set)
        for year, g in ret.groupby(ret.index.year):
            perf = 100*((1 + g).prod()-1)
            annual.append(dict(bp=bp, year=year, sessions=len(g), reference=perf.reference, E1=perf.E1,
                               delta_bp=10000*(g.E1-g.reference).mean(),
                               different_days=diff[df.index.year == year].sum(),
                               direct_days=direct.date.str.startswith(str(year)).sum()))
        pair = campaigns("reference", bp).merge(campaigns("E1", bp), on=["entry", "symbol"], how="outer",
                                                suffixes=("_ref", "_E1"), indicator=True, validate="1:1")
        large = pair.net_pct_ref.ge(15)
        large_e1 = pair.net_pct_E1.ge(15)
        assert large.sum() == z.at["reference", "large"] and large_e1.sum() == z.at["E1", "large"]
        shared = pair._merge.eq("both")
        shared_pnl = (pair.pnl_E1.fillna(0) - pair.pnl_ref.fillna(0))[shared].sum()
        diff_pnl = (pair.pnl_E1.fillna(0) - pair.pnl_ref.fillna(0))[~shared].sum()
        retention.append(dict(bp=bp, big_ref=large.sum(), big_E1=large_e1.sum(),
                              bought_again=(shared & large).sum(), still_big=(large & large_e1).sum(),
                              lost=(large & ~shared).sum(), added=(large_e1 & ~shared).sum(),
                              new_entries=pair._merge.eq("right_only").sum(), different_days=diff.sum(),
                              shared_closed_delta=shared_pnl, distinct_closed_delta=diff_pnl,
                              open_and_interest_delta=df.E1.iloc[-1]-df.reference.iloc[-1]-shared_pnl-diff_pnl))
        export(pair.loc[large | large_e1].sort_values(["entry", "symbol"]), f"grands_gains_{bp}")
        df["ref_bp"], df["E1_bp"] = ret.reference*10000, ret.E1*10000
        df["delta_bp"] = differences[-1]
        df["different_basket"] = diff.values
        df["direct"] = df.index.isin(pd.to_datetime(direct.date))
        export(df.reset_index(), f"quotidien_{bp}")
    export(pd.DataFrame(annual), "annuel")
    export(pd.DataFrame(permutation), "aleatoire")
    export(pd.DataFrame(retention), "capture")
    x = np.column_stack(differences)
    export(pd.concat([bootstrap(x, b) for b in (10, 20, 40)]), "incertitude")
    costs(nav)
    manifest = json.loads((OUT / "protocol.json").read_bytes())
    files = [Path(__file__), Path("scripts/research/us_p5_execution_costs_20261214.py"),
             *OUT.glob("*.csv"), *DOC.glob("*.csv")]
    manifest["results_sha256"] = {p.resolve().relative_to(Path.cwd()).as_posix(): digest(p) for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    analyze()
