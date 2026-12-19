import numpy as np
import pandas as pd
from scipy.special import expit
from scripts.research.us_b_calibration_refresh_20261205 import quarter_split,pooled_sigmoid


def test_refit_requires_mature_labels_and_purges_calibration_boundary():
    dates=pd.bdate_range('2015-01-01','2021-06-30')
    panel=pd.DataFrame(dict(date=dates,available=dates+pd.offsets.BDay(11),long=np.arange(len(dates))%2))
    fit,cal=quarter_split(panel,pd.Timestamp('2021-01-01'),dates)
    assert len(cal)==126
    assert fit.available.max()<cal.date.min()
    assert cal.available.max()<pd.Timestamp('2021-01-01')
    changed=panel.copy();changed.loc[changed.available.ge(pd.Timestamp('2021-01-01')),'long']=1
    f2,c2=quarter_split(changed,pd.Timestamp('2021-01-01'),dates)
    pd.testing.assert_frame_equal(fit,f2);pd.testing.assert_frame_equal(cal,c2)


def test_pooled_calibrator_preserves_raw_score_order_and_rejects_small_samples():
    rng=np.random.default_rng(42);n=3000;x=rng.normal(size=n)
    dates=np.repeat(pd.bdate_range('2020-01-01',periods=100),30)
    f=pd.DataFrame(dict(date=dates,symbol=np.tile([str(i) for i in range(30)],100),
                        available=pd.to_datetime(dates)+pd.offsets.BDay(11),logit=x,
                        y=rng.binomial(1,expit(x-.7))))
    c=pooled_sigmoid(f)
    assert c is not None and c['slope']>=0
    p=expit(c['slope']*np.sort(x)+c['intercept'])
    assert np.all(np.diff(p)>=0)
    assert pooled_sigmoid(f.head(200)) is None
