"""E132 · Tests hors SQL et réseau."""
import pandas as pd
import pytest
from scripts.research.us_e132_checks import swap_allocation
from scripts.research.us_e132_replay import consensus
from scripts.research.us_e132_report import effects


def test_consensus_preserves_order_date_branch_and_reference_data():
    left = pd.DataFrame(dict(date=[1, 1, 2, 1], signal=["b", "b", "b", "b"],
                             symbol=["ZZ", "AA", "CC", "DD"], ev=[1, 2, 3, 4]))
    right = pd.DataFrame(dict(date=[1, 1, 1, 1], signal=["b", "b", "b", "c"],
                              symbol=["AA", "ZZ", "CC", "DD"], ev=[5, 6, 7, 8]))
    pd.testing.assert_frame_equal(consensus(left, right), left.iloc[:2])
    with pytest.raises(ValueError, match="dupliquée"):
        consensus(left, pd.concat([right, right]))


def test_allocation_requires_same_candidates_and_preserves_other_components():
    t = pd.DataFrame(dict(symbol=["AAA"], ev=[1], early=[2], win=[3], tail=[4]))
    c = t.assign(ev=10, early=20, win=30, tail=40)
    pd.testing.assert_frame_equal(swap_allocation(t, c, ["ev"]), t.assign(ev=10))
    pd.testing.assert_frame_equal(swap_allocation(t, c, ["early","win","tail"]), c.assign(ev=1))
    with pytest.raises(AssertionError):
        swap_allocation(t, c.assign(symbol="other"), ["ev"])
    with pytest.raises(ValueError):
        swap_allocation(t, c, ["symbol"])


def test_effects_keep_interactions_and_both_change_orders():
    nav = pd.DataFrame([dict(reference=100, A=102, B=99, T=104, C=94, candidat=90,
                              EV=105, P2=100, NVDA=101)])
    x = effects(nav).iloc[0]
    assert x.total == -10 and x.allocation == -10 and x.liste_179_vers_163 == -4
    assert x.individuel_oracle_actif == 2 and x.individuel_oracle_nouveau == 5
    assert x.changement_NVDA_dans_A == 1
    assert x.EV_seule + x.P2_seul + x.interaction_allocation == x.allocation
