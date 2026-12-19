"""Previous-year predictions on purged, mature observations. No base model refit."""
from pathlib import Path
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import pandas as pd
import joblib
from scipy.special import expit,logit
from scipy.optimize import brentq
from scripts.research import us_b_ev_20261212 as e
from scripts.research.us_concentrated_historical_tapes import digest,atomic_json
OUT=Path('artifacts/research/us_p6_kelly/20261213-v1')
SPLIT=Path('doc/ml/oracle_split_quarantine_20260930.csv')

def calibrate(year):
    folder=e.ROOT/str(year)
    done=e.archive.read(folder/'done.json')
    for f,k in [('scores.parquet','scores'),('models.joblib','models')]:
        assert digest(folder/f)==done[k]
    hist,_=e.prepare(year)
    v=hist[hist.date>=pd.Timestamp(done['check_start'])].copy()
    assert len(v)==done['check'] and v.date.nunique()==126
    assert pd.Timestamp(done['known'])<v.date.min() and v.available.max()<pd.Timestamp(year,1,1)
    assert v.available.max()==pd.Timestamp(done['check_known'])
    models=joblib.load(folder/'models.joblib')
    x=v[e.INPUTS]
    v['prob']=models['prob'].predict_proba(x)[:,1]
    for k in ['gain','loss']:
        v[k]=np.maximum(0.,models[k].predict(x))
    ev=e.expected(v.prob,v.gain,v.loss)
    np.testing.assert_allclose([ev.mean(),v.net.mean()],[done['check_prediction'],done['check_mean']],atol=1.e-9)
    for r in pd.read_csv(SPLIT).drop_duplicates(['symbol','event_ex_date']).itertuples():
        event=pd.Timestamp(r.event_ex_date)
        v=v[~((v.symbol==r.symbol)&(v.date<event)&(v.available>=event))]
    pos=v.net>0
    z=logit(v.prob.to_numpy())
    offset=brentq(lambda b:expit(z+b).mean()-pos.mean(),-10,10)
    gain=v.loc[pos,'net'].mean()/v.loc[pos,'gain'].mean()
    loss=-v.loc[~pos,'net'].mean()/v.loc[~pos,'loss'].mean()
    record=dict(year=year,n=len(v),from_date=str(v.date.min().date()),through=str(v.available.max().date()),
           pred_p=v.prob.mean(),observed_p=pos.mean(),pred_gain=v.loc[pos,'gain'].mean(),
           observed_gain=v.loc[pos,'net'].mean(),pred_loss=v.loc[~pos,'loss'].mean(),
           observed_loss=-v.loc[~pos,'net'].mean(),offset=offset,gain_factor=gain,loss_factor=loss,
           score_hash=done['scores'],model_hash=done['models'],source=digest(__file__),splits=digest(SPLIT))
    atomic_json(OUT/f'calibration-{year}.json',record)
    print(year,len(v),offset,gain,loss,flush=True)

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    from hashlib import sha256
    for f,h in e.archive.read(e.ROOT/'plan.json')['sources'].items():
        if digest(f)!=h:
            assert f.endswith('.py') and sha256(Path(f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,f
    for year in range(2021,2027):
        path=OUT/f'calibration-{year}.json'
        if path.exists() and e.archive.read(path)['source']==digest(__file__):continue
        calibrate(year)
