"""E91. Strict confirmation, immutable decision clock and isolated controls."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e91_impact import contributions
from scripts.research.us_e91_replay import allocate, trailing


def test_price_horizon_splits_and_no_future_close():
    p = SimpleNamespace(
        cols={"X": 0},
        close=np.array([[100.0], [98.0], [48.0], [47.0], [49.0], [500.0]]),
        split=np.array([[1.0], [1.0], [2.0], [1.0], [1.0], [7.0]]),
    )
    assert trailing(p, 5, "X") == pytest.approx((-0.04, 49 / 48 - 1))
    p.close[5] = 0
    p.split[5] = 0.1
    assert trailing(p, 5, "X") == pytest.approx((-0.04, 49 / 48 - 1))
    p.close[1] = np.nan
    assert np.isnan(trailing(p, 5, "X")).all()
    assert np.isnan(trailing(p, 4, "X")).all()
    assert np.isnan(trailing(p, 5, "Y")).all()


def test_four_combinations_and_two_complements():
    r = pd.DataFrame(
        {
            "weak": True,
            "ret1": -0.01,
            "previous": [-0.02, -0.02, -0.005, -0.005],
            "recent2": -0.015,
            "earlier": -0.035,
            "recent": [-0.01, -0.02, -0.01, -0.02],
            "A": 0.16,
            "normal": 0.2,
        }
    )
    out = allocate(r)
    np.testing.assert_allclose(out.B, [0.17, 0.17, 0.16, 0.16])
    np.testing.assert_allclose(out.C, [0.17, 0.16, 0.16, 0.16])
    np.testing.assert_allclose(out.D, [0.17, 0.16, 0.17, 0.16])
    np.testing.assert_allclose(out.U, [0.16, 0.17, 0.16, 0.16])
    np.testing.assert_allclose(out.N, [0.16, 0.16, 0.17, 0.16])


@pytest.mark.parametrize("change", [{"weak": False}, {"ret1": 0.0}, {"ret1": 0.01}, {"normal": 0.16}])
def test_no_oversizing(change):
    row = {
        "weak": True,
        "ret1": -0.01,
        "previous": -0.02,
        "recent2": -0.015,
        "earlier": -0.035,
        "recent": 0.01,
        "A": 0.16,
        "normal": 0.2,
    }
    result = allocate(pd.DataFrame([row | change]))
    np.testing.assert_array_equal(result[list("BCDUN")], 0.16)


def test_ties_and_missing_prices_never_confirm():
    r = pd.DataFrame(
        {
            "weak": True,
            "ret1": -0.01,
            "previous": -0.02,
            "recent2": -0.015,
            "earlier": [0.01, -0.03, -0.03],
            "recent": [0.01, -0.015, np.nan],
            "A": 0.16,
            "normal": 0.2,
        }
    )
    out = allocate(r)
    assert not out.confirm.any()
    np.testing.assert_array_equal(out.C, out.A)
    np.testing.assert_array_equal(out.B, out.U)


def test_closed_opportunity_cost_excludes_open_and_unmatched_lots():
    cases = pd.DataFrame(
        {
            "offset": 20,
            "bp": 8,
            "arm": "C",
            "ref": "B",
            "shares": [-2, -3, -1, -5, 0],
            "matched": [True, True, True, False, True],
            "gap": [12.0, -20.0, np.nan, np.nan, 0.0],
        }
    )
    row = contributions(cases).iloc[0]
    assert (row.closed, row.open, row.unmatched) == (2, 1, 1)
    assert (row.positive, row.negative, row.net) == (12.0, -20.0, -8.0)
