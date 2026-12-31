"""Evaluate US model exposure and counterfactuals without modifying published artifacts."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e121_presence import RANKS
from scripts.research.us_e126_audit import ACTIVE, DOC, KEY, ROOTS, VINTAGES, digest, save
from scripts.research.us_e126_replay import REMOVED

ROOT = ROOTS[ACTIVE]


def flagged():
    events = pd.read_csv(DOC / "ruptures.csv", sep=";", decimal=",", parse_dates=["date"])
    return events[events.divergence].copy()


def scenario(bars, events):
    """Align onward price units at clear integer-scale jumps only, volume unchanged."""
    y = bars.sort_values("date").copy()
    shifts = pd.Series(1.0, index=y.date)
    for row in events.itertuples():
        k = row.ecart_facteur
        near = round(k) if k >= 1 else 1 / round(1 / k)
        if row.saut and abs(k / near - 1) < 0.01:
            shifts.at[row.date] = 1 / near
    cols = ["open", "high", "low", "close", "adj_close"]
    y[cols] = y[cols].multiply(shifts.cumprod().to_numpy(), axis=0)
    return y


def exposed(events):
    rows = []
    for lot in VINTAGES:
        root = ROOTS[lot]
        f = events[events.lot == lot]
        report = json.loads((root / "report.json").read_bytes())
        panel = (
            pd.read_parquet(root / "labels.parquet", filters=[("symbol", "in", sorted(set(f.symbol)))])
            if len(f)
            else None
        )
        models = json.loads((root / "directional/manifest.json").read_bytes())["models"]
        for e in f.itertuples():
            z = panel[
                (panel.symbol == e.symbol)
                & (panel.date < e.date)
                & (panel.oracle_exit_date >= e.date)
                & panel.oracle_path_extreme10.notna()
            ]
            for fold in report["folds"]:
                bound = pd.Timestamp(fold["val_start"])
                cut = pd.Timestamp(fold["fold_start"])
                fit = z.oracle_available_date < bound
                val = (z.date >= bound) & (z.oracle_available_date < cut)
                rows.append(
                    {
                        "lot": lot,
                        "symbol": e.symbol,
                        "rupture": e.date,
                        "famille": "Oracle",
                        "modele": fold["fold_start"],
                        "fit": fit.sum(),
                        "validation": val.sum(),
                        "cibles": len(z),
                        "extremes": z.oracle_path_extreme10.sum(),
                    }
                )
            for m in models:
                if m["symbol"] != e.symbol or m["side"] != "long":
                    continue
                rows.append(
                    {
                        "lot": lot,
                        "symbol": e.symbol,
                        "rupture": e.date,
                        "famille": "LONG",
                        "modele": m["year"],
                        "fit": int(pd.Timestamp(m["fit_start"]) <= e.date <= pd.Timestamp(m["fit_available_max"])),
                        "validation": int(
                            pd.Timestamp(m["calibration_start"]) <= e.date <= pd.Timestamp(m["available"])
                        ),
                    }
                )
    save(pd.DataFrame(rows), "exposition")


def bars_for(root, symbol):
    data = []
    for path in sorted(root.glob("chunks/*/bars.parquet")):
        if symbol in json.loads(path.with_name("done.json").read_bytes())["symbols"]:
            data.append(pd.read_parquet(path, filters=[("symbol", "=", symbol)]))
    assert len(data) == 1
    return data[0]


def long_and_targets(events, ranks):
    import joblib

    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional
    from modelFactory.oracle_path.directional_metrics import predict
    from modelFactory.oracle_path.labels import classify, symbol_paths

    bench = pd.read_parquet(ROOT / "directional/benchmark.parquet")
    cal = pd.DatetimeIndex(bench.date)
    manifest = json.loads((ROOT / "directional/manifest.json").read_bytes())
    registry = load_security_discontinuities()
    cases = []
    preds = []
    durations = []
    for symbol, e in events[events.lot == ACTIVE].groupby("symbol"):
        raw = bars_for(ROOT, symbol)
        alt = scenario(raw, e)
        both = []
        for bars in [raw, alt]:
            f, _ = symbol_paths(bars, cal, start=cal[0], end=cal[-1], registry=registry, horizon=10)
            both.append(f.set_index("date").path_amplitude)
        changes = pd.concat(both, axis=1, keys=["initial", "scenario"])
        diff = changes[(changes.initial - changes.scenario).abs().gt(1e-8)]
        cases.append(diff.assign(symbol=symbol).reset_index())
        original, corrected = [
            directional.labels(
                g, cal, directional.Settings(horizon_sessions=10), registry.get(symbol, ()), include_net=True
            ).set_index("date")
            for g in [raw, alt]
        ]
        for rec in manifest["models"]:
            if rec["symbol"] != symbol or rec["side"] != "long":
                continue
            for phase in ["fit", "calibration"]:
                a, b = [f.loc[rec[phase + "_start"] : rec[phase + "_end"]] for f in (original, corrected)]
                durations.append(
                    {
                        "symbol": symbol,
                        "annee": rec["year"],
                        "phase": phase,
                        "n": a.net.count(),
                        "ecarts": (a.net - b.net).abs().gt(1e-6).sum(),
                        "signes": (a.long - b.long).abs().gt(0.5).sum(),
                    }
                )
        base = ranks[ranks.symbol == symbol].dropna(subset=["long_probability"])
        if base.empty:
            continue
        panels = [
            directional.panels(g, bench, cal, feature_mode="compact_volatility").set_index("date") for g in [raw, alt]
        ]
        for sha, z in base.groupby("long_model_sha256"):
            rec = next(m for m in manifest["models"] if m["sha256"] == sha and m["symbol"] == symbol)
            assert digest(ROOT / rec["file"]) == sha and pd.Timestamp(rec["available"]) < z.date.min()
            w = joblib.load(ROOT / rec["file"])
            scores = z[[*KEY, "long_probability", "selected", "oracle_rank", "long_auc"]].copy()
            for k, panel in zip(["initial", "scenario"], panels, strict=True):
                sub = panel.loc[panel.index.isin(z.date)]
                scores[k] = scores.date.map(pd.Series(predict(w, sub), index=sub.index))
            preds.append(scores)
    save(pd.DataFrame(durations), "etiquettes_long")
    pred = pd.concat(preds, ignore_index=True)
    np.testing.assert_allclose(pred.initial, pred.long_probability, atol=1e-8, rtol=0)
    assert pred.scenario.notna().all()
    save(pred, "scores_long")
    delta = pd.concat(cases, ignore_index=True)
    labels = pd.read_parquet(ROOT / "labels.parquet")
    fields = ["date", "symbol", "path_qualified", "path_amplitude", "oracle_path_extreme10", "feature_eligible"]
    f = labels.loc[labels.date.isin(delta.date), fields].merge(delta, how="left", on=KEY, validate="1:1")
    np.testing.assert_allclose(f.loc[f.initial.notna(), "path_amplitude"], f.initial.dropna(), atol=1e-7, rtol=1e-6)
    target = "oracle_path_extreme10"
    eligible = f[f.feature_eligible].drop(columns=target)
    np.testing.assert_allclose(classify(eligible, horizon=10)[target], f.loc[eligible.index, target], equal_nan=True)
    alt = classify(eligible.assign(path_amplitude=eligible.scenario.fillna(eligible.path_amplitude)), horizon=10)
    f["classe_scenario"] = alt[target]
    f["bascule"] = (f[target] - f.classe_scenario).abs().gt(0.5)
    save(f[f.bascule | f.scenario.notna()], "cibles_oracle")
    return pred


def rerank(scores):
    ordered = scores.sort_values(["date", "proba_extreme", "symbol"], ascending=[True, False, True]).copy()
    ordered["position"] = ordered.groupby("date").cumcount() + 1
    p = ordered[ordered.position.le(179) & ordered.long_probability.notna()].copy()
    p = p.sort_values(["date", "long_probability", "position", "symbol"], ascending=[True, False, True, True])
    p = p[p.groupby("date").cumcount().lt(10) & p.long_probability.gt(0.5) & p.long_auc.ge(0.5)]
    return ordered[ordered.position.le(179)], p


def oracle(ranks, preds):
    import lightgbm as lgb

    from modelFactory.oracle_path.predict import load_contract
    from modelFactory.oracle_path.train import model_probabilities, restore_ranks

    root, _, profile, folds = load_contract("artifacts/models", ROOT.parent.name)
    assert root.resolve() == ROOT.resolve()
    raw = pd.read_parquet(RANKS.parent / "features.parquet")
    cols = profile["feature_columns"]
    dates = ranks.date.unique()
    raw = raw[raw.date.isin(dates)].drop(columns=[c for c in raw if c.endswith("_xs_rank")])
    comparisons = []
    for remove in [False, True]:
        f = raw[~raw.symbol.isin(REMOVED)] if remove else raw
        f = restore_ranks(f, profile["generator_options"])
        f = f.merge(ranks[[*KEY, "fold_start", "proba_extreme"]], on=KEY, validate="1:1")
        assert len(f) == len(ranks[~ranks.symbol.isin(REMOVED)] if remove else ranks)
        for key, z in f.groupby("fold_start"):
            spec = folds[key]
            if spec["backend"] == "catboost":
                from catboost import CatBoostClassifier

                model = CatBoostClassifier().load_model(spec["model_file"])
            else:
                model = lgb.Booster(model_file=str(spec["model_file"]))
            f.loc[z.index, "recalc"] = model_probabilities(
                model, spec["backend"], z[cols].replace([np.inf, -np.inf], np.nan).astype(np.float32)
            )
        if not remove:
            np.testing.assert_allclose(f.proba_extreme, f.recalc, atol=1e-9, rtol=0)
        else:
            comparisons = f[[*KEY, "recalc"]]
    old, base = rerank(ranks)
    assert set(zip(base.date, base.symbol, strict=True)) == set(
        zip(ranks[ranks.selected].date, ranks[ranks.selected].symbol, strict=True)
    )
    changed = ranks.merge(comparisons, on=KEY, validate="1:1")
    delta = (changed.proba_extreme - changed.recalc).abs()
    print("XS", len(changed), delta.gt(1e-8).sum(), delta.mean(), delta.max(), flush=True)
    save(
        changed.assign(ecart=delta)
        .groupby("date")
        .agg(
            n=("symbol", "size"),
            modifies=("ecart", lambda x: x.gt(1e-8).sum()),
            moyenne=("ecart", "mean"),
            maximum=("ecart", "max"),
        )
        .reset_index(),
        "scores_oracle",
    )
    scenario_long = ranks.merge(preds[[*KEY, "scenario"]], on=KEY, how="left", validate="1:1")
    scenario_long["long_probability"] = scenario_long.scenario.fillna(scenario_long.long_probability)
    rows = []
    for name, g in [
        ("retrait", changed),
        ("rangs_recalcules", changed.assign(proba_extreme=changed.recalc)),
        ("prix_long", scenario_long),
    ]:
        oracle_top, b29 = rerank(g)
        for group, ref, new in [("Oracle", old, oracle_top), ("B29", base, b29)]:
            previous = ref.groupby("date").symbol.agg(set)
            after = new.groupby("date").symbol.agg(set)
            for day, left in previous.items():
                right = after.get(day, set())
                rows.append(
                    {
                        "date": day,
                        "scenario": name,
                        "groupe": group,
                        "avant": len(left),
                        "apres": len(right),
                        "sorties": len(left - right),
                        "entrees": len(right - left),
                        "sortants": " ".join(sorted(left - right)),
                        "entrants": " ".join(sorted(right - left)),
                    }
                )
    save(pd.DataFrame(rows), "classements")


if __name__ == "__main__":
    events = flagged()
    exposed(events)
    ranks = pd.read_parquet(RANKS)
    preds = long_and_targets(events, ranks)
    oracle(ranks, preds)
