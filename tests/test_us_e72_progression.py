import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e72_replay import multiplier
from scripts.research.us_e72_review import criteria


@pytest.mark.parametrize(
    ("arm", "expected"), [("N", 10000), ("C", 5000), ("E72A", 6250), ("E72B", 7500), ("E72C", 8750), ("E71D", 10000)]
)
def test_fraction_of_removed_amount(arm, expected):
    assert multiplier(arm, 2, True) * 10000 == expected


@pytest.mark.parametrize("cut", range(4))
def test_preserve_risk_without_signal_or_after_suspension(cut):
    for arm in ("E72A", "E72B", "E72C", "E71D"):
        protected = 1 - cut / 4
        for flag in (None, False, np.nan, pd.NA):
            assert multiplier(arm, cut, flag) == protected
        assert multiplier(arm, cut, True, True) == protected
        assert multiplier(arm, cut, True, False) >= protected
    assert multiplier("E72B", cut, True) == (1 + protected) / 2


@pytest.mark.parametrize(("arm", "cut"), [("E72D", 1), ("E72B", -1), ("E72A", 4)])
def test_unknown_level_or_arm(arm, cut):
    with pytest.raises(ValueError):
        multiplier(arm, cut, True)


def cases():
    x = pd.MultiIndex.from_product([["continuous", "fresh"], [8, 18]], names=["period", "bp"])
    return x.to_frame(index=False).assign(delta=1.0, dd_delta=-0.01, worst_delta=0.1, tested=2)


@pytest.mark.parametrize(
    ("column", "value", "failed"),
    [
        ("delta", 0, "balances"),
        ("dd_delta", -0.0101, "drawdowns"),
        ("worst_delta", 0, "all_symbols"),
        ("worst_delta", -1, "all_symbols"),
        ("tested", 0, "all_symbols"),
    ],
)
def test_one_failed_pair_blocks_followup(column, value, failed):
    frame = cases()
    assert all(criteria(frame, 13, 23).values())
    frame.loc[3, column] = value
    assert not criteria(frame, 13, 23)[failed]


def test_missing_pairs_and_insufficient_wins():
    with pytest.raises(ValueError):
        criteria(cases().iloc[:3], 25, 45)
    result = criteria(cases(), 12, 22)
    assert not result["starts"] and not result["summer"]
