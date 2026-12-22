import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e3_tails as e3
from scripts.research.us_e3_report import pinball


def test_first_stop_and_horizon_are_distinct():
    dates=pd.bdate_range("2020-01-01",periods=12)
    names=["GAP","STOP","HORIZON","TAIL","UNKNOWN"]
    op=pd.DataFrame(100.,index=dates,columns=names)
    low=op.copy()
    # Gap after an earlier touch is not a gap of the campaign.
    op.loc[dates[3],"GAP"]=90.
    low.loc[dates[3],"GAP"]=89.
    low.loc[dates[2],"STOP"]=94.
    op.loc[dates[3],"STOP"]=80.
    low.loc[dates[3],"STOP"]=79.
    # A gap at the mandatory horizon exit belongs to the remaining-return class.
    op.loc[dates[11],"HORIZON"]=90.
    low.loc[dates[11],"HORIZON"]=89.
    op.loc[dates[11],"TAIL"]=120.
    low.loc[dates[11],"TAIL"]=119.
    net=np.array([.90,.95,.90,1.20,np.nan])*(1-e3.FEE)/(1+e3.FEE)-1
    frame=pd.DataFrame(dict(date=dates[0],symbol=names,available=dates[-1],net=net))
    result=e3.labels(frame,op,low)
    assert result.category.iloc[:4].tolist()==[0,1,2,3]
    assert result.severity.iloc[0]==pytest.approx(e3.STOP-net[0])
    assert result.severity.iloc[1:].isna().all()
    assert pd.isna(result.category.iloc[-1])


def test_sec_uses_publication_timestamp_and_missing_history(tmp_path,monkeypatch):
    file=tmp_path/"filings.csv"
    pd.DataFrame([
        dict(symbol="ABC",form="8-K",items="2.02,9.01",accepted="2022-01-03T22:00:00Z"),
        dict(symbol="ABC",form="8-K",items="2.02",accepted="2022-01-05T00:00:00Z"),
        dict(symbol="ABC",form="10-Q",items="",accepted="2022-01-02T00:00:00Z"),
    ]).to_csv(file,index=False)
    monkeypatch.setattr(e3,"SEC",file)
    frame=pd.DataFrame(dict(symbol=["ABC","ABC","ABC","MISSING"],
                            date=pd.to_datetime(["2022-01-02","2022-01-03","2022-01-04","2022-01-04"])))
    x=e3.announcements(frame)
    assert pd.isna(x.sec_days_since_202.iloc[0])
    assert x.sec_days_since_202.iloc[1]==pytest.approx(2/24)
    assert x.sec_days_since_202.iloc[2]==pytest.approx(26/24)
    assert pd.isna(x.sec_202_recent5.iloc[3])


def test_pinball_severity_asymmetric():
    assert pinball(np.array([1.,3.]),np.array([2.,2.]),.9).tolist()==pytest.approx([.1,.9])
