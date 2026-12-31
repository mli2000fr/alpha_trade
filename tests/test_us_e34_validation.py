"""Causality, matched populations and outage handling in E34."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e34_validation as e
from scripts.research.us_e34_concentration import samples
from scripts.research.us_e34_review import checks


def example():
    dates = pd.date_range("2022-03-31", periods=7, freq="QE")
    filings = dates + pd.Timedelta(days=30)
    q = pd.DataFrame(dict(symbol="A", accn=list("abcdefg"), q=[1, 2, 3, 4, 1, 2, 3],
                          filed=filings, tag="sales", end=dates, prior_end=dates-pd.DateOffset(years=1),
                          growth=[.6, .5, .4, .3, .2, .1, -.2], op_change=.1))
    for prefix in ("", "prior_"):
        q[prefix+"start"] = q[prefix+"end"].shift(1) + pd.Timedelta(days=1)
    for lag in (1, 2):
        for field in ("filed", "accn"):
            q[f"{field}_lag{lag}"] = q[field].shift(lag).where(q.index >= 2)
    p = q.loc[[5], ["symbol", "accn", "growth", "op_change", "filed", "filed_lag1", "filed_lag2"]].copy()
    for lag in (1, 2):
        for k in e.e33.SERIES:
            p[f"{k}_lag{lag}"] = q.at[5-lag, k]
    p["date"] = filings[5] + pd.Timedelta(days=2)
    return p.assign(rising=True, E26=1.).reset_index(drop=True), q


def test_depth_only_follows_preexisting_links():
    p, q = example()
    extended = e.extend(p, q)
    pd.testing.assert_frame_equal(extended, e.extend(p, q.iloc[:6]))
    assert extended.depth.item() == 6 and extended.accn_lag5.item() == "a"
    assert e.weights(extended, 2).item() == .75
    assert e.weights(extended, 3).item() == e.weights(extended, 6).item() == .5
    q.at[3, "accn_lag2"] = None
    short = e.extend(p, q)
    assert short.depth.item() == 4 and e.weights(short, 4).item() == .5
    assert e.weights(short, 5).item() == e.weights(short, 3, common=True).item() == 1.


def test_rejects_bad_dates_and_quarter_breaks():
    p, q = example()
    with pytest.raises(ValueError, match="stale"):
        e.extend(p.assign(date=p.filed), q)
    with pytest.raises(ValueError, match="stale"):
        e.extend(p.assign(date=p.filed + pd.Timedelta(days=131)), q)
    q.at[1, "tag"] = "other"
    with pytest.raises(ValueError, match="Discontinuous"):
        e.extend(p, q)


def test_severity_and_never_raise_e26():
    p, q = example()
    z = e.extend(p, q)
    z["growth_lag3"] = -.1
    assert e.weights(z, 3).item() == .5
    assert e.weights(z, 4).item() == .75
    z["op_change"] = -.1
    assert e.weights(z, 2).item() == .5
    z["E26"] = .25
    assert all(e.weights(z, d).item() == .25 for d in e.DEPTHS)
    with pytest.raises(ValueError):
        e.weights(z, 1)


def test_outages_are_paired_and_persistent():
    p = pd.DataFrame(dict(symbol=list("ABCDEFGH") * 2, E26=1., trajectory=.5, changed=True))
    for _, pct, mask in e.missing(p, trials=3):
        np.testing.assert_array_equal(mask[:8], mask[8:])
        assert mask.sum() == round(8 * pct/100) * 2
    for _, symbols, f in samples(p, count=3):
        assert len(set(symbols)) == 5
        np.testing.assert_array_equal(f, np.where(p.symbol.isin(symbols), 1., .5))


def test_report_and_decision():
    report = json.loads((e.DOC / "manifest.json").read_bytes())
    for name, expected in report["hashes"].items():
        if name.startswith(e.DOC.as_posix() + "/"):
            assert e.digest(e.DOC / name.split("/")[-1]) == expected
    assert report["sessions"] == 1190 and report["rising"] == 285 and report["documented"] == 161
    assert not report["propose_virtual"]
    p = pd.read_csv(e.DOC / "decisions.csv")
    assert p.depth.eq(6).sum() == 149
    np.testing.assert_array_equal(e.weights(p), p.trajectory)
    for d in e.DEPTHS:
        matched = e.weights(p, d, common=True)
        assert np.all(matched[p.depth < 6] == p.E26[p.depth < 6])
    runs, refs, outages, five = [pd.read_csv(e.DOC / f"{n}.csv")
                                for n in ("sensitivity", "references", "missing", "five_random")]
    criteria, _, result = checks(runs, refs, outages, five)
    assert result.grid_wins.tolist() == [25, 25]
    assert all([k for k, v in flags.items() if not v] == ["top5"] for flags in criteria.values())
    assert result.top5_advantage.tolist() == pytest.approx([-11633.80, -788.59], abs=.01)
