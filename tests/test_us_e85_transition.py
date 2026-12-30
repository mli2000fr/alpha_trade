"""E85. Endpoints, causal transfer and strictly paired outcomes."""

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e85_replay as r
from scripts.research import us_e85_review as review


def panels():
    return np.tile([0.3, 0.25, 0.2, 0.15, 0.1], (40, 1)), np.tile([0.15, 0.2, 0.2, 0.25, 0.2], (40, 1))


@pytest.mark.parametrize("duration", [5, 10, 20])
def test_linear_path_and_exact_handover(duration):
    a, t = panels()
    u, v = r.mix(a, t, duration)
    np.testing.assert_array_equal(v[0], a[0])
    np.testing.assert_array_equal(v[duration:], t[duration:])
    assert u[0] == 0 and u[duration] == 1
    np.testing.assert_allclose(v[1], a[1] + (t[1] - a[1]) / duration)
    np.testing.assert_allclose(v.sum(axis=1), 1)
    t[duration - 1 :] = t[duration - 1 :, ::-1]
    a[duration - 1 :] = a[duration - 1 :, ::-1]
    np.testing.assert_array_equal(r.mix(a, t, duration)[1][: duration - 1], v[: duration - 1])


def test_live_prepared_voices_and_cold_control():
    a, t = panels()
    a[7] = a[7, ::-1]
    np.testing.assert_array_equal(r.mix(a, t, None)[1], a)
    np.testing.assert_array_equal(r.mix(a, t, 0)[1], t)
    with pytest.raises(ValueError):
        r.mix(a[1:], t, 5)
    with pytest.raises(ValueError):
        r.mix(a, t, 15)
    a[0, 0] = np.nan
    with pytest.raises(ValueError):
        r.mix(a, t, None)


def test_same_first_choices_then_new_rank():
    a, t = panels()
    p = [{"X": 0.2}, {}, {}, {}, {"Y": 0.2}]
    for n in (5, 10, 20):
        _, v = r.mix(a, t, n)
        assert list(r.e.combine(p, v[0])) == ["X", "Y"]
        assert list(r.e.combine(p, v[n])) == ["Y", "X"]


def test_launch_calendar():
    assert len(r.STARTS) == 139
    assert [r.horizon(i) for i in r.LONG] == [178, 84, 78]
    assert set(review.CALENDARS["additional"]).isdisjoint(r.r.LAUNCHES)
    assert len(review.CALENDARS["additional"]) == 90
    assert review.CALENDARS["disjoint"] == (20, 60, 100, 140)
    for i in (19, 159):
        with pytest.raises(ValueError):
            r.horizon(i)


def test_ties_do_not_qualify_and_dates_must_match():
    valid = {"wins": 70, "median_gap": 1.0}
    assert review.eligible(valid, 46, 1, [1, -1, 1], 0.01)
    assert not review.eligible(valid, 45, 1, [1, 1, 1], 0)
    assert not review.eligible(valid, 46, 1, [0, 1, 1], 0)
    assert not review.eligible(valid, 46, 1, [1, 0, 0], 0)
    assert not review.eligible({"wins": 69, "median_gap": 0}, 46, 1, [1, 1, 1], 0)
    frame = pd.DataFrame(
        {
            "offset": [20, 20],
            "sessions": [40, 40],
            "start": ["x", "x"],
            "last": ["a", "b"],
            "end": [100.0, 100.0],
            "arm": ["A", "B"],
        }
    )
    with pytest.raises(ValueError):
        review.paired(frame, [20], 40)
    frame["last"] = "b"
    panel = review.paired(frame, [20], 40)
    assert review.base.gaps(panel.B, panel.A)["ties"] == 1
