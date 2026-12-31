from datetime import date, timedelta

import numpy as np
import pytest

from service.q051_paper import e110_panel as panel
from service.q051_paper import e110_validation as validation


def test_stepdown_maxima_order_ties_and_correction():
    observed = np.array([2.0, 3.0, 2.0])
    samples = np.array([[4, 1, 0], [1, 0, 2], [0, 0, 0], [0, 1, 1]])
    # First compare 3 to all maxima, then 2 to the remaining two columns.
    assert validation._stepdown(observed, samples) == pytest.approx([0.6, 0.4, 0.6])
    samples[:, 1] = 4
    assert validation._stepdown(observed, samples) == pytest.approx([1, 1, 1])


def test_paired_blocks_repeatable_and_invariant_to_order():
    daily = np.random.default_rng(998).normal(0, 0.01, size=(120, 29))
    daily[:, 2] += 0.01
    daily[:, 3] = daily[:, 2]
    adjusted = validation._romano_wolf(daily)
    np.testing.assert_array_equal(adjusted, validation._romano_wolf(daily[:, ::-1])[::-1])
    assert adjusted[2] == adjusted[3] < 0.05
    assert adjusted[2] >= 0.0001
    with pytest.raises(ValueError):
        validation._romano_wolf(daily[:60])


def test_no_early_look_and_negative_returns_are_distinguished(monkeypatch):
    rows = []
    for i in range(121):
        books = {mode: {"nav": 5000 - 4 * i, "transactions": [], "fallback": []} for mode in panel.MEMBERS}
        books["E33"]["nav"] = 5000 - i
        books["E37"]["nav"] = 5000 - 5 * i
        rows.append(
            {
                "day": str(date(2027, 1, 1) + timedelta(days=i)),
                "index": i,
                "books": books,
                "remaining": 0,
            }
        )
    stats = validation.validation_report(rows, panel.MEMBERS)["results"]
    assert "non positif" in stats["E33"]["verdict"] and stats["E33"]["p_adjusted"] <= 0.05
    assert stats["E37"]["verdict"] == "Avantage non démontré"
    assert stats["E56"]["p_adjusted"] is None
    monkeypatch.setattr(validation, "_romano_wolf", lambda *_: pytest.fail("test anticipé"))
    assert validation.validation_report(rows[:61], panel.MEMBERS)["stage"] == "interim"
    with pytest.raises(ValueError):
        validation.validation_report(rows[:120], panel.MEMBERS)
    with pytest.raises(ValueError):
        validation.validation_report(rows, panel.MEMBERS[:-1])
