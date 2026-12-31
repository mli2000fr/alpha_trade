"""E39. Freeze cross-generation votes on the original B29 slate, without outcomes."""
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e38_transition as e38
from scripts.research.us_e37_scores import CANDIDATES, E9, FEATURES, IDS, JOBS, TOL, digest, predict
from scripts.research.us_e38_transition import e37

DOC = Path("doc/backtesting/us_e39_consensus_20261226")
OUT = e37.e36.prev.ROOT / "us_e39_consensus/20261226-v1"
REF = e38.OUT / "equity.csv"
ARMS = ["pair", "majority", "stable", "divergence"]
CONTROLS = ["stable10", "divergence10", "pair_annual", "majority_annual"]
RULES = [*ARMS, *CONTROLS]
KEY = ["symbol", "identity"]


def seal():
    e38.seal()
    files = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd())]
    manifest = e38.DOC / "manifest.json"
    hashes = json.loads(manifest.read_bytes())["hashes"]
    for p in (e38.OUT / "scores.parquet", REF, e38.OUT / "protocol.json",
              Path("scripts/research/us_e38_transition.py")):
        if digest(p) != hashes[p.as_posix()]:
            raise ValueError(f"Different E38 archive {p}")
        files.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix():digest(p) for p in [*files, manifest, CANDIDATES, E9 / "panel.json"]}
    lock = OUT / "protocol.json"
    if lock.exists():
        if json.loads(lock.read_bytes())["hashes"] != spec:
            raise ValueError("Changed E39 inputs")
    else:
        with lock.open("x", encoding="utf-8") as f:
            json.dump({"utc":datetime.now(UTC).isoformat(), "hashes":spec}, f, indent=2)


def anchors(x):
    if x.duplicated(IDS).any() or not x.cal_end.lt(x.date).all():
        raise ValueError("Invalid history")
    a = x.sort_values("date").assign(year=x.date.dt.year)
    last = a.drop_duplicates(KEY+["year"], keep="last").copy()
    if last.duplicated(KEY+["version"]).any():
        raise ValueError("Repeated version across years")
    for n in (1,2):
        for k in ("year","version"):
            last[k+str(n)] = last.groupby(KEY)[k].shift(n)
    return last[KEY+["year","year1","year2","version1","version2"]]


def score_path(panel, prior, end, calendar, record):
    path = Path(record["file"]).resolve()
    if (not path.is_relative_to(JOBS.resolve()) or digest(path) != prior.version.iloc[0]
            or record["features"] != FEATURES or not prior.cal_end.eq(pd.Timestamp(record["available"])).all()):
        raise ValueError("Invalid weights or availability")
    model = joblib.load(path)
    if model["features"] != FEATURES:
        raise ValueError("Feature mismatch")
    archive = prior[prior.date.le(end)].set_index("date").long_probability
    start = prior.cal_end.iloc[0]
    index = calendar[(calendar > start) & (calendar.year >= prior.date.min().year) & (calendar <= end)]
    z = panel[panel.date.isin(index)]
    s = pd.Series(predict(model,z), index=z.date).reindex(index)
    err = (s.reindex(archive.index)-archive).abs()
    if err.isna().any():
        raise ValueError("Missing validation scores")
    s.loc[archive.index] = archive.where(err.le(TOL))
    return s, err


def agreement(current, older, length):
    """Require full market-session windows, excluding today's observation."""
    ok = current.notna() & older.notna()
    same = (current.gt(.5) & older.gt(.5)).astype(float).where(ok)
    return same.shift().rolling(length).sum()


def votes(p):
    z = p.copy()
    known = z.current.notna() & z.old.notna()
    both = z.current.gt(.5) & z.old.gt(.5)
    disagree = z.current.gt(.5) != z.old.gt(.5)
    three = known & z.older.notna()
    majority = z[["current","old","older"]].gt(.5).sum(axis=1).ge(2)
    annual = z.year1.eq(z.year-1)
    rules = {"pair":(known, ~both), "majority":(three, ~majority),
             "pair_annual":(known & annual, ~both),
             "majority_annual":(three & annual & z.year2.eq(z.year-2), ~majority)}
    for length in (5,10):
        count = z[f"prior{length}"]
        ok = known & count.notna()
        recent = count.ge(3*length//5)
        suffix = "" if length==5 else "10"
        rules["stable"+suffix] = ok, ~(both & recent)
        rules["divergence"+suffix] = ok, disagree & recent
    for name,(ok,blocked) in rules.items():
        z["known_"+name] = ok
        z["skip_"+name] = ok & blocked
    z["common"] = z[["known_"+k for k in ARMS]].all(axis=1)
    return z


def build(x, panel, selected, calendar, registry):
    y = selected.copy()
    cache, audit = {}, []
    for field in ("version","version1","version2"):
        for code, g in y.dropna(subset=[field]).groupby(field):
            cache[code] = max(cache.get(code,g.date.max()),g.date.max())
    for code,end in cache.items():
        prior = x[x.version.eq(code)]
        s, err = score_path(panel,prior,end,calendar,registry[code])
        audit.append(dict(symbol=x.symbol.iloc[0],version=code,end=end,checked=len(err),
                          divergent=err.gt(TOL).sum(),max_error=err.max()))
        cache[code] = s
    for (year,code),g in y.groupby(["year","version"]):
        days = calendar[(calendar.year==year) & (calendar <= g.date.max())]
        current = cache[code].reindex(days)
        y.loc[g.index,"current"] = g.date.map(current)
        for k,field in [(1,"old"), (2,"older")]:
            older_code = g["version"+str(k)].iloc[0]
            if pd.isna(older_code):
                continue
            if g["year"+str(k)].iloc[0] >= year or older_code == code:
                raise ValueError("Nonhistorical model")
            old = cache[older_code].reindex(days)
            y.loc[g.index,field] = g.date.map(old)
            if k==1:
                for n in (5,10):
                    y.loc[g.index,f"prior{n}"] = g.date.map(agreement(current,old,n))
    return y, audit


def calculate():
    seal()
    x = pd.read_parquet(CANDIDATES,columns=e37.COLS)
    calendar = pd.DatetimeIndex(sorted(x.date.unique()))
    ref = pd.read_csv(REF,index_col=0,parse_dates=True)
    if not calendar[calendar.year>=2022].equals(ref.index[:-1]):
        raise ValueError("Session alignment")
    p = e37.candidates()
    p = p[p.selected].copy()
    p["year"] = p.date.dt.year
    p = p.merge(anchors(x),on=KEY+["year"],validate="m:1",how="left")
    for field in ("current","old","older","prior5","prior10"):
        p[field] = np.nan
    by_name = {s:g for s,g in p.groupby("symbol")}
    history = x.groupby(KEY)
    parts, rows = [], []
    registry = e37.models()
    with threadpool_limits(limits=1):
        for i,item in enumerate(json.loads((E9 / "panel.json").read_bytes())):
            path = E9 / "panels" / (item["number"]+".parquet")
            if digest(path) != item["sha256"]:
                raise ValueError("Different E9 panel")
            panel = pd.read_parquet(path,columns=[*IDS,"identity",*FEATURES],
                                    filters=[("date",">=",calendar[0])])
            for s, frame in panel.groupby("symbol",observed=True):
                if s not in by_name:
                    continue
                for identity,g in by_name[s].groupby("identity"):
                    values, check = build(history.get_group((s,identity)),frame[frame.identity==identity],
                                          g,calendar,registry)
                    parts.append(values)
                    rows.extend(check)
            if i%18==0:
                print(i, "chunks", len(rows), "models", flush=True)
    y = pd.concat(parts,verify_integrity=True).sort_index()
    if not y.index.equals(p.index) or not y.current.gt(.5).all():
        raise ValueError("Incomplete B29 slate")
    np.testing.assert_array_equal(y.current,y.long_probability)
    ref38 = pd.read_parquet(e38.OUT / "scores.parquet",columns=[*IDS,"old","selected","session"])
    ref38 = ref38[ref38.selected].reset_index(drop=True)
    pd.testing.assert_frame_equal(y[IDS],ref38[IDS])
    matched = ref38.session.le(60) & y.year1.eq(y.year-1)
    np.testing.assert_allclose(y.old[matched],ref38.old[matched],atol=1e-10,rtol=0)
    z = votes(y)
    z.to_csv(DOC/"choices.csv",index=False)
    pd.DataFrame(rows).to_csv(DOC/"models.csv",index=False)
    print(z[["known_"+k for k in ARMS]+["common"]].sum())


if __name__=="__main__":
    calculate()
