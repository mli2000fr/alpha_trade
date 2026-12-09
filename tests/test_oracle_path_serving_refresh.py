"""Causal refresh routing and unchanged annual contracts."""
from dataclasses import replace
from types import SimpleNamespace

import pandas as pd
import pytest

from modelFactory.oracle_path.directional import ModelSelector, Settings
from modelFactory.oracle_path.serving_refresh import split_asof


def manifest(policy='latest_available'):
    def row(year, available, checksum):
        return dict(symbol='A',side='long',year=year,available=available,sha256=checksum)
    return dict(contract=dict(model_selection=policy),models=[
        row(2026,'2025-12-31','old'),row(2027,'2026-09-30','new')])


def test_refresh_is_opt_in_and_same_day_calibration_is_not_available():
    assert Settings().model_selection=='calendar_year'
    annual=ModelSelector(manifest('calendar_year'))
    latest=ModelSelector(manifest())
    assert annual.select('A','long','2026-12-07')['sha256']=='old'
    assert latest.select('A','long','2026-09-30')['sha256']=='old'
    assert latest.select('A','long','2026-10-01')['sha256']=='new'
    assert latest.select('A','short','2026-10-01') is None
    assert latest.select('A','long','2025-12-31') is None
    assert annual.select('A','long','2024-01-01') is None


def test_legacy_manifest_without_policy_is_annual():
    m=manifest();m.pop('contract')
    assert ModelSelector(m).select('A','long','2026-12-07')['sha256']=='old'
    with pytest.raises(ValueError):Settings(model_selection='arbitrary')


def test_terminal_split_excludes_unmatured_labels_and_purges_calibration_boundary():
    days=pd.bdate_range('2025-01-01',periods=90)
    frame=pd.DataFrame(dict(date=days,oracle_available_date=days+pd.offsets.BDay(11),value=range(90)))
    train,val=split_asof(frame,days[80],10,40)
    assert val.oracle_available_date.max()<=days[80]
    assert train.oracle_available_date.max()<val.date.min()
    changed=frame.copy();changed.loc[changed.oracle_available_date.gt(days[80]),'value']=-999
    a,b=split_asof(changed,days[80],10,40)
    pd.testing.assert_frame_equal(train,a);pd.testing.assert_frame_equal(val,b)
    with pytest.raises(ValueError,match='insuffisant'):split_asof(frame,days[20],10,40)


def test_refresh_auc_follows_selected_head_and_not_the_signal_year(tmp_path,monkeypatch):
    from backtesting.per_symbol_selection import attach_calibration_auc
    m=manifest()
    for r,auc in zip(m['models'],[.51,.67]):
        r.update(calibration_rows=126,calibration_start='2026-01-02',calibration_end='2026-09-15',
            metrics=dict(calibration=dict(n=126,first_date='2026-01-02',last_date='2026-09-15',
                independent_test=False,auc=auc),oos=dict(auc=.99)))
    monkeypatch.setattr('modelFactory.oracle_path.directional.load_manifest',lambda p:(m,'manifest'))
    f=pd.DataFrame(dict(symbol=['A','A'],date=['2026-09-30','2026-10-01'],long_model_sha256=['old','new']))
    out=attach_calibration_auc(f,tmp_path)
    assert out.long_auc.tolist()==[.51,.67]
    assert out.long_auc_model_sha256.tolist()==['old','new']
    assert out.long_auc_source.eq('calibration').all()


def test_validation_rejects_an_old_model_hash_after_refresh(tmp_path,monkeypatch):
    from modelFactory.oracle_path.directional import validate_saved
    from modelFactory.oracle_path.train import atomic_json
    m=manifest();m['contract'].update(vars(Settings(model_selection='latest_available')))
    monkeypatch.setattr('modelFactory.oracle_path.directional.load_manifest',lambda p:(m,'manifest'))
    atomic_json(tmp_path/'protocol.json',dict(training_config={}))
    oracle=pd.DataFrame(dict(date=pd.to_datetime(['2026-10-01']),symbol=['A'],proba_extreme=[.9]))
    saved=oracle[['date','symbol']].assign(long_probability=.6,short_probability=None,
        long_model_sha256='old',short_model_sha256=None,manifest_sha256='manifest')
    with pytest.raises(ValueError,match='autre modèle'):
        validate_saved(tmp_path,oracle,saved)


def test_terminal_serving_fold_fits_without_test_and_reuses_frozen_checkpoint(tmp_path,monkeypatch):
    import numpy as np
    from modelFactory.oracle_path import train as t
    from modelFactory.oracle_path.serving_refresh import fit_serving_fold
    from modelFactory.oracle_path.predict import select_fold
    days=pd.bdate_range('2025-01-01',periods=100)
    f=pd.DataFrame(dict(date=days,oracle_available_date=days+pd.offsets.BDay(11),symbol='A',
        oracle_path_extreme10=np.arange(100)%2,path_amplitude=.2,x=np.arange(100)%2))
    # Use the actual target identifier, independent of historical naming.
    from modelFactory.oracle_path import target_name
    f[target_name(10)]=np.arange(100)%2
    (tmp_path/'protocol.json').write_text('{}')
    cfg=SimpleNamespace(data=SimpleNamespace(training_end_date=days[95].date()),
        walk_forward=SimpleNamespace(val_size=10,min_train_size=40),oracle_horizon=10,
        oracle_path_backend='lightgbm',baseline=SimpleNamespace(enable_catboost=False))
    calls=[]
    class Model:
        def save_model(self,p):open(p,'w').write('model')
    monkeypatch.setattr(t,'train_model',lambda a,b,c,d:(calls.append((a.copy(),b.copy())) or Model()))
    monkeypatch.setattr(t,'model_probabilities',lambda m,b,x:np.where(x.x.eq(1),.8,.2))
    result=fit_serving_fold(f,['x'],cfg,tmp_path,lambda *a:None)
    assert len(calls)==1 and result['serving_only'] and result['auc'] is None
    assert result['validation_candidates']['lightgbm']['auc']==1.
    folds={result['fold_start']:dict(metrics=result)}
    with pytest.raises(ValueError,match='Aucun fold causal'):select_fold(days[95],folds)
    assert select_fold(days[96],folds)==result['fold_start']
    assert fit_serving_fold(f,['x'],cfg,tmp_path,lambda *a:None)==result
    assert len(calls)==1


def test_refresh_requires_explicit_supported_bundle():
    from modelFactory.config import TrainingConfig
    with pytest.raises(ValueError,match='Refresh'):TrainingConfig(oracle_path_refresh=True)
    base=TrainingConfig()
    with pytest.raises(ValueError,match='booléen'):replace(base,oracle_path_refresh='true')


def test_real_refresh_head_uses_recent_fit_and_reloads_causally(tmp_path,monkeypatch):
    import numpy as np
    from modelFactory.oracle_path import directional as d
    from modelFactory.oracle_path.train import atomic_json
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory import data_loader
    days=nyse_sessions(date_start:=pd.Timestamp('2016-01-01').date(),pd.Timestamp('2024-01-05').date())
    rng=np.random.default_rng(27);close=100*np.exp(np.cumsum(rng.normal(.0002,.025,len(days))))
    a=pd.DataFrame(dict(date=days,symbol='ABC',open=close,close=close,adj_close=close,
        high=close*1.02,low=close*.98,volume=100000+rng.integers(0,100000,len(days)),
        is_filled=0,instrument_id=1,data_source='alpaca_sip',data_adjustment='raw',vwap=close))
    bench=a.assign(symbol='SPY')
    monkeypatch.setattr(data_loader,'load_benchmark_bars',lambda *args,**kw:bench[bench.date.le(pd.Timestamp(kw['end_date']))])
    root=tmp_path/'oracle_path';chunk=root/'chunks/0000';chunk.mkdir(parents=True)
    a[a.date.le('2023-12-31')].to_parquet(chunk/'bars.parquet',index=False)
    contract=vars(d.Settings(model_selection='latest_available'))
    atomic_json(root/'protocol.json',dict(universe=['ABC'],horizon=10,directional_contract=contract,
        refresh_contract=dict(asof='2023-12-31'),training_config=dict(oracle_path_refresh=True,
        oracle_path_directional_enabled=True,data=dict(benchmark_symbol='SPY',
            training_start_date='2016-01-01',training_end_date='2023-12-31'))))
    cfg=SimpleNamespace(data=SimpleNamespace(training_start_date='2016-01-01',training_end_date='2023-12-31',
        benchmark_symbol='SPY'),reproducibility=SimpleNamespace(seed=42),oracle_path_refresh=True,
        walk_forward=SimpleNamespace(val_size=126))
    result=d.train(cfg,None,root,lambda *a:None)
    assert len(result['models'])==2  # Current mature head for each side, no unnecessary annual refits.
    assert d.load_manifest(root)[0]==result
    for r in result['models']:
        assert r['training_policy']=='asof' and r['calibration_rows']==126
        assert pd.Timestamp(r['fit_end']).year==2023
        assert pd.Timestamp(r['fit_available_max'])<pd.Timestamp(r['calibration_start'])
        assert r['metrics']['oos']['n']==0
    from modelFactory.oracle_path import labels as mod
    monkeypatch.setattr(mod,'load_bars',lambda *args:a[a.date.le(pd.Timestamp(args[-1]))])
    scores=pd.DataFrame(dict(date=pd.to_datetime(['2024-01-02']),symbol=['ABC'],proba_extreme=[.9]))
    out=d.infer(None,root,scores)
    assert out.long_probability.between(0,1).all()
    d.validate_saved(root,scores,out)
    # A too-late fit must not be certified by simply changing the metadata.
    path=root/'directional/manifest.json';result['models'][0]['fit_available_max']=result['models'][0]['calibration_start']
    atomic_json(path,result)
    with pytest.raises(ValueError,match='non causal'):d.load_manifest(root)
