"""E41 portfolio controls and replay invariants."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e41_controls import random_mask
from scripts.research.us_e41_review import compare
from scripts.research.us_e41_tailles import ARMS, DOC, OUT, RULES, flags, panel, scale


@pytest.mark.parametrize("size", [75, 50, 0])
def test_no_recycling_and_no_mutation(size):
    guides = [{"A": 0.16, "B": 0.19, "C": 0.11}, {"A": 0.2}]
    x = scale(guides, [{"A", "C"}, set()], size)
    assert list(x[0]) == (["A", "B", "C"] if size else ["B"])
    assert x[0]["B"] == 0.19 and x[1] == {"A": 0.2}
    assert sum(x[0].values()) == pytest.approx(0.19 + 0.27 * size / 100)
    assert guides[0]["A"] == 0.16 and x[1] is not guides[1]


def test_reject_outside_guide_and_misaligned_calendar():
    with pytest.raises(ValueError, match="Outside"):
        scale([{"A": 0.12}], [{"B"}], 0)
    with pytest.raises(ValueError):
        scale([{"A": 0.12}], [], 50)
    with pytest.raises(ValueError):
        scale([{"A": 0.12}], [{"A"}], 25)


def test_matching_uses_symbol_and_day_not_just_number_of_winners():
    idx = pd.MultiIndex.from_tuples(
        [("2023-01-03", "A"), ("2023-01-04", "A"), ("2023-01-05", "B")], names=["entry", "symbol"]
    )
    base = pd.DataFrame({"pnl": [100.0, -40.0, 60.0], "big": [True, False, True]}, index=idx)
    book = base.copy()
    book["pnl"] = [50.0, -20.0, 60.0]
    r = compare(base, book, idx[:2], 50)
    assert r["kept"] == 2 and r["winner_share"] == 110 / 160
    assert (r["avoided"], r["sacrificed"]) == (20.0, 50.0)
    assert (r["direct_saved"], r["direct_missed"]) == (20.0, 50.0)
    with pytest.raises(ValueError):
        compare(base, book, idx[:2], 0)


def test_no_same_day_substitute():
    idx = pd.MultiIndex.from_tuples([("2025-01-02", "A")], names=["entry", "symbol"])
    base = pd.DataFrame({"pnl": [100.0], "big": [True]}, index=idx)
    with pytest.raises(ValueError, match="Extra"):
        compare(base, base.rename(index={"A": "B"}), idx, 0)


def test_random_allocations_only_use_eligible_proposals_within_year():
    z = pd.read_csv(DOC / "proposals.csv")
    rng = np.random.default_rng(42)
    for rule in RULES:
        chosen = random_mask(z, rule, rng)
        assert z.loc[chosen, "known_" + rule].all()
        year = z.date.str[:4]
        pd.testing.assert_series_equal(chosen.groupby(year).sum(), z[rule].groupby(year).sum(), check_names=False)
        assert sum(map(len, flags(z, chosen, 1190))) == chosen.sum()


def test_frozen_sources_and_panel():
    p = panel()
    assert len(p) == 9472
    assert p[RULES].sum().tolist() == [86, 552, 556, 264, 69, 368]
    z = pd.read_csv(DOC / "proposals.csv")
    assert len(z) == 860 and z[RULES].sum().tolist() == [4, 39, 40, 27, 6, 32]
    assert p.merge(z, on=["date", "symbol", *RULES], validate="1:1").shape[0] == len(z)


def test_portfolio_and_attribution():
    df = pd.read_csv(DOC / "summary.csv")
    assert len(df) == 38
    assert df.groupby("bp").arm.nunique().eq(19).all()
    np.testing.assert_allclose(df.delta, df.avoided - df.sacrificed + df.residual, atol=1e-6)
    partial = df[df["size"].isin([50, 75]) & df.bp.eq(8)]
    assert partial.same.eq(859).all() and partial.kept.eq(95).all()
    tests = pd.read_csv(DOC / "tests.csv")
    assert len(tests) == 90 and set(tests.arm) == set(ARMS)
    if (OUT / "equity.csv").exists():
        nav = pd.read_csv(OUT / "equity.csv")
        assert len(nav) == 1191
        for row in df.itertuples():
            assert row.end == pytest.approx(nav[f"{row.arm}_{row.bp}"].iloc[-1], abs=1e-6)
