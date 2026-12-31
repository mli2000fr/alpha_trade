from types import SimpleNamespace

import numpy as np
import pytest

from scripts.research.us_e116_b5 import measure, signal


def test_measure_cross_pairs_ignore_self_and_next_open():
    x = np.linspace(-0.01, 0.01, 65)
    a = np.column_stack([x, -x, x])
    p = SimpleNamespace(cols={"A": 0, "B": 1, "C": 2}, ret=a, split=np.ones_like(a))
    assert measure(p, 60, ["A"], ["A"]) is None
    assert measure(p, 60, ["A"]) is None
    assert measure(p, 60, ["A"], ["B", "C"]) == pytest.approx(0.0)
    assert measure(p, 60, ["A", "B", "C"]) == pytest.approx(-1 / 3)
    a[60:] = np.nan
    assert measure(p, 60, ["A"], ["B"]) == pytest.approx(-1)
    a[:16, 0] = np.nan
    assert measure(p, 60, ["A"], ["B"]) is None


def test_missing_sessions_and_equal_correlation():
    assert signal([1.0] * 24) == (None, 1.0)
    assert signal([1.0] * 20 + [0.0, 0.0, None, None, None]) == (None, 1.0)
    assert signal([1.0] * 11 + [None] * 9 + [0.0] * 5) == (None, 1.0)
    assert signal([1.0] * 12 + [None] * 8 + [0.0, 0.0, 0.0, None, None]) == (-1.0, 0.5)
    assert signal([0.5] * 25) == (0.0, 0.5)
    assert signal([0.5] * 20 + [0.75] * 5) == (0.25, 1.0)
