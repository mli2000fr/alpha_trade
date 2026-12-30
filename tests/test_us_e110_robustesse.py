import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e110_audit as audit
from scripts.research import us_e110_stress as stress


def test_identical_traces_are_counted_once():
    nav = pd.DataFrame({"A": [100000, 100010], "B": [100000, 100010.001], "C": [100000, 100011]})
    panel, aliases = audit.unique(nav)
    assert list(panel) == ["A", "C"]
    assert aliases["B"] == "A"
    assert audit.returns(nav).A.iloc[1] == pytest.approx(0.0001)


def test_cscv_detects_reversal_and_keeps_equal_weights():
    r = np.array([0.01, 0.02, -0.01, -0.02] * 2)
    a = np.r_[r[:2], r[:2], r[2:4], r[2:4]]
    x = np.stack((a, -a), axis=1)
    both = audit.cscv(x, 2)
    assert len(both) == 2 and both.pbo.eq(1).all()
    same = audit.cscv(np.stack([r, r], axis=1), 4)
    assert len(same) == 6 and same.equal.eq(1).all() and same.ties.eq(2).all()


def test_deflation_and_positive_scaling():
    r = np.random.default_rng(42).normal(0.0005, 0.02, 178)
    assert audit.deflated(r, 0.025, 10) > audit.deflated(r, 0.025, 70)
    assert audit.deflated(r * 3, 0.025, 10) == pytest.approx(audit.deflated(r, 0.025, 10))


def test_walk_uses_only_training_prefix_and_fresh_account():
    rng = np.random.default_rng(700)
    frames = {
        k: pd.DataFrame(
            100000 * np.cumprod(1 + rng.normal(0, 0.01, (178 if k == 20 else 40, 2)), axis=0), columns=["X", "Y"]
        )
        for k in audit.OFFSETS
    }
    first = audit.walk(frames).query("n==58")
    frames[20].iloc[58:] *= 2
    frames[78] *= 1.1
    other = audit.walk(frames).query("n==58")
    pd.testing.assert_series_equal(first.train_sr, other.train_sr)
    assert first.chosen.equals(other.chosen)
    np.testing.assert_allclose(other.gain, frames[78].iloc[-1].to_numpy() - 100000)


def test_stress_changes_only_the_intended_decisions():
    req = pd.DataFrame(
        {"A": [1, 0.5, 0.75], "normal": [1.0, 1.0, 1.0], "votes": [2, 1, 3], "widening": [False, True, True]}
    )
    x = stress.perturb(req)
    assert x.U.tolist() == [1, 0.45, 0.75] and x.R.tolist() == [1, 0.55, 0.75]
    assert x.C.equals(req.A) and x.D.equals(req.A)
    assert [stress.revised(k, 100, 103, 95) for k in "ACBD"] == [95, 97, 97.5, 98]
    assert all(stress.revised(k, 100, 99, 95) == 95 for k in stress.LABELS)
