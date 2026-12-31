"""Separate direct purchase vetoes from downstream changes in cash and positions."""
import numpy as np
import pandas as pd

from scripts.research.us_e39_replay import DOC, OUT, REF, daily_veto, engine, guide_path, setup, shuffle


def direct(pilot, history, days, veto):
    pilot = engine.fork(pilot)
    past = history.copy()
    rows = []
    for i,(day,blocked) in enumerate(zip(days,veto,strict=True)):
        names,_ = engine.ranking(day,pilot)
        if blocked:
            before = engine.guide_day(engine.fork(pilot), past.copy(), day, names)
        guide = engine.guide_day(pilot,past,day,[s for s in names if s not in blocked])
        if blocked:
            rows.append(dict(i=i, date=day.signal, entry=str(day.day), blocked=" ".join(sorted(blocked)),
                             before=" ".join(before), after=" ".join(guide), changed=before!=guide))
    return pd.DataFrame(rows)


def run():
    panel = pd.read_csv(DOC/"choices.csv")
    days,pilot,past,books = setup(pd.read_csv(REF,index_col=0,parse_dates=True))
    ref = pd.read_csv(OUT/"equity.csv")
    veto,_ = daily_veto(panel, days, "divergence")
    audit = direct(pilot,past,days,veto)
    audit.to_csv(DOC/"direct.csv",index=False)
    rows = []

    def simulate(label,blocked,date=None,trial=None):
        guides = guide_path(pilot,past,days,blocked)
        for bp,book in books.items():
            r,nav,_ = engine.follow(days,guides,book,bp,"audit",np.ones(len(days)),0)
            if label in ("divergence","common_divergence"):
                np.testing.assert_allclose(nav,ref[f"{label}_{bp}"].iloc[1:],atol=1e-6,rtol=0)
            rows.append(dict(arm=label,date=date,trial=trial,bp=bp,end=r["end"],dd=r["intraday_dd"],
                             delta=r["end"]-ref[f"B29_{bp}"].iloc[-1],large=r["large"]))

    simulate("divergence",veto)
    for row in audit[audit.changed].itertuples():
        without = veto.copy()
        without[row.i] = set()
        simulate("without",without,row.date)
        alone = [set() for _ in days]
        alone[row.i] = veto[row.i]
        simulate("only",alone,row.date)
    annual = panel.copy()
    annual["skip_divergence"] &= annual.year1.eq(annual.year-1)
    simulate("consecutive",daily_veto(annual,days,"divergence")[0])
    common,movable = daily_veto(panel,days,"common_divergence")
    simulate("common_divergence",common)
    print(audit[audit.changed].to_string(index=False),flush=True)
    rng = np.random.default_rng(39039)
    for i in range(99):
        simulate("random_common",shuffle(common,movable,rng),trial=i)
    pd.DataFrame(rows).to_csv(DOC/"influence.csv",index=False)


if __name__=="__main__":
    run()
