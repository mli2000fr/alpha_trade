"""E94. Exclusive history, strict spread conditions, sizes and launch boundaries."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e94_replay import history, proposals, rates


def test_three_blocks_exclude_entry_and_handle_split():
    p = SimpleNamespace(
        cols={"X": 0},
        close=np.array([100, 90, 80, 40, 44, 40, 55, 1], float)[:, None],
        split=np.array([1, 1, 1, 2, 1, 1, 1, 5], float)[:, None],
    )
    assert history(p, 7, "X") == pytest.approx([-0.20, 0.10, 0.25])
    p.close[7] = np.nan
    p.split[7] = 0
    assert history(p, 7, "X") == pytest.approx([-0.20, 0.10, 0.25])
    p.close[3] = np.nan
    assert np.isnan(history(p, 7, "X")).all()
    assert np.isnan(history(p, 6, "X")).all()
    assert np.isnan(history(p, 7, "Y")).all()


@pytest.mark.parametrize(
    ("blocks", "expected"),
    [
        ([-3, -1, 1], [0, 1, 0.5]),
        ([-1, 1, 2], [1, 1, 1]),
        ([2, 1, 1], [1, 0, 1]),
        ([-2, -1, 0], [0, 0, 0]),
        ([2, 1, -1], [0, 0, 0]),
        ([-1, 0, 1], [0, 1, 0.5]),
        ([np.nan, 1, 2], [0, 0, 0]),
    ],
)
def test_strict_rules(blocks, expected):
    np.testing.assert_array_equal(rates([blocks])[0], expected)


def test_pilot_history_restarts_and_does_not_mix_fees():
    dates = pd.bdate_range("2026-03-02", periods=22)
    p = SimpleNamespace(cols={"X": 0, "SPY": 1}, dates=dates, close=np.full((22, 2), 100.0), split=np.ones((22, 2)))
    entry = dates[7:19].strftime("%Y-%m-%d")
    s = pd.DataFrame({"offset": 20, "bp": 8, "entry": entry, "prior": np.arange(100, 112)})
    s = pd.concat([s, s.assign(bp=18, prior=np.arange(100, 88, -1))], ignore_index=True)
    frozen = s.assign(
        symbol="X",
        signal=list(dates[6:18].strftime("%Y-%m-%d")) * 2,
        base=0.16,
        normal=0.20,
        A=0.17,
        B=0.16,
        C=0.16,
        D=0.16,
        ease=([False] * 10 + [True] * 2) * 2,
    )
    _, r = proposals(p, s, frozen)
    assert r.groupby("bp").head(6).pilot0.isna().all()
    np.testing.assert_allclose(r.groupby("bp").head(10)[list("BCDPQS")], 0.16)
    np.testing.assert_allclose(r[r.bp == 8].P, 0.16)
    np.testing.assert_allclose(r[r.bp == 18].P.tail(2), 0.17)
    np.testing.assert_allclose(r.B, 0.16)
