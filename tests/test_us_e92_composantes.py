"""E92. The two conditions must be independently switchable without changing pilot timing."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e92_replay import ARMS, previous, split_rules


def proposals(**changes):
    rows = pd.DataFrame(
        {
            "normal": 0.2,
            "recent": [0.01, 0.01, 0.01, 0.01],
            "earlier": [0, 0, 0.02, 0.02],
            "recent2": [0, 0.02, 0, 0.02],
            "ease": True,
            **dict.fromkeys(previous.ARMS, 0.16),
        }
    )
    return rows.assign(**changes)


def test_separate_price_signals_and_fixed_size():
    x = proposals()
    out = split_rules(x)
    np.testing.assert_allclose(out.A, 0.17)
    np.testing.assert_allclose(out.B, [0.17, 0.17, 0.16, 0.16])
    np.testing.assert_allclose(out.C, [0.17, 0.16, 0.17, 0.16])
    np.testing.assert_allclose(out.D, [0.17, 0.16, 0.16, 0.16])
    np.testing.assert_array_equal(x.A, 0.16)
    np.testing.assert_array_equal(out.D, np.minimum(out.B, out.C))


@pytest.mark.parametrize("changes", [{"ease": False}, {"normal": 0.16}])
def test_no_extra_when_not_eligible(changes):
    s = split_rules(proposals(**changes))
    np.testing.assert_array_equal(s[list(ARMS)], 0.16)
    assert not s.active.any()


def test_no_confirmation_on_ties_or_invalid_history():
    s = split_rules(proposals(recent=[0, np.nan, 0.02, 0.01], recent2=[0, 0, 0.02, np.nan]))
    assert not s.improves.any()
    assert not s.stronger.any()
    np.testing.assert_array_equal(s[["B", "C", "D"]], 0.16)


def test_stock_can_be_falling_and_confirm():
    s = split_rules(proposals(recent=-0.01, recent2=-0.02, earlier=-0.03))
    np.testing.assert_allclose(s.D, 0.17)
