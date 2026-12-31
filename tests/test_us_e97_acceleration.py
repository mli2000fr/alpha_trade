"""Tests of E97 timing and the live E96-C size calculation."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e97_replay import motion, proposals
from service.q051_paper import e96


def test_motion_excludes_open_and_requires_four_extra_marks():
    x = np.full((30, 5), 20000.0)
    x[9] = [22000, 18000, 20000, 20000, 20000]
    a = motion(x)
    assert a.available.iloc[[6, 7, 9, 13, 14, 23, 24]].tolist() == [0, 1, 2, 2, 3, 3, 4]
    assert a.accelerating.iloc[:10].sum() == 0
    assert a.accelerating.iat[10] == 2
    assert a.speed5.iat[10] == pytest.approx(0.10)
    assert a.accel5.iat[10] == pytest.approx(0.05)
    x[10:] = 100
    pd.testing.assert_frame_equal(a.iloc[:11], motion(x).iloc[:11])


def test_larger_but_decelerating():
    x = np.full((26, 5), 20000.0)
    x[17] = [21000, 19000, 20000, 20000, 20000]
    x[19] = [21400, 18600, 20000, 20000, 20000]
    a = motion(x)
    assert a.expands10.iat[20] and not a.faster10.iat[20]
    assert a.speed10.iat[20] > 0 and a.accel10.iat[20] < 0
    x[:, 1] = 20000
    assert not motion(x).expands10.iat[20]


def test_size_ladders_do_not_stack():
    s = pd.DataFrame(
        {
            "offset": 20,
            "bp": 8,
            "entry": range(5),
            "signal": range(-1, 4),
            "completed": range(24, 29),
            "expanding": [1, 2, 3, 4, 4],
            "accelerating": range(5),
            "spread": 0.1,
            "widening": [True] * 4 + [False],
            "collective": 0.01,
        }
    )
    r = proposals(s.assign(symbol="K", rank=1, A=0.2, C=[0.15] * 4 + [0.2]), s)
    for k, target in {
        "B": [0.18, 0.15, 0.1, 0.1, 0.1],
        "C": [0.2, 0.18, 0.15, 0.1, 0.1],
        "D": [0.18, 0.15, 0.1, 0.1, 0.2],
        "U": [0.2, 0.15, 0.15, 0.15, 0.15],
    }.items():
        np.testing.assert_allclose(r[k], target)
    assert r.A.tolist() == [0.15] * 4 + [0.2]
    with pytest.raises(ValueError):
        proposals(s.assign(symbol="K", rank=1, A=0.2, C=0.15), s.iloc[1:])


def test_live_recovery_then_dispersion():
    x = np.full((11, 5), 20000.0)
    x[-2] = 19500.0
    x[-1] = [21000.0, 17500.0, 19500.0, 19500.0, 19500.0]
    p = SimpleNamespace(cols={"K": 0}, close=np.array([100.0, 90, 90, 90, 95])[:, None], split=np.ones((5, 1)))
    sizes, state = e96.adjust(p, x, {"K": 0.16}, {"K": 0.2})
    assert state["ease"] and state["alert"] and state["restored"] == ["K"]
    assert sizes["K"] == pytest.approx(0.17 * 0.75)
    p.close[-1] = np.nan
    assert e96.adjust(p, x, {"K": 0.16}, {"K": 0.2})[0]["K"] == pytest.approx(0.12)
    assert e96.adjust(p, x[:10], {"K": 0.16}, {"K": 0.2})[0]["K"] == 0.16
