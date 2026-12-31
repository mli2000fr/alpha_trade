"""E90 clock, early signals and independent forward windows."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e90_episodes import episode_table
from scripts.research.us_e90_phases import phases
from scripts.research.us_e90_replay import slowdown


def after(*levels):
    # Include the following opening. Each level is a percentage of initial capital.
    path = np.array([100.0] * 10 + list(levels) + [100.0]) * 200
    return slowdown(np.repeat(path[:, None], 5, axis=1)).iloc[11:]


def test_ladder_continues_only_while_weak():
    s = after(96, 94, 94.1, 94.2, 94.3, 94.4, 94.5)
    assert s.C.tolist() == [0, 0.25, 0.5, 0.75, 1, 1, 0]
    assert s.B.tolist() == [0, 0, 0.5, 0, 0, 0, 0]
    assert not s.weak.iloc[-1]


def test_first_rise_control_and_resets():
    s = after(99, 95, 96, 96)
    assert s.U.iloc[2] == 0.5
    assert not s.B.any() and not s.C.any()
    assert after(95, 94, 94, 94.1).C.tolist() == [0, 0.25, 0, 0]
    assert after(95, 94, 94.1, 93).C.tolist() == [0, 0.25, 0.5, 0]


def test_exploratory_split_is_exhaustive_and_exclusive():
    s = phases(np.random.default_rng(128).uniform(19000, 21000, (500, 5)))
    for arm, metric in [("C", "ret1"), ("D", "recent2")]:
        early = s[arm + "_early"]
        rebound = s[arm + "_rebound"]
        assert early.sum() > 0 and rebound.sum() > 0
        np.testing.assert_array_equal(early + rebound, s[arm])
        assert (s.loc[early > 0, metric] < 0).all()
        assert (s.loc[rebound > 0, metric] >= 0).all()


def test_two_blocks_are_compounded_and_bounded():
    assert after(97, 96, 95, 96 * 0.97).D.iloc[-1] == pytest.approx(0.25)
    assert after(97, 96, 95, 97).D.iloc[-1] == 1
    assert after(97, 96, 95, 90).D.iloc[-1] == 0
    assert after(100, 100, 95, 96).D.iloc[-1] == 0
    assert after(98, 97, 99, 101).D.iloc[-1] == 0


def test_no_lookahead_and_no_early_recovery():
    panel = np.random.default_rng(42).uniform(19000, 21000, (52, 5))
    s = slowdown(panel)
    np.testing.assert_array_equal(s.iloc[:10][list("BCDU")], 0)
    np.testing.assert_array_equal(s.loc[~s.weak, list("BCDU")], 0)
    panel[23:] *= 0.5
    pd.testing.assert_frame_equal(s.iloc[:24], slowdown(panel[:24]))
    with pytest.raises(ValueError):
        slowdown(panel[:, :4])


def test_skip_overlapping_first_signals_and_incomplete_end():
    s = pd.DataFrame(
        {
            "entry": range(12),
            "weak": [True, True, False, True, False, True, True, False, True, False, False, False],
            "forward5": [-0.1] * 8 + [np.nan] * 4,
            "B": 1.0,
            "C": 0.0,
            "D": 1.0,
            "U": 1.0,
        }
    )
    x = episode_table(s)
    assert x[x.arm == "B"].kept.tolist() == [True, False, True, False]
    assert x[x.arm == "C"].forward5.isna().all()
    assert x[x.arm == "A"].days.tolist() == [2, 1, 2, 1]
