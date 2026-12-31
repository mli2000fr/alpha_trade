"""Replay receipts only. No database or account access."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

DOC = Path("doc/backtesting/us_e52_hybride_20261227")
PREV = DOC.parent / "us_e51_modeles_20261227"


def curves(p):
    return pd.read_csv(DOC / f"{p}_equity.csv", index_col="date")


def test_e51_reproduction_across_all_pilots():
    x = curves("reference")
    prev = pd.read_csv(PREV / "cross_equity.csv", index_col="date")
    assert len(x) == 114 and x.index.equals(prev.index)
    for arm, k in {"hybrid": "oracle", "E49": "new", "old_p2": "ev", "old_ev": "p2"}.items():
        for bp in (8, 18):
            np.testing.assert_allclose(x[f"{arm}_{bp}"], prev[f"{k}_{bp}"], rtol=0, atol=1.0e-6)


def test_separate_intervals_and_cutoff():
    ref, fresh, carry, tail = map(curves, ["reference", "fresh", "continuous", "runoff"])
    assert len(fresh) == 84 and fresh.index[0] == "2026-06-18"
    assert fresh.signal.iloc[0] == ref.index[-1]
    assert ref.index.append(fresh.index).equals(carry.index)
    assert carry.index[-1] == "2026-10-16"
    pd.testing.assert_frame_equal(carry.loc[ref.index], ref)
    pd.testing.assert_frame_equal(tail.loc[carry.index], carry)
    coverage = pd.read_csv(DOC / "coverage.csv", index_col="date")
    assert coverage.eligible.eq(coverage["count"] >= 1663).all()
    assert tail.loc[~tail.signal.map(coverage.eligible), "selections"].eq(0).all()
    assert tail.signal.lt(tail.index).all()
    assert pd.read_csv(DOC / "runoff_accounts.csv").held.eq(0).all()


@pytest.mark.parametrize("p", ["reference", "fresh", "continuous", "runoff"])
def test_accounting(p):
    x = curves(p)
    a = pd.read_csv(DOC / f"{p}_accounts.csv")
    assert len(a) == 72 and not a.duplicated(["arm", "capital", "bp"]).any()
    assert (a.buys == a.closed + a.held).all()
    assert a.sessions.eq(len(x)).all()
    np.testing.assert_allclose(a.end / a.capital - 1, a.ret, rtol=0, atol=1.0e-10)
    for t in a[a.capital == 100000].itertuples():
        assert t.end == pytest.approx(x[f"{t.arm}_{t.bp}"].iloc[-1], abs=1.0e-6)
    plans = pd.read_csv(DOC / f"{p}_plans.csv")
    assert plans.signal.lt(plans.date).all() and plans.weight.between(0, 0.20000001).all()
    assert not set(plans.symbol) & {"SATS", "EXPI"}


def test_paired_robustness():
    x = pd.read_csv(DOC / "start_pairs.csv")
    assert len(x) == 90 and x.start.nunique() == 45
    a = pd.read_csv(DOC / "pairs.csv").query('period=="fresh" and capital==100000 and bp==8').iloc[0]
    assert x.query('start=="2026-06-18" and bp==8').advantage.item() == pytest.approx(a.advantage)
    o = pd.read_csv(DOC / "omissions.csv")
    assert o.excluded.nunique() == len(o) == 61
    np.testing.assert_allclose(o.hybrid - o.E49, o.delta, rtol=0, atol=1.0e-6)


def test_market_conditions_use_preceding_closes():
    x = curves("continuous")
    np.testing.assert_allclose(x.spy20.iloc[21:], x.spy.pct_change(20).shift().iloc[21:], rtol=0, atol=1.0e-10)
    np.testing.assert_allclose(
        x.spy60.iloc[60:], (x.spy / x.spy.rolling(60).max() - 1).shift().iloc[60:], rtol=0, atol=1.0e-10
    )
