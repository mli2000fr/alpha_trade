"""E57. Shared votes, no unexplained changes to the E56 reference."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e57_inputs import DOC
from scripts.research.us_e57_pilots import MODES, check, combine, diversity, plans_at, schedules


def test_schedules():
    runs = schedules()
    assert len(set(runs.values())) == 10
    for name, offsets in runs.items():
        assert tuple(sorted(set(offsets))) == offsets and min(offsets) == 0
        if name.startswith("span"):
            assert max(offsets) == 19
        if name.startswith("nested"):
            assert set(runs["original4"]) <= set(offsets)
    assert runs["span20"] == tuple(range(20))


@pytest.mark.parametrize("n", [4, 8, 12, 20])
def test_threshold_and_ramp(n):
    k = n * 3 // 4
    a = {"A": (0.12, 1)}
    assert combine([a] * (k - 1), n)[0] == {}
    assert combine([a] * k, n)[0] == pytest.approx({"A": 0.06})
    assert combine([a] * k, n)[2] is None
    target, prop, agreement = combine([a] * k + [{}] * (n - k), n)
    assert target == pytest.approx({"A": 0.06}) and prop == pytest.approx({"A": 0.09})
    assert agreement == 0.75 and combine([{}] * n, n)[2] is None
    assert combine([a] * n, n)[0] == pytest.approx({"A": 0.12})
    assert combine([a] * n, n)[2] == 1
    assert combine([a] * (n - 1) + [dict(a, B=(0.12, 2))], n)[2] < 1


def test_global_agreement_excludes_empty_pairs():
    a = {"A": (0.12, 1), "B": (0.2, 2)}
    b = {"B": (0.15, 1), "A": (0.1, 2)}
    assert diversity([a, b, {}, {}]) == {"distinct": 1, "active": 2, "matching": 1, "pairs": 5}
    assert diversity([{}] * 12)["pairs"] == 0


def test_prefix_and_offset():
    schedule = schedules()["daily4"]
    paths = {i: [{"A": (0.12, 1)}] * 30 for i in range(5, 9)}
    plans, records = plans_at(paths, 5, 30, schedule, True)
    assert plans["strict"][:3] == [{}, {}, {}] and plans["strict"][3] == pytest.approx({"A": 0.12})
    assert records[0]["i"] == 24
    paths[8][13] = {"B": (0.12, 1)}
    changed, _ = plans_at(paths, 5, 30, schedule)
    for mode in MODES:
        assert changed[mode][:16] == plans[mode][:16]
    assert not changed["strict"][16]


def test_results_and_controls():
    r = pd.read_csv(DOC / "runs.csv")
    assert len(r) == 18480
    assert not r.duplicated(["arm", "period", "mode", "bp", "start", "pilot_start", "schedule"]).any()
    assert r.groupby(["arm", "period", "mode", "bp", "start", "pilot_start"]).schedule.nunique().eq(10).all()
    for arm, frame in r.groupby("arm"):
        check(frame, arm)
    assert r.dd.le(0).all() and r.exposure.between(0, 1.01).all()
    flat = r[r.buys.eq(0)]
    np.testing.assert_allclose(flat.end, 100000)
    assert flat.dd.eq(0).all() and flat.exposure.eq(0).all()
    daily = pd.read_csv(DOC / "diversity.csv")
    assert daily.groupby(["arm", "schedule"]).size().eq(179).all()
    assert daily.distinct.le(daily.active).all() and daily.active.le(daily.pilots).all()
    assert daily.matching.le(daily.pairs).all() and daily.agreement.isna().equals(daily.active.eq(0))
    assert daily.agreement.eq(1).equals(daily.active.eq(daily.pilots) & daily.distinct.eq(1))
