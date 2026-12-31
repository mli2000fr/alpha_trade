"""E34. Offline robustness checks for the unchanged three-quarter E33 overlay."""
import json
from datetime import UTC, datetime
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e33_ventes_marges as e33
from scripts.research.us_e1_inputs import digest

base, prev = e33.base, e33.prev
DOC = Path("doc/backtesting/us_e34_validation_20261226")
OUT = prev.ROOT / "us_e34_validation/20261226-v1"
REF = e33.OUT / "equity.csv"
SIGNALS = e33.OUT / "signals.parquet"
DECISIONS = e33.DOC / "decisions.csv"
DIAGNOSTICS = e33.DOC / "diagnostics.csv"
Q = e33.prior.QUARTERS
DEPTHS = range(2, 7)
GROUPS = ["sector", "first_sector", "regime", "breadth"]
BASES = ("B29", "E26", "E31cap", "E32", "trajectory")
GRID = list(product([.40, .45, .50, .55, .60], [.65, .70, .75, .80, .85]))


def verify():
    sources = {
        e33.DOC / "manifest.json": [REF, SIGNALS, DECISIONS, DIAGNOSTICS, e33.OUT / "matched_trades.csv",
                                    e33.DOC / "exploratory.csv", e33.OUT / "protocol.json"],
        e33.OUT / "protocol.json": [Q, e33.old.REPORTS, base.SPY],
        base.OUT / "protocol.json": [base.SECTOR, base.REGIMES],
    }
    inputs = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources]
    for manifest, files in sources.items():
        spec = json.loads(manifest.read_bytes())
        expected = {Path(k): v for k, v in spec.get("hashes", spec).items()}
        for p in files:
            if digest(p) != expected[p]:
                raise ValueError(f"Changed archive {p}")
            inputs.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in inputs}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E34 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def extend(pool, quarters):
    """E26 stores two explicit backward links for every verified run of three filings."""
    q = quarters.set_index(["symbol", "accn"], verify_integrity=True)
    p = pool.copy()
    p["depth"] = np.where(p.rising, 3, 0)
    for lag in range(3, 6):
        # To get T-3 use T-1's verified second link, and check its overlap with T-2.
        for field in ("filed", "accn", *e33.SERIES):
            p[f"{field}_lag{lag}"] = pd.NaT if field == "filed" else None if field == "accn" else np.nan
    for i, row in p[p.rising].iterrows():
        current = q.loc[(row.symbol, row.accn)]
        chain = [current]
        for lag in (1, 2):
            link = current[f"accn_lag{lag}"]
            prior = q.loc[(row.symbol, link)]
            if prior.filed != row[f"filed_lag{lag}"]:
                raise ValueError("Inconsistent original filing")
            chain.append(prior)
        for lag in range(3, 6):
            middle = chain[lag-2]
            if pd.isna(middle.accn_lag2):
                break
            if middle.accn_lag1 != chain[-1].name[1]:
                raise ValueError("Broken overlapping filing chains")
            prior = q.loc[(row.symbol, middle.accn_lag2)]
            if prior.filed != middle.filed_lag2:
                raise ValueError("Inconsistent earlier filing")
            p.at[i, f"filed_lag{lag}"] = prior.filed
            p.at[i, f"accn_lag{lag}"] = middle.accn_lag2
            for field in e33.SERIES:
                p.at[i, f"{field}_lag{lag}"] = prior[field]
            chain.append(prior)
        if current.filed != row.filed or not 1 <= (row.date - row.filed).days <= 130:
            raise ValueError("Unreleased or stale filing")
        for a, b in zip(chain, chain[1:]):
            if not (a.filed > b.filed and a.q == b.q % 4 + 1 and a.tag == b.tag
                    and (a.start - b.end).days == 1 and (a.prior_start - b.prior_end).days == 1):
                raise ValueError("Discontinuous fiscal quarters")
        p.at[i, "depth"] = len(chain)
    return p


def severity(p, depth):
    if depth not in DEPTHS:
        raise ValueError("Unsupported depth")
    steps = []
    for field in e33.SERIES:
        cols = [field] + [f"{field}_lag{i}" for i in range(1, depth)]
        series = p[cols].to_numpy(dtype=float)
        if not np.isfinite(series[p.depth >= depth]).all():
            raise ValueError("Incomplete series")
        steps.append(series[:, :-1] < series[:, 1:])
    counts = steps[0][:, 0].astype(int) + steps[1][:, 0].astype(int)
    persistent = (depth >= 3) & (steps[0].all(axis=1) | steps[1].all(axis=1))
    return np.where(p.depth >= depth, np.where(persistent, 2, counts), 0)


def weights(p, depth=3, severe=.5, recent=.75, common=False):
    score = severity(p, depth)
    cap = np.select([score == 2, score == 1], [severe, recent], default=1.)
    eligible = p.depth.ge(6 if common else depth)
    return np.where(eligible, np.minimum(p.E26, cap), p.E26)


def inputs():
    cols = [*e33.KEYS, "j", "weight", "reference", "price", "rising", "severity", "state", "accn",
            "filed", "filed_lag1", "filed_lag2", *BASES,
            *[k+s for k in e33.SERIES for s in ("", "_lag1", "_lag2")]]
    p = pd.read_csv(DECISIONS, parse_dates=["date", "filed", "filed_lag1", "filed_lag2"],
                    usecols=cols, float_precision="round_trip")
    quarters = pd.read_parquet(Q)
    p = extend(p, quarters)
    np.testing.assert_array_equal(weights(p), p.trajectory)
    np.testing.assert_array_equal(severity(p, 3), p.severity.where(p.rising, 0))
    p["age"] = (p.date - p.filed).dt.days
    reports = pd.read_parquet(e33.old.REPORTS, columns=["symbol", "filed"])
    last = pd.merge_asof(p[e33.KEYS], reports.sort_values("filed"), by="symbol", left_on="date",
                         right_on="filed", allow_exact_matches=False).filed
    known = pd.MultiIndex.from_frame(p[["symbol", "accn"]]).isin(
        pd.MultiIndex.from_frame(quarters[["symbol", "accn"]]))
    p["coverage"] = np.select([p.price.ne(1), p.rising, last.isna(), (p.date-last).dt.days.gt(130), ~known],
                              ["outside", "ready", "no_prior", "stale", "no_quarter"], default="short_history")
    sec = pd.read_parquet(base.SECTOR)
    p = p.join(base.sectors(sec[sec.sector.fillna("").str.strip().ne("")]), on="symbol", validate="m:1")
    p[["sector", "first_sector"]] = p[["sector", "first_sector"]].fillna("Unknown")
    x = pd.read_parquet(base.SPY).set_index("date", verify_integrity=True).sort_index()
    p["regime"] = p.date.map(base.regime(x.adj_close.fillna(x.close).where(x.is_filled.eq(0))))
    breadth = pd.read_csv(base.REGIMES, index_col="date", parse_dates=True).breadth
    p["breadth"] = p.date.map(breadth.str.split("_").str[0])
    if p[GROUPS].isna().any().any():
        raise ValueError("Missing groups")
    p["changed"] = p.trajectory.ne(p.E26)
    for d in DEPTHS:
        p[f"q{d}"] = weights(p, d)
        p[f"common{d}"] = weights(p, d, common=True)
    return p


def scenarios(p):
    for d in DEPTHS:
        for label in ("q", "common"):
            yield label, str(d), p[f"{label}{d}"].to_numpy()
    for severe, recent in GRID:
        yield "grid", f"{severe:.2f}/{recent:.2f}", weights(p, severe=severe, recent=recent)
    for field in GROUPS:
        for group in sorted(p[field].unique()):
            inside = p[field].eq(group)
            yield "off_" + field, group, np.where(inside, p.E26, p.trajectory)
            yield "only_" + field, group, np.where(inside, p.trajectory, p.E26)
    impact = pd.read_csv(DIAGNOSTICS)
    top = impact[(impact.bp == 8) & (impact.arm == "trajectory") & (impact.kind == "symbol")]
    top = top.sort_values(["end", "value"]).value.tolist()
    assert set(top) == set(p.symbol[p.changed])
    for n in (1, 3, 5, 10):
        yield "top", ",".join(top[:n]), np.where(p.symbol.isin(top[:n]), p.E26, p.trajectory)
    for age in (90, 110):
        yield "max_age", str(age), np.where(p.age > age, p.E26, p.trajectory)
    for delay in (7, 15):
        yield "delay", str(delay), np.where(p.age < delay, p.E26, p.trajectory)
    yield "outage", "overlay", p.E26.to_numpy()
    yield "outage", "shared", p.B29.to_numpy()


def missing(p, trials=100):
    rng = np.random.default_rng(340034)
    symbols = np.array(sorted(p.symbol.unique()))
    for i in range(trials):
        shuffled = rng.permutation(symbols)
        for pct in (10, 25, 50):
            lost = p.symbol.isin(shuffled[:round(pct * len(symbols) / 100)]).to_numpy()
            yield i, pct, lost


def replay():
    verify()
    p = inputs()
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], p, pd.read_parquet(SIGNALS))
    p.to_csv(DOC / "decisions.csv", index=False)
    print("verified", p.depth.value_counts().to_dict(), flush=True)
    rows, paths = [], {}
    cache = {}

    def simulate(f, c, bp):
        key = (c, bp, np.asarray(f, dtype=float).tobytes())
        if key not in cache:
            guide = base.plan(p, f, len(days))
            r, nav, events = base.follow(days, guide, books[c, bp], bp, "account", np.ones(len(days)), 0)
            for k in ("arm", "shift", "guides_scaled", "buys_scaled"):
                del r[k]
            if len(cache) < len(BASES)*4:
                t = pd.DataFrame(events).assign(arm="account", capital=c, bp=bp, mode="account")
                assert base.reconcile(t) == r["closed"]
            curve = np.r_[books[c, bp].nav, nav]
            r["stress"] = curve[ref.index.get_loc("2025-04-08")] / curve[ref.index.get_loc("2024-11-26")] - 1
            cache[key] = r, curve
        return cache[key]

    for arm in BASES:
        for c, bp in books:
            r, nav = simulate(p[arm], c, bp)
            name = f"{arm}_{c}_{bp}"
            np.testing.assert_allclose(nav, ref[name], atol=1e-6, rtol=0)
            paths[name] = nav
            rows.append(dict(r, capital=c, arm=arm))
    pd.DataFrame(rows).to_csv(DOC / "references.csv", index=False)
    runs = []
    for kind, label, f in scenarios(p):
        for bp in base.FEES:
            r, nav = simulate(f, 100000, bp)
            runs.append(dict(r, kind=kind, label=label, changed=int((f != p.E26).sum()),
                             moves=int((f != p.trajectory).sum())))
            paths[f"{kind}_{label}_{bp}"] = nav
    pd.DataFrame(paths, index=ref.index).to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(runs).to_csv(DOC / "sensitivity.csv", index=False)
    print("scenarios", len(runs), flush=True)
    random = []
    for i, pct, lost in missing(p):
        for shared in ([False, True] if pct == 25 else [False]):
            control = np.where(lost & shared, p.B29, p.E26)
            treatment = np.where(lost, control, p.trajectory)
            for bp in base.FEES:
                r, _ = simulate(treatment, 100000, bp)
                b, _ = simulate(control, 100000, bp)
                random.append(dict(trial=i, pct=pct, shared=shared, bp=bp, unavailable=int(lost.sum()),
                                   disabled=int((p.changed & lost).sum()), end=r["end"], baseline=b["end"],
                                   dd=r["intraday_dd"], base_dd=b["intraday_dd"]))
        if pct == 50 and (i+1) % 25 == 0:
            print("trials", i+1, flush=True)
    pd.DataFrame(random).to_csv(DOC / "missing.csv", index=False)
    print("distinct replays", len(cache), flush=True)


if __name__ == "__main__":
    replay()
