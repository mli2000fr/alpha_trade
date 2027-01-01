"""E134 — Reconcile simulated positions, time intervals and expected value effects."""
from math import comb

import numpy as np
import pandas as pd

from scripts.research.us_e133_report import B29, load, shapley
from scripts.research.us_e133_context import AXES, folder
from scripts.research.us_e134_replay import ARMS, CONTEXT, DOC, HEADS, WORK, replay, save


def periods(nav, freq, capital):
    end = nav.groupby(nav.index.to_period(freq)).last()
    return end - end.shift(1, fill_value=capital)


def positions(orders):
    """Match cash P&L to the opening, including all partial operations."""
    x = orders.loc[orders["mode"].eq(B29)]
    key = ["symbol","entry"]
    buys = x.loc[x.reason.eq("OPEN"), ["symbol","day","qty","price"]].rename(columns={"day":"entry"})
    pnl = x.dropna(subset=["pnl"]).groupby(key).pnl.sum()
    joined = buys.set_index(key).join(pnl, how="outer", validate="1:1")
    assert joined.notna().all().all()
    np.testing.assert_allclose(joined.pnl.sum(), x.pnl.sum())
    return joined


def paired(a, b):
    events = positions(a).join(positions(b), how="outer", lsuffix="_A", rsuffix="_N")
    events["type"] = np.select(
        [events.qty_N.isna(), events.qty_A.isna(), events.qty_A.eq(events.qty_N)],
        ["ancien_seul", "nouveau_seul", "commun_meme_quantite"], default="commun_quantite_differente")
    events["ecart"] = events.pnl_N.fillna(0) - events.pnl_A.fillna(0)
    return events.reset_index().sort_values(["entry","symbol"])


def concentration(series):
    largest = series.abs().nlargest(5).index
    gross = series.abs().sum()
    return dict(total=series.sum(), cinq=series.loc[largest].sum(),
                reste=series.drop(largest).sum(),
                part_absolue=series.loc[largest].abs().sum()/gross if gross else 0.)


def signature(nav, orders, reference, book):
    pd.testing.assert_frame_equal(nav, reference, check_exact=True)
    pd.testing.assert_frame_equal(orders.reset_index(drop=True), book.reset_index(drop=True), check_exact=True)


def mixes():
    stats, effects, events, paths = [], [], [], []
    for context, (_, before, after) in CONTEXT.items():
        values = {}
        for arm in (*ARMS, "fixed"):
            nav, records, orders = load(WORK, context+"_"+arm, "principal", 5000.)
            if arm in ("old", "PGL", "fixed"):
                code = after if arm == "PGL" else before
                reference, _, book = load(*folder(code), "principal", 5000.)
                signature(nav, orders, reference, book)
                if arm == "old":
                    initial = orders
                elif arm == "PGL":
                    events.append(paired(initial, orders).assign(contexte=context))
            stats.append(records.assign(contexte=context, variante=arm).reset_index())
            paths.append(nav.rename_axis("date").reset_index().melt("date", var_name="portefeuille",
                         value_name="capital").assign(contexte=context, variante=arm))
            values[arm] = records.final
        frame = pd.DataFrame(values)
        shares = shapley(frame, codes=tuple(HEADS))
        effects.append(shares.assign(total=frame.PGL-frame.old, contexte=context).reset_index())
    save(pd.concat(stats), "portefeuilles")
    save(pd.concat(effects), "composantes")
    save(pd.concat(events), "achats_b29")
    pd.concat(paths).to_parquet(WORK/"trajectoires.parquet", index=False)


def contexts():
    controls, contributions, summary = [], [], []
    prior = pd.read_csv(DOC.parent/"us_e133_20270101/attribution_lots.csv", sep=";", decimal=",")
    for case, capital in replay.CASES.items():
        total = 0.
        for code in ("","M","S","P","MS","MP","SP","MSP"):
            other = "".join(k for k in AXES if k == "V" or k in code)
            weight = 1/(4*comb(3,len(code)))
            (a, _, left), (b, _, right) = [load(*folder(c), case, capital) for c in (code, other)]
            delta = b.iloc[-1]-a.iloc[-1]
            total = total + weight*delta
            controls.append(dict(scenario=case, avant=code or "old", apres=other, poids=weight,
                                 ancien=a[B29].iloc[-1], nouveau=b[B29].iloc[-1], ecart=delta[B29],
                                 mieux=(delta>.005).sum(), pire=(delta<-.005).sum(), mediane=delta.median()))
            if case != "principal":
                continue
            def pnl(df):
                return df.loc[df["mode"].eq(B29)].groupby("symbol").pnl.sum()
            gap = pnl(right).sub(pnl(left), fill_value=0)
            nav = b[B29]-a[B29]
            for label, series in [("titre",gap), ("semaine",periods(nav,"W-SUN",0.)),
                                  ("trimestre",periods(nav,"Q",0.))]:
                np.testing.assert_allclose(series.sum(), delta[B29], atol=.01)
                contributions.append(pd.DataFrame(dict(axe=label, cle=series.index.astype(str),
                    contexte=code or "old", ecart=series.values, pondere=weight*series.values)))
        expected = prior[prior.scenario.eq(case)].set_index("portefeuille").V
        np.testing.assert_allclose(total, expected.reindex(total.index), atol=1e-7)
    table = pd.concat(contributions, ignore_index=True)
    avg = table.groupby(["axe","cle"],as_index=False).pondere.sum()
    full = pd.concat([table,avg.assign(contexte="V_moyen",ecart=avg.pondere)], ignore_index=True)
    for (axis, context), items in full.groupby(["axe","contexte"]):
        if axis != "trimestre":
            summary.append(dict(axe=axis, contexte=context, **concentration(items.ecart)))
    save(pd.DataFrame(controls), "contextes")
    save(full, "contributions_b29")
    save(pd.DataFrame(summary), "concentration_b29")


if __name__ == "__main__":
    mixes()
    contexts()
