"""E88. Check decision time and distinguish severity from acceleration."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e88_replay import collective, requests


def test_only_completed_observations_can_affect_orders():
    x = 20000 * np.cumprod(1 + np.random.default_rng(42).normal(0, 0.01, (90, 5)), axis=0)
    changed = x.copy()
    changed[29:] *= 0.5
    initial = collective(x)
    pd.testing.assert_frame_equal(initial.iloc[:30], collective(changed).iloc[:30])
    pd.testing.assert_frame_equal(initial.iloc[:30], collective(x[:30]))
    np.testing.assert_array_equal(initial.iloc[:10][list("ABCDU")], 1.0)


def test_same_three_pilots_must_lose_on_both_horizons():
    x = np.full((11, 5), 20000.0)
    x[4] = [19000, 19000, 19500, 21000, 21000]
    x[9] = [19500, 19500, 19000, 20500, 20500]
    row = collective(x).iloc[10]
    assert row.losing == 1 and row.B == 1 and row.D == 1
    x[9] = [18500, 18000, 18900, 20500, 20500]
    row = collective(x).iloc[10]
    assert row.losing == 3 and row.B == 0.75 and row.D == 0.9375


def test_collective_decline_does_not_require_a_majority():
    x = np.full((11, 5), 20000.0)
    x[9] = [18500, 18500, 20200, 20200, 20200]
    row = collective(x).iloc[10]
    assert row.C == 0.75 and row.B == row.D == 1


def test_ramp_and_restoration_limited_to_one_step():
    x = np.full((20, 5), 20000.0)
    x[9:13] = 18000
    x[13:] = 22000
    df = collective(x)
    assert df.step.iloc[10:18].tolist() == [1, 2, 3, 4, 3, 2, 1, 0]
    assert df.D.min() == 0.75
    assert (df.D.diff().abs().dropna() <= 0.0625).all()


def test_neutral_or_improving_week():
    x = np.full((11, 5), 20000.0)
    assert collective(x).iloc[10].losing == 0
    x[4] = 19000
    x[9] = 18900
    row = collective(x).iloc[10]
    assert row.B == 0.75 and row.C == 1 and row.target == 3
    x[0, 0] = np.nan
    with pytest.raises(ValueError):
        collective(x)


def test_duplicate_ranks_are_rejected():
    df = pd.DataFrame(
        [{"arm": "A", "offset": 20, "bp": 8, "entry": "2026-02-03", "rank": 1, "symbol": "X", "size": 0.2}] * 2
    )
    with pytest.raises(ValueError):
        requests(df)
