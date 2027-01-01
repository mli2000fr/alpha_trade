"""Cross-check point-in-time overlays and reproduce them on the new 2026 selection."""

import json
from hashlib import sha256

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_metrics import predict
from scripts.research.us_virtual30_data import KEY, OUT, ROOTS, b, read
from service.q051_paper import e28_scores, e33, e37, e42

ROOT = ROOTS["f84316"]


def accounts(x):
    reports = read("us_e25_fondamentaux/*/reports.parquet")
    reports["duplicate"] = reports.duplicated(["symbol", "filed"], keep=False)
    cols = [k + s for k in ("growth", "op_change") for s in ("_lag2", "_lag1", "")]
    keys = ["symbol", "filed", "accn"]
    quarters = read("us_e26_trimestres/*/quarters.parquet")
    reports = reports.merge(quarters[keys + cols + ["filed_lag1", "filed_lag2"]], on=keys, how="left", validate="m:1")
    f = pd.merge_asof(
        x[KEY].sort_values("date"),
        reports.sort_values("filed"),
        left_on="date",
        right_on="filed",
        by="symbol",
        allow_exact_matches=False,
        tolerance=pd.Timedelta(days=130),
    )
    f["age"] = (f.date - f.filed).dt.days
    f["annual"] = f.form.eq("10-K").astype(int)
    ok = f.duplicate.eq(False) & f[cols + e28_scores.FEATURES].notna().all(axis=1)
    assert (f.loc[ok, "filed_lag2"] < f.loc[ok, "filed_lag1"]).all() and (
        f.loc[ok, "filed_lag1"] < f.loc[ok, "filed"]
    ).all()
    return f[ok].set_index(KEY)


def update_sec(x, p, sec):
    selected = x.long_rank.le(10) & x.long_probability.gt(0.5) & x.long_auc.ge(0.5)
    a = (
        x[selected | ((x.date.dt.year == 2026) & x.long_probability.notna())][KEY]
        .join(sec, on=KEY)
        .dropna(subset="age")
    )
    i = p.dates.get_indexer(a.date)
    k = np.array([p.cols[s] for s in a.symbol])
    c = p.close[i[:, None] + np.arange(-60, 1), k[:, None]]
    f = p.split[i[:, None] + np.arange(-60, 1), k[:, None]]
    c = c * f.cumprod(axis=1)
    valid = np.isfinite(c).all(axis=1) & (c.min(axis=1) > 0) & a.date.lt("2026-10-01")
    rising = valid & ((c[:, [-1]] > c[:, [-6, -21, -61]]).sum(axis=1) >= 2)
    a["cap"] = 1.0
    for r in a[rising & selected.loc[a.index]].itertuples():
        a.loc[r.Index, "cap"] = e33.cap(
            [r.growth_lag2, r.growth_lag1, r.growth], [r.op_change_lag2, r.op_change_lag1, r.op_change]
        )
    x.loc[selected, "cap33"] = a.cap.reindex(x.index[selected]).fillna(1.0)
    ready = a[valid & (a.date.dt.year == 2026) & (c[:, -1] / c[:, -6:-1].max(axis=1) <= 0.97 + 1e-12)]
    z = e28_scores.predict(ready)
    pct = z.score.groupby(ready.date).rank(method="average", pct=True)
    x.loc[x.date.dt.year == 2026, "e26"] = 1.0
    x.loc[ready.index, "e26"] = np.select([pct <= 0.125, pct <= 0.25], [0.25, 0.75], 1.0)
    print("SEC", len(ready), sum(x.cap33 < 1), sum(x.e26 < 1))


def rarity2021(x, calendar):
    from scripts.research import us_e37_scores as study

    panel = read("us_e15_fiabilite/*/candidates.parquet")
    f = x[(x.date.dt.year == 2021) & x.long_rank.le(10) & x.long_probability.gt(0.5) & x.long_auc.ge(0.5)]
    candidates = panel[study.COLS].merge(f[KEY + ["long_probability"]], on=KEY, validate="1:1", suffixes=("", "_orig"))
    assert np.allclose(candidates.long_probability, candidates.long_probability_orig)
    registry = study.models()
    lookup = dict(iter(candidates.groupby("symbol")))
    for file in sorted((study.E9 / "panels").glob("*.parquet")):
        a = pd.read_parquet(
            file,
            columns=KEY + ["identity", *study.FEATURES],
            filters=[("date", ">=", pd.Timestamp("2021")), ("date", "<", pd.Timestamp("2022"))],
        )
        for s, frame in a.groupby("symbol", observed=True):
            if s not in lookup:
                continue
            for (identity, code), g in lookup[s].groupby(["identity", "version"]):
                levels, _ = study.build(g, frame[frame.identity == identity], calendar, registry[code])
                candidates.loc[g.index, "pct126"] = levels.pct126.where(
                    levels.C.notna() & levels.A.notna() & levels.B.notna()
                )
    return candidates[KEY + ["pct126"]]


def current_paths(t, bars, bench, calendar):
    from modelFactory.oracle_path.directional import ModelSelector

    manifest = json.loads((ROOT / "directional/manifest.json").read_bytes())
    selector = ModelSelector(manifest)
    results = []
    by_name = dict(iter(t.groupby("symbol")))
    for s, history in bars.groupby("symbol", observed=True):
        if s not in by_name:
            continue
        g = by_name[s]
        model = selector.select(s, "long", g.date.min().date())
        assert g.long_model_sha256.eq(model["sha256"]).all()
        allowed = calendar[(calendar.year == 2026) & (calendar > pd.Timestamp(model["available"]))]
        frame = directional.panels(history, bench, calendar, feature_mode="compact_volatility")
        frame = frame[frame.date.isin(allowed)]
        path = ROOT / model["file"]
        assert sha256(path.read_bytes()).hexdigest() == model["sha256"]
        values = pd.Series(predict(joblib.load(path), frame), index=frame.date).reindex(allowed)
        for r in g.itertuples():
            chunk = values.loc[: r.date].iloc[-127:].copy()
            assert abs(chunk.iloc[-1] - r.long_probability) < 1e-8, (s, r.date, chunk.iloc[-1], r.long_probability)
            chunk.iloc[-1] = r.long_probability
            v = e42.trajectory(chunk.iloc[-21:], None)
            results.append(dict(date=r.date, symbol=s, pct126=e37.percentile(chunk), **v))
    return pd.DataFrame(results)


def new_year(x, sec, *, ranks=None, panel_root=None, benchmark=None):
    from scripts.research.us_e42_risque import FULL, matured

    all_ranks = read("us_e52_hybride/*/ranks.parquet") if ranks is None else ranks
    rank = all_ranks.pivot(index="date", columns="symbol", values="oracle_rank")
    t = x[(x.date.dt.year == 2026) & x.long_rank.le(10) & x.long_probability.gt(0.5) & x.long_auc.ge(0.5)].copy()
    source = panel_root or ROOT
    bench = pd.read_parquet(benchmark or source / "directional/benchmark.parquet")
    calendar = pd.DatetimeIndex(bench.date)
    bars = pd.concat([pd.read_parquet(file) for file in sorted(source.glob("chunks/*/bars.parquet"))])
    bars = bars[bars.symbol.isin(t.symbol)].sort_values(["symbol", "date"])
    assert not bars.duplicated(KEY).any()
    paths = OUT / "current_paths.parquet"
    if not paths.exists():
        current_paths(t, bars, bench, calendar).to_parquet(paths, index=False)
    trajectories = pd.read_parquet(paths)
    assert len(trajectories) == len(t)
    print("trajectories", len(trajectories), flush=True)
    t = t.merge(trajectories.drop(columns="pct126"), on=KEY, validate="1:1")
    t["current"] = t.long_probability
    t["large"] = t.net.ge(0.15).astype(float)
    t = t.join(matured(t, calendar), on="date")
    t = t.join(sec[["growth", "op_change", "growth_lag1", "op_change_lag1", "growth_lag2", "op_change_lag2"]], on=KEY)
    for k in ("growth", "op_change"):
        t[k + "_step"] = t[k] - t[k + "_lag1"]
        t[k + "_prev"] = t[k + "_lag1"] - t[k + "_lag2"]
    for n in (5, 20):
        prev = rank.shift(n).stack().rename("prev")
        t[f"shift{n}"] = t.oracle_rank - t.join(prev, on=KEY).prev
    market = []
    daily = bars[bars.date.ge("2025-09-01")].copy()
    for d, g in t.groupby("date"):
        dates = calendar[calendar <= d][-61:]
        data = daily[daily.date.isin(dates) & daily.symbol.isin(g.symbol)]
        for s, v in e42.market(data, g, dates, bench).items():
            market.append(dict(date=d, symbol=s, **{k: z for k, z in v.items() if k in FULL and k not in t}))
    t = t.merge(pd.DataFrame(market), on=KEY, validate="1:1")
    initial = e42.initial()
    initial = initial[initial.available.lt("2026-01-02") & ~initial.symbol.isin(["EXPI", "SATS"])]
    train = pd.concat([initial, t.reindex(columns=initial.columns)], ignore_index=True)
    for q, g in t.groupby(t.date.dt.to_period("Q")):
        sample = g.reindex(columns=FULL).astype(float)
        sample.index = g.index.astype(str)
        decisions, meta = e42.score(train, sample.to_dict("index"), g.date.min())
        print(q, meta["training"], meta["last"], flush=True)
        for idx, r in decisions.items():
            t.loc[int(idx), ["E42", "E43"]] = r["E42"], r["E43"]
    if ranks is not None:
        return trajectories.merge(t[KEY + ["E42", "E43"]], on=KEY, validate="1:1")
    ref = pd.read_csv(next(b.RESEARCH.glob("us_e49_univers/*/risk.csv")), parse_dates=["date"])
    check = ref.merge(t, on=KEY)
    print("E42 cross-check", len(check), sum(check.E42_x == check.E42_y))
    t = t.set_index(KEY)
    t.update(ref.set_index(KEY)[["E42", "E43"]])
    return trajectories.merge(t[["E42", "E43"]].reset_index(), on=KEY, validate="1:1")


def main():
    x = pd.read_parquet(OUT / "scores.parquet")
    p = b.Prices({f: pd.read_parquet(OUT / f"{f}.parquet") for f in ("open", "low", "close")})
    sec = accounts(x)
    update_sec(x, p, sec)
    x.loc[x.date.dt.year.eq(2026), "pct126"] = np.nan
    updated = new_year(x, sec)
    x = x.set_index(KEY)
    x.update(updated.set_index(KEY))
    x.reset_index().to_parquet(OUT / "enhanced.parquet", index=False)
    early = rarity2021(x.reset_index(), p.dates)
    x.update(early.set_index(KEY))
    print("2021", len(early), early.pct126.count())
    x.reset_index().to_parquet(OUT / "enhanced.parquet", index=False)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
