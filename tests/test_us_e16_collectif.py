from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e16_collectif as e
from scripts.research.us_e16_portfolio import schedules


def sample(dates, n):
    x = pd.MultiIndex.from_product([dates, range(n)], names=["date", "symbol"]).to_frame(index=False)
    x["long_probability"] = 0.6
    x["oracle_rank"] = x.symbol + 1
    x["selected"] = x.symbol < 10
    return x


def test_one_vote_per_symbol_and_score_coverage():
    x = sample([pd.Timestamp("2025-01-02")], 48)
    x.loc[40:, "long_probability"] = np.nan
    ranked = e.groups(x.sample(frac=1, random_state=5))
    assert ranked.symbol[ranked.top].tolist() == list(range(10))
    assert ranked.symbol[ranked.bottom].tolist() == list(range(30, 40))
    x.loc[39, "long_probability"] = np.nan
    assert not e.groups(x).top.any()
    with pytest.raises(ValueError, match="Duplicate"):
        e.groups(pd.concat([x, x.iloc[:1]]))


def test_missing_returns_are_not_winners():
    panel = e.groups(sample([pd.Timestamp("2025-01-02")], 40))
    r = np.r_[np.full(9, -0.02), np.nan, np.ones(30)]
    row = e.measure(panel, r).iloc[0]
    assert row.top_loss == row.severe == row.inversion == 1
    assert row.market_loss == pytest.approx(9 / 39)
    r[1] = np.nan
    row = e.measure(panel, r).iloc[0]
    assert pd.isna(row.top_loss) and pd.isna(row.inversion)
    assert row.market_loss == pytest.approx(8 / 38)


def test_future_prices_never_enter_a_close():
    dates = pd.bdate_range("2024-12-02", periods=26)
    z = np.full((26, 179), 100.0)
    p = SimpleNamespace(
        dates=dates, cols={j: j for j in range(179)}, open=z.copy(), low=z.copy(), close=z.copy(), split=np.ones_like(z)
    )
    x = sample(dates[:-1], 179)
    k = x.groupby("date").selected.sum()
    before = e.features(x, p, k)
    for h in e.HORIZONS:
        assert before[f"top_loss_{h}"].first_valid_index() == dates[h]
        assert before[f"top_loss_{h}_mean3"].first_valid_index() == dates[h + 2]
        assert before[f"top_loss_{h}_change"].first_valid_index() == dates[h + 7]
    p.close[15:] = 105
    p.low[15:, 20:25] = 92
    after = e.features(x, p, k)
    pd.testing.assert_frame_equal(before.iloc[:15], after.iloc[:15])
    assert after.top_loss_1.iloc[15] == pytest.approx(5 / 44)


def test_two_confirmations_required():
    x = pd.DataFrame({f"top_loss_{h}": [0.6, 0.59, 0.9] for h in e.HORIZONS})
    for h in e.HORIZONS:
        x[f"excess_{h}"] = [0.05, 0.25, np.nan]
    x.loc[0, "excess_1"] = np.nan
    x.loc[2, "excess_3"] = 0.1
    np.testing.assert_array_equal(e.rule(x), [0.7, 1.0, 1.0])


def test_folds_exclude_unexpired_outcomes_and_future_features():
    rng = np.random.default_rng(16)
    dates = pd.bdate_range("2021-01-04", "2022-03-31")
    cols = e.MODELS["e16"]
    x = pd.DataFrame(rng.normal(size=(len(dates), len(cols))), index=dates, columns=cols)
    target = e.prev.labels(pd.Series(rng.normal(size=len(dates)), index=dates), dates)
    a, fits = e.predict(x, target)
    target.loc[target.known.ge("2022-01-01"), "loss"] = 1.0
    x.iloc[-1] = 100.0
    b, changed = e.predict(x, target)
    assert fits == changed
    pd.testing.assert_frame_equal(a.iloc[:-1], b.iloc[:-1])


def test_placebos_preserve_factor_distribution():
    x = pd.DataFrame({a: np.resize([0.5, 0.7, 0.85, 1.0], 145) for a in e.ARMS})
    shifts = [(values, offset) for _, values, offset in schedules(x) if offset]
    assert len({offset for _, offset in shifts}) == 100
    for values, _ in shifts:
        np.testing.assert_array_equal(np.sort(values), np.sort(x.e16))
