"""E132 · Rapprochement des livres, des signaux et des effets des changements."""
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e127_report as prior
from scripts.research.us_e131_data import US_RETIRED_SYMBOLS
from scripts.research.us_e131_report import sensitivity
from scripts.research.us_e132_replay import (
    ACTIVE, ARMS, DATES, DOC, KEY, MIX, NEW, ROOTS, SIGNAL, SOURCE, WORK,
    consensus, daily_slates, replay, scores,
)

B29 = prior.B29
ORDER = (ACTIVE, "A", "B", "C", "D", "T", NEW, "NVDA", "EV", "P2")


def folder(arm):
    return SOURCE if arm in ROOTS else WORK


def effects(final):
    """Two paths through the 2×2 Oracle and individual-model experiment."""
    z = pd.DataFrame({
        "individuel_oracle_actif": final.A - final.reference,
        "oracle_individuel_actif": final.B - final.reference,
        "individuel_oracle_nouveau": final["T"] - final.B,
        "oracle_individuel_nouveau": final["T"] - final.A,
        "allocation": final.C - final["T"],
        "liste_179_vers_163": final.candidat - final.C,
        "changement_NVDA_dans_A": final.A - final.NVDA,
        "autres_changements_dans_A": final.NVDA - final.reference,
        "EV_seule": final.EV - final["T"],
        "P2_seul": final.P2 - final["T"],
        "interaction_allocation": final.C + final["T"] - final.EV - final.P2,
        "total": final.candidat - final.reference,
    })
    for x, y in (("individuel_oracle_actif", "oracle_individuel_nouveau"),
                 ("oracle_individuel_actif", "individuel_oracle_nouveau")):
        np.testing.assert_allclose(z[x]+z[y]+z.allocation+z.liste_179_vers_163, z.total, atol=1e-8)
    return z


def selections():
    frames = {arm: daily_slates(folder(arm) / arm) for arm in ORDER}
    expected = consensus(frames[ACTIVE], frames[NEW])
    pd.testing.assert_frame_equal(frames["D"].reset_index(drop=True), expected.reset_index(drop=True))
    for arm, (oracle, individual, allocation) in MIX.items():
        f = pd.read_parquet(WORK / arm / "top.parquet").sort_values(KEY)
        old = pd.read_parquet(SOURCE / oracle / "ranks.parquet",
            columns=KEY + ["oracle_rank", "proba_extreme", "fold_start"])
        source = old[old.oracle_rank.le(179) & old.date.le(DATES[-12])].sort_values(KEY)
        pd.testing.assert_frame_equal(f[source.columns].reset_index(drop=True), source.reset_index(drop=True))
        manifest = json.loads((ROOTS[individual] / "directional/manifest.json").read_bytes())
        models = {r["symbol"]: r["sha256"] for r in manifest["models"] if r["side"] == "long" and r["year"] == 2026}
        available = f[f.long_probability.notna()]
        assert available.long_model_sha256.eq(available.symbol.map(models)).all()
        assert (f.loc[f.selected, "long_auc_available_date"] < f.loc[f.selected, "date"]).all()
        assert set(map(tuple, f.loc[f.selected, KEY].values)) == set(map(tuple, frames[arm].query("signal == 'base'")[KEY].values))
        assert ROOTS[allocation].exists()
    pd.testing.assert_frame_equal(pd.read_parquet(WORK / "T/top.parquet"), pd.read_parquet(WORK / "C/top.parquet"))
    reports = []
    for arm, proposals in frames.items():
        assert not proposals.duplicated(SIGNAL).any()
        base = proposals[proposals.signal == "base"]
        other = frames[ACTIVE].query("signal == 'base'")
        comparison = other.merge(base, on=KEY, how="outer", indicator=True, validate="1:1")
        delta = comparison[comparison._merge != "both"]
        reports.append(dict(essai=arm, choix=len(base), dates=base.date.nunique(),
            communs=int((comparison._merge == "both").sum()), dates_modifiees=delta.date.nunique(),
            ajouts=int((comparison._merge == "right_only").sum()), retraits=int((comparison._merge == "left_only").sum())))
    prior.save(pd.DataFrame(reports), "selections")
    delta = frames["A"].query("signal == 'base'")[KEY].merge(
        frames[ACTIVE].query("signal == 'base'")[KEY], on=KEY, how="outer", indicator=True, validate="1:1")
    delta = delta[delta._merge != "both"].copy()
    delta["decision_A"] = np.where(delta._merge.eq("left_only"), "ajout", "retrait")
    prior.save(delta.drop(columns="_merge"), "changements_A")
    print(pd.DataFrame(reports).to_string(index=False))


def compare():
    summaries, results, steps, contributions, chart = [], [], [], [], {}
    for case, capital in replay.CASES.items():
        nav, records, gains = {}, {}, {}
        for arm in ORDER:
            with patch.multiple(prior, WORK=folder(arm), CAPITAL=capital, EXCLUDED=US_RETIRED_SYMBOLS):
                curve, stats, journal = prior.audit(arm, case, fresh_start=True)
            assert curve.index.equals(DATES) and np.allclose(curve.iloc[0], capital)
            assert journal[journal.reason == "OPEN"].day.max() <= str(DATES[-11].date())
            nav[arm], records[arm] = curve, stats
            if case == "principal":
                gains[arm] = journal.groupby(["mode", "symbol"]).pnl.sum()
                if arm in ARMS:
                    prior.save(journal, "ordres_" + arm)
        final = pd.DataFrame({arm: x.final for arm, x in records.items()})
        steps.append(effects(final).assign(scenario=case).reset_index())
        if gains:
            pnl = pd.DataFrame(gains).fillna(0.)
            np.testing.assert_allclose(pnl.groupby(level=0).sum().reindex(final.index), final-capital, atol=.01)
            contributions.append(pnl.reset_index())
            prior.save(pd.concat([v.add_suffix("_"+k) for k,v in nav.items()], axis=1).reset_index(), "courbes")
        ref = records[ACTIVE]
        for arm, row in records.items():
            output = row[["final", "repli", "achats_2026", "erreur_usd"]].copy()
            output["rendement"] = row[2026]
            output["ecart_usd"] = row.final - ref.final
            output["points"] = 100 * (row[2026] - ref[2026])
            output["points_repli"] = 100 * (row.repli - ref.repli)
            a, b = nav[ACTIVE][B29], nav[arm][B29]
            lo, _, hi = sensitivity(a, b, capital, block=20)
            gap = output.ecart_usd
            summary = dict(scenario=case, essai=arm, mieux=int((gap > .005).sum()),
                identiques=int((gap.abs() <= .005).sum()), pire=int((gap < -.005).sum()),
                positifs=int((row.final > capital).sum()), mediane_pts=output.points.median(),
                repli_median_pts=output.points_repli.median(), b29_usd=b.iloc[-1],
                b29_rdt=row.at[B29, 2026], b29_repli=row.at[B29,"repli"],
                ecart_b29_pts=output.at[B29,"points"], borne_basse_pts=lo, borne_haute_pts=hi)
            summaries.append(summary)
            results.append(output.assign(scenario=case, essai=arm).reset_index())
        chart[case] = dict(capital=capital, dates=DATES.strftime("%Y-%m-%d").tolist(),
            series={k: {s: f[s].round(2).tolist() for s in f} for k,f in nav.items()})
    prior.save(pd.DataFrame(summaries), "synthese")
    prior.save(pd.concat(steps), "effets")
    prior.save(pd.concat(contributions), "contributions")
    table = pd.concat(results, ignore_index=True)
    prior.save(table, "portefeuilles")
    print(pd.DataFrame(summaries).round(4).to_string(index=False))
    return chart, table


def main():
    with patch.object(prior, "DOC", DOC):
        selections()
        chart, table = compare()
        data = {"runs": chart, "rows": json.loads(table.to_json(orient="records"))}
        template = Path(__file__).with_name("us_e132_template.html").read_text(encoding="utf-8")
        page = template.replace("__DATA__", json.dumps(data, allow_nan=False, separators=(",", ":")))
        (DOC / "comparaison.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
