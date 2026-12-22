"""Audit descriptif hors ligne. Aucune connexion, aucun entraînement, aucun ordre."""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "artifacts/research"
B = A / "us_b_overlap_training/20261215-v1"
P = A / "us_pilot_cross/20261214-v1"
OUT = ROOT / "doc/audit/us_pipeline_recherche_20261222"
KEY = ["date", "symbol"]
PROFILE = "P1A+rank+size+P4"
SOURCES = []


def source(path):
    SOURCES.append(dict(fichier=path.relative_to(ROOT).as_posix(),
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    return path


def export(frame, name):
    frame.to_csv(OUT / (name + ".csv"), index=False, sep=";", decimal=",",
                 encoding="utf-8-sig", float_format="%.6f")


def stats(name, frame):
    x = 100 * frame.net
    return dict(groupe=name, n=len(x), dates=frame.date.nunique(), moyenne=x.mean(),
                mediane=x.median(), gagnants=100 * (x > 0).mean(), q05=x.quantile(.05),
                q95=x.quantile(.95), sans_top1=x.nsmallest(int(.99 * len(x))).mean(),
                sans_top5=x.nsmallest(int(.95 * len(x))).mean())


def paired(frame, calendar, name, columns):
    # La série garde les dates sans paire. Toutes les valeurs d'une séance restent ensemble.
    diff = frame[columns[0]] - frame[columns[1]]
    y = (100 * diff.reindex(calendar)).to_numpy()
    rng = np.random.default_rng(20261222)
    for k in [10, 20, 40]:
        draws = []
        for _ in range(50):
            starts = rng.integers(len(y), size=(100, (len(y) + k - 1) // k))
            idx = (starts[:, :, None] + np.arange(k)).reshape(100, -1)[:, :len(y)] % len(y)
            draws.extend(np.nanmean(y[idx], axis=1))
        lo, hi = np.quantile(draws, [.025, .975])
        yield dict(contraste=name, bloc=k, dates=diff.count(), calendrier=len(y),
                   points=np.nanmean(y), borne025=lo, borne975=hi)


def gaps(common):
    base = A / "us_q051_price_repair/20261129-v1/inputs"
    op = pd.read_parquet(source(base / "open.parquet"))
    low = pd.read_parquet(source(base / "low.parquet"))
    assert op.index.equals(low.index) and op.columns.equals(low.columns)
    i = op.index.get_indexer(common.date)
    j = op.columns.get_indexer(common.symbol)
    assert i.min() >= 0 and j.min() >= 0 and i.max() + 11 < len(op)
    o = op.to_numpy()
    entry = o[i+1, j]
    stop = .95 * entry
    hits = low.to_numpy()[i[:, None]+np.arange(1, 11), j[:, None]] <= stop[:, None]
    touched = hits.any(axis=1)
    np.testing.assert_array_equal(touched, common.stop)
    first = i + 1 + hits.argmax(axis=1)
    gap = touched & (o[first, j] < stop)
    fixed = np.where(touched, stop, o[i+11, j])
    np.testing.assert_allclose(fixed / entry - 1 - .0016, common.proxy, atol=1e-7)
    fees = .9992 / 1.0008
    corrected = np.where(gap, o[first, j], fixed) / entry * fees - 1
    delta = (fixed / entry * fees - 1) - corrected
    residual = common.net.to_numpy() - corrected
    rows = []
    for label, mask in [("tous", i >= 0), ("gap", gap), ("stop_sans_gap", touched & ~gap),
                        ("sans_stop", ~touched)]:
        rows.append(dict(groupe=label, n=mask.sum(), dates=common.date[mask].nunique(),
                         cout_gap_pb=10000*delta[mask].mean(), corrige=100*corrected[mask].mean(),
                         residu_pb=10000*residual[mask].mean(),
                         residu_absolu_sup_1pb=(abs(residual[mask]) > .0001).sum()))
    export(pd.DataFrame(rows), "gaps")
    by_vote = common.assign(gap=100*gap, perte_gap_pb=10000*delta,
                            grand_gain=100*(corrected >= .15), gain=100*corrected)
    export(by_vote.groupby("votes")[["gap", "perte_gap_pb", "grand_gain", "gain"]].mean()
           .reset_index(), "queues_votes")


def frozen():
    spec = json.loads(source(A / "us_p5_forward/20261213-v1/forward/protocol.json").read_bytes())
    rows = []
    for filename, digest in spec["code"].items():
        path = ROOT / "scripts/research" / filename
        raw = path.read_bytes()
        rows.append(dict(fichier=filename, protocole=digest, actuel=hashlib.sha256(raw).hexdigest(),
                         egal_apres_LF=hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == digest))
    export(pd.DataFrame(rows), "gel_p5")


def robustness(x, controls):
    """Sensibilité descriptive de l'unanimité au rang, au titre et au calendrier."""
    data = x.merge(controls, on=KEY, validate="1:1")
    data["unanimite"] = (data.votes == 3).astype(float)
    values = data[["net", "unanimite", "oracle_rank", "long_rank", "long_probability", "long_auc"]]
    rows = []
    for year in [None, *sorted(data.date.dt.year.unique())]:
        subset = values.loc[data.date.dt.year != year].copy() if year else values.copy()
        for _ in range(500):
            for key in KEY:
                subset -= subset.groupby(data.loc[subset.index, key]).transform("mean")
            if subset.groupby(data.loc[subset.index, "date"]).mean().abs().max().max() < 1e-8:
                break
        else:
            raise RuntimeError("Décentrage incomplet")
        y = subset.pop("net")
        estimate, _, rank, _ = np.linalg.lstsq(subset, y, rcond=None)
        assert rank == subset.shape[1]
        rows.append(dict(annee_exclue=year or "aucune", n=len(y), points=100*estimate[0]))
    export(pd.DataFrame(rows), "sensibilite")


def signals():
    labels = pd.read_parquet(source(B / "labels.parquet"))
    assert labels.available.max() <= pd.Timestamp("2026-10-01")
    pool = pd.read_parquet(source(B / "variants/CONTROL/pool.parquet"), columns=KEY)
    calendar = np.sort(pool.date.unique())
    table = pd.read_csv(source(B / "etape1.csv"), sep=";", decimal=",").set_index("variante")
    series = {}
    for variant in ["CONTROL", "N10", "LEAF200", "ABSNET"]:
        src = source(B / "variants" / variant / "signals.parquet")
        if variant == "CONTROL":
            controls = pd.read_parquet(src, columns=KEY + [
                "oracle_rank", "long_rank", "long_probability", "long_auc"])
        keys = pd.read_parquet(src, columns=KEY)
        frame = keys.merge(labels, how="left", on=KEY, validate="1:1").dropna(subset=["net"])
        assert len(frame) == table.loc[variant, "signaux"]
        np.testing.assert_allclose(frame.net.mean() * 100, table.loc[variant, "gain_net_moyen"])
        series[variant] = frame.set_index(KEY).net
    ref = series.pop("CONTROL")
    votes = pd.concat(series, axis=1).reindex(ref.index).notna().sum(axis=1)
    x = ref.rename("net").to_frame().assign(votes=votes).reset_index()
    x["accord"] = np.where(x.votes >= 2, "fort", "faible")
    robustness(x, controls)
    groups = [stats("CONTROL", x)]
    groups += [stats(f"votes_{i}", g) for i, g in x.groupby("votes")]
    groups += [stats(key, g) for key, g in x.groupby("accord")]
    export(pd.DataFrame(groups), "signaux")
    daily = x.groupby(["date", "accord"]).net.mean().unstack()
    pairs = list(paired(daily, calendar, "fort - faible", ["fort", "faible"]))
    unanimity = x.groupby(["date", x.votes.eq(3).astype(int)]).net.mean().unstack()
    pairs.extend(paired(unanimity, calendar, "unanimite - reste (post hoc)", [1, 0]))
    annual = daily.dropna().copy()
    annual["delta"] = annual.fort - annual.faible
    annual = annual.groupby(annual.index.year).delta.agg(["size", "mean"])
    annual["points"] = 100 * annual.pop("mean")
    export(annual.rename_axis("annee_signal").reset_index(), "accord_annuel")
    diag = pd.read_parquet(source(A / "us_b_model_diagnostic/20261214-v1/diagnostic_modeles.parquet"),
                           columns=["trade_date", "symbol", "net", "stop"])
    z = diag.rename(columns={"trade_date": "date", "net": "proxy"}).merge(
        x, on=KEY, validate="1:1", how="left")
    common = z.dropna(subset=["net"])
    gaps(common)
    groups = []
    for name, g in [("commun", common), ("stop_proxy", common[common.stop == 1]),
                    ("hors_stop_proxy", common[common.stop == 0]), ("proxy_seul", z[z.net.isna()])]:
        groups.append(dict(groupe=name, n=len(g), proxy=100*g.proxy.mean(), qualifie=100*g.net.mean(),
                           delta_pb=10000*(g.net-g.proxy).mean(), ecart_negatif_sup_1pt=int(
                               (g.net-g.proxy < -.01).sum()), signes_inverses=int((g.net*g.proxy < 0).sum())))
    export(pd.DataFrame(groups), "rapprochement")
    pairs.extend(paired(common.groupby("date")[["net", "proxy"]].mean(), calendar,
                        "qualifie - proxy", ["net", "proxy"]))
    export(pd.DataFrame(pairs), "blocs")


def portfolio():
    ties = pd.read_csv(source(P / "ties.csv"))
    results = pd.read_csv(source(P / "results.csv"))
    rows = []
    for profile, group in ties.groupby("name"):
        ref = results[(results.name == profile) & (results.initial == 4000) & (results.cost == "8bp")].iloc[0]
        rows.append(dict(profil=profile, n=len(group), reference=ref.ret, minimum=group.ret.min(),
                         mediane=group.ret.median(), maximum=group.ret.max(), pire_dd=group.dd.min(),
                         dd_median=group.dd.median(), dd_sous_moins30=(group.dd < -30).sum(),
                         depasse_ref=(group.ret > ref.ret).sum(), mediane_2026=group.y2026.median()))
    export(pd.DataFrame(rows), "permutations")
    mixed = pd.read_csv(source(A / "us_p2p4_mixed_protection/20261214-v1/positions220.csv"),
                        sep=";", decimal=",")
    fields = ["capital", "frais_pb"]
    both = mixed[mixed.regle == "M10-E5-S6-T75_pertes_50"].merge(
        mixed[mixed.regle == "Temoin"], on=fields, suffixes=("", "_ref"), validate="1:1")
    for col in ["rendement", "dd", "intraday"]:
        both["delta_" + col] = both[col] - both[col + "_ref"]
        fields.extend([col, col + "_ref", "delta_" + col])
    export(both[fields].sort_values(["capital", "frais_pb"]), "protection")
    export(results[results.name == PROFILE][["initial", "cost", "ret", "dd", "y2026"]], "couts")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    signals()
    portfolio()
    frozen()
    export(pd.DataFrame(SOURCES), "sources")
