"""E39. Fixed prior votes, thresholds and fail-open coverage."""

import pandas as pd
import pytest

from scripts.research.us_e39_sensitivity import frozen_veto, refused


@pytest.mark.parametrize("length,hits", [(5, 3), (10, 6)])
def test_threshold_and_incomplete_windows(length, hits):
    votes = pd.DataFrame(
        {
            "current": [0.51, 0.51, 0.51, 0.51, 0.5, None, 0.51, 0.51],
            "old": [0.50, 0.4992, 0.49, 0.49, 0.49, 0.49, None, 0.49],
            f"prior{length}": [hits, hits, hits, hits - 1, hits, hits, hits, None],
        }
    )
    assert refused(votes, length, hits, 0.5).tolist() == [True] * 3 + [False] * 5
    assert refused(votes, length, hits, 0.49).tolist() == [False, False, True] + [False] * 5


def test_common_coverage_never_adds_veto():
    votes = pd.DataFrame(
        {
            "date": ["2026-03-02"] * 3,
            "symbol": ["A", "B", "C"],
            "known_pair": [True, True, False],
            "skip_pair": [True] * 3,
            "common": [True, False, False],
        }
    )
    assert frozen_veto(votes, "pair") == {"2026-03-02": {"A", "B"}}
    assert frozen_veto(votes, "common_pair") == {"2026-03-02": {"A"}}
