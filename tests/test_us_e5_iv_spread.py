import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e5_iv_spread import triples
from scripts.research.us_e5_report import qualifies,matches


def test_triple_requires_same_contract_and_consecutive_sessions():
    days=pd.to_datetime(["2026-09-11","2026-09-14","2026-09-15"])
    pair=pd.DataFrame(dict(symbol="A",expiry=pd.Timestamp("2026-10-02"),strike=100.,
                          call="A261002C00100000",put="A261002P00100000",session=days,
                          run_id=["x","y","z"],spread=[-.01,.01,.04],iv_mean=[.3,.31,.32]))
    t=triples(pair)
    assert len(t)==1 and t.date.iat[0]==pd.Timestamp("2026-09-16")
    assert t.change.iat[0]==pytest.approx(.05)
    assert t.pair_iv.iat[0]==pytest.approx(.31)
    pair.loc[1,"call"]="OTHER"
    assert triples(pair).empty


def test_metadata_confirmation_and_known_adjustment(tmp_path,monkeypatch):
    from scripts.research import us_e5_report
    monkeypatch.setattr(us_e5_report,"OUT",tmp_path)
    day=pd.Timestamp("2026-09-15")
    deadline=pd.Timestamp("2026-09-16 13:00")
    pairs=pd.DataFrame(dict(symbol=["A"],expiry=pd.Timestamp("2026-10-02"),strike=100.,
                            call="C",put="P",session=day,run_id="run",deadline=deadline))
    meta=pd.DataFrame(dict(contract=["C","P"],session=day,standard=[True,False],
                           m_t=[pd.Timestamp("2026-09-14"),pd.NaT]))
    raw=pd.DataFrame(dict(contract=["P"],symbol="A",root="A",expiry="2026-10-02",strike="100",
                          side="put",style="american",multiplier="100",size="100",
                          deliverables="[]",contract_status="active",run_id="run",t=day+pd.Timedelta(hours=23),id=1))
    adj=pd.DataFrame(dict(old_root=["A"],new_root=["A1"],effective=[pd.Timestamp("2026-09-20")],
                          published=[day],t=[deadline+pd.Timedelta(hours=1)]))
    adj.to_parquet(tmp_path/"adjustments.parquet",index=False)
    assert qualifies(pairs,meta,raw).qualified.all()
    raw["size"]="150"
    assert qualifies(pairs,meta,raw).qualified.tolist()==[True,False]
    raw["size"]="100"
    adj["t"]=deadline-pd.Timedelta(hours=1)
    adj.to_parquet(tmp_path/"adjustments.parquet",index=False)
    assert not qualifies(pairs,meta,raw).qualified.any()


def test_pair_matching_ignores_outcomes_and_respects_iv_and_dip():
    f=pd.DataFrame(dict(symbol=["A","B","C","D"],date=pd.Timestamp("2026-10-01"),sector="Technology",
                        high_change=[False,False,True,True],relative=[-.03,-.05,-.031,-.07],
                        pair_iv=[.3,.4,.32,.4],change=[-.01,-.02,.04,.05],
                        net3=[.01,.02,.03,.20],net10=[.01,.02,.05,.22]))
    p=matches(f)
    assert list(zip(p.low,p.high))==[("A","C")]
    assert p.delta10.iat[0]==pytest.approx(.04)
    f.net10=np.nan
    assert list(zip(matches(f).low,matches(f).high))==[("A","C")]
