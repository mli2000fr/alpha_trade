"""Chronology, restoration and paired comparisons for the E43 research study."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e43_deux_tailles import DOC, e, predict, simplify
from scripts.research.us_e43_replay import restoration, windows
from scripts.research.us_e43_review import decision, paired_windows


def test_simplification_only_restores_middle():
    x = pd.Series([0.5, 0.75, 1.0], index=[6, 7, 9])
    pd.testing.assert_series_equal(simplify(x), pd.Series([0.5, 1.0, 1.0], index=x.index))
    assert x.loc[7] == 0.75
    for bad in [0, 0.9, np.nan]:
        with pytest.raises(ValueError, match="Invalid E42"):
            simplify(pd.Series([bad]))


def test_new_fold_does_not_read_future_targets():
    rng = np.random.default_rng(2022)
    p = pd.DataFrame(rng.normal(size=(90, len(e.FULL))), columns=e.FULL)
    p["date"] = pd.bdate_range("2022-01-03", periods=90)
    p["symbol"] = "A"
    p["available"] = p.date + pd.Timedelta(days=15)
    p["net"] = [-0.05, 0.04, 0.2] * 30
    p["large"] = p.net.ge(0.15)
    quarter = pd.Period("2022Q2")
    first, log = predict(p, quarter)
    p.loc[p.available.ge(quarter.start_time), ["net", "large"]] = [0.03, False]
    second, log2 = predict(p, quarter)
    assert log == log2 and log[3] < quarter.start_time
    pd.testing.assert_frame_equal(first, second)


def test_restoration_only_changes_the_chosen_group():
    z = pd.DataFrame(
        {
            "symbol": ["A", "B", "A", "B"],
            "quarter": ["a", "a", "b", "b"],
            "B29": 1.0,
            "E42": [0.75, 0.5, 1.0, 0.75],
            "E43": [1.0, 0.5, 1.0, 1.0],
        }
    )
    old = z.copy()
    variants = {(k, s): v.tolist() for k, s, v in restoration(z, "E42")}
    assert variants["symbol", "B"] == [1.0, 0.5, 1.0, 0.75]
    assert variants["quarter", "a"] == [0.75, 0.5, 1.0, 1.0]
    assert {s for k, s, _ in restoration(z, "B29") if k == "symbol"} == {"B"}
    pd.testing.assert_frame_equal(old, z)


def test_dates_cover_complete_quarters_and_no_double_counting():
    dates = pd.bdate_range("2022-01-03", "2026-10-01")
    periods = list(windows(dates))
    early, main, continuous = periods[:3]
    assert early[2] == main[1] and continuous[1:] == (early[1], main[2])
    for n in (1, 2, 4):
        bounds = [(i, j) for k, i, j in periods if k == f"q{n}"]
        assert len(bounds) == 19 - n
        assert bounds[0][0] == early[1] and bounds[-1][1] == main[2]
        for i, j in bounds:
            assert dates[i:j].to_period("Q").nunique() == n
            assert dates[j].to_period("Q") != dates[j - 1].to_period("Q")


def test_regenerated_choices_match_archived_ones():
    x = pd.read_csv(DOC / "choices.csv")
    f = pd.read_csv(e.DOC / "choices.csv")
    assert len(x) == 8999
    pd.testing.assert_frame_equal(
        x.loc[x.date.ge("2023-01-01"), [*e.KEY, "E42"]].reset_index(drop=True), f[[*e.KEY, "E42"]]
    )
    logs = pd.read_csv(DOC / "training.csv").set_index("quarter")
    assert len(logs) == 18 and logs.training.iloc[:3].tolist() == [398, 828, 1201]
    assert (pd.to_datetime(logs.mature) < pd.PeriodIndex(logs.index, freq="Q").start_time).all()
    z = pd.read_csv(DOC / "proposals.csv")
    assert len(z) == 807 and z.date.lt(z.entry).all()
    assert z.groupby(z.date.ge("2023-01-01")).E43.apply(lambda s: s.eq(0.5).sum()).tolist() == [17, 82]
    assert z.E43.eq(simplify(z.E42)).all()
    assert z.E43.eq(0.5).equals(z.risk.ge(z.quarter.map(logs.q90)))


def test_paired_results_and_decision():
    runs = pd.read_csv(DOC / "accounts.csv")
    assert len(runs) == 54 * 6
    paired, counts = paired_windows(runs)
    assert len(paired) == 108
    hard = counts.query("period=='q4' and control=='E42'").set_index("bp")
    assert hard.wins.to_dict() == {8: 8, 18: 5}
    assert (counts.wins + counts.ties + counts.losses).eq(counts.n).all()
    main = runs.query("period=='main' and bp==8").set_index("arm")
    assert main.same.eq(656).all() and main.kept.eq(65).all()
    assert main.loc["E43", "end"] == pytest.approx(429994.15325, abs=1e-5)
    checks = decision(runs, counts, pd.read_csv(DOC / "tests.csv"), pd.read_csv(DOC / "restored.csv"))
    assert not checks["main_18_E42"] and not checks["top5_8_E42"]
    assert not checks["bootstrap_B29"] and not checks["bootstrap_E42"]
    runs.loc[0, "initial"] += 1
    with pytest.raises(ValueError, match="Unpaired"):
        paired_windows(runs)
