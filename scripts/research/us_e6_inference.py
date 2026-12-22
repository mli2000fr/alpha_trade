"""Read-only E6 inference, fixed B29 lineage, no prediction-table writes."""
from pathlib import Path
import json
from unittest.mock import patch

import numpy as np
import pandas as pd
from sqlalchemy import event
from database.connection import get_sqlalchemy_engine

OUT=Path("artifacts/research/us_e6_complementarity/20261222-v1")
BATCH="model-factory-20261118172104-2f6a31"
ROOT=Path("artifacts/models")/BATCH/"oracle_path"
START="2026-09-18"
END="2026-12-02"


def main():
    from modelFactory.oracle_path.predict import load_contract,select_fold,build_inference_features
    from modelFactory.oracle_path.train import model_probabilities,digest
    from modelFactory.oracle_path.directional import infer
    from backtesting.per_symbol_selection import PerSymbolSelection,attach_calibration_auc,select_per_symbol
    import requests
    import lightgbm as lgb
    from catboost import CatBoostClassifier

    OUT.mkdir(parents=True,exist_ok=True)
    root,protocol,profile,folds=load_contract("artifacts/models",BATCH)
    assert protocol["directional_contract"]["feature_mode"]=="compact_volatility" and len(protocol["universe"])==1790
    engine=get_sqlalchemy_engine(db_name="alpha_trade")
    @event.listens_for(engine,"checkout")
    def readonly(dbapi,record,proxy):
        with dbapi.cursor() as cursor:
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
    def no_http(*args,**kwargs):
        raise RuntimeError("External HTTP prohibited in historical inference")
    with patch.object(requests.Session,"request",no_http):
        # Archived table snapshots independently check the retrospective reconstruction.
        with engine.connect() as con:
            query="""select o.prediction_date date,o.symbol,o.proba_extreme,l.fold_start,
                     l.model_available_date,l.model_sha256,l.feature_profile_sha256,
                     d.long_probability,d.long_model_sha256,d.oracle_rank,d.updated_at
                     from oracle_extreme_predictions o join oracle_path_prediction_lineage l
                     on (o.prediction_date=l.prediction_date and o.symbol=l.symbol and o.batch_id=l.batch_id)
                     join oracle_path_directional_predictions d
                     on (o.prediction_date=d.prediction_date and o.symbol=d.symbol and o.batch_id=d.batch_id)
                     where o.batch_id=:batch and o.prediction_date between :start and :end"""
            from sqlalchemy import text
            archived=pd.read_sql_query(text(query),con,params=dict(batch=BATCH,start=START,end=END),parse_dates=["date"])
            archived.to_parquet(OUT/"archived_predictions.parquet",index=False)
            print("archived",len(archived),archived.date.nunique(),flush=True)
        if not (OUT/"oracle_features.parquet").exists():
            features=build_inference_features(engine,sorted(protocol["universe"]),START,END,profile["generator_options"])
            columns=profile["feature_columns"]
            features=features[["date","symbol",*columns]].copy()
            features["date"]=pd.to_datetime(features.date)
            features[columns]=features[columns].replace([np.inf,-np.inf],np.nan).astype(np.float32)
            assert not features.duplicated(["date","symbol"]).any()
            features.to_parquet(OUT/"oracle_features.parquet",index=False)
        else:
            features=pd.read_parquet(OUT/"oracle_features.parquet")
        columns=profile["feature_columns"]
        scores=features[["date","symbol"]].copy()
        scores["fold_start"]=scores.date.map(lambda d:select_fold(d,folds))
        for name,g in scores.groupby("fold_start"):
            f=folds[name]
            model=CatBoostClassifier().load_model(f["model_file"]) if f["backend"]=="catboost" else lgb.Booster(model_file=f["model_file"])
            scores.loc[g.index,"proba_extreme"]=model_probabilities(model,f["backend"],features.loc[g.index,columns])
            scores.loc[g.index,"model_available_date"]=str(max(pd.Timestamp(f["metrics"][k]) for k in ("train_available_max","val_available_max")).date())
            scores.loc[g.index,"model_sha256"]=f["model_sha256"]
        scores["feature_profile_sha256"]=digest(root/"feature_profile.json")
        assert (pd.to_datetime(scores.model_available_date)<scores.date).all()
        scores=scores.sort_values(["date","proba_extreme","symbol"],ascending=[True,False,True])
        scores["oracle_rank"]=scores.groupby("date").cumcount()+1
        scores.to_parquet(OUT/"oracle_scores.parquet",index=False)
        pool=scores[scores.oracle_rank.le(179)].drop(columns="oracle_rank")
        print("Oracle",len(scores),scores.date.nunique(),"pool",len(pool),flush=True)
        raw=infer(engine,root,pool)
        raw.to_parquet(OUT/"directional.parquet",index=False)
        policy=PerSymbolSelection(oracle_top_n=179,long_top_n=10,allow_short=False,min_long_probability=.5,min_long_auc=.5)
        selected=select_per_symbol(attach_calibration_auc(raw,root),policy,apply_anti_sl=False)
        selected.to_parquet(OUT/"b29_pool.parquet",index=False)
        print("B29",len(selected),selected.selected.sum(),selected.date.nunique(),flush=True)
    engine.dispose()

if __name__=="__main__":
    main()
