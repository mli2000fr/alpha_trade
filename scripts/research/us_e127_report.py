"""E127 · Contrôles sur clés communes, rapprochement des journaux, publication locale."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research.us_e127_data import (
    DATES, DOC, EXCLUDED, KEY, ROOTS, WORK, check, digest, predict, read,
)
from service.q051_paper.e110_panel import MEMBERS

CAPITAL = 5000
CASES = ("principal", "depart2026", "daily", "sans_snex")
B29 = "P2-P4-MIXED"


def save(df, name):
    file = f"{name}.csv"
    if name.startswith("ordres_"):
        file += ".gz"
    df.to_csv(DOC / file, encoding="utf-8-sig", index=False,
              decimal=",", sep=";", float_format="%.8f")


def compatibility(root, day):
    """Audit sans publication des dépendances de l'étape 10 et de la migration."""
    from common.q051_paper import profile_scope
    from common.virtual_portfolios import journal
    from service.migration import profiles
    from service.q051_paper import e53, e110_panel, pipeline
    from service.q051_paper.pilot_journal import read_record

    with profile_scope("q051_p2_p4_v1"):
        loaded, _ = pipeline.contract(root.parent.name, "artifacts/models", day)
    assert loaded.resolve() == root.resolve()
    base = Path("artifacts/q051_paper")
    filename = "2026-12-31.json"
    panel = read_record(e110_panel.directory(base, CAPITAL) / filename)["data"]
    anchor = read_record(journal(base, "E87-B", CAPITAL) / filename)["data"]
    stamp = e110_panel.signature(root, {**anchor, "inputs": {**anchor["inputs"], "batch": root.parent.name}})
    cfg = profiles.selected_config(Path("."), root.parent.name)
    return {
        "profil_p2_p4": True, "export_config_modele": root.parent.name.encode() in cfg,
        "export_quotidien_inclut_dependance_e53": profiles.file_included(
            Path("artifacts/models") / e53.PREVIOUS / "oracle_path/protocol.json", root.parent.name),
        "contrat_e53": root.parent.name == e53.ACTIVE and digest(root / "protocol.json") == e53.PROTOCOL,
        "continuite_e110": stamp == panel["signature"],
        "seances_validees_e110": panel["sessions"], "preparation_restante": panel["remaining"],
    }


def controls():
    check()
    verify_prices()
    details = {}
    models = {}
    for arm, root in ROOTS.items():
        report = read(root / "report.json")
        _, protocol, profile, folds = predict.load_contract("artifacts/models", root.parent.name)
        assert report["n_features"] == len(profile["feature_columns"]) == 173
        assert report["n_folds"] == len(folds) == 8
        assert report["status"] == "completed" and not report["quality"]["missing_symbols"]
        assert report["expected_value_years"] == report["p2_years"] == [2026, 2027]
        direction = read(root / "directional/manifest.json")["models"]
        models[arm] = pd.DataFrame(
            [{k: m[k] for k in ("year", "symbol", "sha256", "fit_rows", "calibration_rows", "available")}
             for m in direction if m["side"] == "long"]).set_index(["year", "symbol"])
        for m in direction:
            assert pd.Timestamp(m["available"]) < pd.Timestamp(f"{m['year']}-01-01")
            assert digest(root / m["file"]) == m["sha256"]
        for kind, known in [("p2", "known"), ("expected_value", "available")]:
            for m in read(root / kind / "manifest.json")["models"]:
                assert pd.Timestamp(m[known]) < pd.Timestamp(f"{m['year']}-01-01")
                assert digest(root / m["file"]) == m["sha256"]
        from service.q051_paper import virtual_p2
        from service.q051_paper.pilot import weights_file
        d = pd.Timestamp("2027-01-04").date()
        virtual_p2.paper_model(root, root.parent.name, d)
        details[arm] = dict(
            lot=root.parent.name, titres=len(protocol["universe"]), variables=report["n_features"],
            exploitation=compatibility(root, d),
            long={year: sum(m["year"] == year and m["side"] == "long" for m in direction)
                  for year in (2026, 2027)},
            qualite=report["quality"], oracle=report["overall"],
            prochain_oracle=predict.select_fold(d, folds), esperance=weights_file(root, root.parent.name, d),
            empreintes={f: digest(root / f) for f in ("protocol.json", "report.json",
                "directional/manifest.json", "p2/manifest.json", "expected_value/manifest.json")})
    merged = models["reference"].join(models["candidat"], how="outer", lsuffix="_reference",
                                      rsuffix="_candidat", validate="1:1").reset_index()
    merged["etat"] = np.select(
        [merged.sha256_reference.isna(), merged.sha256_candidat.isna(),
         merged.sha256_reference == merged.sha256_candidat],
        ["ajout", "retrait", "identique"], "empreinte différente")
    save(merged, "modeles_long")
    print(merged.groupby(["year", "etat"]).size())
    print(merged.loc[merged.symbol.isin(["KLAC", "SBS", "NVDA"]), ["year", "symbol", "etat"]])
    (DOC / "lots.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    return details


def verify_prices():
    cases = [("NVDA", "2021-07-19", 18.77975), ("NVDA", "2024-06-07", 120.888),
             ("SBS", "2026-05-06", 6.632), ("KLAC", "2026-06-03", 212.51101),
             ("KLAC", "2026-06-01", 194.004), ("KLAC", "2026-06-18", 259.56)]
    expected = pd.DataFrame(cases, columns=["symbol", "date", "attendu"])
    expected["date"] = pd.to_datetime(expected.date)
    for arm, root in ROOTS.items():
        parts = [pd.read_parquet(p, columns=KEY + ["close", "volume"],
                                 filters=[("symbol", "in", list(expected.symbol.unique())),
                                          ("date", "in", list(expected.date))])
                 for p in root.glob("chunks/*/bars.parquet")]
        market = pd.concat(parts, ignore_index=True).rename(columns={"close": arm, "volume": "volume_" + arm})
        expected = expected.merge(market, on=KEY, how="left", validate="1:1")
    np.testing.assert_allclose(expected.candidat, expected.attendu, rtol=0, atol=1e-8)
    assert expected.volume_candidat.iloc[-1] == 26_167_269
    save(expected, "controle_cours")


def oracle_pairs():
    target = "oracle_path_extreme10"
    columns = KEY + ["proba_path_extreme", "fold_start"]
    parts = []
    for arm, root in ROOTS.items():
        c = columns + ([target] if arm == "candidat" else [])
        part = pd.read_parquet(root / "oof_predictions.parquet", columns=c)
        metrics = {m["fold_start"]: m for m in read(root / "report.json")["folds"]}
        for k, g in part.groupby("fold_start"):
            assert max(pd.Timestamp(metrics[k][v]) for v in ("train_available_max", "val_available_max")) < g.date.min()
        parts.append(part.drop(columns="fold_start").rename(columns={"proba_path_extreme": arm}))
    common = parts[0].merge(parts[1], on=KEY, validate="1:1")
    assert not common.symbol.isin(EXCLUDED).any()
    rows = []
    for year, f in [("ensemble", common), *common.groupby(common.date.dt.year)]:
        row = dict(annee=year, debut=f.date.min(), fin=f.date.max(), lignes=len(f), seances=f.date.nunique())
        for arm in ROOTS:
            row["auc_" + arm] = roc_auc_score(f[target], f[arm])
            top = f.sort_values(["date", arm, "symbol"], ascending=[True, False, True]).groupby("date").head(179)
            row["precision179_" + arm] = top[target].mean()
        rows.append(row)
    result = pd.DataFrame(rows)
    save(result, "oracle_commun")
    return result


def signals():
    picks = {}
    for arm in ROOTS:
        frame = pd.read_parquet(WORK / arm / "scores.parquet")
        f = frame.loc[frame.selected, KEY + ["long_probability", "long_auc_available_date",
                                          "oracle_rank", "long_rank", "available", "long", "net"]]
        assert (f.long_auc_available_date < f.date).all()
        assert (f.available.isna() | (f.available > f.date)).all()
        picks[arm] = f.set_index(KEY).sort_index()
    a, b = picks.values()
    shared = a.index.intersection(b.index)
    print("Séances avec changement de sélection",
          a.index.symmetric_difference(b.index).get_level_values("date").nunique())
    pd.testing.assert_frame_equal(a.loc[shared, ["long", "net"]], b.loc[shared, ["long", "net"]])
    rows = []
    for arm, f in picks.items():
        for label, x in [("ensemble", f), ("communs", f.loc[shared]), ("propres", f.drop(shared))]:
            rows.append(dict(lot=arm, groupe=label, choix=len(x), connus=x.net.count(),
                             positifs=x.long.mean(), rendement_moyen=x.net.mean(), mediane=x.net.median()))
    out = pd.DataFrame(rows)
    save(out, "decisions_long")
    all_signals = pd.concat(picks, names=["lot"]).reset_index()
    save(all_signals, "selection")
    quarters = all_signals.assign(trimestre=all_signals.date.dt.to_period("Q")).groupby(["lot", "trimestre"])
    save(quarters.agg(choix=("symbol", "size"), connus=("net", "count"), positifs=("long", "mean"),
                      rendement_moyen=("net", "mean")).reset_index(), "trimestres")
    return out


def drawdown(nav, initial):
    return (nav / nav.cummax().clip(lower=initial, axis=1) - 1).min()


def audit(arm, case, *, fresh_start=False):
    fresh_start = fresh_start or case == "depart2026"
    path = WORK / arm / case
    nav, extra = [pd.read_csv(path / name, index_col="date", parse_dates=True) for name in ("nav.csv", "extra.csv")]
    pd.testing.assert_index_equal(nav.index, extra.index)
    nav = nav.join(extra)
    orders = pd.concat([pd.read_parquet(path / "orders.parquet"),
                        pd.read_parquet(path / "extra.parquet").assign(sleeve=1)], ignore_index=True)
    assert set(nav) == set(orders["mode"]) == set(MEMBERS) and len(nav.columns) == 32
    assert np.isfinite(nav).all().all() and (nav > 0).all().all()
    assert nav.index.is_unique and nav.index.is_monotonic_increasing
    assert nav.index[-1] == DATES[-1] and nav.index[0] == (
        DATES[0] if fresh_start else pd.Timestamp("2021-01-04"))
    assert np.array_equal(nav["E28-B29"], nav[B29])
    assert not orders.symbol.isin(EXCLUDED | {"SATS", "EXPI"}).any()
    assert orders.qty.gt(0).all() and orders.qty.mod(1).eq(0).all()
    signed = orders.qty.where(orders.side.eq("buy"), -orders.qty)
    lots = orders.assign(delta=signed).groupby(["mode", "sleeve", "symbol"]).delta
    assert (lots.cumsum() >= 0).all() and (lots.sum() == 0).all()
    pnl = orders.groupby("mode").pnl.sum()
    error = (nav.iloc[-1] - CAPITAL - pnl).abs()
    assert error.max() < .01, error
    initial = pd.Series(float(CAPITAL), index=nav.columns)
    start = initial if fresh_start else nav.loc[:"2025"].iloc[-1]
    annual = nav.groupby(nav.index.year).last().pct_change()
    annual.iloc[0] = nav.groupby(nav.index.year).last().iloc[0] / CAPITAL - 1
    results = pd.DataFrame({
        "final": nav.iloc[-1], "repli": drawdown(nav, initial), "debut_2026": start,
        "repli_2026": drawdown(nav.loc["2026"], start),
        "achats_2026": orders[orders.reason.eq("OPEN") & orders.day.ge("2026-01-01")].groupby("mode").size(),
        "erreur_usd": error,
    }).join(annual.T)
    return nav, results.rename_axis("portefeuille"), orders


def paired(case):
    (a, first, left), (b, second, right) = [audit(arm, case) for arm in ROOTS]
    pd.testing.assert_frame_equal(a.loc[:"2025"], b.loc[:"2025"], check_exact=True)
    pd.testing.assert_series_equal(first.debut_2026, second.debut_2026)
    if case == "principal":
        from scripts.research.us_e126_replay import CACHE
        for file in ("nav.csv", "extra.csv"):
            archive = pd.read_csv(CACHE / "retrait" / file, index_col="date", parse_dates=True)
            pd.testing.assert_frame_equal(a.loc[:"2025", archive.columns], archive.loc[:"2025"], check_exact=True)
        exposed = []
        for arm, orders in zip(ROOTS, (left, right)):
            snex = orders[orders.symbol.eq("SNEX") & orders.day.ge("2026-06-22") &
                          orders.entry.lt("2026-06-22")].copy()
            exposed.append(snex.assign(lot=arm))
        save(pd.concat(exposed, ignore_index=True), "positions_snex")
    result = first.add_suffix("_reference").join(second.add_suffix("_candidat"))
    result["ecart_usd"] = second.final - first.final
    result["ecart_points_2026"] = (second[2026] - first[2026]) * 100
    result["ecart_points_repli_2026"] = (second.repli_2026 - first.repli_2026) * 100
    save(result.sort_values("ecart_usd", ascending=False).reset_index(), case)
    if case == "principal":
        save(a.add_suffix("_reference").join(b.add_suffix("_candidat")).reset_index(), "courbes")
        for arm, journal in zip(ROOTS, (left, right)):
            save(journal, "ordres_" + arm)
    return result, a, b


def sensitivity(a, b, block=20, repetitions=5000):
    """Blocs de rendements appariés, rééchantillonnés ensemble, période active seule."""
    x = pd.concat([a[B29], b[B29]], axis=1).pct_change().loc["2026-01-02":"2026-11-02"]
    daily = np.log1p(x.to_numpy())
    rng = np.random.default_rng(127)
    n = len(x)
    ix = rng.integers(0, n, size=(repetitions, int(np.ceil(n / block)), 1))
    indexes = ((ix + np.arange(block)) % n).reshape(repetitions, -1)[:, :n]
    returns = np.expm1(daily[indexes].sum(axis=1))
    gap = (returns[:, 1] - returns[:, 0]) * 100
    return np.percentile(gap, [2.5, 50, 97.5])


def summary(case, result):
    row = result.loc[B29]
    return dict(scenario=case, mieux=int((result.ecart_usd > .005).sum()),
                identiques=int((result.ecart_usd.abs() <= .005).sum()),
                pire=int((result.ecart_usd < -.005).sum()),
                mediane_points=result.ecart_points_2026.median(),
                repli_median_ecart_points=result.ecart_points_repli_2026.median(),
                b29_reference=row["2026_reference"], b29_candidat=row["2026_candidat"],
                b29_points=row.ecart_points_2026, b29_points_repli=row.ecart_points_repli_2026)


def html(runs, *, template_name="us_e127_template.html"):
    payload = {}
    for case, (result, a, b) in runs.items():
        payload[case] = {
            "dates": a.index.strftime("%Y-%m-%d").tolist(),
            "series": {name: [frame[name].round(2).tolist() for frame in (a, b)] for name in a},
            "rows": json.loads(result.reset_index().to_json(orient="records", double_precision=8)),
        }
    template = Path(__file__).with_name(template_name).read_text(encoding="utf-8")
    page = template.replace("__PAYLOAD__", json.dumps(payload, allow_nan=False, separators=(",", ":")))
    (DOC / "comparaison.html").write_text(page, encoding="utf-8")


def main():
    details = controls()
    print("Modèles LONG", {k: v["long"] for k, v in details.items()})
    print(oracle_pairs().to_string(index=False))
    print(signals().to_string(index=False))
    runs = {c: paired(c) for c in CASES}
    table = pd.DataFrame([summary(k, v[0]) for k, v in runs.items()])
    save(table, "synthese")
    print(table.to_string(index=False))
    main, a, b = runs["principal"]
    for block in (10, 20, 40):
        print("B29", block, sensitivity(a, b, block))
    save(pd.DataFrame([dict(bloc=n, **dict(zip(["bas", "mediane", "haut"], sensitivity(a, b, n))))
                       for n in (10, 20, 40)]), "incertitude_b29")
    print(main[["final_reference", "final_candidat", "ecart_points_2026", "ecart_points_repli_2026"]]
          .sort_values("ecart_points_2026").round(2).to_string())
    html(runs)


if __name__ == "__main__":
    main()
