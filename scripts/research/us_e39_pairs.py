"""Recompute the complete path without each pair of effective veto days."""
from itertools import combinations

import numpy as np
import pandas as pd

from scripts.research.us_e39_replay import DOC, REF, daily_veto, engine, guide_path, setup


def main():
    days,pilot,past,books = setup(pd.read_csv(REF,index_col=0,parse_dates=True))
    veto,_ = daily_veto(pd.read_csv(DOC/"choices.csv"),days,"divergence")
    audit = pd.read_csv(DOC/"direct.csv")
    rows = []
    for a,b in combinations(audit[audit.changed].itertuples(),2):
        blocked = veto.copy()
        for row in (a,b):
            assert days[row.i].signal == row.date and blocked[row.i]
            blocked[row.i] = set()
        guides = guide_path(pilot,past,days,blocked)
        for bp,book in books.items():
            r,_,_ = engine.follow(days,guides,book,bp,"audit",np.ones(len(days)),0)
            rows.append(dict(first=a.date,second=b.date,symbol1=a.blocked,symbol2=b.blocked,
                             bp=bp,end=r["end"],dd=r["intraday_dd"],large=r["large"]))
    pd.DataFrame(rows).to_csv(DOC/"pairs.csv",index=False)


if __name__=="__main__":
    main()
