"""E46 decision timing, missing observations, controls and archive regression."""

import hashlib

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e46_replay import permute
from scripts.research.us_e46_resistance import ARMS, DOC, HORIZONS, allocate, matches, old, trajectories
from scripts.research.us_e46_review import decision


def sample():
    z = pd.DataFrame({"state": [2], "ret3": [-0.01], "E43": [1.0], "E44": [0.5625], "E42": [0.75]})
    for h in (1, *HORIZONS):
        z[f"stock{h}"] = 0.01
        z[f"fund{h}"] = 0.005
    return z


def test_strict_outperformance_and_regime():
    z = sample().assign(stock3=0, fund3=-0.1)
    r = allocate(z).iloc[0]
    assert r.votes46 == 3 and r.E46 == 1 and r.partial == 0.75
    assert allocate(z.assign(stock5=z.fund5)).E46.item() == 0.5625
    assert allocate(z.assign(state=1)).E46.item() == 0.5625
    assert allocate(z.assign(ret3=0)).E46.item() == 0.5625
    with pytest.raises(ValueError):
        allocate(z.assign(ret3=np.nan))


def test_missing_horizon_preserves_defense():
    r = allocate(sample().assign(fund20=np.nan)).iloc[0]
    assert not r.covered and r.E46 == r.E44 and r.market_only == r.E43
    r = allocate(sample().assign(stock20=np.nan)).iloc[0]
    assert not r.stock_ok and r.E46 == r.market_only == r.E44


def test_proxy_uses_disjoint_past_and_no_future():
    days = pd.bdate_range("2024-01-02", periods=115)
    s = pd.DataFrame({"S": np.random.default_rng(42).normal(0, 0.01, len(days))}, index=days)
    funds = pd.DataFrame({"X": s.S, "Y": -s.S})
    z = pd.DataFrame({"date": [days[89]], "symbol": ["S"]})
    r = trajectories(z, s, funds)
    funds.iloc[90:] = 23
    s.iloc[90:] = -39
    pd.testing.assert_frame_equal(r, trajectories(z, s, funds))
    s.iloc[70:90] *= -1
    later = trajectories(z, s, funds)
    assert later.etf.item() == "X" and later.correlation.item() == pytest.approx(1)
    assert later.stock20.item() == pytest.approx(-r.stock20.item())
    funds.iloc[10:20] = np.nan
    assert trajectories(z, s, funds).etf.item() == "X"
    funds.iloc[20] = np.nan
    assert trajectories(z, s, funds).fund20.isna().all()


def test_permutations_preserve_size_and_year():
    z = pd.read_csv(DOC / "proposals.csv", parse_dates=["date"])
    mask = permute(z, np.random.default_rng(10))
    assert not mask[~(z.covered & z.eligible46)].any()
    keys = [z.date.dt.year, z.E44]
    pd.testing.assert_series_equal(mask.groupby(keys).sum(), z.E46.gt(z.E44).groupby(keys).sum())


def test_prior_and_replayed_proposals():
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    orig = pd.read_csv(old.DOC / "proposals.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(z[orig.columns], orig, check_exact=True)
    pd.testing.assert_frame_equal(allocate(z), z, check_exact=True)
    assert z[z.date.lt("2023")].E46.eq(z[z.date.lt("2023")].E44).all()
    assert z.E46.gt(z.E44).sum() == 5
    assert (z.E46.le(z.E43) & z.E46.ge(z.E44)).all()


def test_full_eligible_denominator():
    x = pd.read_csv(DOC / "severe.csv").query("bp==8 and eligible46")
    assert len(x) == 96 and x.covered.sum() == 74
    assert x.status.value_counts().to_dict() == {"closed": 92, "open": 3, "unfilled": 1}
    assert x.big_E44.sum() == 16 and x[x.restored].big_E44.sum() == 1
    assert x[x.restored].pnl_E44.gt(0).all()
    assert x[x.restored].difference.sum() == pytest.approx(3101.052, abs=0.01)


def test_paired_decision():
    runs = pd.read_csv(DOC / "accounts.csv")
    assert len(runs) == 57 * 2 * len(ARMS)
    assert runs.groupby(["bp", "period", "start"]).initial.nunique().eq(1).all()
    result = decision(runs, pd.read_csv(DOC / "stability.csv"), pd.read_csv(DOC / "tests.csv"))
    assert result["capital_8_E44"] and result["capital_18_E44"]
    assert not result["capital_8_switch"] and not result["winners"] and not result["bootstrap_E44"]


def test_only_code_and_markdown_can_differ_by_crlf(tmp_path):
    sha = hashlib.sha256(b"abc\n").hexdigest()
    for ext in ["md", "py", "csv", "parquet"]:
        path = tmp_path / f"x.{ext}"
        path.write_bytes(b"abc\r\n")
        assert matches(path, sha) == (ext in ("md", "py"))
        path.write_bytes(b"xyz\n")
        assert not matches(path, sha)
