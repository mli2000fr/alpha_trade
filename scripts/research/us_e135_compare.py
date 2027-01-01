"""Prediction agreement on like-for-like inputs and actual list overlap."""
import numpy as np
import pandas as pd

from scripts.research.us_e131_data import KEY, DATES, NAMES
from scripts.research.us_e135_replay import SOURCE, WORK, save
from scripts.research.us_e135_cross import location


def agreement(label, a, b):
    assert a.index.equals(b.index)
    mask = a.notna() & b.notna()
    x, y = a[mask], b[mask]
    assert x.between(0,1).all() and y.between(0,1).all()
    gap = (x-y).abs()
    result = dict(groupe=label, total=len(a), comparables=len(x), identiques=(x==y).sum(),
                  ecart_moyen=gap.mean(), p95=gap.quantile(.95), maximum=gap.max(),
                  correlation=x.corr(y) if x.nunique()>1 and y.nunique()>1 else np.nan,
                  seuil_50=x.gt(.5).ne(y.gt(.5)).sum(), actif_seul=(a.notna()&b.isna()).sum(),
                  candidat_seul=(a.isna()&b.notna()).sum())
    return result


def compare_masks(label, a, b):
    assert a.index.equals(b.index)
    common = a & b
    return dict(groupe=label, actif=a.sum(), candidat=b.sum(), commun=common.sum(),
                part_actif=common.sum()/a.sum(), part_candidat=common.sum()/b.sum(),
                jours_differents=(a!=b).groupby(level="date").any().sum())


def read_ranks(code):
    path, name = (SOURCE,"candidat") if code=="OIS" else location(code)
    frame = pd.read_parquet(path/name/"ranks.parquet", columns=KEY+[
        "proba_extreme","oracle_rank","long_probability","long_auc","long_rank","selected","reason"],
        filters=[("date","<=",DATES[-12])])
    assert frame.date.nunique()==240 and not frame.duplicated(KEY).any()
    assert frame.groupby("date").size().eq(len(NAMES)).all()
    return frame.set_index(KEY).sort_index()


def calibration(label, lot, values, subset):
    observed = values.loc[subset & values[lot].notna() & values.net.notna()]
    for period, group in [("2026",observed), *observed.groupby(observed.index.get_level_values("date").to_period("Q"))]:
        success = (group.net > 0).astype(float)
        yield dict(lot=lot, etape=label, periode=str(period), mesures=len(group),
                   probabilite=group[lot].mean(), gagne=success.mean(), rendement=group.net.mean(),
                   brier=((group[lot]-success)**2).mean(), titres=group.index.get_level_values("symbol").nunique())


def main():
    a, n = read_ranks(""), read_ranks("OIS")
    assert a.index.equals(n.index)
    base = pd.read_parquet(WORK/"panel.parquet").set_index(KEY).sort_index()
    future = pd.read_parquet(WORK/"snapshot.parquet")
    assert future.date.eq(DATES[-1]).all() and future.symbol.is_unique
    save(future[KEY+["A","N"]].assign(ecart=(future.A-future.N).abs()).sort_values(
        "ecart",ascending=False),"comparaison_2027")
    values = base.reindex(a.index)
    assert (base.available.gt(base.index.get_level_values("date")) | base.net.isna()).all()
    diagnostics = []
    for lot, r, limit in (("A",a,179),("N",n,163)):
        for label, mask in (("univers", r.oracle_rank.notna()), ("Oracle", r.oracle_rank.le(limit)),
                            ("LONG",r.selected), ("communs",a.selected & n.selected)):
            diagnostics.extend(calibration(label,lot,values,mask))
    save(pd.DataFrame(diagnostics),"calibration")
    rows = [agreement("Oracle",a.proba_extreme,n.proba_extreme),
            agreement("LONG_univers",values.A,values.N),
            agreement("LONG_2027_instantane",future.A,future.N)]
    sets = []
    for left,right in ((179,179),(163,163),(179,163)):
        x,y = a.oracle_rank.le(left),n.oracle_rank.le(right)
        sets.append(compare_masks(f"Oracle_{left}_{right}",x,y))
    common = x & y
    rows.append(agreement("LONG_Oracle_commun",a.long_probability[common],n.long_probability[common]))
    for mask, col, source in ((x,"A",a),(y,"N",n)):
        np.testing.assert_allclose(values.loc[mask,col],source.loc[mask,"long_probability"],
                                   rtol=0,atol=1e-12,equal_nan=True)
    for code in ("O","I","S","OI","OS","IS","OIS"):
        other = read_ranks(code) if code!="OIS" else n
        sets.append(compare_masks(code,a.selected,other.selected))
        if code=="I":
            rows.append(agreement("LONG_Oracle_actif",a.long_probability[x],other.long_probability[x]))
            sets.append(compare_masks("AUC_actif_fixe",x & a.long_auc.ge(.5), x & other.long_auc.ge(.5)))
        if code=="OS":
            sets.append(compare_masks("Per_Symbol_sur_Oracle_candidat",other.selected,n.selected))
    chosen = a.selected | n.selected
    rows.append(agreement("LONG_union_choix",values.A[chosen],values.N[chosen]))
    shared = a.selected & n.selected
    rows.append(agreement("LONG_choix_communs",values.A[shared],values.N[shared]))
    proposals = a.loc[chosen].add_suffix("_A").join(n.loc[chosen].add_suffix("_N")).join(values[["A","N","net"]])
    save(proposals.reset_index(),"propositions")
    daily = pd.DataFrame(dict(oracle_commun=common, selection_A=a.selected, selection_N=n.selected,
                               choix_communs=a.selected & n.selected)).groupby(level="date").sum()
    daily["rho_oracle"] = a.oracle_rank.groupby(level="date").corr(n.oracle_rank)
    save(daily.reset_index(),"accord_jour")
    table = pd.DataFrame(rows)
    save(table,"accord")
    save(pd.DataFrame(sets),"listes")
    gap = (values.A-values.N).abs()
    px = pd.DataFrame(dict(abs_long=gap,abs_oracle=(a.proba_extreme-n.proba_extreme).abs(),
        different=gap.gt(0),seuil=gap.notna() & values.A.gt(.5).ne(values.N.gt(.5)),
        commun=common, choix_A=a.selected, choix_N=n.selected, commun_LONG=a.selected & n.selected))
    symbols = px.groupby(level="symbol").agg(mesures=("abs_long","count"),different=("different","sum"),
        ecart_moyen_LONG=("abs_long","mean"),max_LONG=("abs_long","max"),seuil=("seuil","sum"),
        ecart_moyen_Oracle=("abs_oracle","mean"),dans_deux_listes=("commun","sum"),
        choix_A=("choix_A","sum"),choix_N=("choix_N","sum"),choix_communs=("commun_LONG","sum"))
    save(symbols.sort_values("ecart_moyen_LONG",ascending=False).reset_index(),"par_titre")
    save(values[gap.gt(0)][["A","N"]].reset_index(),"differences_long")
    print(table.round(5).to_string(index=False))
    print("Rho Oracle journalier moyen",daily.rho_oracle.mean())


if __name__ == "__main__":
    main()
