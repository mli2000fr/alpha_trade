"""Stage-by-stage calibration, concentration and strictly dated monitoring."""
import numpy as np
import pandas as pd

from scripts.research.us_e136_inputs import DATES, DOC, KEY, NATIVE, WORK, save
from scripts.research.us_e135_compare import read_ranks

SIGNALS = DATES[:-11]
FULL = ("univers","Oracle","top10","seuil","LONG","top10_sans_Oracle")


def load(lot):
    data = pd.read_parquet(WORK/f"{lot}.parquet")
    ranks = read_ranks("" if lot=="A" else "OIS")
    limit = 179 if lot=="A" else 163
    x = data.join(ranks,on=KEY,how="left",validate="1:1")
    assert len(x)==len(data) and x.oracle_rank.notna().all()
    assert x.selected.sum()==ranks.selected.sum()
    oracle = x.oracle_rank.le(limit)
    np.testing.assert_allclose(x.loc[oracle,"p"],x.loc[oracle,"long_probability"],rtol=0,atol=1e-12)
    assert x.long_rank.notna().eq(oracle).all()
    assert x.selected.eq(x.long_rank.le(10)&x.p.gt(.5)&x.long_auc.ge(.5)).all()
    x["win"] = (x.net>0).astype(float).where(x.net.notna())
    x["slot"] = SIGNALS.get_indexer(x.date)
    assert x.slot.ge(0).all()
    x["rank_without"] = x.sort_values(["date","p","symbol"],ascending=[True,False,True]).groupby("date").cumcount()+1
    return x


def stages(x):
    top = x.long_rank.le(10)
    return dict(univers=x.p.notna(),Oracle=x.long_rank.notna(),top10=top,
                seuil=top & x.p.gt(.5),LONG=x.selected,top10_sans_Oracle=x.rank_without.le(10),
                rang1_3=x.long_rank.le(3),rang4_10=x.long_rank.between(4,10),
                rang11_30=x.long_rank.between(11,30),rang31plus=x.long_rank.gt(30),
                hors_Oracle=x.long_rank.isna())


def metrics(group):
    g = group[group.win.notna()]
    return dict(propositions=len(group),mesures=len(g),jours=g.date.nunique(),titres=g.symbol.nunique(),
        prevision=g.p.mean(),reel=g.win.mean(),biais=(g.p-g.win).mean(),
        brut=g.raw.mean(),taux_2025=g.prior.mean(),effet_calibration=(g.p-g.raw).mean(),
        ecart_historique=(g.prior-g.win).mean(),surcroit_score=(g.p-g.prior).mean(),
        net=g.net.mean(),brier=((g.p-g.win)**2).mean(),brier_brut=((g.raw-g.win)**2).mean(),
        brier_taux_2025=((g.prior-g.win)**2).mean(),part_inversee=(g.slope<0).mean())


def interval(frame, block=20, repetitions=5000):
    # Reuse the same draws across populations, including dates with zero coverage.
    dates = frame.groupby("date")[["win","p","raw"]].sum().reindex(SIGNALS,fill_value=0)
    count = frame.groupby("date").size().reindex(SIGNALS,fill_value=0).to_numpy()
    rng = np.random.default_rng(136)
    start = rng.integers(len(SIGNALS),size=(repetitions, (len(SIGNALS)+block-1)//block,1))
    idx = ((start+np.arange(block))%len(SIGNALS)).reshape(repetitions,-1)[:,:len(SIGNALS)]
    denom = count[idx].sum(axis=1)
    def estimates(v):
        return v.to_numpy()[idx].sum(axis=1)/denom
    low,high = np.percentile(estimates(dates.p-dates.win),[2.5,97.5])
    return dict(bas=low,haut=high)


def nonoverlap(group, spacing=11):
    last, keep = {}, []
    for row in group.sort_values("slot").itertuples():
        if row.slot >= last.get(row.symbol,-spacing)+spacing:
            keep.append(row.Index)
            last[row.symbol] = row.slot
    return group.loc[keep]


def sensitivity(lot, group):
    # Decide whether a signal is retained before inspecting its outcome.
    counts = group.groupby("symbol").size().sort_values(ascending=False,kind="stable")
    main = group.symbol.isin(counts.head(5).index)
    checks = {"tous":group,"cinq_frequents":group[main],"hors_cinq":group[~main],
              "sans_recouvrement":nonoverlap(group)}
    for phase in range(11):
        checks[f"phase_{phase}"] = group[group.slot%11==phase]
    for key, sub in checks.items():
        yield dict(lot=lot,controle=key,**metrics(sub))


def persistent(flag, n=5):
    return flag.fillna(False).astype(int).rolling(n,min_periods=n).sum().eq(n)


def monitor(frame, calendar):
    """As of each close. Include only mature rows and keep calendar gaps explicit."""
    known = frame[frame.win.notna()].copy()
    assert known.available.notna().all() and (known.available>known.date).all()
    daily = known.groupby("available").agg(n=("win","size"),p=("p","sum"),wins=("win","sum"))
    daily = daily.reindex(calendar,fill_value=0)
    daily["covered"] = daily.n.gt(0).astype(int)
    out = pd.DataFrame(index=calendar)
    due = known.groupby("available").date.max().reindex(calendar).ffill()
    out["dernier_signal_mesure"] = due
    for n in (20,60):
        total = daily.rolling(n,min_periods=n).sum()
        enough = total.covered.ge(.8*n)
        out[f"jours{n}"] = total.covered
        out[f"n{n}"] = total.n
        out[f"prev{n}"] = (total.p/total.n).where(enough)
        out[f"reel{n}"] = (total.wins/total.n).where(enough)
        out[f"biais{n}"] = out[f"prev{n}"]-out[f"reel{n}"]
    out["precedent"] = out.biais60.shift(20)
    out["variation"] = out.biais20-out.precedent
    out["surestimation"] = persistent(out.biais20.gt(.1+1e-12))
    out["aggravation"] = persistent(out.variation.ge(.1-1e-12))
    out["debut"] = out.aggravation & ~out.aggravation.shift(1,fill_value=False)
    return out.rename_axis("date")


def review(lot, frame, history):
    # These windows are retrospective outcomes, never inputs to monitor().
    for day, line in history[history.debut].iterrows():
        record = dict(lot=lot,date=day,dernier_signal_mesure=line.dernier_signal_mesure,
                      biais20=line.biais20,precedent=line.precedent,variation=line.variation)
        for key, dates in [("avant",SIGNALS[SIGNALS<day][-20:]),("apres",SIGNALS[SIGNALS>day][:20])]:
            sample = frame.loc[frame.date.isin(dates)]
            record[key+"_jours"] = sample.loc[sample.win.notna(),"date"].nunique()
            if len(dates)==20 and record[key+"_jours"]>=16:
                stats = metrics(sample)
                for col in ("mesures","prevision","reel","biais","net"):
                    record[key+"_"+col] = stats[col]
        yield record


def main():
    summary, bins, symbols, tests, history, alerts = [], [], [], [], [], []
    for lot in NATIVE:
        x = load(lot)
        for label, mask in stages(x).items():
            f = x.loc[mask]
            for period, group in [("2026",f), *f.groupby(f.date.dt.to_period("Q"))]:
                row = dict(lot=lot,etape=label,periode=str(period),**metrics(group))
                if period=="2026":
                    row.update(interval(group.dropna(subset=["win"])))
                summary.append(row)
            if label in (*FULL,"hors_Oracle"):
                for k, g in f.groupby(np.minimum((10*f.p).astype(int),9)):
                    bins.append(dict(lot=lot,etape=label,borne=k/10,**metrics(g)))
            if label in ("LONG","Oracle","univers"):
                m = monitor(f,DATES)
                history.append(m.reset_index().assign(lot=lot,etape=label))
                if label=="LONG":
                    alerts.extend(review(lot, f, m))
                    tests.extend(sensitivity(lot, f))
                    for s, g in f.groupby("symbol"):
                        symbols.append(dict(lot=lot,symbol=s,**metrics(g)))
        print(lot,"terminé")
    summary = pd.DataFrame(summary)
    previous = pd.read_csv(DOC.parent/"us_e135_20270101/calibration.csv",sep=";",decimal=",")
    audit = summary.merge(previous,on=["lot","etape","periode"],validate="1:1")
    assert len(audit)==30
    for new, old in [("prevision","probabilite"),("reel","gagne"),("net","rendement"),("mesures_x","mesures_y")]:
        np.testing.assert_allclose(audit[new],audit[old],atol=1e-9,rtol=0.)
    save(summary,"etapes")
    save(pd.DataFrame(bins),"tranches")
    s = pd.DataFrame(symbols).sort_values(["lot","propositions","symbol"],ascending=[True,False,True])
    save(s,"titres")
    save(s.groupby("lot")[["prevision","reel","biais","net"]].mean().reset_index(),"poids_identiques")
    save(pd.DataFrame(tests),"sensibilites")
    save(pd.concat(history,ignore_index=True),"suivi")
    save(pd.DataFrame(alerts) if alerts else pd.DataFrame(columns=["lot","date"]),"episodes")


if __name__=="__main__":
    main()
