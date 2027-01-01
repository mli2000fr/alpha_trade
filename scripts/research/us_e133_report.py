"""E133 · Rapprochement des livres et décomposition symétrique des écarts."""
import itertools
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e127_report as prior
from scripts.research.us_e131_data import US_RETIRED_SYMBOLS, DATES, WORK as E131
from scripts.research.us_e131_report import sensitivity
from scripts.research.us_e133_replay import HEADS, ARMS, WORK, SOURCE, DOC, replay
from scripts.research.us_e133_scores import save

B29 = prior.B29
CODE = ("E","W","T")


def shapley(frame, codes=CODE, baseline="old"):
    """Average of marginal changes over all insertion orders (in dollars)."""
    effects = pd.DataFrame(0., index=frame.index, columns=codes)
    orders = list(itertools.permutations(codes))
    for order in orders:
        before = baseline
        for i, letter in enumerate(order):
            after = "".join(k for k in codes if k in order[:i+1])
            effects[letter] += (frame[after]-frame[before])/len(orders)
            before = after
    np.testing.assert_allclose(effects.sum(axis=1), frame["".join(codes)]-frame[baseline], atol=1e-8)
    return effects


def load(location, arm, case, capital):
    with patch.multiple(prior, WORK=location, CAPITAL=capital, EXCLUDED=US_RETIRED_SYMBOLS):
        nav, records, orders = prior.audit(arm, case, fresh_start=True)
    assert nav.index.equals(DATES) and np.allclose(nav.iloc[0], capital)
    assert orders[orders.reason.eq("OPEN")].day.max() <= str(DATES[-11].date())
    return nav, records, orders


def endpoint(arm, case, capital, nav, orders):
    other = {"old": (SOURCE, "T"), "EWT": (SOURCE, "P2"), "EWT163": (E131,"candidat")}
    if arm not in other:
        return
    check, _, book = load(*other[arm], case, capital)
    pd.testing.assert_frame_equal(check, nav, atol=1e-8, rtol=0.)
    cols = ["mode","sleeve","symbol","day","side","qty","price","reason","pnl"]
    pd.testing.assert_frame_equal(orders[cols],book[cols],atol=1e-8,rtol=0.)


def main():
    summaries, accounts, decompositions, comparisons, outlines, detail, ci = [], [], [], [], [], [], []
    chart = {}
    for case, capital in replay.CASES.items():
        by_size = {}
        for n, suffix in [(179,""),(163,"163")]:
            curves, pnl, totals = {}, {}, {}
            for arm in ARMS:
                code = arm + suffix
                nav, records, orders = load(WORK,code,case,capital)
                endpoint(code, case, capital, nav, orders)
                curves[arm] = nav
                totals[arm] = records.final
                if arm == "old":
                    ref = records
                gap = records.final - ref.final
                accounts.append(records.assign(places=n, scenario=case, essai=arm,
                    ecart_usd=gap, ecart_points=100*gap/capital).reset_index())
                summaries.append(dict(scenario=case,places=n,essai=arm,
                    b29_usd=records.at[B29,"final"], b29_ecart=gap[B29], b29_rdt=records.at[B29,2026],
                    b29_repli=records.at[B29,"repli"],b29_achats=records.at[B29,"achats_2026"],
                    mieux=sum(gap>.005),identiques=sum(gap.abs()<=.005),pire=sum(gap<-.005),
                    mediane_usd=gap.median(),mediane_points=100*gap.median()/capital))
                if arm == "EWT":
                    lo, med, hi = sensitivity(curves["old"][B29],nav[B29],capital)
                    ci.append(dict(scenario=case,places=n,bas=lo,mediane=med,haut=hi))
                if case == "principal":
                    pnl[arm] = orders.groupby(["mode","symbol"]).pnl.sum()
                    detail.append(orders[orders["mode"]==B29].assign(places=n, essai=arm))
            cash = pd.DataFrame(totals)
            if pnl:
                pnl_table = pd.DataFrame(pnl).fillna(0.)
                np.testing.assert_allclose(pnl_table.groupby(level=0).sum().reindex(cash.index),
                                           cash-capital,atol=.01)
                save(pnl_table.reset_index(),f"contributions_{n}")
                save(pd.DataFrame({arm:v[B29] for arm,v in curves.items()}).reset_index(),f"b29_{n}")
            result = shapley(cash)
            result["total"] = cash.EWT - cash.old
            result["priorite_seule"] = cash.priority - cash.old
            result["taille_seule"] = cash["size"] - cash.old
            result["interaction"] = result.total-result.priorite_seule-result.taille_seule
            result["effet_priorite"] = result.priorite_seule+result.interaction/2
            result["effet_taille"] = result.taille_seule+result.interaction/2
            decompositions.append(result.assign(places=n,scenario=case).reset_index())
            by_size[n] = cash
            chart[case+str(n)] = {arm:{s:f[s].round(2).tolist() for s in f} for arm,f in curves.items()}
        for n in (179,163):
            alt = (("EV","C") if n == 179 else ("oldEV_old163","oldEV_new163"))
            base = SOURCE if n==179 else WORK
            old, new = [load(base, key, case, capital)[1].final for key in alt]
            for label, x, y in (("active" if n==179 else "nouvelle",by_size[n].old,by_size[n].EWT),
                                ("nouvelle" if n==179 else "active",old,new)):
                comparisons.append(pd.DataFrame(dict(scenario=case,places=n,esperance=label,ancien=x,
                                                       nouveau=y,ecart=y-x)).reset_index())
                outlines.append(dict(scenario=case,places=n,esperance=label,ancien=x[B29],nouveau=y[B29],
                     ecart=y[B29]-x[B29],mieux=sum(y-x>.005),pire=sum(y-x<-.005),
                     mediane=(y-x).median()))
    summary = pd.DataFrame(summaries)
    save(summary,"synthese")
    table=pd.concat(accounts,ignore_index=True)
    save(table,"portefeuilles")
    save(pd.DataFrame(ci),"incertitude")
    save(pd.concat(detail,ignore_index=True),"ordres_b29")
    save(pd.concat(decompositions,ignore_index=True),"decomposition")
    save(pd.concat(comparisons,ignore_index=True),"contextes")
    view = pd.DataFrame(outlines)
    save(view,"contextes_b29")
    print(view.round(2).to_string(index=False))
    print("Écart de rapprochement maximum",table.erreur_usd.max())
    print(summary.query("scenario=='principal'").round(3).to_string(index=False))
    payload = dict(dates=DATES.strftime("%Y-%m-%d").tolist(),series=chart,
        rows=json.loads(table[["scenario","places","essai","portefeuille","final","repli","achats_2026","ecart_usd"]].to_json(orient="records")))
    (WORK / "dashboard.json").write_text(json.dumps(payload,allow_nan=False,separators=(",",":")),encoding="utf-8")


def html():
    text = Path(__file__).with_name("us_e133_template.html").read_text(encoding="utf-8")
    (DOC / "comparaison.html").write_text(text.replace("__DATA__", (WORK / "dashboard.json").read_text(encoding="utf-8")),encoding="utf-8")


if __name__ == "__main__":
    main()
    html()
