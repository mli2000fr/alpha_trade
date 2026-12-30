"""E84. Warm pilots cannot transfer positions, time or profits to the evaluated account."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e84_replay as r
from scripts.research import us_e84_review as review


def test_available_history_and_common_horizon():
    assert len(r.COMMON) == 39
    assert min(r.COMMON) == 120 and max(r.COMMON) + 40 == 198
    assert r.horizon(120) == 78
    assert r.horizon(114) == 84
    with pytest.raises(ValueError):
        r.reset_pilots({}, 114, 120)
    with pytest.raises(ValueError):
        r.horizon(159)


def test_conversion_honours_the_last_cuk_close_and_rejects_new_candidates():
    dates = pd.bdate_range("2026-05-06", "2026-05-19")
    values = np.tile([27.0, 26.0], (len(dates), 1))
    p = SimpleNamespace(
        dates=dates,
        cols={"CCL": 0, "CUK": 1},
        open=values.copy(),
        low=values.copy(),
        close=values.copy(),
        split=np.ones_like(values),
        ret=np.zeros_like(values),
    )
    m = SimpleNamespace(
        prices=p,
        quality={(str(t.date()), "CCL"): "FULL" for t in dates},
        div={t.date(): [] for t in dates},
        t={str(t.date()): {"CCL": object()} for t in dates},
    )
    r.continue_cuk(m, {"R81": [SimpleNamespace(i=0, lookup={"CUK": 1})]})
    assert "CUK" not in m.t["2026-05-06"]
    assert p.ret[1, 1] == pytest.approx(27 / 26 - 1)
    assert m.t["2026-05-07"]["CUK"] is m.t["2026-05-07"]["CCL"]
    with pytest.raises(ValueError):
        r.continue_cuk(m, {"R81": [SimpleNamespace(i=1, lookup={"CUK": 1})]})


def test_pilot_slice_has_exactly_the_trailing_history(monkeypatch):
    raw = {arm: list(range(198)) for arm in r.e.SOLO}
    monkeypatch.setattr(r.e.e62.replay, "reset", lambda days: days)
    monkeypatch.setattr(r.e.engine, "proposals", lambda x: x.copy())
    for warm in r.WARM.values():
        paths, plans = r.reset_pilots(raw, 121, warm)
        assert paths == plans
        assert paths[0] == list(range(121 - warm, 161))
        assert paths[0][warm:] == list(range(121, 161))


def test_investor_restarts_with_cold_clock_and_no_warm_targets(monkeypatch):
    raw = {arm: list(range(198)) for arm in (*r.e.SOLO, *r.e.REF.values())}

    def reset(days):
        return [SimpleNamespace(day=day, j=j) for j, day in enumerate(days)]

    monkeypatch.setattr(r.e.e62.replay, "reset", reset)
    monkeypatch.setattr(r.e.engine, "proposals", lambda days: [{str(x.day): 0.15} for x in days])
    monkeypatch.setattr(r.e, "merged", lambda days: days[0])

    def fake_prepare(paths, guides, start, arm, bp, storage):
        return guides[0][r.WARM[arm] :], np.full((40, 5), 0.2)

    monkeypatch.setattr(r, "prepare", fake_prepare)

    def capture(days, targets, arm, bp, period, start, storage):
        assert [x.j for x in days] == list(range(40))
        assert [x.day for x in days] == list(range(121, 161))
        assert [list(t) for t in targets] == [[str(x)] for x in range(121, 161)]
        storage["accounts"].append((arm, bp))

    monkeypatch.setattr(r.e.engine, "simulate", capture)
    accounts = r.simulate(121, raw)["accounts"]
    assert len(set(accounts)) == 18


def test_dates_must_match():
    source = pd.DataFrame(
        {
            "offset": [120, 120],
            "arm": ["A", "D"],
            "start": ["x", "x"],
            "last": ["d", "e"],
            "sessions": [40, 40],
            "end": [2, 1],
        }
    )
    with pytest.raises(ValueError):
        review.paired(source, [120], 40)
    source["last"] = "e"
    tab = review.paired(source, [120], 40)
    assert review.gaps(tab.D, tab.A)["losses"] == 1


def test_ties_and_gate():
    a = pd.Series([1] * 20 + [0] * 19)
    b = a * 0
    margin = review.gaps(a, b)
    assert margin["wins"] == 20 and margin["ties"] == 19
    assert review.gate(1, margin, 1, 0.01, 8, 1)
    assert review.gate(1, margin, 1, 0.01)
    assert not review.gate(1, margin, 1, 0.0101)
    assert not review.gate(1, margin, 1, 0.01, 7, 1)
    assert not review.gate(0, margin, 1, 0.01)
    assert not review.gate(1, review.gaps(b, b), 1, 0)
