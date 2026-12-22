"""E3: chronological estimation of gap losses and large gains on the archived Oracle pool."""
from datetime import datetime, UTC
from pathlib import Path
import json

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, LGBMRegressor

from scripts.research.us_e1_inputs import data, digest

OUT = data.RESEARCH / "us_e3_tails/20261222-v2"
DOC = Path("doc/backtesting/us_e3_tails_20261222")
B = data.RESEARCH / "us_b_overlap_training/20261215-v1"
EV = data.RESEARCH / "us_b_expected_value/20261212-v1"
SEC = data.RESEARCH / "us_p2p4_earnings_dates/20261214-v1/filings.csv"
PRICE = data.DATA
KEY = ["date", "symbol"]
FEE = .0008
STOP = .95*(1-FEE)/(1+FEE)-1
CLASSES = ["gap", "stop", "other", "tail"]
PRICE_FEATURES = ["gap_sd20", "gap_down20", "gap_min20", "negative_gap20", "vol20",
                  "ret5", "ret20", "rel_spy5", "rel_pool5", "drawdown20",
                  "intraday_down20", "volume_surprise"]
SCORE_FEATURES = ["oracle_rank", "long_probability", "long_auc", "prob", "gain", "loss", "ev"]
EVENT_FEATURES = ["sec_days_since_202", "sec_202_recent5", "sec_days_since_periodic"]
ARMS = {"prices": PRICE_FEATURES, "scores": PRICE_FEATURES+SCORE_FEATURES,
        "events": PRICE_FEATURES+SCORE_FEATURES+EVENT_FEATURES}
OPTIONS = dict(n_estimators=100, max_depth=3, num_leaves=8, learning_rate=.04,
               min_child_samples=300, reg_lambda=2., verbosity=-1, random_state=42,
               n_jobs=4, deterministic=True, force_col_wise=True)
PLAN = dict(target="first daily stop below stop on opening; excess net loss vs fixed stop; net >=15%",
            fee=FEE, horizon=10, test_years=list(range(2022,2027)),
            warmup="2021; expanding training with available < Jan 1 of prediction year",
            features=ARMS, excluded="IV insufficient historical length; sectors non-PIT",
            sec_coverage="Only activate archived SEC data when the symbol has already appeared in B29 at or before J",
            options=OPTIONS, heads="multiclass gap/fixed stop/other/tail; conditional mean gap excess, "
            "conditional gap excess quantiles .5/.9, other net mean, tail excess mean",
            benchmark="expanding unconditional frequencies, severity quantiles and mean; price model; current EV",
            replay="2021 warmup same trades, replace only EV used by T3 from 2022; annual boundary fallback "
            "preserved; all predictions including unqualified outcomes; P2 P4 and mixed unchanged",
            criterion="improve Brier for both tails and quantile loss relative to climatology; "
            "enrichment vs prices assessed separately; expected value MSE vs old on common population; "
            "portfolio net daily and capture of >=15% realized and qualified labels, at 8 and 18bp")


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    files = [Path("scripts/research/us_e3_tails.py"), Path("scripts/research/us_e3_portfolio.py"),
             B/"labels.parquet", B/"variants/CONTROL/pool.parquet", EV/"panel.parquet", SEC,
             *[PRICE/f"{k}.parquet" for k in ("open","low","close","volume")],
             data.SPLITS, Path("backtesting/winner_pilot_hashes.json"), data.P2_SIGNALS,
             data.CACHE/"cache.json", Path("scripts/research/us_e1_inputs.py"),
             Path("scripts/research/us_e1_b29.py"), Path("scripts/research/us_e2_capacity.py"),
             Path("scripts/research/us_e1_report.py"), Path("backtesting/winner_pilot_book.py"),
             Path("backtesting/winner_mixed.py"), Path("service/q051_paper/virtual_p2.py"),
             Path("common/p4_signal_decay.py"), Path("common/mixed_protection.py"),
             Path("risk_management/concentration.py")]
    spec = dict(plan=PLAN, sha256={p.as_posix():digest(p) for p in files})
    path = OUT/"protocol.json"
    if path.exists():
        previous = json.loads(path.read_bytes())
        previous.pop("utc")
        assert previous == json.loads(json.dumps(spec)), "Protocol changed"
    else:
        path.write_text(json.dumps(dict(utc=datetime.now(UTC).isoformat(), **spec), indent=2))


def labels(frame, op, low):
    """Daily convention from directional.labels. Verify every qualified label exactly."""
    qualified = frame.net.notna()
    x = frame.loc[qualified]
    i, j = op.index.get_indexer(x.date), op.columns.get_indexer(x.symbol)
    assert i.min() >= 0 and j.min() >= 0 and i.max()+11 < len(op)
    assert np.array_equal(op.index[i+11], x.available.to_numpy())
    o, l = op.to_numpy(), low.to_numpy()
    entry = o[i+1,j]
    stop = entry*.95
    hits = l[i[:,None]+np.arange(1,11), j[:,None]] <= stop[:,None]
    touched = hits.any(axis=1)
    first = i+1+hits.argmax(axis=1)
    gap = touched & (o[first,j] < stop)
    exit_price = np.where(touched, np.minimum(o[first,j], stop), o[i+11,j])
    net = exit_price/entry*(1-FEE)/(1+FEE)-1
    np.testing.assert_allclose(net, x.net, atol=1e-10, rtol=0)
    tail = net >= .15
    category = np.select([gap, touched & ~gap, tail], [0,1,3], default=2)
    assert not (gap & tail).any()
    frame.loc[qualified,"category"] = category
    frame.loc[qualified,"severity"] = np.where(gap, STOP-net, np.nan)
    assert (frame.loc[frame.category.eq(0),"severity"] > 0).all()
    return frame


def market_features(frame, op, low, close, volume):
    base = data.Prices({"open":op,"low":low,"close":close})
    split = pd.DataFrame(base.split,index=op.index,columns=op.columns)
    overnight = op.mul(split).div(close.shift())-1
    change = close.mul(split).div(close.shift())-1
    overnight = overnight.where(overnight.abs()<.8)
    change = change.where(change.abs()<.8)
    day_low = low/op-1
    ret5 = (1+change).rolling(5,min_periods=5).apply(np.prod,raw=True)-1
    ret20 = (1+change).rolling(20,min_periods=20).apply(np.prod,raw=True)-1
    # Drawdown is computed in the locally split-corrected return path.
    wealth = (1+change.fillna(0)).cumprod()
    matrices = {
        "gap_sd20":overnight.rolling(20,min_periods=15).std(),
        "gap_down20":overnight.clip(upper=0).pow(2).rolling(20,min_periods=15).mean().pow(.5),
        "gap_min20":overnight.rolling(20,min_periods=15).min(),
        "negative_gap20":overnight.lt(-.02).where(overnight.notna()).rolling(20,min_periods=15).mean(),
        "vol20":change.rolling(20,min_periods=15).std(),
        "ret5":ret5, "ret20":ret20,
        "rel_spy5":ret5.sub(ret5.SPY,axis=0),
        "drawdown20":wealth/wealth.rolling(20,min_periods=20).max()-1,
        "intraday_down20":day_low.clip(upper=0).pow(2).rolling(20,min_periods=15).mean().pow(.5),
        "volume_surprise":np.log(volume.where(volume.gt(0))/volume.where(volume.gt(0)).rolling(20,min_periods=15).median())
    }
    i,j = op.index.get_indexer(frame.date),op.columns.get_indexer(frame.symbol)
    assert min(i)>=0 and min(j)>=0
    for name,m in matrices.items():
        frame[name] = m.to_numpy()[i,j]
    frame["rel_pool5"] = frame.ret5-frame.groupby("date").ret5.transform("median")
    return frame


def announcements(frame):
    filings = pd.read_csv(SEC)
    filings["accepted"] = pd.to_datetime(filings.accepted,utc=True)
    earnings = filings.form.eq("8-K") & filings["items"].fillna("").str.split(",").apply(lambda v:"2.02" in v)
    periodic = filings.form.isin(["10-Q","10-K","20-F"])
    # Use only SEC timestamps strictly before the UTC midnight AFTER J.
    # This is before next regular US session and avoids any use of future scheduled results.
    cutoff = (frame.date+pd.Timedelta(days=1)).dt.tz_localize("UTC")
    for name, mask in [("sec_days_since_202",earnings),("sec_days_since_periodic",periodic)]:
        frame[name] = np.nan
        lookup = {s:np.sort(g.accepted.astype("int64").to_numpy()) for s,g in filings.loc[mask].groupby("symbol")}
        for s,idx in frame.groupby("symbol").groups.items():
            stamp = lookup.get(s)
            if stamp is None:
                continue
            t = cutoff.loc[idx].astype("int64").to_numpy()
            pos = np.searchsorted(stamp,t,side="left")-1
            good = pos>=0
            frame.loc[idx[good],name] = np.minimum((t[good]-stamp[pos[good]])/86400e9,365.)
    frame["sec_202_recent5"] = frame.sec_days_since_202.le(5).where(frame.sec_days_since_202.notna()).astype(float)
    return frame


def prepare():
    pool = pd.read_parquet(B/"variants/CONTROL/pool.parquet")
    assert not pool.duplicated(KEY).any() and pool.groupby("date").size().eq(179).all()
    archive = pd.read_parquet(B/"labels.parquet")
    ev = pd.read_parquet(EV/"panel.parquet",columns=KEY+["prob","gain","loss","ev"])
    frame = pool[KEY+["oracle_rank","long_probability","long_auc","selected"]].merge(
        archive,on=KEY,how="left",validate="1:1").merge(ev,on=KEY,how="left",validate="1:1")
    assert len(frame)==258297
    # Predictions that lack a mature outcome remain eligible in portfolio replays.
    op,lo,cl,vol = [pd.read_parquet(PRICE/f"{n}.parquet") for n in ("open","low","close","volume")]
    assert all(t.index.equals(op.index) and t.columns.equals(op.columns) for t in (lo,cl,vol))
    frame = labels(frame,op,lo)
    assert frame.net.count()==245818 and frame.category.eq(0).sum()==17275
    assert frame.loc[frame.selected,"net"].count()==10054
    frame = market_features(frame,op,lo,cl,vol)
    frame = announcements(frame)
    # The SEC archive was collected for B29 names over the complete historical
    # interval. Do not expose membership of future B29 selections via missingness.
    first_selected = frame.loc[frame.selected].groupby("symbol").date.min()
    known = frame.date.ge(frame.symbol.map(first_selected))
    frame.loc[~known, EVENT_FEATURES] = np.nan
    frame.replace([np.inf,-np.inf],np.nan,inplace=True)
    frame.to_parquet(OUT/"panel.parquet",index=False)
    return frame


def fit_predict(train,test,features):
    X = train[features]
    Z = test[features]
    y = train.category.astype(int)
    classifier = LGBMClassifier(objective="multiclass",num_class=4,**OPTIONS).fit(X,y)
    probs = classifier.predict_proba(Z)
    assert np.array_equal(classifier.classes_,np.arange(4))
    pred = pd.DataFrame(probs,columns=["p_"+c for c in CLASSES],index=test.index)
    gap = y.eq(0)
    tail = y.eq(3)
    other = y.eq(2)
    def regression(mask, target, low, high, **kwargs):
        model = LGBMRegressor(**OPTIONS,**kwargs).fit(X.loc[mask],target.loc[mask])
        return np.clip(model.predict(Z),low,high)
    pred["severity_mean"] = regression(gap,train.severity,0,1+STOP)
    pred["q50"] = regression(gap,train.severity,0,1+STOP,objective="quantile",alpha=.5)
    pred["q90"] = np.maximum(pred.q50,regression(gap,train.severity,0,1+STOP,objective="quantile",alpha=.9))
    pred["other_mean"] = regression(other,train.net,-1,.15)
    pred["tail_mean"] = .15+regression(tail,train.net-.15,0,np.inf)
    pred["ev_new"] = (pred.p_gap*(STOP-pred.severity_mean)+pred.p_stop*STOP+
                      pred.p_other*pred.other_mean+pred.p_tail*pred.tail_mean)
    assert np.allclose(pred[["p_"+c for c in CLASSES]].sum(axis=1),1)
    assert np.isfinite(pred.to_numpy()).all()
    return pred


def climatology(train,test):
    p = train.category.value_counts(normalize=True)
    out = pd.DataFrame(index=test.index)
    for i,c in enumerate(CLASSES):
        out["p_"+c]=p[i]
    out["severity_mean"]=train.severity.mean()
    out["q50"]=train.severity.quantile(.5)
    out["q90"]=train.severity.quantile(.9)
    out["other_mean"]=train.loc[train.category.eq(2),"net"].mean()
    out["tail_mean"]=train.loc[train.category.eq(3),"net"].mean()
    out["ev_new"]=train.net.mean()
    return out


def train_and_predict(frame):
    results, folds = [], []
    for year in PLAN["test_years"]:
        boundary = pd.Timestamp(year,1,1)
        train = frame.loc[frame.net.notna() & frame.available.lt(boundary)]
        test = frame.loc[frame.date.dt.year.eq(year)]
        assert train.date.max()<boundary and train.available.max()<boundary
        folds.append(dict(year=year,train=len(train),available=str(train.available.max()),test=len(test),
                          qualified=test.net.count(),gaps=train.category.eq(0).sum(),tails=train.category.eq(3).sum()))
        for arm in ["climatology",*ARMS]:
            pred = climatology(train,test) if arm=="climatology" else fit_predict(train,test,ARMS[arm])
            pred = pd.concat([test[KEY+["available","selected","net","category","severity","ev"]],pred],axis=1)
            pred["arm"]=arm
            results.append(pred)
        print(year, len(train),len(test),flush=True)
    pd.DataFrame(folds).to_csv(OUT/"folds.csv",index=False)
    x = pd.concat(results,ignore_index=True)
    assert not x.duplicated(KEY+["arm"]).any()
    x.to_parquet(OUT/"predictions.parquet",index=False)


def run():
    seal()
    train_and_predict(prepare())


if __name__=="__main__":
    run()
