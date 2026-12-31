import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e18_etats as e
from scripts.research.us_e18_portfolio import gaps, schedules


def feed(s):
    return pd.DataFrame(
        {"alert": [c in "as" for c in s], "strong": [c == "s" for c in s], "rebound": [c == "r" for c in s]},
        index=pd.bdate_range("2024-12-30", periods=len(s)),
    )


def test_double_alert_across_year_and_two_stage_recovery():
    v = e.trace(feed("a.a...."))
    assert v.state.tolist() == ["watch", "watch", "protect", "protect", "recover", "recover", "normal"]
    assert v.factor.tolist() == [0.85, 0.85, 0.7, 0.7, 0.85, 0.85, 1.0]
    assert v.quiet.tolist() == [0, 1, 0, 1, 0, 1, 0]


def test_single_alert_and_relapse():
    assert e.trace(feed("a..")).state.tolist() == ["watch", "watch", "normal"]
    assert e.trace(feed("ar")).state.tolist() == ["watch", "normal"]
    assert e.trace(feed("s..a")).state.tolist() == ["protect", "protect", "recover", "protect"]
    assert e.trace(feed("sra")).state.tolist() == ["protect", "recover", "protect"]


def test_rapid_recovery_and_controls():
    obs = feed("srr..")
    assert e.trace(obs).factor.tolist() == [0.7, 0.85, 1.0, 1.0, 1.0]
    assert e.trace(obs, fast=False).factor.tolist() == [0.7, 0.7, 0.85, 0.85, 1.0]
    assert e.trace(obs, ramp=False).factor.tolist() == [0.7, 1.0, 1.0, 1.0, 1.0]


def test_consensus_collective_and_rebound_missing_horizon():
    d = pd.DataFrame(
        [[1, 1, 1], [1, 0.85, 0.85], [0.7, 1, 0.5], [1, 1, 0.85], [0.85, 0.85, 1], [1, 1, 1]], columns=e.VOTERS
    )
    x = pd.DataFrame({f"top_loss_{h}": [0.40, 0.1, 0.2, 0.6, 0.7, np.nan] for h in (1, 3, 5)})
    x.loc[5, "top_loss_1"] = 0.3
    for h in (1, 3, 5):
        x[f"excess_{h}"] = [0.1, 0.2, 0.3, 0.05, 0.06, 0.01]
    v = e.signals(d, x)
    assert v.instant.tolist() == [1, 0.85, 0.7, 0.85, 0.7, 1.0]
    assert v.rebound.tolist() == [True, False, False, False, False, False]
    assert v.broad.tolist() == [False, False, False, True, True, False]
    d.loc[0, "e17"] = np.nan
    with pytest.raises(ValueError, match="vote"):
        e.signals(d, x)
    with pytest.raises(ValueError, match="calendar"):
        e.signals(d, x.iloc[::-1])


def test_prefix_and_transition_invariants():
    rng = np.random.default_rng(18)
    raw = feed("".join(rng.choice(list(".asr"), 500)))
    v = e.trace(raw)
    for length in (1, 26, 412):
        pd.testing.assert_frame_equal(e.trace(raw.iloc[:length]), v.iloc[:length])
    assert v.factor[raw.strong].eq(0.7).all()
    assert v.factor[raw.alert].lt(1).all()
    assert v.factor.eq(v.state.map(e.SIZES)).all()
    assert v.quiet.isin([0, 1]).all()


def test_gaps_and_constant_size_controls():
    f = pd.Series([1.0, 0.85, 1.0, 0.7, 1.0, 1.0, 0.7, 1.0])
    assert np.flatnonzero(gaps(f)).tolist() == [2]
    d = pd.DataFrame({arm: np.resize(f, 145) for arm in e.ARMS})
    controls = list(schedules(d))
    uniform = next(x for arm, x, _ in controls if arm == "uniform")
    np.testing.assert_allclose(uniform, d.e18.mean())
    assert len({offset for _, _, offset in controls if offset}) == 100
    for _, values, offset in controls:
        if offset:
            np.testing.assert_array_equal(values, np.roll(d.e18, offset))
