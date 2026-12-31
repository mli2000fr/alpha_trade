"""Positive proposer counts, rank invariance and day-level budget control."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e98_replay import DAY, SLATE, proposals
from scripts.research.us_e98_review import attribution
from scripts.research.us_e98_votes import PILOTS, aggregate


def fixture():
    x = pd.DataFrame(
        {
            "offset": 20,
            "entry": "2026-03-04",
            "signal": "2026-03-03",
            "bp": 8,
            "rank": range(1, 6),
            "symbol": list("XYABC"),
            "widening": True,
            "completed": 20,
            "spread": 0.1,
            "collective": 0.0,
            "R": [0.2, 0.12, 0.1, 0.09, 0.07],
        }
    )
    x["A"] = 0.75 * x.R
    rows = [
        (20, x.entry.iat[0], x.signal.iat[0], symbol, pilot, 0.2 / (i + 1))
        for i, symbol in enumerate(x.symbol)
        for pilot in PILOTS[: i + 1]
    ]
    return x, rows


def test_support_ignores_weights_and_is_not_a_rank():
    x, rows = fixture()
    v = aggregate(rows)
    r = proposals(x, v)
    pd.testing.assert_frame_equal(r[SLATE], x[SLATE])
    assert r.votes.tolist() == [1, 2, 3, 4, 5]
    np.testing.assert_allclose(r.B / r.R, [0.5, 0.5, 0.75, 1, 1])
    np.testing.assert_allclose(r.C / r.R, [0.75, 0.75, 0.75, 1, 1])
    np.testing.assert_allclose(r.D / r.R, [0.5, 0.5, 0.75, 0.75, 0.75])
    np.testing.assert_allclose(r.B, r.C + r.D - r.A)


def test_control_is_paired_by_fee_and_no_change_without_alert():
    x, rows = fixture()
    other = x.assign(bp=18, R=x.R[::-1].values, A=x.A[::-1].values)
    quiet = x.assign(bp=30, widening=False, A=x.R)
    r = proposals(pd.concat([x, other, quiet], ignore_index=True), aggregate(rows))
    sums = r.groupby(DAY)[["B", "U"]].sum()
    np.testing.assert_allclose(sums.B, sums.U)
    for _, g in r.groupby(DAY):
        assert np.ptp(g.U / g.R) < 1.0e-12
    z = r[r.bp == 30]
    for arm in "ABCDU":
        np.testing.assert_array_equal(z[arm], z.R)


def test_invalid_and_missing_votes_fail_closed():
    x, rows = fixture()
    with pytest.raises(ValueError):
        aggregate(rows + [rows[0]])
    for bad in [0, -1, np.nan, np.inf]:
        with pytest.raises(ValueError):
            aggregate([(*rows[0][:-1], bad)])
    with pytest.raises(ValueError):
        proposals(x, aggregate(rows[1:]))
    with pytest.raises(ValueError):
        aggregate([(20, "2026-03-03", "2026-03-03", "X", "R81", 0.1)])


def test_open_and_unfilled_are_not_realized_losses():
    x, rows = fixture()
    r = proposals(x, aggregate(rows))
    orders = pd.DataFrame(
        {
            "bp": 8,
            "offset": 20,
            "arm": "B",
            "symbol": ["X", "X", "Y"],
            "day": ["2026-03-04", "2026-03-08", "2026-03-04"],
            "entry": [None, "2026-03-04", None],
            "qty": [15, 15, 12],
            "price": [15, 14, 12],
            "reason": ["OPEN", "STOP", "OPEN"],
            "pnl": [np.nan, -15.0, np.nan],
        }
    )
    panel, stats = attribution(r, orders)
    b = stats[stats.arm == "B"]
    assert (b.requests.sum(), b.bought.sum(), b.closed.sum(), b.net.sum()) == (5, 2, 1, -15.0)
    assert panel.query("arm=='B' and symbol=='Y'").pnl.isna().all()
