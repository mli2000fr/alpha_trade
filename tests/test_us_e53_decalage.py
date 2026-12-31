"""E53. Confirm aligned intraday sums and the frozen research outputs."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e53_replay import DOC, E52, FULL, OFFSETS, TOTAL, combine, metrics


def test_idle_cash_and_short_session_alignment():
    edges = np.array([0, 2, 3])
    early = np.array([[48000, 30000], [51000, 27000], [52000, 31000]])
    late = np.array([[47500, 35000]])
    result = combine([early, late], [0, 1], edges)
    np.testing.assert_array_equal(result, [[98000, 30000], [101000, 27000], [99500, 66000]])
    with pytest.raises(ValueError, match="Unaligned"):
        combine([early, early], [0, 1], edges)


def test_drawdown_uses_synchronous_sum_and_initial_cash():
    a = np.full((16, 2), [50000.0, 0.0])
    b = a.copy()
    a[0, 0], b[0, 0] = 46000, 52000
    a[1, 0], b[1, 0] = 61000, 39000
    a[-2:, 0] = [55000, 50000]
    edges = np.arange(17)
    m = metrics(combine([a, b], [0, 0], edges), edges, 16)
    assert m["dd"] == pytest.approx(100 / 105 - 1)
    assert m["after"] == pytest.approx(TOTAL * 100 / 105)
    with pytest.raises(ValueError, match="At least one session"):
        metrics(combine([a, b], [0, 0], edges), edges, FULL)
    a[-2:, 0] = 50_000
    assert metrics(combine([a, b], [0, 0], edges), edges, 16)["dd"] == pytest.approx(-0.02)


@pytest.mark.parametrize("period", ["fresh", "continuous", "reference"])
def test_account_against_e52(period):
    curves = pd.read_csv(DOC / "equity.csv")
    curves = curves[curves.period == period]
    ref = pd.read_csv(E52 / f"{period}_equity.csv")
    accounts = pd.read_csv(E52 / f"{period}_accounts.csv")
    for (arm, bp), group in curves.groupby(["arm", "bp"]):
        matrix = group.pivot(index="date", columns="mode", values="nav")
        assert list(matrix.index) == ref.date.tolist()
        np.testing.assert_allclose(matrix.single, ref[f"{arm}_{bp}"], atol=1e-6, rtol=0)
        np.testing.assert_allclose(matrix.four.iloc[:5], matrix.same.iloc[:5] / 4 + 75000, atol=1e-6, rtol=0)
        np.testing.assert_allclose(matrix.shared.iloc[:5], matrix.four.iloc[:5], atol=1e-6, rtol=0)
        for name, amount in [("single", TOTAL), ("same", TOTAL // 4)]:
            row = accounts[(accounts.arm == arm) & (accounts.bp == bp) & (accounts.capital == amount)].iloc[0]
            assert matrix[name].iloc[-1] == pytest.approx(TOTAL * row.end / amount, abs=1e-6)


def test_no_early_trades():
    orders = pd.read_csv(DOC / "orders.csv")
    calendars = pd.read_csv(DOC / "equity.csv")
    assert orders.day.ge(orders.activated).all()
    assert orders.qty.gt(0).all() and orders.qty.mod(1).eq(0).all()
    for (period, _arm, mode), group in orders.groupby(["period", "arm", "mode"]):
        dates = calendars[calendars.period == period].date.unique()
        assert group.groupby("sleeve").activated.first().tolist() == [dates[i] for i in OFFSETS[mode]]


def test_paired_starts_and_rebasing():
    runs = pd.read_csv(DOC / "runs.csv")
    assert not runs.duplicated(["arm", "bp", "mode", "window", "start"]).any()
    assert runs.groupby(["window", "start", "arm", "bp"])["mode"].nunique().eq(len(OFFSETS)).all()
    assert runs.groupby("window").start.nunique().to_dict() == {
        "continuous": 1,
        "fresh": 1,
        "reference": 1,
        "fixed": 45,
        "common": 45,
        "winter_spring": 75,
    }
    assert runs[runs.window.isin(["fixed", "winter_spring"])].sessions.eq(40).all()
    np.testing.assert_allclose(runs.after, TOTAL * runs.end / runs.before, rtol=1e-10)
    curves = pd.read_csv(DOC / "equity.csv")
    keys = ["arm", "bp", "mode", "period"]
    base = curves.groupby(keys).nav.apply(lambda x: x.iloc[FULL - 1]).sort_index()
    anchors = runs.rename(columns={"window": "period"}).set_index(keys).loc[base.index]
    np.testing.assert_allclose(anchors.before, base, rtol=1e-10)
