"""E47 timing, allocations, controlled replays and ticker identity sensitivity."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e47_essoufflement import ARMS, DOC, RULES, attach, old, signals
from scripts.research.us_e47_identity import exclusions
from scripts.research.us_e47_replay import permute
from scripts.research.us_e47_review import decision


def sample():
    p = pd.Series(
        [100.0] * 5 + [100.0, 97.0, 94.0, 90.0, 89.0, 88.0, 87.0, 88.0, 89.0],
        index=pd.bdate_range("2020-02-01", periods=14),
    )
    return p, pd.Series(2, index=p.index[11:])


def test_reference_windows_and_stabilization():
    p, state = sample()
    t = signals(p, state)
    assert t.prior3.iloc[0] == pytest.approx(-0.10)
    assert t.recent3.iloc[0] == pytest.approx(87 / 90 - 1)
    assert t.E47.tolist() == [0.5, 1.0, 0.0]
    assert t.phase.tolist() == ["slower", "stable", "outside"]
    assert signals(p, state - 1).E47.eq(0).all()
    p.iloc[11] = 81
    assert signals(p, state).E47.iloc[0] == 0
    p.iloc[11] = 90
    assert signals(p, state).phase.iloc[0] == "outside"


def test_no_lookahead_and_bad_dates():
    p, state = sample()
    x = signals(p, state)
    p.iloc[-1] = 170
    pd.testing.assert_frame_equal(x.iloc[:-1], signals(p, state).iloc[:-1])
    with pytest.raises(ValueError):
        signals(p, state.iloc[::2])
    with pytest.raises(ValueError):
        signals(p.iloc[2:], state)
    with pytest.raises(ValueError):
        signals(p.iloc[::-1], state)


def test_inputs_and_amounts():
    z = pd.read_csv(DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip")
    orig = pd.read_csv(old.DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip")
    d = pd.read_csv(DOC / "signals.csv", index_col="date", parse_dates=True, float_precision="round_trip")
    pd.testing.assert_frame_equal(z, attach(orig, d), check_exact=True)
    for a in RULES:
        assert z[a].between(z.E44, z.blanket).all()
    np.testing.assert_allclose(z.E47, z.E44 + z.fraction47 * (z.E43 - z.E44))
    assert z.groupby("date").fraction47.nunique().max() == 1
    assert z.loc[z.date.ge("2023") & z.eligible46, "fraction47"].value_counts().to_dict() == {0.0: 74, 0.5: 20, 1.0: 2}


def test_permutations_preserve_whole_dates_by_year():
    z = pd.read_csv(DOC / "proposals.csv", parse_dates=["date"])
    s = permute(z, np.random.default_rng(42))
    assert s[~z.eligible46].eq(0).all()
    assert s.groupby(z.date).nunique().eq(1).all()
    for _, g in z.drop_duplicates("date").groupby(z.date.dt.year):
        assert sorted(s.loc[g.index]) == sorted(g.fraction47)


def test_ticker_mapping_and_effective_session():
    z = pd.DataFrame(
        {
            "entry": ["2026-03-26"] + ["2026-04-08"] * 3 + ["2026-05-08"] * 2,
            "symbol": ["AGNT", "AGNT", "EXPI", "XYZ", "AGNT", "EXPI"],
        }
    )
    m = exclusions(z)
    assert m["drop_duplicate"].tolist() == [False, True, False, False, False, True]
    assert m["drop_stale"].tolist() == [True, True, False, False, False, True]
    assert m["exclude_pair_day"].sum() == 4


def test_paired_results_and_decision():
    runs = pd.read_csv(DOC / "accounts.csv")
    assert len(runs) == 57 * 2 * len(ARMS)
    assert runs.groupby(["bp", "period", "start"]).initial.nunique().eq(1).all()
    t = pd.read_csv(DOC / "phases.csv").query("bp==8")
    assert (t.proposals.sum(), t.closed.sum(), t.large.sum()) == (96, 92, 16)
    assert t[t.phase.ne("no_slowdown")].large.sum() == 1
    checks = decision(runs, pd.read_csv(DOC / "stability.csv"), pd.read_csv(DOC / "tests.csv"))
    assert checks["capital_8_E44"] and checks["risk_8"]
    assert not checks["capital_8_switch"] and not checks["risk_18"] and not checks["rebound60_8"]
    assert not checks["bootstrap_E44"]


def test_duplicate_changes_apparent_advantage():
    x = pd.read_csv(DOC / "identity.csv").query("bp==8").pivot(index="mode", columns="arm", values="end")
    gap = x.E47 - x.E44
    assert gap.original == pytest.approx(11750.43, abs=0.01)
    assert gap.drop_duplicate == pytest.approx(3509.32, abs=0.01)
    assert x.E47.lt(x.E43).all()
