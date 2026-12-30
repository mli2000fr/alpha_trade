import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e64_selection as e64


def shape(rows, days=None):
    if days is None:
        days = [0] * len(rows)
    paths = np.array(rows, dtype=float)
    dates = pd.Series(days)
    signal = e64.prior.strength(pd.Series(-e64.prior.slope(paths, paths.shape[1])), dates)
    return e64.shapes(paths, dates, signal)


def test_reward_penalty_and_regular_progress():
    x = shape([[10, 9, 8, 7, 6], [6, 7, 8, 9, 10], [10, 7, 8, 7, 6], [7, 7, 7, 7, 7]])
    np.testing.assert_allclose(x["C"] + x["D"], x["B"])
    assert x["D"][0] == x["C"][1] == x["E"][1] == 0
    assert x["C"][0] == x["E"][0] > 0
    assert x["E"][2] == pytest.approx(x["C"][2] * 4 / 6)
    assert x["E"][3] == x["B"][3] == 0


@pytest.mark.parametrize("h", e64.WINDOWS)
def test_shape_signs_and_pivot(h):
    j = np.arange(h)
    pivot = h // 2
    steady = 60 - j
    faster = steady - np.maximum(0, j - pivot)
    reversal = 60 - 3 * j + 4 * np.maximum(0, j - pivot)
    x = shape([steady, faster, reversal])
    np.testing.assert_allclose(x["first"], [1, 1, 3])
    np.testing.assert_allclose(x["last"], [1, 2, -1])
    np.testing.assert_allclose(x["F"], [0, 1, 0])
    np.testing.assert_allclose(x["G"], [0, 0, -1])


def test_reversal_threshold_is_local_and_no_rebound_bonus():
    x = shape([[10, 9, 11], [10, 6, 9], [10, 9, 11], [8, 10, 3]], [1, 1, 2, 2])
    np.testing.assert_allclose(x["G"], [0, -1, -1, 0])
    assert x["F"][3] == 0


def test_missing_points_disable_shape_only():
    x = shape([[20, np.nan, 13, 12, 4], [10, np.nan, 4, 8, 9]])
    assert x["B"][0] > 0
    for key in "EFG":
        np.testing.assert_array_equal(x[key], [0, 0])


def test_cold_start_and_future_invariance():
    dates = pd.bdate_range("2026-01-02", periods=24)
    ranks = pd.DataFrame({"date": dates, "symbol": "X", "oracle_rank": np.arange(30, 6, -1)})
    eligible = ranks.assign(**{f"oracle{h}": (np.arange(24) >= h - 1).astype(float) for h in e64.WINDOWS})
    before = e64.trajectories(ranks.iloc[:21], eligible.iloc[:21])
    ranks.loc[21:, "oracle_rank"] = 100
    after = e64.trajectories(ranks, eligible.iloc[:21])
    pd.testing.assert_frame_equal(before, after)
    for h in e64.WINDOWS:
        assert before[f"E{h}"].iloc[: h - 1].eq(0).all()
        assert before[f"E{h}"].iloc[h - 1] == 1


def test_exact_grid():
    assert len(set(e64.ARMS)) == 25
    assert e64.CONTROLS == {"A": "A", "B5": "C"}
    assert set(e64.ARMS[1:]) == {f"{r}{h}" for r in "BCDEFG" for h in (3, 5, 10, 20)}
