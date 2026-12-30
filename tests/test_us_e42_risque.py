"""Checks on information timing, sizing and historical outputs for E42."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e42_replay import ALL, allocate, permute
from scripts.research.us_e42_review import decision
from scripts.research.us_e42_risque import DOC, GROUPS, fit, fundamentals, matured, sizes, split, transform
from scripts.research.us_e42_sensitivity import variants


def test_collective_waits_until_after_maturity():
    dates = pd.bdate_range("2022-01-03", periods=18)
    p = pd.DataFrame(
        {"date": dates[:4], "available": dates[11:15], "net": [0.2, -0.01, -0.02, 0.04], "large": [1, 0, 0, 0]}
    )
    x = matured(p, dates)
    assert x.loss_5.iloc[:14].isna().all()
    assert x.loss_5.iloc[14] == pytest.approx(2 / 3)
    p.loc[3, "net"] = -0.01
    y = matured(p, dates)
    pd.testing.assert_frame_equal(x.iloc[:15], y.iloc[:15])
    assert y.loss_5.iloc[15] == 0.75
    p.loc[2, "available"] = dates[12]
    with pytest.raises(ValueError, match="J\\+11"):
        matured(p, dates)


def test_filings_must_precede_signal():
    p = pd.DataFrame({"date": [pd.Timestamp("2024-06-11")]})
    for k, n in zip(("", "_lag1", "_lag2"), (1, 90, 180), strict=True):
        p["filed" + k] = p.date - pd.Timedelta(days=n)
        p["growth" + k] = p["op_change" + k] = 1 / n
    assert fundamentals(p).growth_step.iloc[0] == pytest.approx(1 - 1 / 90)
    for lag in (0, 131):
        with pytest.raises(ValueError, match="stale"):
            fundamentals(p.assign(filed=p.date - pd.Timedelta(days=lag)))
    assert fundamentals(p.assign(growth_lag1=np.nan))[GROUPS["reports"]].isna().all().all()


def test_split_excludes_outcome_on_quarter_boundary():
    p = pd.DataFrame(
        {
            "date": pd.to_datetime(["2022-12-01", "2022-12-15", "2023-01-03"]),
            "available": pd.to_datetime(["2022-12-16", "2023-01-01", "2023-01-18"]),
            "net": [0, 0.1, 0.2],
        }
    )
    train, test = split(p, pd.Period("2023Q1"))
    assert train.index.tolist() == [0] and test.index.tolist() == [2]


def test_future_observations_do_not_change_preprocessing_or_predictions():
    train = pd.DataFrame(
        {
            "date": pd.bdate_range("2022-01-03", periods=12),
            "net": [-0.05, 0.2, 0.04] * 4,
            "large": [0, 1, 0] * 4,
            "x": [np.nan, 1.0, 2.0, 3.0] * 3,
        }
    )
    test = train.iloc[:2].copy()
    altered = test.assign(x=[np.nan, 1000.0], net=0.0, large=1)
    a, b = transform(train[["x"]], test[["x"]])
    c, d = transform(train[["x"]], altered[["x"]])
    np.testing.assert_array_equal(a, c)
    np.testing.assert_array_equal(b[0], d[0])
    assert d[0, 1] == 1 and d[1, 0] <= a[:, 0].max()
    for (_, first), (_, other) in zip(fit(train, test, ["x"]), fit(train, altered, ["x"]), strict=True):
        assert first[0] == pytest.approx(other[0])


def test_sizing_boundaries_and_cash():
    f, *_ = sizes(np.array([74, 75, 90]), np.arange(101))
    np.testing.assert_equal(f, [1, 0.75, 0.5])
    z = pd.DataFrame({"symbol": ["A", "B", "C"], "i": [0, 0, 1], "E42": f})
    guides = [{"A": 0.1, "B": 0.2}, {"C": 0.1}]
    result = allocate(guides, z, f)
    assert result[0] == pytest.approx({"A": 0.1, "B": 0.15}) and result[1] == {"C": 0.05}
    assert guides[0]["B"] == 0.2 and guides[1]["C"] == 0.1
    with pytest.raises(ValueError):
        allocate(guides, z, np.array([1.0, np.nan, 0.5]))
    restored = {name: x.tolist() for kind, name, x in variants(z) if kind == "restore"}
    assert restored == {"B": [1.0, 1.0, 0.5], "C": [1.0, 0.75, 1.0]}


def test_permutations_preserve_quarter():
    z = pd.DataFrame({"E42": [1.0, 0.75, 0.5, 1.0], "quarter": [1, 2, 1, 2]}, index=range(5, 9))
    before = z.copy()
    for seed in range(10):
        f = permute(z, np.random.default_rng(seed))
        for idx in z.groupby("quarter").indices.values():
            assert sorted(f[idx]) == sorted(z.E42.iloc[idx])
    pd.testing.assert_frame_equal(z, before)


def test_quarterly_history_and_frozen_predictions():
    log = pd.read_csv(DOC / "training.csv").query('arm=="E42"').set_index("quarter")
    c = pd.read_csv(DOC / "choices.csv")
    assert len(log) == 15 and len(c) == 7660
    assert (pd.to_datetime(log.mature) < pd.PeriodIndex(log.index, freq="Q").start_time).all()
    np.testing.assert_allclose(c.risk, c.p_loss - 2 * c.p_large)
    assert c.groupby("quarter").size().eq(log.predictions).all()
    x = c.join(log[["q75", "q90"]], on="quarter")
    np.testing.assert_equal(x.E42.to_numpy(), np.select([x.risk >= x.q90, x.risk >= x.q75], [0.50, 0.75], default=1.0))


def test_review_enforces_prespecified_primary_fee():
    s = pd.read_csv(DOC / "summary.csv").set_index(["arm", "bp"])
    assert len(s) == 2 * len(ALL)
    r = s.loc[("E42", 8)]
    assert r.same == r.buys == 656 and r.kept == r.original == 65
    p = pd.read_csv(DOC / "paired_8.csv")
    assert len(p) == 656 and p.pnl_B29.count() == p.pnl_E42.count() == 652
    assert p.fixed_effect.sum() == pytest.approx(r.direct_saved - r.direct_missed)
    a = pd.read_csv(DOC / "annual.csv")
    t = pd.read_csv(DOC / "tests.csv")
    checks = decision(s, a, t)
    assert not checks.pop("statistics") and all(checks.values())
    assert t.query("bp==18 and block==20").passed.item()
