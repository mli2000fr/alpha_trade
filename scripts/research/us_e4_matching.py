"""E4 sensitivity: within-session, same-sector pairs with explicit dip and IV calipers."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from scripts.research.us_e4_rebound import OUT,DOC,digest,export,bootstrap

DIP=.005
IV=.03


def pair_group(g):
    low=g[~g.highvol].sort_values("symbol")
    high=g[g.highvol].sort_values("symbol")
    if min(len(low),len(high))==0:
        return []
    dip=np.abs(low.relative.to_numpy()[:,None]-high.relative.to_numpy()[None,:])
    iv=np.abs(low.iv3.to_numpy()[:,None]-high.iv3.to_numpy()[None,:])
    allowed=(dip<=DIP)&(iv<=IV)
    # Large finite penalty guarantees maximum feasible cardinality and then minimum distance.
    cost=np.where(allowed,dip/DIP+iv/IV,1e6)
    i,j=linear_sum_assignment(cost)
    rows=[]
    for a,b in zip(i,j):
        if not allowed[a,b]:
            continue
        x,y=low.iloc[a],high.iloc[b]
        row=dict(date=x.date,sector=x.sector,low=x.symbol,high=y.symbol,
                 dip_diff=y.relative-x.relative,iv_diff=y.iv3-x.iv3,
                 low_valid=pd.notna(x.net10),high_valid=pd.notna(y.net10))
        for field in ("early","late","net3","net10","speed3","speed7"):
            row["low_"+field]=x[field]
            row["high_"+field]=y[field]
            row["diff_"+field]=y[field]-x[field]
        row["speed_diff"]=row["diff_speed3"]-row["diff_speed7"]
        rows.append(row)
    return rows


def main():
    frame=pd.read_parquet(OUT/"panel.parquet")
    pairs=pd.DataFrame([r for _,g in frame.groupby(["date","sector"],observed=True) for r in pair_group(g)])
    assert not pairs.duplicated(["date","low"]).any() and not pairs.duplicated(["date","high"]).any()
    assert pairs.dip_diff.abs().le(DIP+1e-12).all() and pairs.iv_diff.abs().le(IV+1e-12).all()
    valid=pairs[pairs.low_valid & pairs.high_valid]
    numeric=[c for c in pairs if c.startswith(("low_","high_","diff_")) and not c.endswith("_valid")]+["speed_diff","dip_diff","iv_diff"]
    daily=valid.groupby("date")[numeric].mean().reset_index()
    daily["pairs"]=daily.date.map(valid.groupby("date").size())
    coverage=pd.read_csv(OUT/"coverage.csv",parse_dates=["date"])
    stats=pd.concat([bootstrap(daily,coverage.date,b) for b in (5,10,20)])
    monthly=pd.DataFrame([dict(period=label,n=len(g),**g[numeric].mean().to_dict())
                          for label,g in [("all",daily),("outside_october",daily[daily.date.dt.month.ne(10)]),
                                          *[(str(m),g) for m,g in daily.groupby(daily.date.dt.month)]]])
    for name,g in [("paires_fines",pairs),("paires_fines_quotidien",daily),("paires_fines_incertitude",stats),("paires_fines_periodes",monthly)]:
        export(g,name)
    path=DOC/"manifest.json"
    manifest=json.loads(path.read_bytes())
    manifest["sensitivity"]=dict(method="same-date and sector one-to-one assignment, abs relative dip <=0.5pp and IV <=3pp; "
                                "selected after primary balance diagnostic, descriptive",
                                 source_sha256=digest(Path("scripts/research/us_e4_matching.py")))
    manifest["results_sha256"].update({p.as_posix():digest(p) for p in DOC.glob("paires_fines*.csv")})
    path.write_text(json.dumps(manifest,indent=2))
    print("Pairs",len(pairs),len(valid),"dates",len(daily),flush=True)
    print(monthly.to_string(index=False))
    print(stats.to_string(index=False))


if __name__=="__main__":
    main()
