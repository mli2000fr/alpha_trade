import numpy as np
import pandas as pd
import pytest
from modelFactory.oracle_path import window60 as w


def sample():
    from modelFactory.oracle_path.directional import INPUTS
    days=pd.bdate_range('2020-01-01',periods=150)
    bars=pd.DataFrame(dict(date=days,symbol='A',open=100.+np.arange(150),high=102.+np.arange(150),
        low=99.+np.arange(150),close=101.+np.arange(150),adj_close=101.+np.arange(150),volume=1000.+np.arange(150),
        is_filled=0,instrument_id=1,data_source='alpaca_sip',data_adjustment='split'))
    features=pd.DataFrame(dict(date=days,symbol='A',**{c:np.arange(150,dtype=float) for c in INPUTS}))
    return days,bars,features


def test_full_chronological_window_and_no_future_dependence():
    days,bars,features=sample();meta,x=w.windows(bars,features,days)
    assert x.shape[1]==61*29==1769
    last=meta.date.iloc[-1];j=days.get_loc(last)
    assert x[-1,0]==j-60 and x[-1,-29]==j
    future=bars.copy();future.loc[120:,['open','high','low','close','adj_close']]*=100
    mf,xf=w.windows(future,features,days)
    np.testing.assert_array_equal(x[meta.date.lt(days[120])],xf[mf.date.lt(days[120])])
    # A missing candle is never silently imputed as a temporal observation.
    broken=bars.drop(index=90);mb,_=w.windows(broken,features,days)
    assert not mb.date.between(days[90],days[-1]).any()


def test_identity_break_invalidates_crossing_window_and_contract_is_enforced():
    days,bars,features=sample();bars.loc[90:,'instrument_id']=2
    meta,_=w.windows(bars,features,days)
    assert not meta.date.between(days[90],days[-1]).any()
    with pytest.raises(ValueError,match='contract'):
        w.predict({'contract_sha256':'wrong'},np.zeros((1,1769)))


def test_anti_window_preserves_its_own_44_indicators():
    days,bars,features=sample();contract=w.WindowContract(indicator_mode='anti44')
    for name in w.step_columns(contract):
        if name not in features and name not in w.BAR_COLUMNS:features[name]=np.arange(len(days),dtype=float)
    meta,x=w.windows(bars,features,days,contract)
    assert len(w.columns(contract))==x.shape[1]==61*49==2989
    assert x[-1,0]==89 and x[-1,-49]==149
    assert w.contract_hash(contract)!=w.contract_hash()


def test_saved_model_serves_identical_windows_and_fit_only_normalization(tmp_path):
    import joblib
    rng=np.random.default_rng(42)
    x=rng.normal(size=(800,1769)).astype(np.float32);z=rng.normal(size=(200,1769)).astype(np.float32)
    y=x[:,0]>0;cy=z[:,0]>0
    z[:,10]=1000.  # A calibration extreme cannot alter learned fit bounds.
    weights,metrics=w.fit(x,y,z,cy)
    assert weights is not None and metrics['auc']>.6
    assert weights['hi'][10]==pytest.approx(np.quantile(x[:,10],.99),rel=1e-5)
    p=w.predict(weights,z);file=tmp_path/'window.joblib';joblib.dump(weights,file)
    np.testing.assert_array_equal(p,w.predict(joblib.load(file),z))
    with pytest.raises(ValueError,match='contract'):w.predict(weights,z[:,:-1])
