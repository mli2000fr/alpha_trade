"""Check E35 timing, missing observations, and ex-post attribution."""
import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e35_alertes as e
from scripts.research.us_e35_review import bootstrap, drawdowns, early, episodes, summarize


def history():
    dates = pd.bdate_range("2020-01-01", periods=100)
    x = pd.DataFrame(dict(vol20=.02, above20=.6, dispersion=.03, win2=.5), index=dates)
    out = pd.DataFrame(dict(wins=5, k=10), index=dates)
    return x, out


def test_disjoint_windows_and_thresholds():
    x, _ = history()
    x.iloc[-5:] = [.022, .5, .033, .4]
    delta, flags = e.votes(x)
    np.testing.assert_allclose(delta.iloc[-1], [.1, -.1, .1, -.1])
    assert flags.iloc[-1].all() and not flags.iloc[-2].any()


def test_missing_abstains_and_zero_prior_does_not_vote():
    x, _ = history()
    x.iloc[-5:] = [.03, .4, .04, .25]
    x.loc[x.index[-2:], "win2"] = np.nan
    x.loc[x.index[-25:-5], "vol20"] = 0.
    assert e.votes(x)[1].iloc[-1].tolist() == [False, True, True, False]


def test_two_hits_among_three():
    s = pd.Series([False, True, False, True, False, False])
    assert e.persist(s).tolist() == [False, False, False, True, False, False]


def test_no_future_changes_and_maturity():
    x, y = history()
    x.iloc[50:, :2] = [.04, .3]
    y.iloc[50:, 0] = 0
    a = e.alerts(x, y)
    assert not a.mature.iloc[:61].any() and a.mature.iloc[62]
    assert not a.E35.any()
    pd.testing.assert_frame_equal(e.alerts(x.iloc[:58], y.iloc[:58]), a.iloc[:58])
    x.iloc[65:, 2:] = [.08, .1]
    b = e.alerts(x, y)
    pd.testing.assert_frame_equal(a.iloc[:65], b.iloc[:65])
    assert b.E35.iloc[66] and not b.delay.iloc[66] and b.delay.iloc[67]
    with pytest.raises(ValueError):
        e.alerts(x, y.iloc[1:])


def test_targets_require_common_maturity_and_eight_baskets():
    x, _ = history()
    nav = pd.Series(np.arange(100)+100., index=x.index)
    basket = pd.Series(np.arange(99.), index=x.index[:-1])
    z = e.labels(basket, nav)
    assert z.iloc[0].net10 == 4.5 and z.iloc[0].known == x.index[20]
    assert z.iloc[79].net10 == 83.5 and z.iloc[80:].net10.isna().all()
    assert z.iloc[0].account20 == pytest.approx(.2)
    basket.iloc[:3] = np.nan
    z = e.labels(basket, nav)
    assert np.isnan(z.iloc[0].net10) and z.iloc[1].net10 == 6.5


def test_unfinished_drawdown_and_lead_excludes_peak():
    x, _ = history()
    nav = pd.Series([100., 90., 102., 92., 88., 89.], index=x.index[:6])
    gate = pd.Series([True, False, False, True, False], index=x.index[:5])
    first, last = drawdowns(nav, gate)
    assert not early(gate, nav.index[0]).any()
    assert first["lag"] == 0 and first["recovery"] == nav.index[2]
    assert last["prior_alerts"] == 1 and last["lag"] == 1 and pd.isna(last["recovery"])


def test_unknown_targets_are_not_false_alerts():
    x = pd.DataFrame(dict(E35=[True, True, False, True], net10=[-.1, .0, -.1, np.nan],
                          proposals=[0, 1, 0, 2], account20=.1, known=pd.NaT))
    r = summarize(x, "E35")
    assert (r["evaluated"], r["false_alerts"], r["proposals"], r["tradable"]) == (2, 1, 3, 2)
    assert [s["sessions"] for s in episodes(x)] == [2, 1]


def test_blocks_keep_portfolio_returns_paired():
    x = pd.DataFrame(dict(E35=[True, False]*20, net10=[-.1, 0.]*20))
    nav = pd.DataFrame({f"E26_{arm}_{bp}": np.arange(41)+20.
                        for arm in ("reference", "E35") for bp in (8, 18)})
    risk, low, high = bootstrap(x, nav, 5, 50)
    assert risk["low"] == risk["high"] == 1.
    assert low["low"] == high["high"] == 0.
