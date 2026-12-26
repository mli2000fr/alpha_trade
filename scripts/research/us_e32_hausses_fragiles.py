"""E32. Score fragile rallies at the close and size the next opening purchase offline."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e31_divergences as prior
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e7_report import bootstrap

base, prev = prior.base, prior.prev
DOC = Path("doc/backtesting/us_e32_hausses_fragiles_20261226")
OUT = prev.ROOT / "us_e32_hausses_fragiles/20261226-v3"
REPORTS = prev.ROOT / "us_e25_fondamentaux/20261226-v1/reports.parquet"
RANKS = prev.ROOT / "us_q051_feature_groups/20261116-lot1/variants/B/rankings.parquet"
SECTOR = base.SECTOR
REF = prior.OUT / "equity.csv"
SIGNALS = prior.OUT / "signals.parquet"
VOTES = ["sales", "margin", "cash", "volume", "long", "sector_vote"]
DELTAS = ["delta_" + col for col in prior.METRICS]
ARMS = ["B29", "E26", "E31cap", "E32", "fixed25", "fixed75", "static_sector", *["omit_" + k for k in VOTES]]


def verify():
    sources = {
        prior.DOC / "manifest.json": [SIGNALS, REF, prior.DOC / "decisions.csv"],
        prior.OUT / "protocol.json": [base.SPY, prior.SPLITS, prior.QUARTERS, prior.SCORES, *prior.BARS],
        prev.ROOT / "us_e10_suivi/20261223-v2/protocol.json": [RANKS],
        DOC.parent / "us_e25_fondamentaux_20261226/manifest.json": [REPORTS],
    }
    inputs = [DOC / "protocole.md", SECTOR, Path(__file__).resolve().relative_to(Path.cwd()), *sources]
    for manifest, files in sources.items():
        expected = {Path(k): v for k, v in json.loads(manifest.read_bytes())["hashes"].items()}
        for p in files:
            if digest(p) != expected[p]:
                raise ValueError(f"Changed archive {p}")
            inputs.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E32 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def long_history(ranks, cal):
    """Previous 20 sessions, not previous 20 appearances. No comparisons across model versions."""
    z = ranks.dropna(subset=["long_probability"]).sort_values("date").copy()
    if (z.duplicated(prior.KEYS).any() or z.long_model_sha256.isna().any()
            or not z.model_available_date.le(z.date).all() or not z.long_probability.between(0, 1).all()):
        raise ValueError("Invalid LONG history")
    z["session"] = cal.get_indexer(z.date)
    if z.session.min() < 0:
        raise ValueError("Unknown session")
    medians = np.full(len(z), np.nan)
    counts = np.zeros(len(z), dtype=int)
    for indices in z.groupby(["symbol", "long_model_sha256"]).indices.values():
        idx = z.session.to_numpy()[indices]
        values = z.long_probability.to_numpy()[indices]
        # With one score per session, a lag of 21 rows cannot be in the window.
        pos = np.arange(len(idx))[:, None] - np.arange(1, 21)
        valid = (pos >= 0) & (idx[np.maximum(pos, 0)] >= idx[:, None] - 20)
        counts[indices] = valid.sum(axis=1)
        keep = valid.sum(axis=1) >= 2
        if keep.any():
            history = np.where(valid[keep], values[np.maximum(pos[keep], 0)], np.nan)
            medians[indices[keep]] = np.nanmedian(history, axis=1)
    z["long_n"] = counts
    z["long_median"] = medians
    z["long"] = z.long_probability.lt(medians).astype(float).where(counts >= 2)
    return z[[*prior.KEYS, "long_model_sha256", "long_probability", "long_n", "long_median", "long"]]


def volume_features(vol):
    if vol.ndim != 2 or vol.shape[1] != 60:
        raise ValueError("Expected sixty sessions")
    ok = np.isfinite(vol).all(axis=1) & (vol > 0).all(axis=1)
    x = np.where(ok[:, None], vol, 1.)
    short = np.median(x[:, -5:], axis=1) / np.median(x[:, -20:-5], axis=1)
    medium = np.median(x[:, -20:], axis=1) / np.median(x[:, :-20], axis=1)
    return pd.DataFrame({"ratio5": short, "ratio20": medium,
                         "volume": ((short < 1) & (medium < 1)).astype(float)}).where(pd.Series(ok), axis=0)


def volumes(z, cal):
    splits = pd.read_csv(prior.SPLITS).drop_duplicates(["symbol", "event_ex_date"])
    results = []
    for path in prior.BARS:
        bars = pd.read_parquet(path, columns=["date", "symbol", "volume", "is_filled"])
        here = z[z.symbol.isin(bars.symbol.unique())]
        if here.empty:
            continue
        matrix = bars[bars.is_filled.eq(0)].pivot(index="date", columns="symbol", values="volume").reindex(cal)
        for event in splits[splits.symbol.isin(here.symbol)].itertuples():
            day = pd.Timestamp(event.event_ex_date)
            if day in cal:
                matrix.at[day, event.symbol] = np.nan
        ids = cal.get_indexer(here.date)
        cols = matrix.columns.get_indexer(here.symbol)
        if ids.min() < 59 or cols.min() < 0:
            raise ValueError("Missing signal")
        x = matrix.to_numpy()[ids[:, None] + np.arange(-59, 1), cols[:, None]]
        results.append(pd.concat([here[prior.KEYS].reset_index(drop=True), volume_features(x)], axis=1))
    return pd.concat(results, ignore_index=True)


def financial_flags(z):
    x = z.copy()
    for flag, key in [("sales", "growth"), ("margin", "op_change")]:
        x[flag] = ((x[key] < x[key + "_lag1"]) & (x[key + "_lag1"] < x[key + "_lag2"])).astype(float)
    x["cash_gap"] = x.cash_change - x.op_change
    x["cash"] = ((x.cash_gap < 0) & (x.delta_cash_change < x.delta_op_change)).astype(float)
    return x


def peer_snapshot(z, reports, sectors, dated=True):
    """Within-sector medians at T excluding the subject. Only the diagnostic can use a static map."""
    latest = reports.sort_values("filed").reset_index(drop=True)
    members = sectors.sort_values("observed").drop_duplicates("symbol").set_index("symbol")
    rows = []
    for day, sample in z.groupby("date"):
        left = latest.filed.searchsorted(day - pd.Timedelta(days=130))
        right = latest.filed.searchsorted(day)
        available = latest.iloc[left:right].drop_duplicates("symbol", keep="last").dropna(subset=DELTAS)
        mapping = members[members.observed < day] if dated else members
        valid = available.join(mapping["sector"], on="symbol").dropna(subset=["sector"])
        for r in sample.itertuples():
            sector = mapping.at[r.symbol, "sector"] if r.symbol in mapping.index else None
            peers = valid[(valid.symbol != r.symbol) & (valid.sector == sector)]
            vote = np.nan
            if len(peers) >= 5:
                medians = peers[DELTAS].median()
                vote = float(sum(getattr(r, col) < medians[col] for col in DELTAS) >= 2)
            rows.append((day, r.symbol, sector, len(peers), vote))
    return pd.DataFrame(rows, columns=[*prior.KEYS, "sector", "peers", "sector_vote"])


def sector_inputs():
    sectors = pd.read_parquet(SECTOR).sort_values(["t", "d", "run_id"])
    sectors = sectors[sectors.sector.fillna("").str.strip().ne("")].copy()
    sectors["observed"] = pd.concat([pd.to_datetime(sectors.d), pd.to_datetime(sectors.t)], axis=1).max(axis=1)
    sectors["sector"] = sectors.sector.replace({"Consumer Cyclical": "Consumer Discretionary",
                                               "Consumer Defensive": "Consumer Staples"})
    reports = pd.read_parquet(REPORTS, columns=["symbol", "filed", "accn"])
    q = pd.read_parquet(prior.QUARTERS, columns=["symbol", "filed", "accn", *prior.FIELDS])
    for key in prior.METRICS:
        q["delta_" + key] = q[key] - (q[key + "_lag1"] + q[key + "_lag2"]) / 2
    merged = reports.merge(q[["symbol", "filed", "accn", *DELTAS]], on=["symbol", "filed", "accn"],
                           how="left", validate="m:1")
    merged.loc[merged.duplicated(["symbol", "filed"], keep=False), DELTAS] = np.nan
    return merged, sectors


def inputs():
    selected = pd.read_parquet(SIGNALS)
    z = financial_flags(selected[selected.group == "weakening_up"])
    cal = pd.DatetimeIndex(pd.read_parquet(base.SPY, columns=["date"]).date).sort_values()
    ranks = pd.read_parquet(RANKS, columns=[*prior.KEYS, "long_probability", "long_model_sha256", "model_available_date"],
                            filters=[("oracle_rank", "<=", 179)])
    reports, sectors = sector_inputs()
    for part in (volumes(z, cal), long_history(ranks, cal), peer_snapshot(z, reports, sectors),
                 peer_snapshot(z, reports, sectors, dated=False).rename(
                     columns={k: "static_" + k for k in ("sector", "peers", "sector_vote")})):
        z = z.merge(part, on=prior.KEYS, how="left", validate="1:1")
    if z[["long_probability", "long_n", "peers", "static_peers"]].isna().any().any():
        raise ValueError("Missing coverage")
    z["points"] = z[VOTES].sum(axis=1)
    z["ceiling"] = ceilings(z.points)
    pool = pd.read_csv(prior.DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    pool = pool[[*prior.KEYS, "j", "weight", "group", "reference", "matched", "cap"]]
    pool = pool.merge(z.drop(columns="group"), on=prior.KEYS, how="left", validate="1:1")
    assert pool.points.notna().equals(pool.group.eq("weakening_up"))
    return selected, z, pool


def ceilings(points):
    return np.select([points >= 3, points == 2, points <= 1], [.25, .5, .75], default=1.)


def sizing(pool):
    use = pool.group.eq("weakening_up")

    def limit(cap):
        return np.where(use, np.minimum(pool.matched, cap), pool.matched)

    out = pd.DataFrame({"B29": 1., "E26": pool.matched, "E31cap": limit(.5), "E32": limit(ceilings(pool.points)),
                        "fixed25": limit(.25), "fixed75": limit(.75)})
    np.testing.assert_array_equal(out.E31cap, pool.cap)
    static = pool.points - pool.sector_vote.fillna(0) + pool.static_sector_vote.fillna(0)
    out["static_sector"] = limit(ceilings(static))
    for k in VOTES:
        out["omit_" + k] = limit(ceilings(pool.points - pool[k].fillna(0)))
    return out[ARMS]


def randomizations(pool, weights, n=200):
    rng = np.random.default_rng(320032)
    sub = pool[pool.group == "weakening_up"]
    strata = list(sub.groupby([sub.date.dt.year, "matched"]).groups.values())
    for i in range(n):
        yield i, base.shuffle(weights.to_numpy(), strata, rng)

def replay():
    verify()
    selected, z, pool = inputs()
    masks = sizing(pool)
    z.to_parquet(OUT / "signals.parquet", index=False)
    decisions = pd.concat([pool.rename(columns={"static_sector": "static_sector_name"}), masks],
                          axis=1, verify_integrity=True)
    decisions.to_csv(DOC / "decisions.csv", index=False)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, selected)
    print("verified", len(days), len(pool), pool.points.value_counts().to_dict(), flush=True)
    paths, rows, orders = {}, [], []
    for arm, coefficients in masks.items():
        guides = base.plan(pool, coefficients, len(days))
        for (c, bp), book in books.items():
            r, nav, events = base.follow(days, guides, book, bp, arm, np.ones(len(days)), 0)
            for k in ("shift", "guides_scaled", "buys_scaled"):
                del r[k]
            receipts = pd.DataFrame(events).assign(arm=arm, capital=c, bp=bp, mode="account")
            assert base.reconcile(receipts) == r["closed"]
            orders.append(receipts)
            rows.append(dict(r, capital=c, changed=int(coefficients.ne(pool.cap).sum())))
            key = f"{arm}_{c}_{bp}"
            paths[key] = np.r_[book.nav, nav]
            if arm in ("B29", "E26", "E31cap"):
                np.testing.assert_allclose(paths[key], ref[key.replace("E31cap", "cap")], atol=1e-6, rtol=0)
        print(arm, [round(r["end"], 2) for r in rows[-4:]], flush=True)
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    runs = pd.DataFrame(rows)
    runs.to_csv(DOC / "portfolios.csv", index=False)
    equity = pd.DataFrame(paths, index=ref.index)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    ret = equity.pct_change(fill_method=None).iloc[1:]
    diff = pd.DataFrame({f"{a}_{b}": 10000 * (ret[f"E32_100000_{b}"] - ret[f"{a}_100000_{b}"])
                         for b in base.FEES for a in ("E26", "E31cap")})
    pd.concat([bootstrap(diff, n) for n in (10, 20, 40)]).to_csv(DOC / "bootstrap.csv", index=False)
    controls = []

    def simulate(f, bp, trial, cap=None):
        guides = base.plan(pool, f, len(days))
        r, _, _ = base.follow(days, guides, books[100000, bp], bp, "control", np.ones(len(days)), 0)
        return dict(trial=trial, bp=bp, end=r["end"], intraday_dd=r["intraday_dd"], exposure=r["exposure"], cap=cap)

    for bp in base.FEES:
        target = runs[(runs.capital == 100000) & (runs.bp == bp) & (runs.arm == "E32")].exposure.item()
        lo, hi = .25, 1.
        attempts = []
        for i in range(12):
            cap = (lo + hi) / 2
            f = np.where(pool.points.notna(), np.minimum(cap, pool.matched), pool.matched)
            row = simulate(f, bp, i, cap)
            attempts.append(row)
            if row["exposure"] < target:
                lo = cap
            else:
                hi = cap
        controls.append(min(attempts, key=lambda a: abs(a["exposure"] - target)))
    for i, factors in randomizations(pool, masks.E32):
        controls.extend(simulate(factors, bp, i) for bp in base.FEES)
        if (i + 1) % 50 == 0:
            print("controls", i+1, flush=True)
    pd.DataFrame(controls).to_csv(DOC / "controls.csv", index=False)


if __name__ == "__main__":
    replay()
