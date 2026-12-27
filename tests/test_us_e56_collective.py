"""Collective voting and historical checks. No external accounts."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e56_collective import DOC, check, factors, policies


def test_collective_requires_identical_nonempty_lists():
    dates = pd.bdate_range("2026-03-02", periods=20)
    days = [SimpleNamespace(signal=a, day=b.date()) for a, b in zip(dates[:-1], dates[1:], strict=True)]
    paths = [[{} for _ in range(19 - delay)] for delay in (0, 5, 10, 15)]
    for k, path in enumerate(paths):
        path[15 - 5 * k] = {"A": (0.12, 1)}
        path[16 - 5 * k] = {"A": (0.12, 1)}
        if k < 3:
            path[14 - 5 * k] = {"C": (0.14, 1)}
            path[17 - 5 * k] = {"A": (0.12, 1)}
    paths[0][16]["B"] = (0.12, 2)
    plans, records = policies(days, paths)
    assert records[14]["agreement"] is None and plans["split"][14] == pytest.approx({"C": 0.07})
    assert plans["strict"][15] == pytest.approx({"A": 0.12})
    assert plans["all4"][16] and not plans["strict"][16]
    assert records[16]["agreement"] == 5 / 8
    assert plans["broad"][16] == pytest.approx({"A": 0.06})
    assert plans["broad"][17] == pytest.approx({"A": 0.06})
    assert records[18]["agreement"] is None and not plans["strict"][18]


def test_empty_dates_occupy_one_slot_without_casting_votes():
    assert factors(None, [1, 1, 1])["strict"] == 0
    assert factors(0.75, [0.25, None, 0.5])["rising"] == 1
    assert factors(0.75, [0.75, 0.75])["rising"] == 0.5
    assert factors(0.75, [0.75, 0.75])["persistent"] == 1
    assert factors(0.75, [0.25, 0.25, None, None, None, None])["rising"] == 0.5
    assert factors(1, [1, 1, None, None, None, None])["persistent"] == 0.5


def test_controls_signal_chronology_and_strict_purchases():
    frame = pd.read_csv(DOC / "runs.csv")
    check(frame)
    assert len(frame) == 2322
    s = pd.read_csv(DOC / "signals.csv")
    assert s.signal.lt(s.date).all()
    assert s.agreement.isna().equals((s.names == 0) | (s.i < 15))
    assert s.strict.eq(1).equals((s.names > 0) & s.unanimous.eq(s.names))
    keys = ["arm", "date"]
    valid = s[s.period == "continuous"].set_index(keys)
    ref = s[s.period == "reference"].set_index(keys)
    pd.testing.assert_frame_equal(
        ref.drop(columns=["period", "last"]), valid.loc[ref.index].drop(columns=["period", "last"])
    )
    o = pd.read_csv(DOC / "orders.csv")
    entries = o[(o["mode"] == "strict") & (o.reason == "OPEN")].rename(columns={"day": "date"})
    merged = entries.merge(s, on=["arm", "period", "start", "date"], validate="m:1")
    assert len(entries) == len(merged) and merged.strict.eq(1).all()


def test_shifted_pilots_keep_identical_follower_dates():
    w = pd.read_csv(DOC / "warm.csv")
    shifted = pd.read_csv(DOC / "pilot_starts.csv")
    assert shifted.groupby(["arm", "mode"]).pilot_start.nunique().eq(25).all()
    assert shifted.start.eq("2026-06-18").all() and shifted["last"].eq("2026-10-16").all()
    first = shifted[shifted.pilot_start.eq("2026-01-05")].set_index(["arm", "mode"])
    expected = w[w.period.eq("fresh")].set_index(["arm", "mode"]).loc[first.index]
    np.testing.assert_allclose(first.end, expected.end, atol=1.0e-6, rtol=0)
    assert len(w) == 828
