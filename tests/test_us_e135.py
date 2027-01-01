"""E135 — Neutralisation d’un seul rang et attribution des cinq changements."""
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e133_replay import combined
from scripts.research.us_e133_report import shapley
from scripts.research.us_e135_compare import agreement, calibration, compare_masks
from scripts.research.us_e135_cross import AXES, location
from scripts.research.us_e135_replay import neutral
from scripts.research.us_e135_report import subsets
from service.q051_paper.virtual_p2 import joint_score


def test_neutral_keeps_weights_ties_singletons_and_legacy():
    frame = pd.DataFrame(dict(date=[1,1,1,1,2], signal=list("aaaba"), symbol=list("ABCDE"),
        early=[1,2,3,1,0], tail=[2,2,1,1,0], win=[.2,.9,.4,.1,.7], ev=.1,old_score=.3))
    zero = neutral(frame)
    pd.testing.assert_frame_equal(frame.drop(columns="win"),zero.drop(columns="win"))
    np.testing.assert_allclose(combined(zero),[.5,1/6,-2/3,0.,0.])
    for _, g in zero.groupby(["date","signal"]):
        np.testing.assert_allclose(combined(zero).loc[g.index],joint_score(g[["early","tail","win"]]))


def test_only_measurable_pairs_and_strict_threshold():
    result = agreement("x",pd.Series([.5,.4,.2,np.nan]),pd.Series([.51,.4,np.nan,.8]))
    assert result["identiques"] == 1 and result["comparables"] == 2
    assert result["seuil_50"] == result["actif_seul"] == result["candidat_seul"] == 1
    assert result["ecart_moyen"] == pytest.approx(.005)


def test_same_symbol_different_date_is_not_common():
    index = pd.MultiIndex.from_product([[1,2],["ABC","DEF"]],names=["date","symbol"])
    result = compare_masks("x",pd.Series([1,1,0,0],index).astype(bool),pd.Series([0,1,1,0],index).astype(bool))
    assert result["commun"] == 1 and result["jours_differents"] == 2


def test_factorial_unique_paths_and_mapping():
    assert len(set(map(location,subsets()))) == 32
    assert location("")[1]=="reference" and location("OISVP")[1]=="candidat"
    assert location("O")[1]=="B" and location("I")[1]=="A"


def test_calibration_keeps_only_scored_and_mature_selected_rows():
    x = pd.DataFrame(dict(symbol=list("ABCDE"), date=pd.Timestamp("2026-03-02"),
                     A=[.6,.8,.9,np.nan,.3], net=[.1,-.1,np.nan,.05,.01])).set_index(["date","symbol"])
    row, quarter = calibration("LONG","A",x,x.index.get_level_values("symbol")!="E")
    assert row["mesures"] == 2 and row["probabilite"] == pytest.approx(.7)
    assert quarter["gagne"] == .5 and quarter["periode"] == "2026Q1"


def test_distribution_over_120_orders():
    frame = pd.DataFrame({code or "old":[int("O" in code)*2+int("S" in code and "I" in code)*6]
                          for code in subsets()})
    result = shapley(frame,codes=AXES)
    np.testing.assert_allclose(result.iloc[0],[2.,3.,3.,0.,0.])
