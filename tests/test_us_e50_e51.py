"""Audit the sealed, local E50 and E51 reports without database or broker access."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

BASE = Path("doc/backtesting")
E50 = BASE / "us_e50_combinaison_20261227"
E51 = BASE / "us_e51_modeles_20261227"


def test_e50_common_reference():
    actual = pd.read_csv(E50 / "equity.csv", index_col="date")
    expected = pd.read_csv(BASE / "us_e49_univers_20261227/equity.csv", index_col="date")
    assert len(actual) == 114
    for bp in (8, 18):
        col = f"B29_{bp}"
        pd.testing.assert_series_equal(actual[col], expected[col], rtol=0, atol=1.0e-6)
    assert len(pd.read_csv(E50 / "omissions.csv")) == 70


def test_e50_time_and_caps():
    x = pd.read_csv(E50 / "choices.csv")
    assert not x.duplicated(["date", "symbol"]).any()
    assert x.e33.le(x.e26).all()
    assert x.loc[x.filed.notna(), "filed"].lt(x.loc[x.filed.notna(), "date"]).all()
    assert x.loc[x.rarity.notna(), "prior"].between(20, 126).all()
    assert x.rarity.dropna().between(0, 1).all()
    assert not set(x.symbol) & {"EXPI", "SATS"}
    assert x[x.date < "2026-02-02"].rarity.isna().all()


def test_e50_independent_pilots_and_no_lookahead():
    g = pd.read_csv(E50 / "guides.csv")
    assert g.signal.lt(g.entry).all()

    def plans(arm):
        return g[g.arm == arm].set_index(["signal", "symbol"]).weight.sort_index()

    for arm in ("E26", "E33"):
        pd.testing.assert_series_equal(plans("B29"), plans(arm))
    pd.testing.assert_series_equal(plans("E37"), plans("E37+E33"))
    assert not plans("E37").equals(plans("B29"))
    x = pd.read_csv(E50 / "equity.csv").query("date<='2026-02-02'")
    np.testing.assert_allclose(x["E37+E33_8"], x["E33_8"])


@pytest.mark.parametrize("doc", [E50, E51])
def test_accounts_match_compounded_months(doc):
    accounts = pd.read_csv(doc / "accounts.csv")
    monthly = pd.read_csv(doc / "monthly.csv", index_col="date")
    for r in accounts.itertuples():
        if r.arm in ("oracle", "ev"):
            continue
        k = f"{r.arm}_{r.bp}" if doc == E50 else f"B29_{r.bp}_{r.arm}"
        assert (1 + monthly[k]).prod() * 100000 == pytest.approx(r.end, abs=0.00001)
        assert r.closed + r.held == r.buys


def test_e51_matches_signal_detail():
    daily = pd.read_csv(E51 / "daily.csv")
    x = pd.read_csv(E51 / "signals.csv")
    assert len(daily) == 114 and daily.common_top.between(0, 179).all()
    assert not x.duplicated(["date", "symbol", "arm"]).any()
    assert x.dropna(subset=["net"]).available.le("2026-06-17").all()
    common = x.pivot(index=["date", "symbol"], columns="arm", values="long_probability").dropna()
    assert len(common) == daily.common.sum()
    np.testing.assert_allclose(common.old, common.new, atol=1e-10, rtol=0)
    assert not set(x[x.arm == "new"].symbol) & {"EXPI", "SATS"}


def test_e51_recombination_uses_same_new_universe():
    v = pd.read_csv(E51 / "versions.csv").set_index("year")
    assert v.loc[2026, "identical"] == v.loc[2026, "new"] == 1719
    cross = pd.read_csv(E51 / "cross_equity.csv", index_col="date")
    actual = pd.read_csv(E50 / "equity.csv", index_col="date")
    for bp in (8, 18):
        np.testing.assert_allclose(cross[f"new_{bp}"], actual[f"B29_{bp}"], rtol=0, atol=1.0e-6)
    exclusions = pd.read_csv(E51 / "cross_omissions.csv")
    assert exclusions.excluded.is_unique and len(exclusions) == 77
    assert not exclusions.isna().any().any()
