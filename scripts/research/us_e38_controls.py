"""Exploratory sensitivity to the previous model definition and to account history."""
import numpy as np
import pandas as pd

from scripts.research.us_e38_transition import CANDIDATES, DOC, OUT, REF, IDS, RAW, seal, variants
from scripts.research.us_e38_replay import PRIORITIES, SCORES, engine, priority_path, select


def same_start(panel, ref):
    schedule = engine.load()
    pilot = engine.Book("pilot",engine.CFG,engine.CFG.capital,.0008,engine.ARGS.margin_interest_annual)
    books = {bp:engine.Book("account",engine.CFG,100000,bp/10000,engine.ARGS.margin_interest_annual)
             for bp in engine.FEES}
    history = []
    selected = panel[panel.selected].set_index("symbol")
    slates = {str(t.date()):v for t,v in selected.groupby("date")}
    arms = [*PRIORITIES,*["usual_"+key for key in ["previous",*RAW]]]
    for j,d in enumerate(schedule):
        yr = int(d.signal[:4])
        if yr >= 2022 and d.signal[:4] != schedule[j-1].signal[:4]:
            days = schedule[j:j+60]
            rank = {key:[] for key in arms}
            for i,day in enumerate(days):
                z = slates.get(day.signal,selected.iloc[:0])
                if set(z.index)!=set(day.names):
                    raise ValueError("Different selections")
                for arm in arms:
                    if arm == "B29" or (i>=40 and (arm in SCORES or arm.startswith("usual_"))):
                        rank[arm].append({})
                    else:
                        rank[arm].append(z[arm].dropna().rank(ascending=False).sub(1).to_dict())
            for arm in arms:
                guides,_ = priority_path(pilot,history,days,rank[arm],arm)
                for bp,book in books.items():
                    r,nav,_ = engine.follow(days,guides,book,bp,arm,np.ones(len(days)),0)
                    if arm == "B29":
                        ix = pd.to_datetime([str(day.day) for day in days])
                        np.testing.assert_allclose(nav,ref.loc[ix,f"B29_{bp}"],atol=1e-6,rtol=0)
                    yield dict(year=yr,arm=arm,bp=bp,initial=book.nav,ret20=nav[19]/book.nav-1,
                               ret40=nav[39]/book.nav-1,ret60=nav[59]/book.nav-1,dd=r["intraday_dd"])
        guide = engine.guide_day(pilot,history,d,engine.ranking(d,pilot)[0])
        for book in books.values():
            engine.advance(book,d,guide)


def main():
    seal()
    p = pd.read_parquet(OUT/"scores.parquet")
    usual = variants(p.assign(old=p.usual))
    for k in ["previous",*RAW]:
        p["usual_"+k] = usual[k]
    ref = pd.read_csv(REF,index_col=0,parse_dates=True)
    pd.DataFrame(same_start(p,ref)).to_csv(DOC/"common_start.csv",index=False)
    rows = []
    for label, scores in [("last",p),("usual",usual)]:
        choices,_ = select(scores)
        q = choices[choices.session.le(40)].merge(pd.read_parquet(CANDIDATES,columns=[*IDS,"net"]),
                                                  on=IDS,validate="1:1")
        for arm in SCORES:
            z = q[q["pick_"+arm]]
            g = z.groupby("date").net
            r = g.mean().where(g.count().eq(g.size()))
            for year in range(2022,2027):
                x = r[r.index.year==year]
                rows.append(dict(anchor=label,arm=arm,year=year,days=x.count(),first40=x.mean(),
                                 january=x[x.index.month==1].mean(),february=x[x.index.month==2].mean()))
    pd.DataFrame(rows).to_csv(DOC/"sensitivity.csv",index=False)


if __name__=="__main__":
    main()
