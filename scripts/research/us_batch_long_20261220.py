"""Audit descriptif LONG USA hors us_pipeline. Exécuter avec python -m scripts.research.us_batch_long_20261220."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("artifacts/research/us_batch_long_20261220")
END = pd.Timestamp("2026-12-21")
runs = pd.read_parquet(ROOT / "runs.parquet")
ok = runs.loc[runs.status.isin(["COMPLETED", "COMPLETED_WITH_WARNINGS"])].set_index("run_id").finished_at


def read(key):
    x = pd.read_parquet(ROOT / f"{key}.parquet")
    if "run_id" in x:
        x["end"] = x.run_id.map(ok)
        x = x.dropna(subset=["t", "end"]).copy()
        x["t"] = x[["t", "end"]].max(axis=1)
    if "d" in x:
        x["d"] = pd.to_datetime(x.d)
    if key not in ("bars", "macro"):
        x = x[x.symbol.isin(symbols)]
    return x[x.t < END].copy()


bars = read("bars")
bars = bars[bars.d.between("2026-09-03", "2026-12-16")]
dates = pd.DatetimeIndex(sorted(bars.d.unique()), name="date")
symbols = pd.Index(sorted(bars.symbol.unique()), name="symbol")
cut = dates + pd.Timedelta(hours=13)
ix = pd.MultiIndex.from_product([dates, symbols])
panel = pd.DataFrame(index=ix)


def wide(x, col):
    return x.pivot(index="d", columns="symbol", values=col).reindex(index=dates, columns=symbols)


def recent(x, fields, days):
    # Le dernier millésime effectivement reçu. Les corrections tardives ne remontent pas dans le temps.
    x = x.sort_values(["d", "t"])
    items = []
    for day, limit in zip(dates, cut):
        subset = x[(x.t < limit) & x.d.between(day - pd.Timedelta(days=days), day, inclusive="left")]
        items.append(subset.drop_duplicates("symbol", keep="last").set_index("symbol")[fields].reindex(symbols))
    joined = pd.concat(items, keys=dates)
    for col in fields:
        panel[col] = joined[col]


def previous(x, col):
    # Choix de la dernière collecte disponible avant 13h UTC le lendemain de bourse.
    valid = x[x.t < x.d.map(dict(zip(dates[:-1], cut[1:])))]
    return wide(valid.sort_values("t").drop_duplicates(["d", "symbol"], keep="last"), col).shift()


o, h, l, c, v = [wide(bars, k) for k in "ohlcv"]
events = read("events")
events = events[events.kind.isin(["split", "reverse_split", "spinoff", "spinoff_from",
                                    "ticker_adopted", "ticker_retired"])]
breaks = wide(events.groupby(["symbol", "d"], as_index=False).t.min(), "t")
r = c / c.shift() - 1
liq = (v*c).rolling(10).mean()
features = dict(
    close=c, liq=liq, momentum1=r, momentum5=c/c.shift(5)-1, momentum10=c/c.shift(10)-1,
    lowvol=-r.rolling(10).std(), contraction=r.rolling(10).std()-r.rolling(3).std(),
    high10=c/h.rolling(10).max(), close_high=(c-l)/(h-l).replace(0, np.nan),
    vol_spike=v/v.shift().rolling(5).mean().replace(0, np.nan),
    accumulation=((v*np.sign(r)).rolling(5).sum()/v.rolling(5).sum()),
    prior_trend=c.shift(2)/c.shift(10)-1, dip2=1-c/c.shift(2),
)
# Toutes les barres jusqu'au dernier cours retenu doivent avoir été reçues.
stamp = wide(bars, "t")
known = stamp.astype("int64").where(stamp.notna()).rolling(11).max().to_numpy()
row = np.arange(len(dates))[:, None]
col = np.arange(len(symbols))[None, :]
last = np.full(c.shape, -1)
for lag in (3, 2, 1):
    available = known[:-lag] < cut.asi8[lag:, None]
    last[lag:] = np.where(available, row[:-lag], last[lag:])
valid = last >= 0
for j in range(10):
    valid &= ~(breaks.to_numpy()[last-j, col] < cut.to_numpy()[:, None])
panel["age"] = np.where(valid, row-last, np.nan).ravel()
for k, x in features.items():
    panel[k] = np.where(valid, x.to_numpy()[last, col], np.nan).ravel()
panel["reversal1"] = -panel.momentum1
panel["reversal5"] = -panel.momentum5

# Rendements bruts de dividendes, coûts de transaction hypothétiques de 20 pb.
for horizon in (1, 5, 10):
    path = (c.gt(0) & v.gt(0)).rolling(horizon).min().shift(1-horizon).eq(1) & o.gt(0)
    if horizon > 1:
        path &= breaks.notna().rolling(horizon-1).sum().shift(1-horizon).eq(0)
    panel[f"y{horizon}"] = ((c.shift(1-horizon)/o-1)*100 - .2).where(path).to_numpy().ravel()

sec = read("sec")
sec = sec[sec.kind.isin(["8-K", "8-K/A"])].assign(filing=1.)
recent(sec, ["filing"], 7)
panel["filing"] = panel.filing.fillna(0.)
sector = read("sector")
sector["sector"] = sector.sector.replace({"Consumer Cyclical": "Consumer Discretionary",
                                         "Consumer Defensive": "Consumer Staples", "": None})
recent(sector, ["sector"], 30)
borrow = read("borrow")
borrow["d"] = borrow.t.dt.normalize()
recent(borrow, ["easy", "tradable"], 7)
cap = read("cap")
recent(cap[(cap.source == "FINNHUB") & cap.cap.gt(0)], ["cap"], 14)
fund = read("fund")
fund["period"] = pd.to_datetime(fund.fiscal_period_end)
old = fund[(fund.source == "SEC_EDGAR") & fund.form.isin(["10-Q", "10-K"])
           & (fund.d - fund.period).dt.days.between(365, 460)]
recent(old.rename(columns={"roe":"old_roe", "growth":"old_growth"}), ["old_roe", "old_growth"], 150)
fund = fund[(fund.source == "SEC_EDGAR") & fund.form.isin(["10-Q", "10-K"])
            & (fund.d - fund.period).dt.days.between(0, 120)]
recent(fund, ["roe", "growth", "net_margin"], 150)
cons = read("cons")
cons = cons[(cons.en >= 3) & cons.eps_avg.between(cons.eps_low, cons.eps_high)]
cons["eps_change"] = (cons.eps_current-cons.eps_30d_ago)/cons.eps_30d_ago.abs().replace(0, np.nan)
cons["revisions"] = (cons.up30-cons.dn30)/cons.en
cons = cons.sort_values(["period", "t"]).drop_duplicates(["symbol", "d", "t"], keep="last")
recent(cons, ["eps_change", "revisions"], 7)

opening = read("opening")
opening = opening[(opening.n == opening.nu) & opening.n.between(45, 60)
                  & (opening[["a", "b", "z"]] > 0).all(axis=1)]
opening["hour"] = opening.z/opening.a-1
opening["first15"] = opening.b/opening.a-1
opening["last45"] = opening.z/opening.b-1
opening["hour_vol"] = opening.vol
snap = read("snap")
snap["lowiv"] = (-(snap.ci+snap.pi)/2).where((snap.ci > 0) & (snap.pi > 0))
snap["tight"] = -snap.spread
snap["call_oi"] = (snap.co/(snap.co+snap.po)).where(snap.co+snap.po >= 100)
opt = read("opt")
opt["call_vol"] = (opt.cv/(opt.cv+opt.pv)).where(opt.cv+opt.pv >= 100)
for source, cols in [(opening, ["hour", "first15", "last45", "hour_vol"]),
                     (snap, ["lowiv", "tight", "call_oi"]), (opt, ["call_vol"])]:
    for k in cols:
        x = previous(source, k)
        panel[k] = x.to_numpy().ravel()
        if k in ["hour", "call_vol", "call_oi", "lowiv", "tight"]:
            panel[k+"_3"] = x.rolling(3).mean().to_numpy().ravel()
            panel[k+"_delta"] = x.diff(2).to_numpy().ravel()
        if k == "hour_vol":
            panel["hour_surge"] = (x/x.shift().rolling(3).mean()).to_numpy().ravel()
panel["hour_reversal"] = -panel.hour
panel["hour_reversal_3"] = -panel.hour_3
macro = read("macro")
m = macro[macro.k.eq("TREASURY_CMT_NOMINAL_10Y") & macro.val.notna()].sort_values(["d", "t"])
rate = {}
for day, limit in zip(dates, cut):
    history = m[(m.t < limit) & (m.d < day)].drop_duplicates("d", keep="last")
    if len(history) >= 6 and (day-history.d.iloc[-1]).days <= 7:
        rate[day] = history.val.iloc[-1]-history.val.iloc[-6]

panel = panel.replace([np.inf, -np.inf], np.nan)
base = panel[(panel.close >= 5) & (panel.liq >= 5e6) & panel.lowvol.notna() & panel.tradable.eq(1)].copy()
base["sector_trend"] = base.groupby([pd.Grouper(level=0), "sector"]).momentum5.transform("mean")
base["relative_dip"] = base.sector_trend-base.momentum5
print("Base", len(base), base.index.get_level_values(1).nunique(), base.groupby(level=0).size().describe())
print("Age", base.age.value_counts(), "Easy", base.easy.value_counts(dropna=False))
print("Secteurs", base.sector.notna().mean(), "Observations", base.count().to_dict())
print("Age minimal disponible par séance", panel.age.groupby(level=0).min().value_counts(dropna=False))
base.to_parquet(ROOT / "panel.parquet")

single = """momentum1 momentum5 momentum10 reversal1 reversal5 lowvol contraction high10 close_high
vol_spike liq accumulation dip2 prior_trend cap roe growth net_margin eps_change revisions
hour first15 last45 hour_surge hour_3 hour_delta hour_reversal hour_reversal_3
lowiv lowiv_3 lowiv_delta tight tight_3 tight_delta call_oi call_oi_3 call_oi_delta
call_vol call_vol_3 call_vol_delta sector_trend relative_dip old_roe old_growth""".split()
combos = {
    "trend_dip": ["prior_trend", "dip2"],
    "trend_flow": ["momentum5", "accumulation"],
    "trend_iv": ["momentum5", "lowiv"],
    "trend_calls": ["momentum5", "call_vol_3"],
    "trend_hour": ["momentum5", "hour_3"],
    "calm_dip": ["lowvol", "reversal5"],
    "calm_trend": ["lowvol", "momentum5"],
    "calm_iv": ["lowvol", "lowiv"],
    "calm_hour": ["lowvol", "hour_reversal_3"],
    "dip_hour": ["reversal5", "hour"],
    "dip_iv": ["reversal5", "lowiv"],
    "oi_flow": ["call_oi_delta", "call_vol_3"],
    "hour_flow": ["hour_3", "call_vol_3"],
    "quality": ["roe", "net_margin", "growth"],
    "quality_dip": ["roe", "growth", "reversal5"],
    "quality_trend": ["roe", "growth", "momentum5"],
    "quality_calm": ["roe", "growth", "lowvol"],
    "revisions_trend": ["revisions", "momentum5"],
    "revisions_quality": ["eps_change", "roe"],
    # Exploration complémentaire après examen des premiers résultats.
    "old_quality_iv": ["old_growth", "old_roe", "lowiv_3"],
    "sector_dip": ["sector_trend", "relative_dip"],
    "relative_dip_iv": ["relative_dip", "lowiv_3"],
    "hour_iv": ["hour_reversal", "lowiv_3"],
    "dip_iv3": ["reversal5", "lowiv_3"],
}
tests = {s: [s] for s in single} | combos | {"filing": ["filing"], "hard": ["easy"]}
pairs = {k+"_3": k for k in ["hour", "hour_reversal", "lowiv", "tight", "call_oi", "call_vol"]}
pairs.update({k+"_delta": k for k in ["hour", "lowiv", "tight", "call_oi", "call_vol"]})
pairs.update({"momentum5": "momentum1", "momentum10": "momentum1", "reversal5": "reversal1"})
rng = np.random.default_rng(20261220)
results, daily, comparisons = [], [], []


def top(scores):
    return scores.groupby(level=0).rank(pct=True) > .80


def block_interval(series, horizon):
    a = series.to_numpy()
    n = len(a)
    if n < 15:
        return np.nan, np.nan
    # Blocs circulaires au moins aussi longs que la détention.
    length = max(5, horizon)
    starts = rng.integers(n, size=(2000, (n+length-1)//length, 1))
    idx = ((starts+np.arange(length)) % n).reshape(2000, -1)[:, :n]
    return np.percentile(a[idx].mean(axis=1), [2.5, 97.5])


def mean_by_day(x):
    return x.groupby(level=0).mean()


for name, fields in tests.items():
    u = base.dropna(subset=fields)
    ranks = u[fields].groupby(level=0).rank(pct=True)
    chosen = top(ranks.mean(axis=1))
    if name in ("filing", "hard"):
        chosen = u.filing.eq(1) if name == "filing" else u.easy.eq(0)
    for hzn in (1, 5, 10):
        y = u[f"y{hzn}"]
        picked = y.where(chosen)
        g = y.groupby(level=0)
        stats = pd.DataFrame(dict(n=g.count(), selected=picked.groupby(level=0).count(),
                                  missing=(chosen & y.isna()).groupby(level=0).sum(),
                                  ret=mean_by_day(picked), universe=g.mean(),
                                  win=100*mean_by_day(picked.gt(0).where(picked.notna())),
                                  win_base=100*mean_by_day(y.gt(0).where(y.notna())),
                                  other=mean_by_day(y.where(~chosen))))
        stats = stats[(stats.n >= 50) & (stats.selected >= 10) & (stats.n-stats.selected >= 10)].copy()
        if stats.empty:
            print("Insuffisant", name, hzn)
            continue
        stats["edge"] = stats.ret-stats.universe
        stats["loss5"] = 100*mean_by_day(picked.le(-5).where(picked.notna()))
        stats["gain5"] = 100*mean_by_day(picked.ge(5).where(picked.notna()))
        stats["loss5_base"] = 100*mean_by_day(y.le(-5).where(y.notna()))
        stats["gain5_base"] = 100*mean_by_day(y.ge(5).where(y.notna()))
        stats["vs_rest"] = stats.ret-stats.other
        stats["hit_edge"] = stats.win-stats.win_base
        stats["positive"] = 100*stats.edge.gt(0)
        stats["sector_edge"] = mean_by_day((y-y.groupby([pd.Grouper(level=0), u.sector]).transform("mean")).where(chosen))
        stats["vol_edge"] = mean_by_day((y-y.groupby([pd.Grouper(level=0),
            np.ceil(u.lowvol.groupby(level=0).rank(pct=True)*10)]).transform("mean")).where(chosen))
        stats["rate"] = stats.index.map(rate)
        stats["early"] = stats.index <= dates[dates.get_loc("2026-11-06")-hzn+1]
        stats["late"] = stats.index >= "2026-11-09"
        daily.append(stats.assign(signal=name, horizon=hzn))
        lo, hi = block_interval(stats.edge, hzn)
        offsets = stats.edge.groupby(dates.get_indexer(stats.index) % hzn).mean()
        results.append(dict(signal=name, h=hzn, days=len(stats), start=stats.index.min().date(),
            end=stats.index.max().date(), obs=stats.selected.sum(), missing=stats.missing.sum(),
            mean_n=stats.n.mean(), early_n=stats.early.sum(), late_n=stats.late.sum(),
            early=stats.edge[stats.early].mean(), late=stats.edge[stats.late].mean(),
            **stats.drop(columns=["n", "selected", "missing", "rate", "early", "late"]).mean().to_dict(),
            lo=lo, hi=hi, offsets_positive=(offsets>0).sum(), offsets_min=offsets.min(),
            offsets_max=offsets.max(), worst_day=stats.ret.min(), median_edge=stats.edge.median()))
        if hzn in (5, 10):
            for key in fields if name in combos else ([pairs[name]] if name in pairs else []):
                ref = y.where(top(u[key]))
                benchmark = mean_by_day(ref).where(ref.groupby(level=0).count() >= 10)
                delta = (stats.ret-benchmark).dropna()
                if delta.empty:
                    continue
                low, high = block_interval(delta, hzn)
                comparisons.append(dict(signal=name, reference=key, h=hzn, days=len(delta),
                    gain=delta.mean(), early=delta[stats.early.reindex(delta.index)].mean(),
                    late=delta[stats.late.reindex(delta.index)].mean(),
                    positive=100*delta.gt(0).mean(), lo=low, hi=high))

for tag, table in [("scores", pd.DataFrame(results)), ("pairs", pd.DataFrame(comparisons)),
                   ("daily", pd.concat(daily).reset_index())]:
    table.to_csv(ROOT / f"{tag}.csv", index=False, float_format="%.6f")

# Sensibilité aux règles de sélection et aux absences, sans réoptimiser les scores.
details = pd.concat(daily).reset_index()
checks = []
for signal, cols in {"lowiv_3": ["lowiv_3"], "hour_iv": ["lowiv_3", "hour_reversal"],
                     "dip_iv3": ["lowiv_3", "reversal5"], "old_roe": ["old_roe"],
                     "sector_dip": ["sector_trend", "relative_dip"]}.items():
    sample = details[(details.signal == signal) & (details.horizon == 10)].set_index("date")
    for day, sample_day in sample.iterrows():
        frame = base.loc[day].dropna(subset=cols)
        ranks = frame[cols].rank(pct=True)
        score = ranks.mean(axis=1)
        masks = {"quintile":score.rank(pct=True) > .80, "top20":score.rank(ascending=False,method="first") <= 20,
                 "first_only":ranks[cols[0]] > .80}
        if "lowiv_3" in cols:
            masks["last_iv_only"] = frame.lowiv.rank(pct=True) > .80
        for rule, mask in masks.items():
            y = frame.y10[mask]
            if rule == "quintile":
                assert np.isclose(y.mean(), sample_day.ret)
            checks.append(dict(signal=signal, rule=rule, date=day, late=sample_day.late, early=sample_day.early,
                n=y.count(), missing=y.isna().sum(), net=y.mean(), edge=y.mean()-sample_day.universe,
                win=100*(y.dropna()>0).mean(), loss5=100*(y.dropna()<=-5).mean(),
                gain5=100*(y.dropna()>=5).mean(), stress=y.fillna(-100).mean(),
                clipped=y.clip(-15, 15).mean()-frame.y10.clip(-15, 15).mean()))
pd.DataFrame(checks).to_csv(ROOT / "checks.csv", index=False, float_format="%.6f")
