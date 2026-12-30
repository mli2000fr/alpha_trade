"""E87. Isolate ranking, sizing, common support and timing."""

import numpy as np
import pytest

from scripts.research import us_e87_replay as r

W = np.full(5, 0.2)


def test_separate_price_independent_channels():
    proposals = [{"HIGH": 0.2}, {"LOW": 0.18}, {}, {}, {}]
    x = r.requests(proposals, W, np.array([1.0, 0, 0, 0, 0]))
    assert list(x["A"]) == list(x["B"]) == list(x["U"]) == ["HIGH", "LOW"]
    assert list(x["C"]) == list(x["D"]) == ["LOW", "HIGH"]
    assert x["C"] == x["A"]
    assert x["B"] == pytest.approx({"HIGH": 0.15, "LOW": 0.18})
    assert x["D"] == pytest.approx({"HIGH": 0.175, "LOW": 0.18})
    assert sum(x["U"].values()) == pytest.approx(sum(x["B"].values()))


def test_repeated_symbol_only_reduces_the_penalized_contribution():
    x = r.requests(
        [{"X": 0.2}, {"X": 0.1}, {}, {}, {}], np.array([0.3, 0.1, 0.2, 0.2, 0.2]), np.array([1.0, 0, 0, 0, 0])
    )
    assert x["A"]["X"] == pytest.approx(0.175)
    assert x["B"]["X"] == pytest.approx((0.3 * 0.15 + 0.1 * 0.1) / 0.4)
    assert x["D"]["X"] == pytest.approx((0.3 * 0.175 + 0.1 * 0.1) / 0.4)
    assert x["C"] == x["A"]


def test_no_penalty_and_empty_slates():
    for proposals in [[{}] * 5, [dict.fromkeys("FEDCB", 0.1), {"A": 0.1}, {}, {}, {}]]:
        x = r.requests(proposals, W, np.zeros(5))
        for v in x.values():
            assert list(v.items()) == list(x["A"].items())
            assert len(v) <= 5
    with pytest.raises(ValueError):
        r.requests([{}] * 5, W, np.full(5, np.nan))


def test_priority_can_change_the_fifth_candidate_without_resizing_it():
    x = r.requests([{"X": 0.2}, dict.fromkeys("ABCDE", 0.19), {}, {}, {}], W, np.array([1.0, 0, 0, 0, 0]))
    assert "X" in x["B"] and "X" not in x["C"]
    assert x["C"]["E"] == pytest.approx(0.19)


def test_degradation_uses_only_completed_sessions_of_proposal_group():
    nav = np.full((17, 5), 20000.0)
    nav[:, 0] -= np.arange(1, 18) * 100
    levels = r.prev.signals(nav)["D"]
    np.testing.assert_array_equal(levels[:10], 0)
    np.testing.assert_array_equal(levels[10:14, 0], [0.25, 0.5, 0.75, 1])
    nav[10:, 0] = 30000
    np.testing.assert_array_equal(r.prev.signals(nav)["D"][:11], levels[:11])
