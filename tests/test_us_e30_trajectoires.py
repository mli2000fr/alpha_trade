"""E30 common-date, signal timing and sizing checks."""

import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e30_trajectoires as exp


def inputs():
    t = pd.bdate_range("2020-01-01", periods=285)
    spy = pd.Series(100 + np.arange(len(t)) * .05, index=t)
    sectors = pd.DataFrame(100., columns=range(11), index=t)
    return spy, sectors, spy * 0 + .45, spy * 0 - .01, 1 - spy * .002


def test_strict_majority_and_abstention():
    obs = [pd.Series(row) for row in ([1, 1, 1, 1], [1, 1, 0, 1], [0, 1, 0, 1], [0, -1, 0, np.nan])]
    np.testing.assert_equal(exp.vote(obs).values, [0, 1, 0, np.nan])
    data = inputs()
    data[1].iloc[:200] = np.nan
    x = exp.trajectories(*data)
    assert x.sectors.iloc[:260].isna().all()
    assert x.points.iloc[259] == 5 and x.points.iloc[260] == 6
    assert x.E30.iloc[-1] and x.no_sector.iloc[-1]


def test_no_future_information():
    data = inputs()
    reference = exp.trajectories(*data).iloc[:240]
    for series in data:
        series.iloc[240:] = -1
    pd.testing.assert_frame_equal(reference, exp.trajectories(*data).iloc[:240])


def test_threshold_and_score_gap():
    spy, etf, rising, net, score = inputs()
    net[:] = .02
    rising[:] = .51
    x = exp.trajectories(spy, etf, rising, net, score)
    assert x.points.iloc[-1] == 4 and x.E30.iloc[-1] and not x.no_sector.iloc[-1]
    score.iloc[-4] = np.nan
    y = exp.trajectories(spy, etf, rising, net, score)
    assert pd.isna(y.decline.iloc[-1]) and not y.E30.iloc[-1] and y.opposite.iloc[-1]


def test_shifts_only_touch_reducible_proposals():
    pool = pd.DataFrame({"matched": [1., .25, 1., .75, .25, .75]})
    gate = np.array([True, False, False, True, True, False])
    np.testing.assert_equal(exp.factors(pool, gate), [1., 1., 1., .75, .25, 1.])
    controls = list(exp.placebos(pool, gate))
    assert len(controls) == 3
    for _, f in controls:
        assert (f < 1).sum() == 2 and np.all((f == 1) | (f == pool.matched))


def test_archived_e30_references():
    doc = exp.DOC
    if not (doc / "manifest.json").is_file():
        pytest.skip("Offline report unavailable")
    report = json.loads((doc / "manifest.json").read_bytes())
    for name, value in report["hashes"].items():
        if name.startswith(doc.as_posix() + "/"):
            assert exp.digest(doc / name.split("/")[-1]) == value
    runs = pd.read_csv(doc / "portfolios.csv").set_index(["capital", "bp", "arm"])
    assert runs.loc[(4000, 8, "B29"), "end"] == pytest.approx(15160.96, abs=.005)
    assert runs.loc[(4000, 8, "E26"), "end"] == pytest.approx(17169.14, abs=.005)
    proposals = pd.read_csv(doc / "decisions.csv", parse_dates=["date"])
    daily = pd.read_csv(doc / "signals.csv", parse_dates=["date"]).set_index("date")
    assert len(daily) == report["sessions"] == 1190
    assert len(proposals) == report["proposals"] == 860
    np.testing.assert_equal(exp.factors(proposals.rename(columns={"E26": "matched"}),
                                        proposals.date.map(daily.E30)), proposals.E30.values)
    assert (proposals.E30 < 1).sum() == 47 and (proposals.E26 < 1).sum() == 97
    assert not report["approved"]
