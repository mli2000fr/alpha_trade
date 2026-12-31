"""E44 state transitions, publication lags, snapshots and paired replay controls."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e44_regime import DOC, VOTES, classify, factor, indicators, prior
from scripts.research.us_e44_replay import roll_states
from scripts.research.us_e44_review import decision, paired


def test_majorities_and_boundaries():
    row = {
        "daily": 0.0,
        "rising": 0.5,
        "last_net": np.nan,
        "above20": 0.5,
        "above50": 0.5,
        "rising5": 0.5,
        "gap5": -0.01,
        "gap20": 0.0,
        "gap60": 0.0,
        "vol5": 0.21,
        "vol10": 0.20,
        "vol20": 0.2,
        "net_5": np.nan,
        "net_20": -0.01,
        "net_60": 0.0,
    }
    x = pd.DataFrame([row] * 5)
    x.loc[1:, "gap20"] = -0.01
    x.loc[2:, "vol20"] = 0.21
    x.loc[3:, ["above20", "rising5"]] = 0.49
    x.loc[4, "net_60"] = -0.01
    state = classify(x)
    assert state.alerts.tolist() == [0, 1, 2, 3, 4]
    assert state.state.tolist() == [0, 0, 1, 2, 2]
    assert state.instant.eq(0).all()
    with pytest.raises(ValueError, match="Incomplete"):
        classify(x.assign(above20=np.nan))


def test_outcomes_are_lagged_and_future_prices_ignored():
    idx = pd.bdate_range("2020-01-01", periods=115)
    spy = pd.Series(np.arange(len(idx)) + 100.0, index=idx)
    market = pd.DataFrame(0.55, columns=["above20", "above50", "rising"], index=idx)
    trades = pd.DataFrame({"date": idx[:-11], "available": idx[11:], "net": 0.01, "large": False})
    original = indicators(spy, market, trades)
    cutoff = idx[90]
    spy.loc[spy.index > cutoff] *= 0.80
    market.loc[market.index > cutoff] = 0.1
    trades.loc[trades.available >= cutoff, "net"] = -0.03
    other = indicators(spy, market, trades)
    pd.testing.assert_frame_equal(original.loc[:cutoff], other.loc[:cutoff])
    assert other.at[idx[91], "last_net"] == -0.03
    assert other.at[idx[91], "net_5"] == pytest.approx(0.002)
    assert not classify(other.iloc[60:]).loc[cutoff, "long"]


def test_size_fractions_and_no_double_discount():
    z = pd.DataFrame({"E43": [1.0, 1.0, 0.5] * 3, "E42": [1.0, 0.75, 0.5] * 3})
    state = np.repeat([0, 1, 2], 3)
    np.testing.assert_array_equal(factor(z, state), [1.0, 1.0, 0.5, 1.0, 0.75, 0.5, 0.75, 0.5625, 0.375])
    with pytest.raises(ValueError):
        factor(z, np.repeat(3, 9))


def test_placebo_shifts_all_sessions_not_just_trades():
    states = pd.Series([0, 2, 1, 0, 2], index=list("abcde"))
    z = pd.DataFrame({"i": [0, 0, 2, 4], "date": ["a", "a", "c", "e"]})
    np.testing.assert_equal(roll_states(states, z, 1), [2, 2, 2, 0])
    with pytest.raises(ValueError):
        roll_states(states, z, 0)
    with pytest.raises(ValueError):
        roll_states(states, z.assign(date="x"), 1)


def test_frozen_proposals_and_regimes():
    x = pd.read_csv(DOC / "regimes.csv")
    z = pd.read_csv(DOC / "proposals.csv")
    old = pd.read_csv(prior.DOC / "proposals.csv")
    pd.testing.assert_frame_equal(z[old.columns], old, check_exact=True)
    assert len(x) == 1128 and x.date.is_unique and x[VOTES].sum(axis=1).eq(x.alerts).all()
    assert z.state.eq(z.date.map(x.set_index("date").state)).all()
    assert z.query('date>="2023-01-03"').state.value_counts().sort_index().tolist() == [418, 122, 117]
    np.testing.assert_array_equal(z.E44.to_numpy(), factor(z, z.state))
    np.testing.assert_array_equal(z.switch.to_numpy(), factor(z, z.state.clip(upper=1)))


def test_same_start_and_reconciled_orders():
    r = pd.read_csv(DOC / "accounts.csv")
    assert len(r) == 54 * 7 * 2
    windows, counts = paired(r)
    assert len(windows) == 108
    summary = r.query('period=="main" and bp==8 and arm=="E44"').iloc[0]
    assert summary.same == summary.buys == 656 and summary.kept == 65
    a = pd.read_csv(DOC / "attribution.csv").query('period=="main" and bp==8 and arm=="E44"')
    assert a.closed.sum() == summary.closed
    assert a.net.sum() == pytest.approx(summary.profit - summary.losses)
    assert a.big_pnl.sum() == pytest.approx(summary.winner_pnl)
    stats = pd.read_csv(DOC / "tests.csv")
    checks = decision(r, counts, stats)
    assert checks["winter_8"] and checks["risk_8"] and not checks["winners"]
    assert not any(checks[f"bootstrap_{a}"] for a in prior.ARMS)
    r.loc[0, "initial"] += 1
    with pytest.raises(ValueError, match="Unpaired"):
        paired(r)
