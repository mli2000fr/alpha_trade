"""Only closed blocks can restore an E87-B reduction."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e95_replay import prior, proposals, rates


@pytest.mark.parametrize(
    ("lag", "lead", "improves", "target"),
    [
        (-2, 1, True, [1, 1, 0.5]),
        (-1, 1, False, [1, 0, 1]),
        (0, 1, True, [1, 1, 1]),
        (-1, 0, True, [0, 0, 0]),
        (1, 2, True, [0, 0, 0]),
        (-2, -1, True, [0, 0, 0]),
        (np.nan, 1, True, [0, 0, 0]),
        (-1, np.inf, True, [0, 0, 0]),
    ],
)
def test_cross(lag, lead, improves, target):
    np.testing.assert_array_equal(rates([lag], [lead], np.array([improves]))[0], target)


def test_quarter_cap_and_collective_gate():
    frame = pd.DataFrame(
        {
            "normal": [0.2, 0.2, 0.16],
            "base": 0.16,
            "ease": [True, False, True],
            "improves": True,
            "stock1": -0.05,
            "stock2": -0.01,
            "pilot1": -0.01,
            "pilot2": -0.03,
            **dict.fromkeys(prior.ARMS, 0.16),
        }
    )
    r = proposals(frame)
    np.testing.assert_allclose(r.B, [0.17, 0.16, 0.16])
    np.testing.assert_allclose(r.C, r.B)
    np.testing.assert_allclose(r.D, [0.165, 0.16, 0.16])
    pd.testing.assert_frame_equal(r[["A", "P"]], frame[["A", "P"]])
