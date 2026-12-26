"""E32 signal availability and independent sizing checks."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e32_hausses_fragiles as exp


def test_same_model_long_window_excludes_future_and_today():
    cal = pd.bdate_range("2022-01-03", periods=30)
    days = cal[[0, 1, 5, 15, 21, 22]]
    ranks = pd.DataFrame(dict(date=days, symbol="T", long_model_sha256=["a", "a", "b", "a", "a", "a"],
                              model_available_date=cal[0], long_probability=[.1, .6, .05, .8, .65, .99]))
    z = exp.long_history(ranks, cal)
    assert z.iloc[2].long_n == 0 and pd.isna(z.iloc[2].long)
    assert z.iloc[4].long_n == 2 and z.iloc[4].long_median == pytest.approx(.7) and z.iloc[4].long == 1
    assert z.iloc[5].long_n == 2 and z.iloc[5].long == 0
    pd.testing.assert_frame_equal(z.iloc[:5], exp.long_history(ranks.iloc[:5], cal))
    ranks.loc[1, "model_available_date"] = days[-1]
    with pytest.raises(ValueError):
        exp.long_history(ranks, cal)


def test_volume_two_windows_and_missing_data():
    data = np.ones((3, 60)) * 300
    data[:, -20:] = 200
    data[[0, 2], -5:] = 100
    data[2, 0] = np.nan
    got = exp.volume_features(data)
    assert got.volume.tolist()[:2] == [1, 0] and pd.isna(got.volume.iloc[2])
    assert got.ratio5.iloc[0] == .5 and got.ratio20.iloc[0] == pytest.approx(2/3)


def test_financial_acceleration_and_cash_gap():
    frame = pd.DataFrame(dict(growth=[.1, .1], growth_lag1=.2, growth_lag2=[.3, .15],
                              op_change=[.05, -.01], op_change_lag1=.06, op_change_lag2=[.07, .06],
                              cash_change=[.01, .01], delta_cash_change=-.06, delta_op_change=-.02))
    flags = exp.financial_flags(frame)
    assert flags.sales.tolist() == flags.margin.tolist() == flags.cash.tolist() == [1., 0.]


def test_sector_uses_only_previous_filings_and_excludes_subject():
    day = pd.Timestamp("2024-06-05")
    sample = pd.DataFrame({"date": [day], "symbol": ["T"], **{k: [0.] for k in exp.DELTAS}})
    tickers = list("TABCDE")
    reports = pd.DataFrame({"symbol": tickers + ["A"], "filed": [day - pd.Timedelta(days=2)]*6 + [day],
                            **{k: [-1, 2, 2, 2, -3, -3, -5] for k in exp.DELTAS}})
    sectors = pd.DataFrame(dict(symbol=tickers, sector="Tech", observed=day - pd.Timedelta(days=1)))
    r = exp.peer_snapshot(sample, reports, sectors).iloc[0]
    assert r.peers == 5 and r.sector_vote == 1
    sectors.loc[1, "observed"] = day
    late = exp.peer_snapshot(sample, reports, sectors).iloc[0]
    assert late.peers == 4 and pd.isna(late.sector_vote)
    assert exp.peer_snapshot(sample, reports, sectors, dated=False).sector_vote.item() == 1
    reports.loc[2, "filed"] = day - pd.Timedelta(days=131)
    assert exp.peer_snapshot(sample, reports, sectors, dated=False).peers.item() == 4


def test_caps_never_exceed_e26_and_permutations_preserve_sizes():
    pool = pd.DataFrame(dict(date=pd.Timestamp("2024-02-01"), matched=[1., 1., 1., 1., .25, .75],
                             group=["weakening_up"] * 5 + ["unchanged"], points=[0, 1, 2, 3, 0, np.nan],
                             cap=[.5, .5, .5, .5, .25, .75], static_sector_vote=1.,
                             **{k: 0. for k in exp.VOTES}))
    sizes = exp.sizing(pool)
    assert sizes.E32.tolist() == [.75, .75, .5, .25, .25, .75]
    assert sizes.static_sector.tolist() == [.75, .5, .25, .25, .25, .75]
    assert sizes.drop(columns="B29").le(pool.matched, axis=0).all().all()
    for _, f in exp.randomizations(pool, sizes.E32, 4):
        assert sorted(f[:4]) == sorted(sizes.E32.iloc[:4])
        assert f[4:].tolist() == [.25, .75]


def test_replay_report():
    report = json.loads((exp.DOC / "manifest.json").read_bytes())
    for name, expected in report["hashes"].items():
        if name.startswith(exp.DOC.as_posix() + "/"):
            assert exp.digest(exp.DOC / name.split("/")[-1]) == expected
    assert report["sessions"] == 1190 and report["proposals"] == 860
    pool = pd.read_csv(exp.DOC / "decisions.csv")
    assert pool.points.notna().sum() == 89 and pool.sector_vote.isna().all()
    assert pool.E32.ne(pool.E31cap).sum() == 50 and pool.E32.le(pool.E26).all()
    np.testing.assert_array_equal(exp.sizing(pool), pool[exp.ARMS])
    table = pd.read_csv(exp.DOC / "portfolios.csv").set_index(["capital", "bp", "arm"])
    assert table.loc[(100000, 8, "E31cap"), "end"] == pytest.approx(441094.09, abs=.005)
    assert table.loc[(100000, 8, "E32"), "end"] == pytest.approx(444568.51, abs=.005)
    assert not report["approved"]
