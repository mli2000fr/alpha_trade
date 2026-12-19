"""P3 holding time. Purely local walk-forward study, no serving model modifications."""
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json
import joblib
import numpy as np
from lightgbm import LGBMRegressor

OUT=Path('artifacts/research/us_p3_holding_time/20261214-v1')
YEARS=range(2021,2027)
PLAN=dict(
    period=['2021-01-04','2026-10-01'], profiles=['P1A','P4','P2'],
    capital=[4000,2000,6000,8000,10000],fees_bp=[8,18],
    base='Annual B / EV30 / T3, whole-share followers, 5 slots, SL5, open11, no TP. Same 44 neutral year-boundary rows.',
    fit='One pooled LightGBM regression per year per target on prior OOF Oracle TOP10%, same split as EV, last 126 dates purged for validation, no refit.',
    duration='Sessions to first SL inclusive, maximum 10, open11 counts as 10. Labels mature at open11.',
    lost='Same duration if net<=0 and zero otherwise. Loss of opportunity, not a financial loss in dollars.',
    primary='duration: replace positive EV with EV / predicted duration before T3. Keep negative EV unchanged.',
    secondary='lost: positive EV / (1 + predicted lost sessions) before T3. No change to exit/size rules.',
    aim='Improve net return without deeper max intraday DD at 4000 and >=4/5 capital amounts for both cost levels per profile. No threshold tuning.',
    validation='Compare on complete B cohorts to historical training mean, evaluate actual isolated holding times; portfolio re-simulated independently.')


def duration(enter,lows):
    hit=lows<=.95*enter[:,None]
    return np.where(hit.any(axis=1),hit.argmax(axis=1)+1,10)


def labels(g,calendar,breaks):
    from modelFactory.oracle_path.directional import Settings,labels as native
    contract=Settings(horizon_sessions=10)
    assert contract.stop_loss_pct==.05 and contract.fee_per_leg==.0008
    y=native(g,calendar,contract,breaks,include_net=True)
    z=g.set_index('date').reindex(calendar)
    adj=z.adj_close.fillna(z.close)/z.close
    enter=(z.open*adj).to_numpy(float)[1:len(y)+1]
    lows=np.lib.stride_tricks.sliding_window_view((z.low*adj).to_numpy(float)[1:],11)[:,:10]
    y['duration']=duration(enter,lows)
    y['lost']=y.duration.where(y.net<=0,0)
    y=y.loc[y.long.notna(),['date','available','long','duration','lost']]
    assert (y.loc[y.long.eq(1),'duration']==10).all()
    return y


def train(year):
    from scripts.research import us_b_ev_20261212 as ev
    folder=OUT/str(year)
    folder.mkdir(exist_ok=True)
    print('Preparing',year,flush=True)
    with patch.object(ev,'labels',labels):
        past,test=ev.prepare(year)
    boundary=sorted(past.date.unique())[-126]
    fit=past.loc[past.available.lt(boundary)]
    val=past.loc[past.date.ge(boundary)]
    assert fit.available.max()<val.date.min() and val.available.max()<test.date.min()
    prior=json.loads((ev.ROOT/str(year)/'done.json').read_text())
    assert len(fit)==prior['train'] and len(val)==prior['check'] and fit.long.sum()==prior['wins']
    info=dict(year=year,train=len(fit),validation=len(val),first=str(fit.date.min()),known=str(fit.available.max()),
              check_end=str(val.available.max()),start=str(test.date.min()),features=ev.INPUTS)
    keep=test.loc[test.keep_B].copy()
    output=keep[ev.KEY+['B','oracle_rank']].copy()
    models={}
    for target in ('duration','lost'):
        model=LGBMRegressor(**ev.OPTIONS).fit(fit[ev.INPUTS],fit[target])
        models[target]=model
        pred=model.predict(val[ev.INPUTS])
        mean=float(fit[target].mean())
        info[target]=dict(mean=mean,rmse=float(np.sqrt(np.mean((pred-val[target])**2))),
                          null_rmse=float(np.sqrt(np.mean((mean-val[target])**2))))
        output[target]=model.predict(keep[ev.INPUTS]).clip(int(target=='duration'),10)
        output[target+'_mean']=mean
        assert np.isfinite(output[target]).all()
    output.to_parquet(folder/'predictions.parquet',index=False)
    joblib.dump(models,folder/'models.joblib')
    info.update(scores=ev.digest(folder/'predictions.parquet'),model=ev.digest(folder/'models.joblib'),selected=len(output))
    ev.atomic_json(folder/'done.json',info)
    print('DONE',year,len(fit),len(output),flush=True)


if __name__=='__main__':
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
        os.environ[key]='1'
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'plan.json'
    if path.exists():
        assert json.loads(path.read_text())==PLAN
    else:
        path.write_text(json.dumps(PLAN,indent=2))
    todo=[y for y in YEARS if not (OUT/str(y)/'done.json').exists()]
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(train,todo))

