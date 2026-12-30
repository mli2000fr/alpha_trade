"""E103 precision and counterfactual checks."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e103_replay import ID, proposals
from scripts.research.us_e103_sensitivity import aggregate, restore, targets


def fixture():
    x = pd.DataFrame(
        {
            "offset": 20,
            "bp": 8,
            "entry": [2, 2, 2, 2, 3],
            "signal": [1, 1, 1, 1, 2],
            "completed": [10, 10, 10, 10, 11],
            "symbol": list("ABCDA"),
            "rank": [1, 2, 3, 4, 1],
            "widening": [True] * 4 + [False],
            "votes": [1, 1, 1, 3, 1],
            "v1": [2, 2, 1, 4, 2],
            "normal": 0.2,
            "A": [0.1, 0.1, 0.1, 0.15, 0.2],
            "spread": 0.1,
            "collective": 0.01,
        }
    )
    paths = x.loc[x.votes == 1, ID].assign(
        state=["drop_same", "drop_switch", "repeat", "drop_same"],
        pilot="R81",
        before=[2, 2, 1, 2],
        pilots1=["R81 R82", "R82 R83", "R81", "R81 R84"],
    )
    return x, paths


def test_only_persistent_alert_moves():
    x, paths = fixture()
    out = proposals(x, paths)
    np.testing.assert_array_equal(out.boost, [True, False, False, False, False])
    np.testing.assert_allclose(out.B, [0.15, 0.1, 0.1, 0.15, 0.2])
    np.testing.assert_allclose(out.C, [0.20, 0.1, 0.1, 0.15, 0.2])
    pd.testing.assert_series_equal(out.A, x.A)
    assert list(out.symbol) == list(x.symbol)


def test_fee_clock_and_identity_are_separate():
    x, paths = fixture()
    second = x.assign(bp=18, widening=False, A=0.2)
    both = proposals(pd.concat([x, second]), paths)
    assert both.boost.sum() == 1 and not both[both.bp == 18].boost.any()
    changed = paths.assign(widening=False, qty=0, ret=-1)
    pd.testing.assert_frame_equal(proposals(x, paths), proposals(x, changed))


def test_reject_invalid_signal():
    x, paths = fixture()
    for bad in [paths.iloc[1:], paths.assign(pilot="R85"), paths.assign(before=4), paths.assign(state="drop_same")]:
        with pytest.raises(ValueError):
            proposals(x, bad)
    for bad in [x.assign(completed=9), x.assign(signal=x.entry), x.assign(A=0.2), x.assign(normal=0), x.assign(rank=1)]:
        with pytest.raises(ValueError):
            proposals(bad, paths)


def test_restore_one_title_even_with_two_signals_on_same_date():
    x, paths = fixture()
    paths.loc[1, ["state", "pilot"]] = ["drop_same", "R82"]
    r = proposals(x, paths)
    plans, overrides = targets(
        [SimpleNamespace(day=2), SimpleNamespace(day=3)], r.assign(entry=r.entry.astype(str)), "C"
    )
    assert len(overrides) == 2
    new = restore(plans, (0, "A"), overrides[0, "A"])
    assert list(new[0]) == list("ABCD") and new[0]["A"] == 0.1 and new[0]["B"] == 0.2
    assert plans[0]["A"] == 0.2 and new[1] == plans[1]


def test_omission_changes_all_affected_launches_together():
    frame = pd.DataFrame(
        {
            "offset": [1, 1, 2, 2, 3, 3],
            "arm": list("ABABAB"),
            "bp": 8,
            "sessions": 40,
            "end": [100, 102, 100, 103, 100, 99],
        }
    )
    omissions = pd.DataFrame(
        {
            "offset": [1, 2],
            "bp": 8,
            "arm": "B",
            "sessions": 40,
            "entry": "day",
            "symbol": "X",
            "restored_gap": [0.0, 1.0],
            "effect": [2.0, 2.0],
        }
    )
    row = aggregate(omissions, frame).iloc[0]
    assert (row.wins, row.ties, row.losses) == (1, 1, 1)
    assert row.effect == pytest.approx(4 / 3) and row["mean"] == 0
