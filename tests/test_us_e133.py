"""E133 · Contrôles de composition, de rang et d'attribution."""
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e133_replay import HEADS, slates, combined
from scripts.research.us_e133_context import AXES, folder
from scripts.research.us_e133_report import shapley
from scripts.research.us_e133_scores import within_day_auc
from service.q051_paper.virtual_p2 import joint_score
from itertools import combinations


def test_same_session_score_including_ties_and_singleton():
    x = pd.DataFrame(dict(signal=["a","a","a","b","a"], date=[1,1,1,1,2],
        symbol=list("ABCDE"), early=[1,1,0,1,1], win=[0,1,1,1,0], tail=[1,1,0,1,0]))
    score = combined(x)
    for _, g in x.groupby(["date","signal"]):
        np.testing.assert_allclose(score[g.index], joint_score(g[list(HEADS.values())]))
    assert score.iloc[-1] == score.iloc[-2] == 0


def test_head_swap_and_separation_of_order_from_sizing():
    a = pd.DataFrame(dict(symbol=["A"], early=[1], win=[2], tail=[3], ev=[4]))
    b = a.assign(early=11, win=12, tail=13)
    pd.testing.assert_frame_equal(slates("ET",a,b),a.assign(early=11,tail=13))
    pd.testing.assert_frame_equal(slates("priority",a,b),b)
    pd.testing.assert_frame_equal(slates("size",a,b),a)
    with pytest.raises(AssertionError):
        slates("W",a,b.assign(ev=2))


def test_shapley_share_of_interaction_and_conservation():
    frame = pd.DataFrame(dict(old=[10],E=[9],W=[14],T=[15],EW=[13],ET=[14],WT=[19],EWT=[12]))
    result = shapley(frame)
    np.testing.assert_allclose(result.iloc[0],[-3,2,3])
    assert result.sum(axis=1).iloc[0] == pytest.approx(2)


def test_all_16_contexts_once():
    options = ["".join(c) for n in range(5) for c in combinations(AXES,n)]
    assert len(set(map(folder,options))) == 16
    assert folder("")[1] == "reference" and folder("MSVP")[1] == "candidat"


def test_same_day_auc_ignores_single_class_sessions():
    assert within_day_auc([1,0,0,1,0],[.5,.5,.1,.2,1.],[1,1,2,2,3]) == pytest.approx(.75)
