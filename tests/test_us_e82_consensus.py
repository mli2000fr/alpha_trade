from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e82_replay import documented_move, runner, verified_zd
from scripts.research.us_e82_review import compare
from scripts.research.us_e82_selection import SOLO, choose, consensus


def sample(n=25):
    z = pd.MultiIndex.from_product([range(n), list("abcde")], names=["t", "symbol"]).to_frame(index=False)
    z["trade_date"] = z.t
    z["oracle_rank"] = z.groupby("t").cumcount() + 1
    for col in SOLO:
        z[col] = 0.5
    return z


def test_probability_median_and_votes():
    z = sample(1)
    z.loc[z.symbol.eq("b"), list(SOLO)] = [0.99, 0.98, 0.30, 0.40, 0.50]
    x = consensus(z.sample(frac=1, random_state=5)).set_index("symbol")
    assert x.loc["b", "C"] == 0.50
    assert x.loc["b", "B"] == pytest.approx(0.634)
    assert x.loc["a", "votes"] == 3 and x.loc["b", "votes"] == 2
    assert x.votes.sum() == 5
    # Three votes and a tied mean rank of 2.5/5 versus two votes and the top rank.
    assert x.loc["a", "D"] == pytest.approx((3 / 5 + 2.5 / 5) / 2)
    assert x.loc["b", "D"] == pytest.approx((2 / 5 + 1) / 2)
    np.testing.assert_array_equal(x.D, x.E)


def test_no_lookahead_and_full_windows():
    z = sample()
    z.loc[z.t.ge(19) & z.symbol.eq("b"), list(SOLO)] = 0.9
    x = consensus(z)
    y = x[x.symbol.eq("b")].set_index("t")
    assert np.isnan(y.loc[19, "past20"])
    assert y.loc[19, "trend"] == pytest.approx(2 / 3)
    assert y.loc[20, "past5"] == pytest.approx(0.2)
    assert y.loc[20, "past10"] == pytest.approx(0.1)
    assert y.loc[20, "past20"] == pytest.approx(0.05)
    assert y.loc[20, "E"] == pytest.approx(y.loc[20, "D"] + (0.8 + 0.9 + 0.95) / 12)
    z.loc[z.t.gt(20), list(SOLO)] = 0.1
    pd.testing.assert_frame_equal(x[x.t <= 20], consensus(z[z.t <= 20]))


def test_missing_sessions_are_not_negative_votes():
    z = sample()
    a = z.symbol.eq("a")
    z = z[~(a & z.t.isin([15, 16, 17]))]
    x = consensus(z)
    row = x[(x.t == 20) & x.symbol.eq("a")].iloc[0]
    assert np.isnan(row.past5)
    assert row.past10 == 1 and row.trend == 0


@pytest.mark.parametrize("bad", [np.nan, -0.1, 1.1])
def test_bad_input_rejected(bad):
    z = sample()
    z.loc[0, "R82"] = bad
    with pytest.raises(ValueError):
        consensus(z)


def test_original_controls_and_quota():
    x = consensus(sample(1))
    x["A"] = x.B
    x["F"] = x.B
    ref = pd.DataFrame({"trade_date": 0, "arm": ["A", "B", "E"], "symbol": ["c", "a", "a"], "priority": 1})
    s = choose(x, ref)
    assert s.arm.nunique() == len(s) == 11
    assert s.set_index("arm").symbol["F"] == "c"


def test_both_controls_and_both_tariffs_required():
    rows = []
    for arm, end in zip("ABCDEF", [100, 120, 110, 125, 105, 115], strict=True):
        for bp in (8, 18):
            for i, period in enumerate(["continuous", "fresh", "fork", "omit"] + ["window"] * 15):
                value = 90 if (arm, bp, period) == ("D", 18, "fork") else end
                rows.append([arm, bp, period, i, 100, value, -0.1, value / 100 - 1])
    accounts = pd.DataFrame(rows, columns=["arm", "bp", "period", "offset", "initial", "end", "dd", "ret"])
    _, summary = compare(accounts)
    assert set(summary[summary.eligible].arm) == {"B"}
    assert summary[summary.arm.eq("C")].both_A.all()
    assert not summary[summary.arm.eq("C")].both_F.any()


def test_held_zd_keeps_market_return_and_other_moves_blocked(monkeypatch):
    dates = pd.bdate_range(end="2026-03-03", periods=60)
    x = SimpleNamespace(
        dates=dates,
        cols={"ZD": 0, "Q": 1},
        split=np.ones((60, 2)),
        ret=np.zeros((60, 2)),
        close=np.ones((60, 2)),
        open=np.ones((60, 2)),
    )
    x.close[-2:, 0] = [28.01, 41.48]
    x.open[-1, 0] = 44.76
    change = 41.48 / 28.01 - 1
    x.ret[-1, 0] = change
    pilot = runner.engine.e62.replay.base.pilot
    original = pilot.forecast
    series = []

    def collect(names, ev, returns, weights):
        series.append(returns["ZD"][-1])
        return []

    monkeypatch.setattr(pilot, "priority", collect)
    book = SimpleNamespace(held={"ZD": {"qty": 1}}, nav=100.0, settle=lambda *a: {})
    empty = pd.DataFrame(columns=["symbol", "ev", "rank"])
    args = (book, 0, x, "2026-03-04", empty, [])
    with pytest.raises(ValueError, match="ZD"):
        original(*args)
    with documented_move():
        pilot.forecast(*args)
        assert series == [change] and x.ret[-1, 0] == change
        x.ret[-2, 0] = 0.46
        with pytest.raises(ValueError, match="ZD"):
            pilot.forecast(*args)
    assert pilot.forecast is original
    x.split[-1, 0] = 2
    with pytest.raises(ValueError, match="split"):
        verified_zd(x)
