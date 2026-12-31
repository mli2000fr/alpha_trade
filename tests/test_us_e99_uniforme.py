"""E99 exception isolation and additive date attribution."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e99_attribution import shapley
from scripts.research.us_e99_replay import SLATE, proposals, uniform


def frozen():
    x = pd.DataFrame(
        {
            "offset": 20,
            "bp": 8,
            "entry": "2026-03-04",
            "signal": "2026-03-03",
            "rank": range(1, 6),
            "symbol": list("XZYAB"),
            "votes": range(1, 6),
            "completed": 20,
            "widening": True,
            "R": [0.2, 0.16, 0.14, 0.12, 0.08],
            "C": 0.0,
            "D": 0.0,
        }
    )
    x["A"] = x.R * 0.75
    x["B"] = x.R * [0.5, 0.5, 0.75, 1, 1]
    x["U"] = x.R * (x.B.sum() / x.R.sum())
    return x


def test_flat_does_not_depend_on_votes():
    x = frozen()
    r = proposals(x)
    pd.testing.assert_frame_equal(r[SLATE], x[SLATE])
    np.testing.assert_array_equal(r.A, x.B)
    np.testing.assert_array_equal(r.R, x.A)
    np.testing.assert_array_equal(r.B, x.R * 0.5)
    np.testing.assert_allclose(r.C / x.R, [0.5, 0.5, 0.75, 0.5, 0.5])
    np.testing.assert_allclose(r.D / x.R, [0.5, 0.5, 0.5, 1, 1])
    np.testing.assert_array_equal(proposals(x.assign(votes=1)).B, r.B)
    np.testing.assert_array_equal(uniform(x.R, x.widening), r.B)


def test_no_cut_outside_alert():
    x = frozen()
    r = proposals(x.assign(widening=False, completed=3, A=x.R, B=x.R, U=x.R))
    for arm in "ABCDUR":
        np.testing.assert_array_equal(r[arm], x.R)


def test_reject_contradictory_requests():
    x = frozen()
    for y in [
        x.assign(votes=0),
        x.assign(completed=9),
        x.assign(widening=[True, False, True, True, True]),
        x.assign(R=np.nan),
        x.assign(rank=3),
        x.assign(symbol="K"),
    ]:
        with pytest.raises(ValueError):
            proposals(y)
    with pytest.raises(ValueError):
        uniform(x.R, x.widening.iloc[::-1])


def test_date_attribution_treats_interactions_symmetrically():
    # A decision adds 3, another adds 5, together they add 12. The third is unfilled.
    values = [100.0, 103.0, 105.0, 112.0] * 2
    np.testing.assert_allclose(shapley(values, 3), [5.0, 7.0, 0.0])
    np.testing.assert_allclose(shapley([100.0, 90.0], 1), [-10.0])
    for ends in [[1, 2, 3], [1, 2, 3, np.nan]]:
        with pytest.raises(ValueError):
            shapley(ends, 2)
