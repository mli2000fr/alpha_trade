"""Shared point-in-time selection inputs and historical prices for the 30 books."""

import json

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd

from backtesting import winner_pilot_data as b
from scripts.research.us_e1_inputs import VARIANTS
from scripts.research.us_e80_panel import BASE, LOCAL
from scripts.research.us_virtual30_train import DOC, OUT, PANEL, ROOTS
from service.q051_paper import e33, e80, e83

KEY = ["date", "symbol"]
HEADS = ["early", "win", "tail"]


def read(pattern):
    return pd.read_parquet(next(b.RESEARCH.glob(pattern)))


def prices():
    from common.daily_bar_sources import select_daily_bars

    if not (OUT / "spy_late.parquet").exists():
        from database.connection import get_sqlalchemy_engine
        from modelFactory.data_loader import load_benchmark_bars

        engine = get_sqlalchemy_engine(db_name="alpha_trade")
        late = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date="2026-10-01", end_date="2026-12-30")
        assert late.date.max() == pd.Timestamp("2026-12-30")
        late.to_parquet(OUT / "spy_late.parquet", index=False)
    spy = pd.concat([pd.read_parquet(OUT / f"spy{x}.parquet") for x in ("", "_late")])
    spy = spy.drop_duplicates("date", keep="last").sort_values("date").set_index("date").loc["2020":]
    bars = []
    for key, start, end in [("7c13c0", "2020", "2026"), ("f84316", "2026", "2027")]:
        for path in sorted(ROOTS[key].glob("chunks/*/bars.parquet")):
            f = pd.read_parquet(path, filters=[("date", ">=", pd.Timestamp(start)), ("date", "<", pd.Timestamp(end))])
            if f.duplicated(KEY).any():
                f = select_daily_bars(f)
            bars.append(f[KEY + ["open", "low", "close"]])
    raw = pd.concat(bars)
    for field in ("open", "low", "close"):
        m = raw.pivot(index="date", columns="symbol", values=field).reindex(spy.index)
        archive = pd.read_parquet(b.DATA / f"{field}.parquet")
        m.update(archive)
        m["SPY"] = spy[field]
        print(field, m.shape, m.index[-1], m.loc["2026-10-19":"2026-11-03"].count(axis=1).min())
        m.to_parquet(OUT / f"{field}.parquet")


def overlay():
    q = read("us_e26_trimestres/*/scores.parquet")
    a = q[KEY + ["matched_rank"]].copy()
    a["e26"] = np.select([a.matched_rank.le(0.125), a.matched_rank.le(0.25)], [0.25, 0.75], 1.0)
    t = read("us_e33_ventes_marges/*/signals.parquet")
    cols = [k + s for k in ("growth", "op_change") for s in ("_lag2", "_lag1", "")]
    t["cap33"] = 1.0
    for i, r in t[t.rising.eq(True)].dropna(subset=cols).iterrows():
        v = r[cols].to_numpy(dtype=float)
        if np.isfinite(v).all():
            t.loc[i, "cap33"] = e33.cap(v[:3], v[3:])
    v = read("us_e37_scores/*/features.parquet")
    w = pd.read_csv("doc/backtesting/us_e43_deux_tailles_20261227/choices.csv", parse_dates=["date"])
    for f in (t[KEY + ["cap33"]], v[KEY + ["pct126"]], w[KEY + ["E42", "E43"]]):
        a = a.merge(f, on=KEY, how="outer", validate="1:1")
    return a


def annual(x, year, *, root_2026=None):
    def predict(model, cols=BASE + ["oracle_rank"], frame=x):
        if isinstance(model, tuple):
            model = model[0]
        if hasattr(model, "booster_"):
            model = model.booster_
        assert model.feature_name() == cols
        return model.predict(frame[cols], num_threads=2)

    def load(study):
        path = next(b.RESEARCH.glob(f"us_{study}/*/{year}/models.joblib"))
        info = json.loads(path.with_name("done.json").read_bytes())
        assert all(
            pd.Timestamp(info[k]) < x.date.min()
            for k in ("known", "check_known", "calibrated_to", "check_end")
            if k in info
        )
        return joblib.load(path)

    def ev(models):
        p = predict(models["prob"])
        return p * predict(models["gain"]).clip(0) - (1 - p) * predict(models["loss"]).clip(0)

    x["old_ev"] = ev(load("b_expected_value"))
    x["lost"] = predict(load("p3_holding_time")["lost"]).clip(0, 10)
    p2 = load("p2_joint")
    for h in HEADS:
        x["old_" + h] = predict(p2[h])
        x[h] = x["old_" + h]
    x["ev"] = x.old_ev
    if year == 2026:
        root = root_2026 or ROOTS["f84316"]
        x["ev"] = ev(joblib.load(root / "expected_value/ev-2026.joblib"))
        for h, model in json.loads((root / "p2/2026.json").read_bytes())["models"].items():
            x[h] = predict(lgb.Booster(model_str=model))
        from hashlib import sha256

        path = next(b.RESEARCH.glob("us_e80_mutualisation/*/C.txt"))
        assert sha256(path.read_bytes()).hexdigest() == e80.CHECKSUM
        x["C"] = predict(lgb.Booster(model_file=str(path)), BASE + LOCAL)
        x["old_ev"] = ev(joblib.load(ROOTS["2320eb"] / "expected_value/ev-2026.joblib"))
        x[list(e83.NAMES)] = e83.predict(x.set_index("symbol")).to_numpy()
    else:
        directory = OUT / str(year)
        assert pd.Timestamp(json.loads((directory / "checks.json").read_bytes())["last"]) < x.date.min()

        def trained(name):
            return lgb.Booster(model_file=str(directory / (name + ".txt")))

        x["C"] = predict(trained("C"), BASE + LOCAL)
        for name, groups in json.loads((directory / "groups.json").read_bytes()).items():
            for j, f in x.groupby(x.symbol.map(groups)):
                x.loc[f.index, name] = predict(trained(f"{name}_{int(j)}"), BASE, f)
    assert x[["ev", "C", *e83.NAMES, *HEADS]].notna().all().all()
    return x.drop(columns=BASE + LOCAL)


def scores():
    p = pd.read_parquet(VARIANTS / "CONTROL/pool.parquet")
    assert (p.model_available_date < p.date).all()
    q = read("us_e52_hybride/*/ranks.parquet")
    keep = KEY + [
        "long_probability",
        "long_auc",
        "long_auc_available_date",
        "long_model_sha256",
        "oracle_rank",
        "fold_start",
    ]
    x = pd.concat([p[p.date.dt.year.between(2021, 2025)][keep], q[q.oracle_rank <= 179][keep]], ignore_index=True)
    assert x.groupby("date").size().eq(179).all()
    x = x[~x.symbol.isin(["EXPI", "SATS"])].sort_values(["date", "oracle_rank"])
    x["oracle_rank"] = x.groupby("date").cumcount() + 1
    x["long_rank"] = x.groupby("date").long_probability.rank(method="first", ascending=False)
    x["long_auc_available_date"] = pd.to_datetime(x.long_auc_available_date)
    assert (x.loc[x.long_auc.ge(0.5), "long_auc_available_date"] < x.loc[x.long_auc.ge(0.5), "date"]).all()
    x = x.merge(overlay(), on=KEY, how="left", validate="1:1")
    features = pd.read_parquet(PANEL, filters=[("date", ">=", pd.Timestamp("2021"))])
    x = x.merge(features, on=KEY, how="left", validate="1:1")
    out = []
    for year, g in x.groupby(x.date.dt.year):
        print(year, len(g), g[BASE].isna().any(axis=1).sum(), flush=True)
        out.append(annual(g.copy(), year))
    pd.concat(out, ignore_index=True).to_parquet(OUT / "scores.parquet", index=False)


if __name__ == "__main__":
    DOC.mkdir(parents=True, exist_ok=True)
    if not (OUT / "close.parquet").exists():
        prices()
    scores()
