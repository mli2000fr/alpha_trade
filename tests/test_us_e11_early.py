from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.research.us_e11_early import FEE, MODELS, labels, marks, predict, snapshots
from scripts.research.us_e11_portfolio import schedules


def market(n=1):
    values = np.full((24, n), 100.0)
    return SimpleNamespace(
        dates=pd.bdate_range("2022-01-03", periods=24),
        open=values.copy(),
        low=values.copy(),
        close=values.copy(),
        split=np.ones_like(values),
    )


def test_gap_stop_locked_even_when_later_prices_missing():
    p = market(2)
    p.close[1] = 98
    p.low[1] = 97
    p.low[2] = [94, 85]
    p.open[2] = [100, 90]
    p.open[3:] = np.nan
    m = dict(marks(p, np.array([0, 0]), np.array([0, 1])))
    np.testing.assert_array_equal(m[2]["stop2"], [1, 1])
    np.testing.assert_array_equal(m[3]["persistent3"], [1, 1])
    np.testing.assert_allclose(m[10]["net10"], np.array([0.95, 0.90]) * (1 - FEE) / (1 + FEE) - 1)


def test_entry_split_and_later_split_are_neutral():
    p = market()
    for a in [p.open, p.low, p.close]:
        a[1:] /= 2
        a[3:] /= 2
    p.split[[1, 3]] = 2
    m = dict(marks(p, np.array([0]), np.array([0])))
    assert m[1]["gap1"][0] == 0 and m[10]["stop10"][0] == 0
    np.testing.assert_allclose(m[3]["change3"], 0)


def test_perturbing_future_closes_and_lows_cannot_change_snapshots():
    p = market(180)
    p.cols = {str(i): i for i in range(179)} | {"SPY": 179}
    dates = p.dates[:-1]
    panel = pd.MultiIndex.from_product([dates, list(p.cols)[:-1]], names=["date", "symbol"]).to_frame(index=False)
    panel["selected"] = panel.symbol.isin(["0", "1"]) & panel.date.ne(dates[5])
    k = panel.groupby("date").selected.sum()
    p.close[2, 0] = np.nan
    before = snapshots(panel, p, k)
    assert np.isnan(before.net1.iloc[2]) and np.isnan(before.net1.iloc[6])
    assert np.isnan(before.net10.iloc[9]) and np.isfinite(before.net10.iloc[10])
    p.close[15:, 0] = 96
    p.low[15:, 0] = 92
    after = snapshots(panel, p, k)
    pd.testing.assert_frame_equal(before.iloc[:15], after.iloc[:15])
    assert after.stop2.iloc[15] == 0.5 and before.stop2.iloc[15] == 0


def test_five_basket_target_waits_for_last_maturity():
    dates = pd.bdate_range("2021-01-04", periods=30)
    b = pd.Series(1.0, index=dates[:-1])
    b.iloc[:3] = np.nan
    b.iloc[5] = -4
    t = labels(b, dates)
    assert np.isnan(t.loss.iloc[0]) and t.loss.iloc[1] == 1 and t.known.iloc[1] == dates[16]
    assert t.loss.iloc[14] == 0 and t.loss.iloc[15:].isna().all()


def test_training_excludes_pending_outcomes_and_future_values():
    dates = pd.bdate_range("2021-01-04", periods=310)
    rng = np.random.default_rng(42)
    x = pd.DataFrame(rng.normal(size=(len(dates), len(MODELS["e11"]))), index=dates, columns=MODELS["e11"])
    t = labels(pd.Series(rng.normal(size=len(dates)), index=dates), dates)
    before, fits = predict(x, t)
    t.loc[t.known.ge("2022-01-01"), "loss"] = 1.0
    x.iloc[-10:] = 200
    after, other = predict(x, t)
    assert fits == other and all(r["known"] < "2022-01-01" for r in fits)
    pd.testing.assert_frame_equal(before.iloc[:-10], after.iloc[:-10])


def test_placebos_preserve_weights_and_counts():
    f = np.tile([1, 0.85, 0.7, 0.5], 40)
    v = pd.DataFrame(dict.fromkeys(["e10", *MODELS], f))
    controls = list(schedules(v))
    assert len(controls) == 107
    assert len({offset for _, _, offset in controls if offset}) == 100
    for name, w, offset in controls:
        if offset:
            np.testing.assert_array_equal(w, np.roll(f, offset))
        elif name == "uniform":
            np.testing.assert_allclose(w, f.mean())
