"""E102 path reconstruction, identity, matching and horizon regression tests."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e102_panel import PILOTS, classify, reconstruct
from scripts.research.us_e102_review import bootstrap, daily, nonoverlap, pair_rows, unique_rows


def test_single_vote_paths():
    a, b, c, d = map(set, ["a", "ab", "abc", "abcd"])
    assert classify([d, c, b, a])["path"] == "4-3-2-1"
    assert classify([d, c, b, a])["state"] == "drop_same"
    assert classify([d, c, b, a])["continuous"]
    assert classify([a] * 4)["unchanged"]
    assert classify([set(), set(), set(), a])["state"] == "new"
    assert classify([d, set(), set(), a])["state"] == "revived"
    with pytest.raises(ValueError):
        classify([a, a, a])
    with pytest.raises(ValueError):
        classify([a, a, a, b])


def test_count_does_not_imply_same_pilot():
    a, b, c = map(set, "abc")
    r = classify([a, b, a, b])
    assert not r["unchanged"] and r["state"] == "steady" and r["role"] == "return"
    assert classify([a, b, a | b, c])["role"] == "first"
    assert classify([c, b, a | b, c])["role"] == "return"
    assert classify([c, b, a | b, c])["state"] == "drop_switch"
    assert classify([a, b, b, b])["role"] == "same"


def test_session_clock_and_no_lookahead():
    calendar = pd.DataFrame(
        {
            "offset": [20] * 5 + [21] * 3,
            "entry": [1, 2, 3, 4, 5, 3, 4, 5],
            "signal": [0, 1, 2, 3, 4, 2, 3, 4],
            "completed": [0, 1, 2, 3, 4, 0, 1, 2],
            "widening": False,
        }
    )
    snap = calendar.merge(pd.DataFrame({"pilot": PILOTS}), how="cross")
    snap["proposed"] = np.where((snap.pilot == "R81") & (snap.entry >= 4), "X", "")
    result = reconstruct(calendar, snap)
    assert list(result.offset) == [20, 20] and list(result.path) == ["0-0-0-1", "0-0-1-1"]
    snap.loc[snap.entry == 5, "proposed"] = "Z"
    pd.testing.assert_frame_equal(reconstruct(calendar, snap), result.iloc[:1])
    with pytest.raises((AssertionError, ValueError)):
        reconstruct(calendar, snap.iloc[1:])
    with pytest.raises(ValueError):
        reconstruct(calendar[calendar.entry != 2], snap[snap.entry != 2])


def test_match_same_launch_and_neighbouring_rank_once():
    x = pd.DataFrame(
        {
            "entry": 1,
            "symbol": list("ABCABDA"),
            "offset": [20, 20, 20, 21, 21, 22, 23],
            "rank": [1, 2, 3, 3, 2, 2, 3],
            "before": [2, 2, 3, 2, 2, 2, 2],
            "ret": [0.1, 0.04, 0.05, 0.1, 0.04, 0.15, 0.1],
        }
    )
    a = x.symbol == "A"
    assert len(pair_rows(x, a, ~a)) == 2
    for links in [pair_rows(x, a, ~a, adjacent=True), pair_rows(x, a, ~a, equal_before=True)]:
        assert len(links) == 1 and links.symbol_ref.iloc[0] == "B"
        assert daily(links).iloc[0] == pytest.approx(0.06)


def test_balance_dates_and_titles():
    pairs = pd.DataFrame({"entry": [1, 1, 1, 2], "symbol": list("AABC"), "gap": [0.1, 0.2, 0.05, -0.2]})
    np.testing.assert_allclose(daily(pairs), [0.1, -0.2])
    assert np.isnan(bootstrap(daily(pairs), [1, 2])).all()


def test_deduplication_does_not_mix_membership_or_overlapping_titles():
    z = pd.DataFrame({"entry": [1, 1, 2, 3, 3, 6], "symbol": list("AAABBA"), "ret": 0.1})
    valid = unique_rows(z, pd.Series([True, False, True, True, True, True]))
    assert list(valid.ambiguous) == [True, False, False, False]
    assert list(nonoverlap(valid, {i: i for i in range(1, 7)}, 5).entry) == [1, 3, 6]
