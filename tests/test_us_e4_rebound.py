import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e4_rebound import extend_vol, future, available_shares
from scripts.research.us_e4_matching import pair_group


def test_volatility_uses_twenty_returns_and_only_known_rows():
    dates=pd.bdate_range("2026-09-01",periods=24)
    day=dates[-1]
    prior=dates[:-1]
    rows=pd.DataFrame({"symbol":"X","d":prior,"t":prior+pd.Timedelta(hours=23),
                       "c":100*np.cumprod(1+np.linspace(.001,.02,len(prior))),"v":1000,
                       "run_id":"base"})
    base=pd.DataFrame({"price_day":[prior[-1]]},index=pd.Index(["X"],name="symbol"))
    events=pd.DataFrame({"symbol":pd.Series(dtype=str),"d":pd.Series(dtype="datetime64[ns]"),
                         "t":pd.Series(dtype="datetime64[ns]")})
    late=rows.iloc[[-1]].assign(t=day+pd.Timedelta(hours=14),c=999.)
    x=extend_vol(day,prior,base,pd.concat([rows,late]),events)
    expected=rows.c.tail(21).pct_change().std()
    assert x.vol20.iat[0]==pytest.approx(expected)
    broken=events.copy()
    broken.loc[0]=["X",prior[-4],prior[-3]]
    assert extend_vol(day,prior,base,rows,broken).vol20.isna().all()


def test_three_and_ten_session_results_compound_and_charge_cost_once():
    dates=pd.bdate_range("2026-10-01",periods=10)
    bars=pd.DataFrame({"symbol":"X","d":dates,"t":dates+pd.Timedelta(hours=23),
                       "o":100.,"c":[100,101,103,103,104,104,105,106,108,110],"v":100,
                       "run_id":"base"})
    frame=pd.DataFrame({"selected":[True],"iv_score_rank":[1],"dip_iv_rank":[1]},
                       index=pd.Index(["X"],name="symbol"))
    events=pd.DataFrame({"symbol":pd.Series(dtype=str),"d":pd.Series(dtype="datetime64[ns]")})
    x=future(frame,dates,bars,events)
    assert x.early.iat[0]==pytest.approx(.03)
    assert x.late.iat[0]==pytest.approx(110/103-1)
    assert x.net10.iat[0]==pytest.approx(.098)
    assert x.net3.iat[0]==pytest.approx(.028)


def test_matching_respects_calipers_and_is_outcome_independent():
    frame=pd.DataFrame(dict(symbol=["A","B","C","D"],date=pd.Timestamp("2026-10-01"),
        sector="Technology",highvol=[False,False,True,True],relative=[-.03,-.05,-.031,-.07],
        iv3=[.3,.4,.32,.4],early=[.01,.02,.03,.20],late=.03,net3=.02,net10=.05,speed3=.01,speed7=.01))
    result=pair_group(frame)
    assert [(r["low"],r["high"]) for r in result]==[("A","C")]
    frame["net10"]=np.nan
    assert [(r["low"],r["high"]) for r in pair_group(frame)]==[("A","C")]


def test_share_freshness_and_publication_cutoff():
    day=pd.Timestamp("2026-10-01")
    rows=pd.DataFrame({"symbol":["A","B","C"],"d":pd.to_datetime(["2026-09-01"]*3),
                       "basis":pd.to_datetime(["2026-06-30","2025-12-31","2026-06-30"]),
                       "t":pd.to_datetime(["2026-09-02","2026-09-02","2026-10-01 14:00:00"],format="mixed"),
                       "id":[1,2,3],"shares":[1e6,1e6,1e6]})
    events=pd.DataFrame({"symbol":pd.Series(dtype=str),"d":pd.Series(dtype="datetime64[ns]"),
                         "t":pd.Series(dtype="datetime64[ns]")})
    assert available_shares(day,rows,events).index.tolist()==["A"]
