"""Supplementary diagnostics after inspecting E136. No change to trade selection."""
import numpy as np
import pandas as pd

from scripts.research.us_e136_audit import DOC, NATIVE, load, metrics, save


def auc_per_symbol(frame, col):
    # Mann-Whitney statistic with midranks and no single-class approximation.
    ranks = frame.groupby("symbol")[col].rank()
    counts = frame.groupby("symbol").win.agg(["size","sum"])
    wins = counts["sum"]
    pos = (ranks*frame.win).groupby(frame.symbol).sum()
    return (pos-wins*(wins+1)/2)/(wins*(counts["size"]-wins)).replace(0,np.nan)


def main():
    cal = pd.read_csv(DOC/"controle.csv",sep=";",decimal=",", keep_default_na=False)
    rows, models, groups = [], [], []
    for lot in NATIVE:
        x = load(lot)
        controls = cal[cal.lot.eq(lot)].set_index("symbol")
        measured = x[x.win.notna()]
        controls = controls.assign(auc_2026=auc_per_symbol(measured,"p"),
                                   auc_brute_2026=auc_per_symbol(measured,"raw"),
                                   n_2026=measured.groupby("symbol").size())
        controls["auc_brute_2025"] = np.where(controls.pente.lt(0),1-controls.auc,controls.auc)
        assert controls.pente.ne(0).all()
        observed = controls.auc_2026.notna()
        np.testing.assert_allclose(controls.loc[observed,"auc_2026"],
            np.where(controls.loc[observed,"pente"].lt(0),1-controls.loc[observed,"auc_brute_2026"],
                     controls.loc[observed,"auc_brute_2026"]),atol=1e-8)
        models.append(controls.reset_index())
        for label,mask in [("tous",observed), ("negative",controls.pente.lt(0)),
                           ("positive",controls.pente.gt(0)), ("AUC_admise",controls.auc.ge(.5)),
                           ("AUC_rejetee",controls.auc.lt(.5))]:
            sample = controls[mask&observed]
            groups.append(dict(lot=lot,groupe=label,titres=len(sample),auc_2025=sample.auc.mean(),
                auc_2026=sample.auc_2026.mean(),brute_2026=sample.auc_brute_2026.mean(),
                sous_05=sample.auc_2026.lt(.5).sum(),
                correlation=sample.auc.corr(sample.auc_2026)))
        for stage, mask in [("univers",x.p.notna()),("Oracle",x.long_rank.notna()),("LONG",x.selected)]:
            for label,sub in [("negative",x.slope.lt(0)),("positive",x.slope.ge(0))]:
                rows.append(dict(lot=lot,etape=stage,pente=label,**metrics(x[mask & sub])))
    save(pd.DataFrame(rows),"pentes")
    save(pd.concat(models),"auc_titres")
    save(pd.DataFrame(groups),"auc_groupes")


if __name__=="__main__":
    main()
