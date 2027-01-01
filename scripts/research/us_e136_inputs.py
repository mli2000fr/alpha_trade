"""Audit annual Per Symbol calibration on the frozen E135 inputs, in memory only."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path import directional
from modelFactory.oracle_path.named_prediction import predict_proba
from modelFactory.oracle_path.train import digest
from scripts.research.us_e131_data import DATES, KEY, ROOTS, WORK as SOURCE
from scripts.research.us_e135_replay import WORK as PREVIOUS, NATIVE

DOC = Path("doc/backtesting/us_e136_20270101")
WORK = Path("artifacts/research/us_e136")


def save(frame, name):
    DOC.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DOC/f"{name}.csv", encoding="utf-8-sig", index=False,
                 sep=";", decimal=",", float_format="%.10f")


def predict_raw(weights, data):
    features = weights["features"]
    x = data[features].replace([np.inf,-np.inf],np.nan).clip(weights["lo"],weights["hi"],axis=1)
    raw = predict_proba(weights["model"],x,features)[:,1].clip(1e-6,1-1e-6)
    calibrated = weights["calibrator"].predict_proba(np.log(raw/(1-raw)).reshape(-1,1))[:,1]
    return raw, calibrated


def main():
    WORK.mkdir(exist_ok=True, parents=True)
    data = pd.read_parquet(SOURCE/"panel", filters=[("date","<=",DATES[-12])])
    expected = pd.read_parquet(PREVIOUS/"panel.parquet")
    panel = data.merge(expected.drop(columns=["net","available"]), on=KEY, validate="1:1")
    assert len(panel)==len(expected)==len(data)
    valid = panel.net.notna()
    assert panel.loc[valid,"long"].eq(panel.loc[valid,"net"].gt(0)).all()
    date_map = pd.Series(DATES[11:], index=DATES[:-11])
    assert panel.loc[valid,"date"].map(date_map).eq(panel.loc[valid,"available"]).all()
    checks, cache = [], {}
    for lot, name in NATIVE.items():
        root = ROOTS[name]
        manifest, _ = directional.load_manifest(root)
        selector = directional.ModelSelector(manifest)
        scores = []
        for i, (symbol, rows) in enumerate(panel.groupby("symbol", observed=True)):
            record = selector.select(symbol,"long",DATES[0])
            assert record == selector.select(symbol,"long",DATES[-12])
            if record is None:
                assert rows[lot].isna().all()
                continue
            path = root/record["file"]
            key = (symbol,record["sha256"])
            assert digest(path)==key[1] and rows["hash_"+lot].eq(key[1]).all()
            assert pd.Timestamp(record["available"]) < DATES[0]
            if key not in cache:
                weights = joblib.load(path)
                assert weights["features"] == manifest["features"]
                cache[key] = (*predict_raw(weights,rows), float(weights["calibrator"].coef_[0,0]))
            raw, calibrated, slope = cache[key]
            np.testing.assert_allclose(rows[lot],calibrated,atol=1e-12,rtol=0.)
            m = record["metrics"]["calibration"]
            assert m["n"]==record["calibration_rows"] and m["positive_rate"]==m["positives"]/m["n"]
            scores.append(rows[KEY+["available","net"]].assign(
                p=calibrated, raw=raw, prior=m["positive_rate"], slope=slope))
            checks.append(dict(lot=lot,symbol=symbol,n=m["n"],fin=record["available"],
                taux=m["positive_rate"],auc=m["auc"],pente=slope,
                erreur=np.abs(rows[lot].to_numpy()-calibrated).max()))
            if i%400==0:
                print(lot,i,flush=True)
        result = pd.concat(scores,ignore_index=True)
        assert len(result)==expected[lot].count()
        result.to_parquet(WORK/f"{lot}.parquet",index=False)
    save(pd.DataFrame(checks),"controle")
    print("Modèles distincts",len(cache))


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
