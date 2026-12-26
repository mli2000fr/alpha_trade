"""E33: causal training, quarterly trajectories and large-winner reconciliation."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e33_ventes_marges as e


def test_severity_and_acceleration():
    z = pd.DataFrame(dict(growth=[.3, .2, .2, .1, .2], growth_lag1=[.2, .1, .3, .2, .3],
                          growth_lag2=[.1, .2, .1, .3, .1], op_change=[0, 0, 0, 0, -.1],
                          op_change_lag1=0., op_change_lag2=0.))
    got = e.features(z)
    assert got.state.tolist() == ["stable_or_up", "interrupted", "recent", "persistent", "recent"]
    assert got.severity.tolist() == [0, 0, 1, 2, 2]
    assert got.growth_accel.tolist() == pytest.approx([0., .2, -.3, 0., -.3])


def test_availability_excludes_cutoff_and_unfinished_labels():
    z = pd.DataFrame(dict(date=pd.Timestamp("2023-12-01"),
                          available=pd.to_datetime(["2023-12-29", "2024-01-01", None, "2023-12-29"]),
                          stop3=1., large=[0., 0., 0., np.nan], net=-.05))
    assert e.training(z, 2024).index.tolist() == [0]


def test_one_filing_has_one_unit_of_weight():
    z = pd.DataFrame(dict(symbol=list("ABCDE"), accn=list("abcde"), growth=[-1., 0., .1, .2, .5],
                          stop3=[1, 1, 0, 1, 0]))
    pred, spec = e.fit(z, z, ["growth"], "stop3")
    more = pd.concat([z, *[z.iloc[:1]] * 10], ignore_index=True)
    again, updated = e.fit(more, z, ["growth"], "stop3")
    np.testing.assert_allclose(pred, again, atol=1e-8, rtol=0)
    assert spec["threshold"] == pytest.approx(updated["threshold"])


def test_gain_protection_never_exceeds_e26():
    p = pd.DataFrame(dict(B29=1., E26=[1., 1., 1., .25, 1., 1.], E31cap=.5, E32=.5,
                          rising=[True]*5+[False], severity=[2, 2, 1, 1, 0, np.nan],
                          snapshot_severity=0, group="weakening_up",
                          path_stop3_high=[True, True, False, False, True, False],
                          path_large_high=[False, True, True, True, True, False],
                          snapshot_stop3_high=False, snapshot_large_high=False))
    arms = e.sizing(p)
    assert arms.E33.tolist() == [.25, .5, 1., .25, 1., 1.]
    assert arms.trajectory.tolist() == [.5, .5, .75, .25, 1., 1.]
    assert arms.E33.le(p.E26).all() and arms.E33.ge(arms.risk_only).all()
    assert arms.E33.gt(0).all()


def test_shuffles_respect_annual_risk_and_severity_groups():
    p = pd.DataFrame(dict(date=pd.to_datetime(["2023-01-03"]*4 + ["2024-01-02"]), rising=True, E26=1.,
                          severity=[2, 2, 1, 0, 2], path_stop3_high=[True, True, True, False, True],
                          path_large_high=[False, True, True, False, False]))
    for _, f, movable, flexible in e.randomizations(p, n=5):
        assert movable == flexible == 2
        assert sorted(f[:2]) == [.25, .5]
        assert f[2:].tolist() == [.75, 1., .25]


def test_frozen_report():
    report = json.loads((e.DOC / "manifest.json").read_bytes())
    for name, expected in report["hashes"].items():
        if name.startswith(e.DOC.as_posix() + "/"):
            assert e.digest(e.DOC / name.split("/")[-1]) == expected
    assert report["sessions"] == 1190 and report["proposals"] == 860 and report["rising"] == 161
    assert not report["approved"]
    days = pd.read_csv(e.DOC / "training.csv", parse_dates=["last_available", "first_test"])
    assert (days.last_available.dt.year < days.year).all() and (days.first_test.dt.year == days.year).all()
    d = pd.read_csv(e.DOC / "decisions.csv")
    assert set(e.TARGETS + ["net", "available"]).isdisjoint(d.columns)
    np.testing.assert_array_equal(e.sizing(d), d[e.ARMS])
    w = pd.read_csv(e.DOC / "winners.csv")
    matched = w[w.arm.isin(["E33", "trajectory"]) & w.subset.eq("all")]
    assert matched.ref_large.eq(matched.retained).all() and len(matched) == 4
    assert matched.loc[matched.bp == 8, "retained"].eq(95).all()
    r = pd.read_csv(e.DOC / "portfolios.csv").set_index(["capital", "bp", "arm"])
    assert r.loc[(100000, 8, "trajectory"), "end"] == pytest.approx(465988.62, abs=.005)
