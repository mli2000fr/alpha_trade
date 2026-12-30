"""E33: two accounting trajectories, annual out-of-time stop and large-gain scores."""
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from scripts.research import us_e32_hausses_fragiles as old
from scripts.research.us_e1_inputs import digest
from scripts.research.us_e7_report import bootstrap

base, prev, prior = old.base, old.prev, old.prior
DOC = Path("doc/backtesting/us_e33_ventes_marges_20261226")
OUT = prev.ROOT / "us_e33_ventes_marges/20261226-v1"
PANEL = prev.ROOT / "us_e14_formes/20261223-v1/panel.parquet"
REF = old.OUT / "equity.csv"
KEYS = ["date", "symbol"]
SERIES = ["growth", "op_change"]
NOW = [*SERIES, "op_margin"]
FULL = NOW + [f"{k}_{suffix}" for k in SERIES for suffix in ("step", "accel", "persistent")]
TARGETS = ["stop3", "large"]
BASES = ["B29", "E26", "E31cap", "E32"]
ARMS = [*BASES, "E33", "trajectory", "risk_only", "snapshot", "restricted"]


def verify():
    sources = {
        old.DOC / "manifest.json": [REF, old.DOC / "decisions.csv"],
        prior.DOC / "manifest.json": [old.SIGNALS],
        prior.OUT / "protocol.json": [prior.QUARTERS, base.SPY],
        DOC.parent / "us_e25_fondamentaux_20261226/manifest.json": [old.REPORTS],
        DOC.parent / "us_e14_formes_20261223/manifest.json": [PANEL],
    }
    inputs = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), *sources]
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
            raise ValueError("Changed E33 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def features(q):
    z = q.copy()
    for col in SERIES:
        current = z[col] - z[col + "_lag1"]
        previous = z[col + "_lag1"] - z[col + "_lag2"]
        z[col + "_step"] = current
        z[col + "_accel"] = current - previous
        z[col + "_persistent"] = ((current < 0) & (previous < 0)).astype(int)
        z[col + "_state"] = np.select(
            [(current < 0) & (previous < 0), current < 0, previous < 0],
            ["persistent", "recent", "interrupted"], default="stable_or_up")
    states = z[[k + "_state" for k in SERIES]]
    persistent = states.eq("persistent").any(axis=1)
    recent = states.eq("recent").sum(axis=1)
    z["state"] = np.select([persistent, recent > 0, states.eq("interrupted").any(axis=1)],
                           ["persistent", "recent", "interrupted"], default="stable_or_up")
    z["severity"] = np.where(persistent, 2, recent)
    z["snapshot_severity"] = z[SERIES].lt(0).sum(axis=1)
    return z


def panel():
    x = pd.read_parquet(PANEL, columns=[*KEYS, "selected", "long_probability", "available", "net", *TARGETS])
    x = x[x.long_probability.notna()].sort_values("date")
    cal = pd.DatetimeIndex(pd.read_parquet(base.SPY, columns=["date"]).date).sort_values()
    labeled = x[x.net.notna()]
    idx = cal.get_indexer(labeled.date)
    if idx.min() < 0 or not cal.take(idx + 11).equals(pd.DatetimeIndex(labeled.available)):
        raise ValueError("Unexpected label maturity")
    reports = pd.read_parquet(old.REPORTS, columns=["symbol", "filed", "accn"]).sort_values("filed")
    reports["ambiguous"] = reports.duplicated(["symbol", "filed"], keep=False)
    z = pd.merge_asof(x, reports, by="symbol", left_on="date", right_on="filed",
                      allow_exact_matches=False, tolerance=pd.Timedelta(days=130))
    cols = [*NOW, *[k + lag for k in SERIES for lag in ("_lag1", "_lag2")]]
    q = pd.read_parquet(prior.QUARTERS, columns=["symbol", "filed", "accn", "filed_lag1", "filed_lag2", *cols])
    z = z[z.ambiguous.eq(False)].merge(q, on=["symbol", "accn", "filed"], validate="m:1").dropna(subset=cols)
    if not ((z.filed_lag2 < z.filed_lag1) & (z.filed_lag1 < z.filed) & (z.filed < z.date)).all():
        raise ValueError("Filing dates")
    if z.duplicated(KEYS).any() or not np.isfinite(z[cols]).all().all():
        raise ValueError("Financial series")
    return features(z)


def training(z, year):
    cutoff = pd.Timestamp(year, 1, 1)
    return z[(z.date < cutoff) & (z.available < cutoff) & z.net.notna() & z[TARGETS].notna().all(axis=1)]


def fit(train, test, cols, target):
    """One unit of total weight per company filing, regardless of repeated Oracle signals."""
    keys = ["symbol", "accn"]
    distinct = train.drop_duplicates(keys)
    lo, hi = distinct[cols].quantile(.01), distinct[cols].quantile(.99)
    clipped = distinct[cols].clip(lo, hi, axis=1)
    mean = clipped.mean()
    scale = clipped.std(ddof=0).replace(0., 1.)

    def transform(frame):
        return (frame[cols].clip(lo, hi, axis=1) - mean) / scale

    weights = 1. / train.groupby(keys)[target].transform("size")
    assert abs(weights.sum() - len(distinct)) < 1e-6
    model = LogisticRegression(C=1., solver="lbfgs", max_iter=500, tol=1e-8)
    model.fit(transform(train), train[target], sample_weight=weights)
    limit = float(np.quantile(model.predict_proba(transform(distinct))[:, 1], .75))
    spec = dict(lo=lo.to_dict(), hi=hi.to_dict(), mean=mean.to_dict(), scale=scale.to_dict(),
                coef=dict(zip(cols, model.coef_[0].tolist(), strict=True)),
                intercept=float(model.intercept_[0]), threshold=limit)
    return model.predict_proba(transform(test))[:, 1], spec


def scores(z):
    models, logs, results = {}, [], []
    for year in range(2022, 2027):
        train = training(z, year)
        test = z[z.date.dt.year.eq(year) & z.selected].copy()
        for version, cols in (("path", FULL), ("snapshot", NOW)):
            for target in TARGETS:
                name = f"{version}_{target}"
                prob, spec = fit(train, test, cols, target)
                models[f"{year}_{name}"] = spec
                test[name] = prob
                test[name + "_high"] = prob >= spec["threshold"]
                logs.append(dict(year=year, model=name, rows=len(train), titles=train.symbol.nunique(),
                                 filings=len(train.drop_duplicates(["symbol", "accn"])),
                                 last_available=train.available.max(), first_test=test.date.min(),
                                 scored=len(test), threshold=spec["threshold"]))
        results.append(test.drop(columns=["long_probability", "available", "net", "selected", "ambiguous", *TARGETS]))
    pd.DataFrame(logs).to_csv(DOC / "training.csv", index=False)
    (OUT / "models.json").write_text(json.dumps(models, indent=2, allow_nan=False), encoding="utf-8")
    return pd.concat(results, ignore_index=True)


def inputs():
    predicted = scores(panel())
    selected = pd.read_parquet(old.SIGNALS, columns=[*KEYS, "price", "group", "fund", "filed", "accn"])
    z = selected.merge(predicted, on=[*KEYS, "filed", "accn"], how="left", validate="1:1")
    if not z.fund.notna().equals(z.severity.notna()) or len(predicted) != z.severity.count():
        raise ValueError("Disagreement on three-quarter coverage")
    z["rising"] = z.price.eq(1) & z.severity.notna()
    for version in ("path", "snapshot"):
        for target in TARGETS:
            k = f"{version}_{target}_high"
            z[k] = z[k].eq(True)
    p = pd.read_csv(old.DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip",
                    usecols=[*KEYS, "j", "weight", "reference", *BASES])
    pool = p.merge(z, how="left", on=KEYS, validate="1:1")
    if pool.rising.isna().any() or pool.rising.sum() != 161:
        raise ValueError("Unexpected rising slate")
    return z, pool


def limit(severity, risk, upside):
    raw = severity + np.asarray(risk, dtype=int) - np.asarray(upside, dtype=int)
    return np.where(severity > 0, 1. - .25 * np.clip(raw, 0, 3), 1.)


def factors(p, upside):
    cap = limit(p.severity, p.path_stop3_high, upside)
    return np.where(p.rising, np.minimum(p.E26, cap), p.E26)


def sizing(p):
    arms = p[BASES].copy()
    arms["E33"] = factors(p, p.path_large_high)
    simple = limit(p.severity, False, False)
    arms["trajectory"] = np.where(p.rising, np.minimum(p.E26, simple), p.E26)
    arms["risk_only"] = factors(p, False)
    snap = limit(p.snapshot_severity, p.snapshot_stop3_high, p.snapshot_large_high)
    arms["snapshot"] = np.where(p.rising, np.minimum(p.E26, snap), p.E26)
    arms["restricted"] = np.where(p.group.eq("weakening_up"), arms.E33, p.E26)
    return arms[ARMS]


def randomizations(pool, n=100):
    rng = np.random.default_rng(330033)
    sub = pool[pool.rising & pool.severity.gt(0)]
    strata = list(sub.groupby([sub.date.dt.year, "severity", "path_stop3_high"]).groups.values())
    original = pool.path_large_high.to_numpy()
    movable = np.zeros(len(pool), dtype=bool)
    for indices in strata:
        if np.unique(original[indices]).size > 1:
            movable[indices] = True
    flexible = movable & (factors(pool, True) != factors(pool, False))
    for trial in range(n):
        flags = base.shuffle(original, strata, rng)
        yield trial, factors(pool, flags), int(movable.sum()), int(flexible.sum())

def replay():
    verify()
    selected, pool = inputs()
    selected.to_parquet(OUT / "signals.parquet", index=False)
    masks = sizing(pool)
    pool.drop(columns=BASES).join(masks).to_csv(DOC / "decisions.csv", index=False)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, selected)
    print("verified", len(days), len(pool), pool[pool.rising].state.value_counts().to_dict(), flush=True)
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
            rows.append(dict(r, capital=c, changed=int(coefficients.ne(pool.E26).sum())))
            key = f"{arm}_{c}_{bp}"
            paths[key] = np.r_[book.nav, nav]
            if arm in BASES:
                np.testing.assert_allclose(paths[key], ref[key], atol=1e-6, rtol=0)
        print(arm, [round(r["end"], 2) for r in rows[-4:]], flush=True)
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)
    pd.DataFrame(rows).to_csv(DOC / "portfolios.csv", index=False)
    equity = pd.DataFrame(paths, index=ref.index)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    ret = equity.pct_change(fill_method=None).iloc[1:]
    diff = pd.DataFrame({f"{a}_{b}": 10000 * (ret[f"E33_100000_{b}"] - ret[f"{a}_100000_{b}"])
                         for b in base.FEES for a in ("E26", "E31cap")})
    pd.concat([bootstrap(diff, n) for n in (10, 20, 40)]).to_csv(DOC / "bootstrap.csv", index=False)
    controls = []
    for i, f, movable, flexible in randomizations(pool):
        guides = base.plan(pool, f, len(days))
        for bp in base.FEES:
            r, _, _ = base.follow(days, guides, books[100000, bp], bp, "control", np.ones(len(days)), 0)
            controls.append(dict(trial=i, bp=bp, movable=movable, flexible=flexible, changed=int((masks.E33 != f).sum()),
                                 end=r["end"], intraday_dd=r["intraday_dd"], large=r["large"]))
    pd.DataFrame(controls).to_csv(DOC / "controls.csv", index=False)


if __name__ == "__main__":
    replay()
