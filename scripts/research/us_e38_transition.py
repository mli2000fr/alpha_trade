"""E38. Replay previous B29 versions on the current year's features, before labels."""
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e37_scores as e37
from scripts.research.us_e37_scores import CANDIDATES, E9, FEATURES, IDS, JOBS, TOL, digest, predict

DOC = Path("doc/backtesting/us_e38_transition_20261226")
OUT = e37.e36.prev.ROOT / "us_e38_transition/20261226-v1"
FEATURE_FILE = e37.OUT / "features.parquet"
REF = e37.OUT / "equity.csv"
KEY = ["symbol", "identity", "year"]
PERIODS = (10, 20, 40)
RAW = [f"mix{n}" for n in PERIODS]
PCT = [f"bridge{n}" for n in PERIODS]


def seal():
    e37.seal()
    files = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd())]
    manifest = e37.DOC / "manifest.json"
    hashes = json.loads(manifest.read_bytes())["hashes"]
    for p in (FEATURE_FILE, REF, e37.OUT / "protocol.json", Path("scripts/research/us_e37_replay.py"),
              Path("scripts/research/us_e37_scores.py")):
        if digest(p) != hashes[p.as_posix()]:
            raise ValueError(f"Different E37 archive {p}")
        files.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix():digest(p) for p in [*files, manifest, CANDIDATES, E9 / "panel.json"]}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E38 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc":datetime.now(UTC).isoformat(), "hashes":spec}, f, indent=2)


def anchors(x):
    if x.duplicated(IDS).any() or not x.cal_end.lt(x.date).all():
        raise ValueError("Duplicate or future score")
    p = x.assign(year=x.date.dt.year+1)
    g = p.groupby(KEY+["version"]).date.agg(["max","size"]).reset_index()
    last = g.sort_values("max").drop_duplicates(KEY, keep="last").set_index(KEY)
    common = g.sort_values(["size","max"]).drop_duplicates(KEY, keep="last").set_index(KEY)
    return last.rename(columns={"version":"last_version","max":"last_date","size":"last_count"}).join(
        common.version.rename("usual_version")).reset_index()


def score_previous(panel, past, target, dates, record):
    path = Path(record["file"]).resolve()
    if (not path.is_relative_to(JOBS.resolve()) or digest(path) != past.version.iloc[0]
            or record["features"] != FEATURES or not past.cal_end.eq(pd.Timestamp(record["available"])).all()
            or not past.date.lt(target.min()).all()):
        raise ValueError("Unsafe model chronology or changed weights")
    model = joblib.load(path)
    if model["features"] != FEATURES:
        raise ValueError("Model columns")
    index = dates[(dates.year >= target[0].year-1) & (dates > past.cal_end.iloc[0]) & (dates <= target.max())]
    active = panel[panel.date.isin(index)]
    s = pd.Series(predict(model, active), index=active.date).reindex(index)
    archive = past.set_index("date").long_probability
    err = (s.reindex(archive.index)-archive).abs()
    if err.isna().any() or not np.isfinite(s.loc[target]).all():
        raise ValueError("Missing daily predictors")
    s.loc[archive.index] = archive.where(err.le(TOL))
    window = s.rolling(127, min_periods=1)
    count = window.count()-1
    pct = (window.rank(method="average")-1)/count.where(count.ge(20))
    return s.loc[target], pct.loc[target], err


def transition(day, old, new, n, start=0):
    w = ((day-start)/n).clip(lower=0, upper=1)
    mixed = (1-w)*old+w*new
    return mixed.fillna(new).fillna(old).where(day < start+n, new)


def variants(p):
    p = p.copy()
    p["current"] = p.long_probability
    p["previous"] = p.old.fillna(p.current).where(p.session.le(40), p.current)
    p["rarity"] = p.pct126.where(p.trend.notna() & p.accel.notna())
    for n in PERIODS:
        p[f"mix{n}"] = transition(p.session, p.old, p.current, n)
        p[f"bridge{n}"] = transition(p.session, p.old_pct, p.rarity, n, 20)
    return p


def calculate():
    seal()
    x = pd.read_parquet(CANDIDATES, columns=e37.COLS)
    dates = pd.DatetimeIndex(sorted(x.date.unique()))
    calendar = pd.read_csv(REF, index_col=0, parse_dates=True).index[:-1]
    if not dates[dates.year >= 2022].equals(calendar):
        raise ValueError("Missing session")
    p = pd.read_parquet(FEATURE_FILE)
    p["year"] = p.date.dt.year
    p["session"] = p.date.map(pd.Series(calendar, index=calendar).groupby(calendar.year).cumcount()+1)
    p = p.merge(anchors(x), on=KEY, how="left", validate="m:1")
    if not p.last_date.dropna().dt.year.add(1).eq(p.loc[p.last_date.notna(),"year"]).all():
        raise ValueError("Anchor outside prior year")
    for field in ("old","old_pct","usual"):
        p[field] = np.nan
    active = p[p.last_version.notna() & p.session.le(60)]
    by_symbol = {s:g for s,g in active.groupby("symbol")}
    registry = e37.models()
    past = x.groupby(["symbol","identity",x.date.dt.year,"version"])
    checks = []
    with threadpool_limits(limits=1):
        for i,item in enumerate(json.loads((E9 / "panel.json").read_bytes())):
            path = E9 / "panels" / (item["number"]+".parquet")
            if digest(path) != item["sha256"]:
                raise ValueError("Different E9 panel")
            panel = pd.read_parquet(path, columns=[*IDS,"identity",*FEATURES],
                                    filters=[("date",">=",dates[0])])
            for s, frame in panel.groupby("symbol", observed=True):
                if s not in by_symbol:
                    continue
                for (_, identity, year), g in by_symbol[s].groupby(KEY):
                    target = pd.DatetimeIndex(g.date)
                    last, usual = g.last_version.iloc[0], g.usual_version.iloc[0]
                    for code in dict.fromkeys([last, usual]):
                        prior = past.get_group((s,identity,year-1,code))
                        values, pct, err = score_previous(frame[frame.identity == identity], prior, target,
                                                          dates, registry[code])
                        if code == last:
                            p.loc[g.index,"old"] = values.to_numpy()
                            p.loc[g.index,"old_pct"] = pct.to_numpy()
                        if code == usual:
                            p.loc[g.index,"usual"] = values.to_numpy()
                        checks.append(dict(year=year, symbol=s, version=code, last=code==last, usual=code==usual,
                                           pairs=len(g), verified=len(err), divergent=err.gt(TOL).sum(),
                                           max_error=err.max()))
            if i%18 == 0:
                print(i, "chunks", len(checks), "versions", flush=True)
    if p.loc[active.index, ["old","usual"]].isna().any().any():
        raise ValueError("Missing prior model")
    variants(p).to_parquet(OUT / "scores.parquet", index=False)
    pd.DataFrame(checks).to_csv(DOC / "checks.csv", index=False)
    print("Paired scores",len(active),flush=True)


if __name__ == "__main__":
    calculate()
