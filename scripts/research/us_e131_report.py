"""E131 · Comparaison appariée, vérifications et sortie locale."""
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e127_report as prior
from scripts.research.us_e131_data import DATES, DOC, NAMES, ROOTS, WORK, US_RETIRED_SYMBOLS, check, read
from scripts.research.us_e131_replay import CASES


def sensitivity(left, right, capital, block=20, repetitions=5000):
    """Rééchantillonner les deux courbes sur les mêmes blocs de séances."""
    assert left.index.equals(right.index)
    levels = np.vstack([[capital, capital], np.column_stack((left, right))])
    daily = np.diff(np.log(levels), axis=0)
    rng = np.random.default_rng(131)
    n = len(daily)
    starts = rng.integers(0, n, size=(repetitions, int(np.ceil(n / block)), 1))
    indexes = ((starts + np.arange(block)) % n).reshape(repetitions, -1)[:, :n]
    returns = np.expm1(daily[indexes].sum(axis=1))
    return np.percentile(100 * (returns[:, 1] - returns[:, 0]), [2.5, 50, 97.5])


def comparisons():
    runs, summary, ci, controls = {}, [], [], []
    for case, capital in CASES.items():
        with patch.object(prior, "CAPITAL", capital):
            (a, first, left), (b, second, right) = [prior.audit(arm, case, fresh_start=True) for arm in ROOTS]
            middle, control, control_orders = prior.audit("temoin163", case, fresh_start=True)
        for df, journal in ((a, left), (b, right), (middle, control_orders)):
            assert df.index.equals(DATES)
            assert np.allclose(df.iloc[0], capital)
            assert journal[journal.reason == "OPEN"].day.max() <= str(DATES[-11].date())
        result = first.add_suffix("_reference").join(second.add_suffix("_candidat"))
        result["ecart_usd"] = second.final - first.final
        result["ecart_points_2026"] = (second[2026] - first[2026]) * 100
        result["ecart_points_repli_2026"] = (second.repli_2026 - first.repli_2026) * 100
        decomposition = pd.DataFrame(dict(scenario=case, reference179=first.final,
            reference163=control.final, candidat163=second.final,
            liste_usd=control.final-first.final, lot_usd=second.final-control.final))
        np.testing.assert_allclose(decomposition.liste_usd + decomposition.lot_usd, result.ecart_usd)
        controls.append(decomposition.reset_index())
        prior.save(result.sort_values("ecart_usd", ascending=False).reset_index(), case)
        runs[case] = result, a, b
        summary.append(prior.summary(case, result))
        if case == "principal":
            prior.save(a.add_suffix("_reference").join(b.add_suffix("_candidat")).reset_index(), "courbes")
            pnl = pd.DataFrame({key: orders.groupby(["mode", "symbol"]).pnl.sum()
                for key, orders in zip(("reference", "temoin163", "candidat"), (left, control_orders, right))}).fillna(0.)
            pnl["ecart_usd"] = pnl.candidat - pnl.reference
            np.testing.assert_allclose(pnl.groupby(level=0).ecart_usd.sum().reindex(result.index),
                                       result.ecart_usd, atol=.01)
            prior.save(pnl.reset_index().sort_values(["mode", "ecart_usd"]), "contributions")
            for arm, journal in zip(ROOTS, (left, right)):
                prior.save(journal, "ordres_" + arm)
        for block in (10, 20, 40):
            lo, med, hi = sensitivity(a[prior.B29], b[prior.B29], capital, block)
            ci.append(dict(scenario=case, bloc=block, borne_basse=lo, mediane=med, borne_haute=hi))
    print(pd.DataFrame(summary).to_string(index=False))
    prior.save(pd.DataFrame(summary), "synthese")
    prior.save(pd.concat(controls, ignore_index=True), "effets")
    prior.save(pd.DataFrame(ci), "incertitude_b29")
    prior.html(runs, template_name="us_e131_template.html")


def alerts():
    coverage = pd.DataFrame(index=pd.Index(NAMES, name="symbol"))
    for arm, root in ROOTS.items():
        manifest = read(root / "directional/manifest.json")
        for year in (2026, 2027):
            records = {m["symbol"] for m in manifest["models"] if m["side"] == "long" and m["year"] == year}
            coverage[f"{arm}_{year}"] = coverage.index.isin(records)
    prior.save(coverage.reset_index(), "disponibilite_long")
    alerts = read(ROOTS["candidat"] / "market_checks.json")
    assert alerts["symbols"] == 1626
    frame = pd.DataFrame.from_dict(alerts["warnings"], orient="index").rename_axis("symbol")
    assert not frame.retard.any() and not frame.hors_calendrier.any()
    prior.save(frame.reset_index(), "alertes_marche")
    print("Alertes", len(frame), "trous internes", frame.loc[frame.manquantes_internes > 0,
        "manquantes_internes"].to_dict())


if __name__ == "__main__":
    with patch.multiple(prior, ROOTS=ROOTS, DOC=DOC, WORK=WORK, check=check, EXCLUDED=US_RETIRED_SYMBOLS):
        if "technical" in sys.argv:
            prior.controls()
            print(prior.oracle_pairs())
        else:
            print(prior.signals())
            comparisons()
        alerts()
