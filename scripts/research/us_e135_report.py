"""Audit the full factorial comparison and the independent P2 Win ablation."""
from itertools import combinations

import numpy as np
import pandas as pd

from scripts.research.us_e133_report import B29, load, shapley, sensitivity
from scripts.research.us_e134_report import paired, periods, signature
from scripts.research.us_e135_replay import NATIVE, WORK, SOURCE, replay, save
from scripts.research.us_e135_cross import AXES, location


def subsets():
    return ["".join(c) for n in range(len(AXES)+1) for c in combinations(AXES,n)]


def cross():
    values, trades = {}, {}
    for code in subsets():
        _, results, orders = load(*location(code), "principal", 5000.)
        values[code or "old"] = results.final
        trades[code or "old"] = orders
    frame = pd.DataFrame(values)
    save(frame.reset_index(),"lots")
    effects = shapley(frame, codes=AXES)
    effects["total"] = frame.OISVP-frame.old
    save(effects.reset_index(),"attribution")
    comparisons = []
    for axis in AXES:
        for code in subsets():
            if axis in code:
                continue
            before = code or "old"
            after = "".join(k for k in AXES if k == axis or k in code)
            gap = frame[after]-frame[before]
            comparisons.append(dict(composante=axis,avant=before,apres=after,
                b29_avant=frame.at[B29,before],b29_apres=frame.at[B29,after],ecart=gap[B29],
                mieux=sum(gap>.005),pire=sum(gap<-.005),mediane=gap.median()))
    save(pd.DataFrame(comparisons),"effets")
    save(pd.concat([paired(trades["old"],trades[k]).assign(lot=k)
                   for k in ("O","I","S","OI","OIS","OISVP")]),"achats_lots")
    print(effects.loc[B29].round(2).to_dict(), effects.median().round(2).to_dict())


def win():
    summaries, timelines, books, windows, differences = [], [], [], [], []
    for context, name in NATIVE.items():
        for case, capital in replay.CASES.items():
            nav, base, orders = load(SOURCE,name,case,capital)
            if case == "principal":
                check, _, book = load(WORK,context+"_control",case,capital)
                signature(check,book,nav,orders)
            values = {}
            for variant in (("priority","size","both") if case == "principal" else ("both",)):
                other, result, trades = load(WORK,context+"_"+variant,case,capital)
                gap = result.final-base.final
                values[variant] = gap
                for untouched in ("B","E53","P1-A","P1-B","P4","T3","P1-A-P3B"):
                    pd.testing.assert_series_equal(nav[untouched],other[untouched])
                ci = sensitivity(nav[B29],other[B29],capital)
                summaries.append(dict(contexte=context,scenario=case,essai=variant,
                    avec=base.at[B29,"final"],sans=result.at[B29,"final"],ecart=gap[B29],
                    repli_avec=base.at[B29,"repli"],repli_sans=result.at[B29,"repli"],
                    achats_avec=base.at[B29,"achats_2026"],achats_sans=result.at[B29,"achats_2026"],
                    mieux=sum(gap>.005),pire=sum(gap<-.005),stable=sum(gap.abs()<=.005),
                    mediane=gap.median(),bas=ci[0],haut=ci[2]))
                books.append(result.assign(contexte=context,scenario=case,essai=variant,avec=base.final,
                    ecart=gap,repli_avec=base.repli,achats_avec=base.achats_2026).reset_index())
                if case=="principal":
                    timelines.append(other.rename_axis("date").assign(essai=variant,contexte=context).reset_index())
                    if variant=="both":
                        differences.append(paired(orders,trades).assign(contexte=context))
                        for freq in ("Q","W-SUN"):
                            a,b = [periods(curve[B29],freq,capital) for curve in (nav,other)]
                            windows.append(pd.DataFrame(dict(contexte=context,periode=a.index.astype(str),
                                avec=a.values,sans=b.values,ecart=(b-a).values)))
            if case=="principal":
                timelines.append(nav.rename_axis("date").assign(essai="control",contexte=context).reset_index())
                interaction = values["both"]-values["priority"]-values["size"]
                print(context,"interaction",interaction[B29])
    save(pd.DataFrame(summaries),"synthese")
    save(pd.concat(books),"portefeuilles")
    save(pd.concat(timelines),"courbes")
    save(pd.concat(windows),"periodes")
    save(pd.concat(differences),"achats_win")


if __name__ == "__main__":
    win()
    cross()
