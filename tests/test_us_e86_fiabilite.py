"""E86. Timing, confirmation, symmetric restoration and evaluation rules."""

import numpy as np
import pytest

from scripts.research import us_e86_replay as r
from scripts.research import us_e86_review as review


def test_history_stops_at_signal_close():
    nav = 20000 * np.cumprod(1 + np.random.default_rng(42).normal(0, 0.01, (100, 5)), axis=0)
    changed = nav.copy()
    changed[61:, 0] *= 2
    initial = r.signals(nav)
    revised = r.signals(changed)
    independent = review.independent(nav)
    for a in initial:
        np.testing.assert_array_equal(initial[a], independent[a])
        np.testing.assert_array_equal(initial[a][:62], revised[a][:62])
        np.testing.assert_array_equal(initial[a][:62], r.signals(nav[:62])[a])


def test_confirmation_uses_complete_horizons_only():
    nav = np.full((65, 5), 20000.0)
    nav[:, 0] = np.r_[np.linspace(20500, 28000, 30), np.linspace(27500, 22500, 35)]
    data = r.signals(nav)
    np.testing.assert_array_equal(data["C"][:60], data["C20"][:60])
    assert data["C"][59, 0] == 1
    assert data["C20"][60, 0] == 1
    assert data["C"][60, 0] == 0
    assert data["B"][60, 0] == 1


def test_slow_ramp_restore_and_neutral_ties():
    nav = np.full((40, 5), 20000.0)
    nav[:, 0] = np.r_[np.arange(19900, 18400, -100), np.arange(18500, 21000, 100)]
    data = r.signals(nav)
    np.testing.assert_array_equal(data["B"][:10], 0)
    np.testing.assert_array_equal(data["C"][:20], 0)
    np.testing.assert_array_equal(data["D"][10:14, 0], [0.25, 0.5, 0.75, 1.0])
    assert data["D"][-1, 0] == 0
    assert set(np.diff(data["D"][:, 0])) == {-0.25, 0, 0.25}
    np.testing.assert_array_equal(data["D"][:, 1:], 0)


def test_weight_conservation_and_saturation():
    base = np.full(5, 0.2)
    np.testing.assert_allclose(
        r.redistribute(base, np.array([1.0, 0, 0, 0, 0])), [0.15, 0.2125, 0.2125, 0.2125, 0.2125]
    )
    np.testing.assert_allclose(r.redistribute(base, np.ones(5)), base)
    np.testing.assert_allclose(r.redistribute(base, np.array([1, 1, 1, 1, 0])), [0.175, 0.175, 0.175, 0.175, 0.3])
    with pytest.raises(ValueError):
        r.redistribute(base, np.full(5, 2.0))


def test_gate_requires_risk_and_portfolio_outcome():
    assert review.gate(70, 1, 0, 0, 0.01, 2, 8)
    assert not review.gate(70, 1, 0, 0, 0, 2, 8)
    assert not review.gate(70, 1, 0, 0, 0.01, 2, 7)
    assert not review.gate(70, 1, 0, -1, 0.01, 2, 10)
    assert not review.gate(69, 1, 0, 0, 0.01, 2, 10)
