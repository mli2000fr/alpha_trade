"""E133 · Contrôle des apprentissages P2 et mesure des prédictions hors échantillon."""
import json
import sys
from unittest.mock import patch
import shutil

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from modelFactory.oracle_path import directional, expected_value as ev, p2
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path.train import digest
from scripts.research.us_e131_data import WORK as E131, KEY, ROOTS, DATES, read
from scripts.research.us_e133_replay import WORK, DOC, SOURCE, combined, paired, replay, daily_slates, sim


def save(frame, name):
    frame.to_csv(DOC / f"{name}.csv", encoding="utf-8-sig", index=False, sep=";", decimal=",", float_format="%.9f")


def predict(root, frame):
    model_path, checksum = p2.published_model(root, 2026)
    assert digest(model_path) == checksum
    bundle = read(model_path)
    assert bundle["inputs"] == ev.INPUTS and pd.Timestamp(bundle["known"]) < frame.date.min()
    output = frame[KEY].copy()
    for head in p2.HEADS:
        model = lgb.Booster(model_str=bundle["models"][head])
        output[head] = model.predict(frame[ev.INPUTS], num_threads=1, validate_features=True)
    return output


def training():
    rows, fits = [], []
    for arm, root in ROOTS.items():
        manifest = p2.load_manifest(root)
        file = root / "expected_value/training-panel.parquet"
        assert digest(file) == manifest["training_sha256"]
        fit, holdout = ev.split(pd.read_parquet(file), 2026)
        model = next(m for m in manifest["models"] if m["year"] == 2026)
        assert len(fit) == model["fit_rows"] and len(holdout) == model["check_rows"]
        assert fit.available.max() < holdout.date.min() <= holdout.available.max() < DATES[0]
        fits.append(fit.set_index(KEY))
        bundle = read(root / model["file"])
        for head, target in p2._targets(fit).items():
            # Refit deterministically in memory to check the original artifacts.
            refit = lgb.LGBMClassifier(**ev.OPTIONS).fit(fit[ev.INPUTS], target.astype(int))
            published = lgb.Booster(model_str=bundle["models"][head])
            yhat = published.predict(holdout[ev.INPUTS], num_threads=1, validate_features=True)
            again = refit.booster_.predict(holdout[ev.INPUTS], num_threads=1)
            err = np.abs(yhat-again).max()
            assert err < 1e-10
            y = p2._targets(holdout)[head]
            auc = roc_auc_score(y, yhat)
            assert abs(model["metrics"][head]["auc"] - auc) < 1e-10
            rows.append(dict(lot=arm, score=head, apprentissage=len(fit), rang_max=fit.oracle_rank.max(),
                fin_apprentissage=fit.available.max(), controle=len(holdout), debut_controle=holdout.date.min(),
                fin_controle=holdout.available.max(), auc=auc, ecart_reproduction=err))
    save(pd.DataFrame(rows), "apprentissage")
    a,b = fits
    common = a.index.intersection(b.index)
    x, y = a.loc[common], b.loc[common]
    diff = dict(commun=len(common),seulement_actif=len(a)-len(common),seulement_nouveau=len(b)-len(common),
                rang_different=x.oracle_rank.ne(y.oracle_rank).sum())
    for head in p2.HEADS:
        diff[head] = p2._targets(x)[head].ne(p2._targets(y)[head]).sum()
    print(diff)
    save(pd.DataFrame([diff]), "exemples")


def labels(top):
    bench = pd.read_parquet(E131 / "spy.parquet")
    cal = pd.DatetimeIndex(bench.date)
    cfg = directional.Settings(horizon_sessions=10)
    breaks = load_security_discontinuities()
    names = set(top.symbol)
    pieces = []
    for path in sorted(ROOTS["candidat"].glob("chunks/*/bars.parquet")):
        bars = pd.read_parquet(path)
        for symbol, g in bars[bars.symbol.isin(names)].groupby("symbol", observed=True):
            z = directional.labels(g, cal, cfg, breaks.get(symbol, ()), include_net=True, include_early=True)
            pieces.append(z[z.date.isin(DATES)].assign(symbol=symbol))
    actual = top[KEY+["net"]].merge(pd.concat(pieces), on=KEY, suffixes=("_archive", ""), validate="1:1")
    assert len(actual) == len(top)
    np.testing.assert_allclose(actual.net_archive, actual.net, equal_nan=True)
    actual["win"] = (actual.net > 0).where(actual.net.notna())
    actual["tail"] = (actual.net > .20).where(actual.net.notna())
    return actual[KEY+["available","net","early","win","tail"]]


def metrics(g, pred, name, arm, period):
    ok = g.net.notna()
    y, p = g.loc[ok, name].astype(int), pred[ok]
    return dict(periode=period, lot=arm, score=name, choix=len(g), mesurables=len(y),
        positifs=y.sum(), frequence=y.mean(), prevision=p.mean(), brier=((y-p)**2).mean(),
        auc=roc_auc_score(y,p) if y.nunique()==2 else None,
        auc_jour=within_day_auc(y, p, g.loc[ok,"date"]))


def within_day_auc(y, p, days):
    # Rank comparable candidates within a session. Weight each mixed session equally.
    f = pd.DataFrame(dict(y=np.asarray(y), p=np.asarray(p), day=np.asarray(days)))
    ranks = f.groupby("day").p.rank()
    n = f.groupby("day").y.agg(["sum","size"])
    pos = n["sum"]
    numerator = (ranks*f.y).groupby(f.day).sum() - pos*(pos+1)/2
    return (numerator / (pos*(n["size"]-pos)).replace(0,np.nan)).mean()


def outcomes():
    a,b = paired()
    top = pd.read_parquet(SOURCE/"T/top.parquet")
    top = top[top.selected].reset_index(drop=True)
    actual = labels(top)
    records, ranking = [], []
    for arm, source, root in zip(("actif","nouveau"), (a,b), ROOTS.values()):
        frame = source[source.signal=="base"].reset_index(drop=True)
        predictions = predict(root,top)
        f = frame.merge(predictions, on=KEY, validate="1:1", suffixes=("", "_verif"))
        assert len(f) == len(top) == len(frame)
        for head in p2.HEADS:
            np.testing.assert_allclose(f[head], f[head+"_verif"], atol=1e-12,rtol=0)
        f["joint"] = combined(f)
        for day, group in f.groupby("date"):
            np.testing.assert_allclose(group.joint, sim.virtual_p2.joint_score(group[list(p2.HEADS)]), atol=1e-14)
        f["rang"] = f.groupby("date").joint.rank(ascending=False)
        ranking.append(f[KEY+["rang","joint",*p2.HEADS]].set_index(KEY).add_suffix("_"+arm))
        g = actual.merge(f[KEY+list(p2.HEADS)],on=KEY,validate="1:1",suffixes=("", "_score"))
        for period, group in [("2026",g), *g.groupby(g.date.dt.to_period("Q"))]:
            for head in p2.HEADS:
                records.append(metrics(group,group[head+"_score"],head,arm,period))
    save(pd.DataFrame(records), "qualite")
    joined = actual.set_index(KEY).join(ranking).reset_index()
    joined["ecart_rang"] = joined.rang_nouveau - joined.rang_actif
    save(joined, "decisions")
    print(pd.DataFrame(records).query("periode=='2026'").round(5).to_string(index=False))


def matched():
    # Keep E131's native 163-place selection and new EV. Only swap the P2 models.
    src = E131 / "candidat"
    top = pd.read_parquet(src/"top.parquet")
    native = daily_slates(src)
    q = predict(ROOTS["reference"], top)
    out = native.drop(columns=list(p2.HEADS)).merge(q,on=KEY,how="left",validate="m:1")
    assert out[list(p2.HEADS)].notna().all().all()
    folder = WORK / "old163"
    folder.mkdir(exist_ok=True, parents=True)
    out[native.columns].to_parquet(folder/"slates.parquet",index=False)
    for field in ("open","low","close","enhanced"):
        shutil.copyfile(src/f"{field}.parquet", folder/f"{field}.parquet")
    with patch.object(replay, "WORK", WORK):
        for case in replay.CASES:
            replay.run("old163",case)


if __name__ == "__main__":
    if "matched" in sys.argv:
        matched()
    else:
        training()
        outcomes()
