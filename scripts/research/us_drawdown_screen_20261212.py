"""Offline risk diagnostics only. Daily close curves, no execution or order simulation."""
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path("artifacts/research")
EV = ROOT / "us_b_expected_value/20261212-v1"
OUT = ROOT / "us_drawdown_screen/20261212-v1"


def load():
    def curve(folder, name):
        x = pd.read_csv(folder / name, index_col=0)
        x.index = pd.to_datetime(x.index, utc=True).tz_localize(None)
        assert x.index.is_monotonic_increasing and x.index.is_unique
        return x

    daily = curve(EV, "daily.csv")
    mod = curve(ROOT / "us_q051_modulated_budget/20261130-v1", "capital-curves.csv")
    check = curve(ROOT / "us_b_qualification/20261212-v1", "daily.csv")
    assert daily.index.equals(mod.index) and daily.index.equals(check.index)
    np.testing.assert_allclose(daily.B, check.B, rtol=1e-10)
    np.testing.assert_allclose(mod.VOL20_REGIME, check.V, rtol=1e-10)
    data = pd.concat([daily[["B", "RERANK"]], mod[["CONTROL", "C_VOL25_20_RECOVERY",
                                                   "VOL20", "VOL20_REGIME"]], check.SPY], axis=1)
    assert (data > 0).all().all() and len(data) == 1443
    data.loc[pd.Timestamp("2021-01-01")] = 4000.
    return data.sort_index()


def stats(curve):
    a = curve.to_numpy()
    dd = a / np.maximum.accumulate(a) - 1
    w = np.lib.stride_tricks.sliding_window_view(a, 64)
    loss = (w / np.maximum.accumulate(w, axis=1) - 1).min(axis=1)
    k = int(np.ceil(.05 * len(loss)))
    years = (curve.index[-1] - curve.index[0]).days / 365.25
    return dict(total=100*(a[-1]/a[0]-1), cagr=100*((a[-1]/a[0])**(1/years)-1),
                dd=100*dd.min(), bad_63=100*np.sort(loss)[:k].mean(),
                worst_63=100*loss.min(), windows=len(loss), tail_windows=k)


def diagnostic(s):
    # Observe the shadow portfolio at close t, change the synthetic weight at
    # t+1 close, receive the first scaled return between t+1 and t+2.
    ret = s.pct_change(fill_method=None)
    vol = ret.rolling(20).std()
    trigger = vol > vol.shift().rolling(252).quantile(.90)
    scale = 1 - .5 * trigger.shift(2, fill_value=False).astype(float)
    constant = pd.Series(1., index=s.index)
    constant.iloc[274:] = scale.iloc[274:].mean()
    assert np.isclose(constant.mean(), scale.mean())
    scenarios = {"original": pd.Series(1., index=s.index),
                 "extreme": scale, "same_mean_ex_post": constant}
    for mode, weights in scenarios.items():
        # Indicative 8bp per change in notional, in addition to embedded costs.
        fee = .0008 * weights.diff().abs().fillna(0.)
        path = (1 + weights * ret.fillna(0.) - fee).cumprod() * 4000
        yield dict(scenario=mode, **stats(path), mean_scale=weights.iloc[1:].mean(),
                   days_reduced=int((weights < 1).sum()), switches=int((fee>0).sum()))


def remaining(trades, sessions):
    """Continuation value at H5 close for B positions still open after five sessions."""
    calendar = sessions[1:]
    entry = calendar.get_indexer(pd.to_datetime(trades.entry_date, utc=True).dt.tz_localize(None).dt.normalize())
    exit_day = calendar.get_indexer(pd.to_datetime(trades.exit_date, utc=True).dt.tz_localize(None).dt.normalize())
    assert min(entry.min(), exit_day.min()) >= 0
    h = trades.loc[exit_day-entry >= 5].copy()
    h["date"] = calendar[entry[h.index]+4]
    h["open6"] = calendar[entry[h.index]+5]
    h["year"] = h.date.dt.year
    base = ROOT / "us_q051_feature_groups/20261116-lot1/years"
    keys = ["date", "symbol"]
    ranks = []
    for year in range(2021, 2027):
        x = pd.read_parquet(base/str(year)/"oracle.parquet",columns=keys+["proba_extreme"])
        x = x.sort_values(keys[:1]+["proba_extreme","symbol"], ascending=[True,False,True])
        x["oracle_rank"] = x.groupby("date").cumcount()+1
        ranks.append(x.merge(h[keys].drop_duplicates(),on=keys,validate="1:1"))
    h = h.merge(pd.concat(ranks)[keys+["oracle_rank"]],on=keys,how="left",validate="1:1")
    op = pd.read_parquet(ROOT / "us_q051_price_repair/20261129-v1/inputs/open.parquet")
    h["price6"] = [op.at[day, symbol] for day,symbol in zip(h.open6,h.symbol)]
    assert (h.price6 > 0).all()
    h["stay"] = 100*(h.exit_price/h.price6-1)
    h["group"] = np.select([h.oracle_rank.isna(), h.oracle_rank<=179], ["missing", "in"], "out")
    close = pd.read_parquet(ROOT / "us_q051_price_repair/20261129-v1/inputs/close.parquet")
    h["gain5"] = [close.at[day, symbol] for day,symbol in zip(h.date,h.symbol)] / h.entry_price-1
    h["stay_usd"] = h.quantity*(h.exit_price-h.price6)*.9992
    assert h.gain5.notna().all() and not (h.group=="missing").any()
    h.to_csv(OUT/"hold5.csv",index=False)
    print(h.groupby([pd.cut(h.gain5,[-1.,0.,.05,.10,np.inf]),"group"],observed=True).stay.agg(["mean","size"]))
    print(h.groupby("group").stay_usd.sum())
    print(h[h.group=="out"].groupby("symbol").stay_usd.sum().nsmallest(5))
    for sub in [h,h[h.year<2025],h[h.year>=2025]]:
        print(sub.groupby("group").stay.agg(["size","mean"]))
    # Resample whole 22-session blocks, including sessions with no position.
    by_day = h.pivot_table(index="date", columns="group",values="stay",aggfunc=["sum","count"])
    matrix = by_day.reindex(calendar).fillna(0).to_numpy()
    rng = np.random.default_rng(20261212)
    n = len(calendar)
    offsets = np.arange(22)
    batch = []
    for _ in range(50):
        starts = rng.integers(n,size=(100,(n+21)//22,1))
        idx = ((starts+offsets)%n).reshape(100,-1)[:,:n]
        cumul = matrix[idx].sum(axis=1)
        batch.append(cumul[:,:2]/cumul[:,2:])
    bs = np.vstack(batch)
    print(by_day.columns, np.quantile(np.c_[bs,bs[:,0]-bs[:,1]], [.025,.975],axis=0))
    def diff(g):
        return g.loc[g.group=="in","stay"].mean()-g.loc[g.group=="out","stay"].mean()
    loo = [diff(h[h.symbol!=s]) for s in h.symbol.unique()]
    print("Omit one stock", min(loo),max(loo))
    for group in [["group"],["group","year"]]:
        print(h.groupby(group).stay.agg(["size","mean","median"]).round(3))


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    curves = load()
    original = pd.DataFrame({col: stats(curves[col]) for col in curves}).T
    screen = pd.DataFrame([dict(name=c, **v) for c in curves if c != "SPY"
                           for v in diagnostic(curves[c])])
    np.testing.assert_allclose(screen.query("scenario=='original'").total, original.drop("SPY").total)
    trades = pd.read_csv(EV/"B/trades.csv")
    remaining(trades,curves.index)
    trades["below_stop_usd"] = np.maximum(.95*trades.entry_price-trades.exit_price,0)*trades.quantity
    breakdown = trades.groupby("exit_reason").agg(count=("symbol","size"),net=("pnl","sum"),
                                                     below_stop_usd=("below_stop_usd","sum"))
    for name, frame in [("daily_risk",original), ("screen",screen), ("exit_reasons",breakdown)]:
        frame.to_csv(OUT/f"{name}.csv", index=name!="screen")
        print(frame.round(3).to_string())


if __name__ == "__main__":
    main()
