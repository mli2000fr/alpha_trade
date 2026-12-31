"""No broker, trained weights or network needed for the E55 checks."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e55_consensus import DOC, RULES, check, proposals
from scripts.research.us_e55_review import paired


def test_weights_late_votes_and_expiry():
    dates = pd.bdate_range("2026-03-02", periods=22)
    days = [SimpleNamespace(signal=a, day=b.date()) for a, b in zip(dates[:-1], dates[1:], strict=True)]
    paths = [[{} for _ in range(21 - delay)] for delay in (0, 5, 10, 15)]
    for k in range(4):
        paths[k][15 - 5 * k] = {"A": (0.12, 1)}
        if k < 3:
            paths[k][15 - 5 * k]["B"] = (0.14, 2)
        if k < 2:
            paths[k][15 - 5 * k]["C"] = (0.1, 3)
            paths[k][15 - 5 * k]["D"] = (0.1, 4)
            paths[k][15 - 5 * k]["E"] = (0.1, 5)
    paths[2][6] = {"C": (0.08, 1)}
    paths[2][8] = {"D": (0.08, 1)}
    paths[2][10] = {"E": (0.08, 1)}
    paths[0][0] = {"F": (0.2, 1)}
    plans, records = proposals(paths, days)
    assert plans["vote1"][0] == {"F": 0.05}
    assert plans["all4"][15] == {"A": 0.12}
    assert plans["min3"][15] == pytest.approx({"A": 0.12, "B": 0.14})
    assert plans["split"][15] == pytest.approx({"A": 0.12, "B": 0.07})
    assert plans["rise3"][16] == {"C": 0.08}
    assert not plans["rise3"][18] and plans["rise5"][18] == {"D": 0.08}
    assert not plans["rise5"][20]
    assert all(r["signal"] < r["date"] for r in records)


def test_same_day_pairing_not_pooled_by_order():
    frame = pd.DataFrame(
        {
            "arm": "E49",
            "votes": [4, 4, 4, 1, 1, 4, 2],
            "date": [1, 2, 2, 2, 3, 4, 4],
            "net": [0.9, 0.05, 0.15, 0.1, 0.02, 0.1, -0.1],
        }
    )
    paired_days = paired(frame)
    x = paired_days[paired_days.threshold == 4]
    assert x.date.tolist() == [2, 4]
    np.testing.assert_allclose(x.delta, [0, 0.2], atol=1.0e-10)


def test_reproduction_and_dates():
    rows = pd.read_csv(DOC / "runs.csv")
    check(rows)
    assert len(rows) == 2064 and rows.groupby(["period", "start", "arm", "bp"])["mode"].nunique().eq(len(RULES)).all()
    assert rows.exposure.between(0, 1.01).all() and rows.dd.le(0).all()
    a = rows[rows["mode"] == "all4"]
    np.testing.assert_allclose(a.before, 100000)
    x = pd.read_csv(DOC / "equity.csv")
    keys = ["arm", "mode", "date"]
    ref, full = [x[x.period == k].set_index(keys).nav for k in ("reference", "continuous")]
    np.testing.assert_allclose(ref, full.loc[ref.index], rtol=0, atol=1.0e-6)


def test_trades_have_required_support_and_complete_probe_horizons():
    votes = pd.read_csv(DOC / "votes.csv", dtype={"pilots": str})
    assert votes.votes.eq(votes.pilots.str.len()).all()
    assert votes.signal.lt(votes.date).all()
    orders = pd.read_csv(DOC / "orders.csv")
    entries = orders[orders.reason == "OPEN"].rename(columns={"day": "date"})
    controls = entries.merge(votes, on=["arm", "period", "symbol", "date"], validate="m:1")
    assert len(controls) == len(entries)
    assert controls[controls["mode"] == "all4"].votes.eq(4).all()
    assert controls[controls["mode"].isin(["min3", "split"])].votes.ge(3).all()
    for window in (3, 5):
        proposed = controls[controls["mode"] == f"rise{window}"]
        assert (proposed.votes.ge(3) | proposed[f"join{window}"]).all()
    probes = pd.read_csv(DOC / "probes.csv")
    expected = votes[votes.period.eq("continuous") & votes.i.between(15, 187)]
    keys = ["arm", "symbol", "date", "votes"]
    assert probes[keys].equals(expected[keys].reset_index(drop=True))
    assert probes.exit_date.ge(probes.date).all() and np.isfinite(probes.net).all()


def test_exclusions_are_paired():
    x = pd.read_csv(DOC / "omissions.csv")
    assert x["count"].eq(x.excluded.str.split().str.len()).all()
    for (_, basis, _), group in x.groupby(["arm", "basis", "count"]):
        assert group.excluded.nunique() == 1
        assert set(group["mode"]) == {basis, "vote1", "single"}
